"""Offline regression tests for E3.6 payloads, references and retry receipts."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

import run_e36_fill_only_single_batch as e36


class FillOnlyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.real, cls.references, _, _, _ = e36.prepare(37)

    def fixture(self, k=37):
        ids = [f'chunk-{i:02d}' for i in range(k)]
        jobs = [{'candidate_id': f'q{i}', 'question': f'Question {i}', 'healthy': True,
                 'hygiene': 'self_contained', 'pool': ids[7:], 'v4_order': ids} for i in range(2)]
        chunks = {c: {'member_document_ids': ['doc'], 'member_locators': [{'locator': {'paragraph_number': 1}}],
                      'content': c} for c in ids}
        docs = {'doc': {'title': 'Example'}}
        qrels = {j['candidate_id']: ({ids[0]}, '') for j in jobs}
        prior = {'scores': {c: int(c[-2:]) % 10 for c in ids[7:]}, 'latency_s': 5}
        refs = {j['candidate_id']: {'frozen': ids[:10], 'cached_k37': ids[:10], 'cached_same_k': ids[:10],
                'e35_k40': ids[:10], 'e34': prior, 'e35': prior} for j in jobs}
        plan = {'pool_k': k, 'batch_size': k - 7, 'stratified_60_ids': ['q0', 'q1']}
        return plan, jobs, refs, chunks, docs, qrels

    def fake_open(self, request, timeout, *, sent, replies, k):
        payload = json.loads(request.data)
        self.assertEqual(payload['model'], e36.scored.MODEL)
        self.assertEqual(payload['temperature'], 0)
        self.assertEqual(payload['max_tokens'], 450)
        self.assertEqual(payload['thinking'], {'type': 'disabled'})
        self.assertEqual(payload['messages'][0]['content'], e36.scored.SYSTEM)
        body = json.loads(payload['messages'][1]['content'])
        rows = body['candidates']
        self.assertEqual([r[0] for r in rows], list(range(1, k - 6)))
        self.assertEqual([r[3] for r in rows], [f'chunk-{i:02d}' for i in range(7, k)])
        sent.append(body['question'])
        event = replies.pop(0)
        if event == 'URLError':
            raise URLError('mock timeout')
        if type(event) is int:
            raise HTTPError(request.full_url, event, 'mock', None, io.BytesIO(b'{}'))
        pairs = [[r[0], int(r[3][-2:]) % 10] for r in rows]
        text = 'first response malformed' if event == 'malformed' else json.dumps(pairs)
        raw = {'choices': [{'finish_reason': 'stop', 'message': {'content': text}}],
               'usage': {'prompt_tokens': 100, 'completion_tokens': 20}}
        response = io.BytesIO(json.dumps(raw).encode())
        response.status = 200
        return response

    def mocks(self, k, replies, sent):
        stack = contextlib.ExitStack()
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        gateway = stack.enter_context(patch.object(e36, 'gateway',
                          return_value=('https://ai-diag.ragfinance.ir/v1/chat/completions', 'test')))
        opener = stack.enter_context(patch.object(e36.scored.urllib.request, 'build_opener'))
        sleeper = stack.enter_context(patch.object(e36.time, 'sleep'))
        opener.return_value.open.side_effect = lambda request, timeout: self.fake_open(
            request, timeout, sent=sent, replies=replies, k=k)
        return stack, gateway, sleeper

    def test_exact_payload_and_one_batch_with_limit_offset_resume(self):
        for k in (32, 37, 40):
            with self.subTest(k=k), tempfile.TemporaryDirectory() as tmp:
                sent = []
                stack, gateway, sleep = self.mocks(k, ['ok', 'ok'], sent)
                with stack:
                    fixture = self.fixture(k)
                    directory = Path(tmp)
                    dry = e36.run(*fixture, directory, limit=1)
                    self.assertEqual(dry['attempts'], 0)
                    gateway.assert_not_called()
                    first = e36.run(*fixture, directory, live=True, limit=1, offset=1)
                    self.assertEqual(first['attempts'], 1)
                    self.assertEqual(sent, ['Question 1'])
                    self.assertEqual(first['slices']['full']['paired']['e35_k40']['score_pairs'], k - 7)
                    complete = e36.run(*fixture, directory, live=True, limit=1)
                    self.assertEqual(complete['status'], 'PASS')
                    self.assertEqual(complete['paired_latency']['stratified_60']['e35']['n'], 2)
                    e36.run(*fixture, directory, live=True)
                    self.assertEqual(sent, ['Question 1', 'Question 0'])
                    sleep.assert_not_called()

    def test_504_and_urlerror_retry_with_backoff_and_usage(self):
        for event in (504, 'URLError'):
            with self.subTest(event=event), tempfile.TemporaryDirectory() as tmp:
                sent = []
                stack, _, sleep = self.mocks(37, [event, 'malformed', 'ok'], sent)
                with stack:
                    directory = Path(tmp)
                    summary = e36.run(*self.fixture(), directory, live=True, limit=1)
                    self.assertEqual(sent, ['Question 0'] * 3)
                    self.assertEqual(summary['prompt_tokens'], 200)
                    self.assertEqual(summary['prompt_tokens_missing_attempts'], 1)
                    self.assertEqual(summary['transport_backoff_total_s'], 4)
                    self.assertEqual(summary['invalid'], 0)
                    self.assertFalse(summary['cost_complete'])
                    archived = list((directory / 'http_failures' / 'q0').glob('*.json'))
                    self.assertEqual(len(archived), 1)
                    self.assertEqual(e36.load(archived[0])['disposition'], 'retry_transport')
                    sleep.assert_called_once_with(4)

    def test_429_hard_stop_and_clean_explicit_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            sent = []
            stack, _, sleep = self.mocks(37, [429, 'ok'], sent)
            with stack:
                fixture = self.fixture()
                with self.assertRaisesRegex(RuntimeError, 'transport error'):
                    e36.run(*fixture, directory, live=True)
                self.assertEqual(sent, ['Question 0'])
                self.assertFalse((directory / 'q0.result.json').exists())
                summary = e36.run(*fixture, directory, live=True, limit=1)
                self.assertEqual(sent, ['Question 0', 'Question 0'])
                self.assertEqual(summary['blocking_429s'], 1)
                self.assertEqual(summary['attempts'], 2)
                self.assertEqual(summary['completed'], 1)
                sleep.assert_not_called()

    def test_second_504_stops_and_resume_after_receipt_sends_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            sent = []
            stack, _, sleep = self.mocks(37, [504, 504, 'ok'], sent)
            with stack:
                fixture = self.fixture()
                with self.assertRaisesRegex(RuntimeError, 'transport error'):
                    e36.run(*fixture, directory, live=True)
                sleep.assert_called_once_with(4)
                self.assertEqual(sent, ['Question 0'] * 2)
                e36.run(*fixture, directory, live=True, limit=1)
                (directory / 'q0.result.json').unlink()
                report = e36.run(*fixture, directory, live=True, limit=1)
                self.assertEqual(report['completed'], 1)
                self.assertEqual(len(sent), 3)
                self.assertEqual(report['other_transport_errors'], 2)

    def test_full_v4_rank_then_fill_pool_order(self):
        _, (job, *_), *_ = self.fixture()
        job['pool'] = ['unranked-b', 'chunk-10', 'unranked-a', 'chunk-09']
        scores = {c: 7 for c in job['pool']}
        record = {'valid': True, 'scores': scores,
                  'ordered': ['chunk-09', 'chunk-10', 'unranked-b', 'unranked-a']}
        top = e36.ranking(job, record)
        self.assertEqual(top[:7], job['v4_order'][:7])
        self.assertEqual(top[7:], ['chunk-09', 'chunk-10', 'unranked-b'])

    def test_pinned_ids_metrics_and_frozen_hashes(self):
        self.assertEqual(self.real['stratified_60_ids'], e36.load(e36.E35_K40 / 'plan.json')['stratified_60_ids'])
        ids = self.real['stratified_60_ids']
        self.assertEqual(len(ids), 60)
        by_id = {j['candidate_id']: j for j in self.real['jobs']}
        self.assertEqual(sum(by_id[q]['healthy'] for q in ids), 31)
        self.assertEqual(len(self.real['jobs']), 297)
        self.assertTrue(all(len(by_id[q]['pool']) == 30
                            and not set(by_id[q]['pool']).intersection(by_id[q]['v4_order'][:7]) for q in ids))
        self.assertTrue(all('e35' in self.references[q] for q in ids))


if __name__ == '__main__':
    unittest.main()
