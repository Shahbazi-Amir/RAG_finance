"""Offline unit tests. Every holdout job and logit here is synthetic."""
import contextlib
from fractions import Fraction
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import run_e43_v5_n297_eval as runner


def fake_jobs():
    gold = [f'c{i:02}' for i in range(60)]
    return [{'candidate_id': f'mock_{i:03}', 'question': 'گام دوم چیست؟' if i < 9 else 'مالیات شرکت چقدر است؟',
             'v4_order': gold, 'bge_bm25_100': gold, 'healthy': i < 152} for i in range(297)]


class ValidatorTests(unittest.TestCase):
    def test_exact_fusion_and_prefix_rerank(self):
        job = fake_jobs()[0]
        pool = job['bge_bm25_100']
        scores = list(map(float, range(60)))
        arms = runner.rankings(job, {'candidate_ids': pool, 'logits': scores})
        for depth in (40, 60):
            expected = sorted(range(depth), key=lambda i: (
                -Fraction(1, 61 + i) - Fraction(4, 60 + depth - i), pool[i]))
            self.assertEqual(arms[f'v5_k{depth}_rrf_1_4'], [pool[i] for i in expected[:10]])
            self.assertEqual(arms[f'raw_int8_k{depth}'], list(reversed(pool[depth - 10:depth])))
        ties = runner.rankings(job, {'candidate_ids': pool, 'logits': [1.0] * 60})
        self.assertEqual(ties[runner.PRIMARY], pool[:10])
        with self.assertRaises(ValueError):
            runner.rankings(job, {'candidate_ids': pool[::-1], 'logits': scores})

    def test_splits_and_duplicate_rejection(self):
        jobs = fake_jobs()
        slices = runner.cohort_slices(jobs)
        self.assertEqual([len(slices[key]) for key in ('full', 'standalone')], [297, 288])
        self.assertEqual(slices['standalone'], jobs[9:])
        self.assertEqual(runner.cohort_slices(jobs, [j['candidate_id'] for j in jobs[10:19]])['standalone'],
                         jobs[:10] + jobs[19:])
        with self.assertRaises(ValueError):
            runner.cohort_slices(jobs, ['missing'] * 9)
        for excluded in runner.e42.e34.EXCLUDED:
            replacement = {**jobs[0], 'candidate_id': excluded}
            with self.assertRaises(ValueError):
                runner.cohort_slices([replacement] + jobs[1:])

    def test_paired_statistics(self):
        self.assertEqual(runner.wilcoxon_exact([0, 0]), 1)
        self.assertEqual(runner.wilcoxon_exact([0, 1, 1, 2]), .25)
        self.assertEqual(runner.wilcoxon_exact([0, 1, -1, 2, -2]), 1)

    def test_resume_and_secondary_replays_without_extra_scoring(self):
        slices = runner.cohort_slices(fake_jobs())
        jobs = slices['full']
        chunks = {key: {'content': key} for key in jobs[0]['bge_bm25_100']}
        qrels = {j['candidate_id']: ({'c01'}, None) for j in jobs}
        gemini = {j['candidate_id']: j['v4_order'][:10] for j in jobs}
        calls = []

        def score(query, passages):
            calls.append((query, list(passages)))
            return list(map(float, range(len(passages))))

        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            path = Path(tmp)
            first = runner.run(slices, chunks, qrels, gemini, path, lambda: score, limit=1, offset=9)

            def no_model():
                self.fail('Model loaded for a cache-only pass')

            resumed = runner.run(slices, chunks, qrels, gemini, path, no_model, limit=0)
            self.assertEqual(first, resumed)
            self.assertEqual(resumed['slices']['standalone']['complete'], 1)
            self.assertEqual(resumed['slices']['full']['healthy_total'], 152)
            self.assertEqual(set(resumed['slices']['full']['metrics']), set(runner.ARMS + runner.REFERENCES))
            self.assertEqual(len(calls), 1)
            self.assertEqual(len(calls[0][1]), 60)

    def test_dry_run_ignores_holdout_and_checks_integrity(self):
        output = io.StringIO()
        with patch('sys.argv', ['eval', '--dry-run']), contextlib.redirect_stdout(output), \
                patch.object(runner.e42.e34, 'load_holdout', side_effect=AssertionError('holdout touched')), \
                patch.object(runner, 'scorer', side_effect=AssertionError('model loaded')):
            runner.main()
        self.assertIn(runner.INTEGRITY, output.getvalue())
        self.assertIn('"holdout_loaded": false', output.getvalue())


if __name__ == '__main__':
    unittest.main()
