"""Offline tests for the K=60 INT8 reader and paired ranking report."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import run_e42b_onnx_int8_parity as e42b


class ParityTests(unittest.TestCase):
    def fixture(self):
        members = [f'chunk-{i:03d}' for i in range(100)]
        jobs = [{'candidate_id': q, 'question': 'Question', 'healthy': True,
                 'bge_bm25_100': members, 'v4_order': members[50:] + members[:50]} for q in ('q0', 'q1')]
        chunks = {c: {'content': c} for c in members}
        refs = {j['candidate_id']: {'candidate_ids': members[::-1], 'wall_s': 100,
                                   'logits': [float(i) for i in reversed(range(100))]} for j in jobs}
        qrels = {j['candidate_id']: ({members[59]}, '') for j in jobs}
        return jobs, chunks, refs, qrels

    def test_exact_k60_pair_order_correlations_and_resume(self):
        jobs, chunks, refs, qrels = self.fixture()
        scorer = Mock(side_effect=lambda _, passages: [int(p.split('-')[-1]) + .25 for p in passages])
        factory = Mock(return_value=scorer)
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            target = Path(tmp)
            first = e42b.run(jobs, chunks, refs, qrels, target, factory, 1, 0)
            self.assertEqual(first['completed'], 1)
            self.assertEqual(first['mean_top10_overlap'], 10)
            self.assertEqual(first['compared_pairs'], 60)
            self.assertAlmostEqual(first['paired_logits']['pearson'], 1)
            self.assertAlmostEqual(first['paired_logits']['spearman'], 1)
            self.assertEqual(first['max_abs_diff'], .25)
            self.assertEqual(first['mean_abs_diff'], .25)
            self.assertEqual(first['fp32_scaled_k60_s']['mean_s'], 60)
            self.assertEqual(scorer.call_args.args[1], jobs[0]['bge_bm25_100'][:60])
            before = (target / 'q0.json').read_bytes()
            result = e42b.run(jobs, chunks, refs, qrels, target, factory, 2, 0)
            self.assertEqual(scorer.call_count, 2)
            self.assertEqual(result['paired_n'], 2)
            self.assertEqual((target / 'q0.json').read_bytes(), before)
            cached_factory = Mock()
            e42b.run(jobs, chunks, refs, qrels, target, cached_factory, 2, 0)
            cached_factory.assert_not_called()

    def test_missing_fp32_reference_is_reported_without_rescoring(self):
        jobs, chunks, refs, qrels = self.fixture()
        del refs['q1']
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            out = e42b.run(jobs, chunks, refs, qrels, Path(tmp),
                           lambda: lambda _, p: list(range(len(p))), None, 0)
        self.assertEqual(out['completed'], 2)
        self.assertEqual(out['paired_n'], 1)
        self.assertEqual(out['missing_fp32_ids'], ['q1'])
        self.assertEqual(out['standalone']['int8_k60']['recall_at_10'], 1)
        self.assertEqual(out['standalone']['int8_k40']['recall_at_10'], 0)
        self.assertEqual(out['paired_vs_fp32']['k60']['int8']['n'], 1)
        self.assertEqual(out['standalone']['win_tie_loss']['int8_k40']['frozen_v4']['recall_at_10']['loss'], 2)

    def test_full_cohort_reuses_interleaved_pilot_and_limit_counts_new_work(self):
        examples, chunks, _, _ = self.fixture()
        template = examples[0]
        members = template['bge_bm25_100']
        jobs = [{**template, 'candidate_id': f'q{i:03}', 'question': str(i), 'healthy': i < 59}
                for i in range(100)]
        qrels = {j['candidate_id']: ({members[59 if j['healthy'] else 99]}, '') for j in jobs}
        pilot = jobs[::5]
        gemini = {j['candidate_id']: j['v4_order'][:10] for j in jobs}
        scorer = Mock(side_effect=lambda _, passages: list(range(len(passages))))
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            target = Path(tmp)
            for job in pilot:
                e42b.e42.score_receipt(job, members[:60], chunks, target, scorer)
            scorer.reset_mock()
            partial = e42b.run(jobs, chunks, {}, qrels, target, lambda: scorer, 20, 0, gemini)
            self.assertEqual((partial['cached_reused'], partial['newly_scored'], partial['remaining']), (20, 20, 60))
            self.assertEqual(scorer.call_args_list[0].args[0], '1')
            self.assertEqual(partial['standalone']['win_tie_loss']['int8_k60']['gemini_top7']['n'], 40)
            final = e42b.run(jobs, chunks, {}, qrels, target, lambda: scorer, None, 0, gemini)
        self.assertEqual(scorer.call_count, 80)
        self.assertEqual(final['standalone']['int8_k60']['n'], 100)
        self.assertEqual(final['standalone']['int8_k60']['healthy_preserved'], 59)
        self.assertEqual(final['standalone']['baseline_healthy_total'], 59)
        self.assertEqual(final['paired_vs_fp32']['k60']['int8']['n'], 0)

    def test_previous_plan_is_reused_only_when_inputs_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'plan.json'
            source = {'runner_sha256': 'current', 'pool_k': 60}
            e42b.save(path, {**source, 'runner_sha256': e42b.PRIOR_RUNNER_SHA})
            previous = path.read_bytes()
            e42b.bind_cache(path, source)
            self.assertEqual(path.read_bytes(), previous)
            with self.assertRaises(ValueError):
                e42b.bind_cache(path, {**source, 'pool_k': 40})

    def test_ort_session_options_and_cpu_provider(self):
        options, inference = Mock(), Mock()
        fake = SimpleNamespace(SessionOptions=lambda: options, InferenceSession=inference,
                               GraphOptimizationLevel=SimpleNamespace(ORT_ENABLE_ALL='all'))
        with patch.dict('sys.modules', {'onnxruntime': fake}):
            e42b.session(Path('model_int8.onnx'), 3)
        inference.assert_called_once_with('model_int8.onnx', sess_options=options,
                                          providers=['CPUExecutionProvider'])
        self.assertEqual((options.intra_op_num_threads, options.inter_op_num_threads,
                          options.graph_optimization_level), (3, 1, 'all'))

    def test_fixed_dev_and_fp32_cache_bindings_frozen_hashes(self):
        r = e42b.e42
        with patch.object(r.e34, 'load_holdout', side_effect=AssertionError('holdout touched')):
            jobs, _, _, source = r.prepare('n100')
            refs = e42b.fp32_references(jobs, source)
        pilot = r.stratified_20(jobs)
        self.assertEqual(len(pilot), 20)
        self.assertEqual(set(refs), {job['candidate_id'] for job in pilot})
        self.assertEqual(set(e42b.gemini_references(jobs)), {job['candidate_id'] for job in jobs})
        r.verify_frozen()


if __name__ == '__main__':
    unittest.main()
