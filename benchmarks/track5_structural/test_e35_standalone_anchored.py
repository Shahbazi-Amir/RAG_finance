"""Offline regression tests for E3.5 standalone requests and cached reporting."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import run_e35_standalone_anchored as e35


class StandaloneTests(unittest.TestCase):
    def fixture(self, k):
        pool = [f'chunk-{i:02d}' for i in range(k)]
        v4 = pool[::-1]
        jobs = [{'candidate_id': f'q{i}', 'question': f'Question {i}', 'healthy': True,
                 'hygiene': 'self_contained', 'pool': pool, 'v4_order': v4}
                for i in range(3)]
        chunks = {cid: {'member_document_ids': ['doc'], 'member_locators': [{'locator': {'paragraph_number': 1}}],
                        'content': cid} for cid in pool}
        docs = {'doc': {'title': 'Example'}}
        qrels = {j['candidate_id']: ({v4[0]}, '') for j in jobs}
        scores = {cid: int(cid[-2:]) % 10 for cid in pool}
        reference = {j['candidate_id']: {'frozen': v4[:10], 'simulation': v4[:10],
                     'response': {'scores': scores, 'latency_s': 14.0}} for j in jobs}
        plan = {'batches': k // 20, 'e34_baseline_latency': e35.e34.latency([14.41, 47.92])}
        return plan, jobs, reference, chunks, docs, qrels

    def fake_open(self, request, timeout, *, sent, retry, block):
        payload = json.loads(request.data)
        self.assertEqual(payload['model'], e35.e34.scored.MODEL)
        self.assertEqual(payload['temperature'], 0)
        self.assertEqual(payload['thinking'], {'type': 'disabled'})
        self.assertEqual(payload['messages'][0]['content'], e35.e34.scored.SYSTEM)
        body = json.loads(payload['messages'][1]['content'])
        rows = body['candidates']
        self.assertEqual(len(rows), 20)
        head = rows[0][3]
        entry = body['question'], head
        sent.append(entry)
        if block and head == 'chunk-00':
            raise HTTPError(request.full_url, 429, 'blocked', None, io.BytesIO(b'{}'))
        pairs = [[row[0], int(row[3][-2:]) % 10] for row in rows]
        if retry and head == 'chunk-00' and sent.count(entry) == 1:
            pairs[1][0] = pairs[0][0]
        raw = {'choices': [{'finish_reason': 'stop', 'message': {'content': json.dumps(pairs)}}],
               'usage': {'prompt_tokens': 100, 'completion_tokens': 20}}
        response = io.BytesIO(json.dumps(raw).encode())
        response.status = 200
        return response

    def test_batch_shapes_resume_parse_retry_and_scope(self):
        for k in (40, 60):
            with self.subTest(k=k), tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()),                     patch.object(e35, 'gateway', return_value=('https://ai-diag.ragfinance.ir/v1/chat/completions', 'test')) as gateway,                     patch.object(e35.e34.scored.urllib.request, 'build_opener') as opener:
                fixture = self.fixture(k)
                directory = Path(tmp)
                sent = []
                opener.return_value.open.side_effect = lambda request, timeout: self.fake_open(
                    request, timeout, sent=sent, retry=True, block=False)
                e35.run(*fixture, directory, limit=1)
                gateway.assert_not_called()
                first = e35.run(*fixture, directory, live=True, limit=1, offset=1)
                self.assertEqual(first['attempts'], k // 20 + 1)
                self.assertEqual(first['paired']['score_pairs'], k)
                self.assertAlmostEqual(first['paired']['pooled_score_spearman'], 1.0)
                self.assertEqual({q for q, _ in sent}, {'Question 1'})
                self.assertEqual({h for _, h in sent}, {f'chunk-{i:02d}' for i in range(k // 20)})
                second = e35.run(*fixture, directory, live=True, limit=1, offset=1)
                self.assertEqual(second['completed'], 2)
                self.assertEqual(len(sent), 2 * (k // 20 + 1))
                e35.run(*fixture, directory, live=True, offset=1)
                self.assertEqual(len(sent), 2 * (k // 20 + 1))
                mini = (fixture[0], fixture[1][1:2], *fixture[2:])
                subset = e35.run(*mini, directory)
                self.assertEqual(subset['attempts'], k // 20 + 1)
                self.assertEqual(subset['status'], 'PASS')
                self.assertEqual(subset['known_cost_toman'], (k // 20 + 1) * 5.76)

    def test_blocking_429_archived_and_successful_batch_reused(self):
        fixture = self.fixture(60)
        sent = []
        blocked = True
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()),                 patch.object(e35, 'gateway', return_value=('https://ai-diag.ragfinance.ir/v1/chat/completions', 'test')),                 patch.object(e35.e34.scored.urllib.request, 'build_opener') as opener:
            opener.return_value.open.side_effect = lambda request, timeout: self.fake_open(
                request, timeout, sent=sent, retry=False, block=blocked)
            directory = Path(tmp)
            with self.assertRaisesRegex(RuntimeError, 'transport error'):
                e35.run(*fixture, directory, live=True)
            self.assertFalse((directory / 'q0.result.json').exists())
            self.assertEqual(len(sent), 3)
            blocked = False
            summary = e35.run(*fixture, directory, live=True, limit=1)
            self.assertEqual(len(sent), 4)
            self.assertEqual(summary['blocking_429s'], 1)
            self.assertEqual(summary['prompt_tokens_missing_attempts'], 1)

    def test_stratified_reproducibility_and_frozen_hashes(self):
        _, _, qrels, questions, trace = e35.e34.load_holdout()
        self.assertEqual(len(trace), 297)
        jobs = [{'candidate_id': row['candidate_id'],
                 'healthy': qrels[row['candidate_id']][0] <= set(row['final']['top10'])} for row in trace]
        a = e35.stratified_ids(jobs)
        b = e35.stratified_ids(jobs[::-1])
        self.assertEqual(a, b[::-1])
        self.assertEqual(len(a), 60)
        flags = {job['candidate_id']: job['healthy'] for job in jobs}
        self.assertEqual(sum(flags[q] for q in a), 31)
        self.assertTrue(set(a).isdisjoint(e35.e34.EXCLUDED))
        self.assertEqual(e35.hygiene('چه چیزی می‌تواند اتفاق بیفتد؟'), 'context_dependent')
        self.assertEqual(e35.hygiene('گام دوم چیست؟'), 'context_dependent')
        self.assertEqual(e35.hygiene('اولین گام مدیریت هزینه‌ها چیست؟'), 'self_contained')
        self.assertEqual(len({questions[q] for q in a}), 60)


if __name__ == '__main__':
    unittest.main()
