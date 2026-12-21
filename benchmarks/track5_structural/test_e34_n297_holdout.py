"""Offline regression checks for the E3.4 runner."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import run_e34_n297_holdout as holdout


class E34Tests(unittest.TestCase):
    def fixture(self):
        rr = [f'chunk-{i:03d}' for i in range(100)]
        jobs = [{'candidate_id': f'q{i}', 'question': f'Question {i}', 'hygiene': 'self_contained',
                 'healthy': True, 'rr100': rr, 'v4_order': rr[::-1], 'v4_anchored80': rr[:80]}
                for i in range(4)]
        chunks = {cid: {'member_document_ids': ['doc'], 'member_locators': [{'locator': {'paragraph_number': 1}}],
                        'content': cid} for cid in rr}
        documents = {'doc': {'title': 'Title'}}
        qrels = {job['candidate_id']: ({rr[-1]}, '') for job in jobs}
        return {'jobs': jobs}, chunks, documents, qrels

    def test_limit_offset_resume_request_retry_and_accounting(self):
        plan, chunks, documents, qrels = self.fixture()
        sent = []
        first_batch_attempts = 0

        def open_mock(request, timeout):
            nonlocal first_batch_attempts
            payload = json.loads(request.data)
            user = json.loads(payload['messages'][1]['content'])
            expected = {'model': holdout.scored.MODEL, 'temperature': 0, 'max_tokens': 450,
                        'thinking': {'type': 'disabled'}}
            self.assertEqual({k: payload[k] for k in expected}, expected)
            self.assertEqual(payload['messages'][0]['content'], holdout.scored.SYSTEM)
            self.assertEqual(timeout, 120)
            rows = user['candidates']
            self.assertEqual(len(rows), 25)
            first_chunk = rows[0][3]
            sent.append((user['question'], first_chunk))
            pairs = [[row[0], 1] for row in rows]
            if (user['question'], first_chunk) == ('Question 1', 'chunk-000'):
                first_batch_attempts += 1
                if first_batch_attempts == 1:
                    pairs[1][0] = pairs[0][0]
            raw = {'choices': [{'finish_reason': 'stop', 'message': {'content': json.dumps(pairs)}}],
                   'usage': {'prompt_tokens': 100, 'completion_tokens': 20}}
            response = io.BytesIO(json.dumps(raw).encode())
            response.status = 200
            return response

        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()),                 patch.object(holdout, 'gateway', return_value=('https://ai-diag.ragfinance.ir/v1/chat/completions', 'test')) as gateway,                 patch.object(holdout.scored.urllib.request, 'build_opener') as opener:
            opener.return_value.open.side_effect = open_mock
            directory = Path(tmp)
            offline = holdout.run(plan, chunks, documents, qrels, directory, limit=1)
            gateway.assert_not_called()
            self.assertEqual(offline['slices']['full']['scored'], 0)
            first = holdout.run(plan, chunks, documents, qrels, directory, live=True, offset=1, limit=1)
            self.assertEqual(first['api']['attempts'], 5)
            self.assertEqual(first['api']['prompt_tokens'], 500)
            self.assertEqual(first['api']['completion_tokens'], 100)
            self.assertEqual(first['api']['known_cost_toman'], 28.8)
            self.assertEqual({q for q, _ in sent}, {'Question 1'})
            receipt = (directory / 'q1.result.json').read_bytes()
            second = holdout.run(plan, chunks, documents, qrels, directory, live=True, offset=1, limit=1)
            self.assertEqual(second['slices']['full']['scored'], 2)
            self.assertEqual(len(sent), 9)
            self.assertEqual((directory / 'q1.result.json').read_bytes(), receipt)
            self.assertFalse((directory / 'q0.result.json').exists())
            complete = holdout.run(plan, chunks, documents, qrels, directory, live=True)
            self.assertEqual(complete['slices']['full']['scored'], 4)
            self.assertEqual(complete['status'], 'FAIL')  # Recall ties frozen.
            self.assertFalse(complete['gates']['recall_beats_frozen'])
            self.assertEqual(len(sent), 17)
            holdout.run(plan, chunks, documents, qrels, directory, live=True)
            self.assertEqual(len(sent), 17)
            self.assertEqual(gateway.call_count, 3)

    def test_blocking_429_archived_and_paid_batches_reused(self):
        plan, chunks, documents, qrels = self.fixture()
        blocked = True
        sent = []

        def open_mock(request, timeout):
            rows = json.loads(json.loads(request.data)['messages'][1]['content'])['candidates']
            head = rows[0][3]
            sent.append(head)
            if blocked and head == 'chunk-000':
                raise HTTPError(request.full_url, 429, 'blocked', None, io.BytesIO(b'{"usage":[1]}'))
            raw = {'choices': [{'finish_reason': 'stop', 'message': {
                'content': json.dumps([[row[0], 2] for row in rows])}}],
                'usage': {'prompt_tokens': 100, 'completion_tokens': 20}}
            response = io.BytesIO(json.dumps(raw).encode())
            response.status = 200
            return response

        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()),                 patch.object(holdout, 'gateway', return_value=('https://ai-diag.ragfinance.ir/v1/chat/completions', 'test')),                 patch.object(holdout.scored.urllib.request, 'build_opener') as opener:
            opener.return_value.open.side_effect = open_mock
            directory = Path(tmp)
            with self.assertRaisesRegex(RuntimeError, 'transport error'):
                holdout.run(plan, chunks, documents, qrels, directory, live=True, limit=4)
            self.assertFalse((directory / 'q0.result.json').exists())
            self.assertEqual(len(list((directory / 'http_failures' / 'q0').glob('*.json'))), 1)
            blocked = False
            report = holdout.run(plan, chunks, documents, qrels, directory, live=True, limit=1)
            self.assertEqual(report['api']['blocking_429s'], 1)
            self.assertEqual(report['api']['attempts'], 5)
            self.assertEqual(report['api']['prompt_tokens_missing_attempts'], 1)
            self.assertEqual(sent.count('chunk-000'), 2)
            self.assertEqual(len(sent), 5)

    def test_threshold_free_v4_tiebreak_and_secondary_pool_simulation(self):
        plan, _, _, _ = self.fixture()
        job = plan['jobs'][0]
        scores = {cid: 1 for cid in job['rr100']}
        scores['chunk-078'] = scores['chunk-081'] = 3
        batches = [{'valid': True, 'scores': scores}]
        ordered, scores = holdout.scored.merge_scores(batches, job['rr100'], job['v4_order'])
        rankings, overlaps = holdout.evaluate({'batches': batches, 'scores': scores, 'ordered': ordered}, job)
        frozen = job['v4_order'][:10]
        self.assertEqual(rankings[holdout.PRIMARY], frozen[:7] + ['chunk-081', 'chunk-078', 'chunk-092'])
        top5, raw, fusion, k60, k80 = holdout.SECONDARY
        self.assertEqual(rankings[top5][:7], frozen[:5] + ['chunk-081', 'chunk-078'])
        self.assertEqual(rankings[raw], ordered[:10])
        self.assertEqual(rankings[fusion], holdout.rrf_2_to_1(job['v4_order'], ordered))
        self.assertEqual(rankings[k60][7:], ['chunk-059', 'chunk-058', 'chunk-057'])
        self.assertEqual(rankings[k80][7:], ['chunk-078', 'chunk-079', 'chunk-077'])
        self.assertEqual(overlaps[k60], {'rr100_overlap': 60, 'scored_overlap': 60, 'pool_size': 60})

    def test_holdout_exclusions_baseline_and_hygiene(self):
        _, _, qrels, questions, trace = holdout.load_holdout()
        ids = {row['candidate_id'] for row in trace}
        self.assertEqual(len(ids), 297)
        self.assertTrue(set(holdout.EXCLUDED).isdisjoint(ids))
        self.assertTrue(all(questions[q] != questions[holdout.DUPLICATE_N100] for q in ids))
        self.assertEqual(holdout.baseline_metrics(trace, qrels)['max_healthy_drops'], 3)
        self.assertEqual(holdout.hygiene('چه چیزی می‌تواند اتفاق بیفتد؟'), 'context_dependent')
        self.assertEqual(holdout.hygiene('پاسخ سؤال قبلی چیست؟'), 'context_dependent')
        self.assertEqual(holdout.hygiene('تورم چیست؟'), 'self_contained')

    def test_e33_candidate_prompt_and_pool_parity(self):
        _, chunks, _, _, _ = holdout.load_holdout()
        documents = {d['document_id']: d for d in holdout.read_rows(
            holdout.checked(holdout.DOCUMENTS, holdout.DOCUMENTS_SHA))}
        e33 = holdout.load(holdout.ROOT / 'tmp/track5_e33/plan.json')
        trace = holdout.read_rows((holdout.ROOT / 'benchmarks/track4_recall/n100_full_rank_trace.jsonl').read_bytes())
        cache = holdout.read_rows((holdout.N100_CACHE / 'rankings_locked.jsonl').read_bytes())
        bge_ranks = {r['candidate_id']: r['rankings']['dense_bge'] for r in cache}
        pools = holdout.make_pools(trace, bge_ranks, chunks)
        self.assertEqual(e33['model'], holdout.scored.MODEL)
        self.assertEqual(e33['system'], holdout.scored.SYSTEM)
        for job in e33['jobs']:
            q = job['candidate_id']
            rebuilt = holdout.candidates(pools[q]['rr100'], chunks, documents)
            self.assertEqual(rebuilt, job['candidates'])
            for new, old in zip(holdout.scored.split_batches(rebuilt, 4),
                                holdout.scored.split_batches(job['candidates'], 4), strict=True):
                self.assertEqual(holdout.scored.batch_prompt(job, new), holdout.scored.batch_prompt(job, old))


if __name__ == '__main__':
    unittest.main()
