"""Offline checks for pool membership, pointwise replay and per-query receipts."""
from contextlib import nullcontext, redirect_stdout
import io
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

import run_e42_local_bge_reranker as e42


class RerankerTests(unittest.TestCase):
    def fixture(self):
        names = [f'chunk-{i:03d}' for i in range(240)]
        v4 = names[20:120]
        trace = {'candidate_id': 'q0', 'dense100': names[:100], 'sparse100': names[40:140],
                 'quota100': v4, 'character800': v4, 'final': {'top10': v4[:10]}}
        chunks = {n: {'content': n} for n in names}
        gold = {v4[0], v4[8]}
        job = e42.build_job(trace, names[80:180], 'Question', gold)
        return job, chunks, {'q0': (gold, '')}

    @staticmethod
    def pointwise(question, passages):
        assert question == 'Question'
        return [float(int(p.split('-')[-1])) for p in passages]

    def test_union_is_unique_and_pointwise_replay_matches_direct_prefixes(self):
        job, chunks, _ = self.fixture()
        self.assertEqual(len(job['union']), len(set(job['union'])))
        self.assertEqual(set(job['union']), set(job['rr100']) | set(job['bge_bm25_100']))
        self.assertLess(len(job['union']), 200)
        for k in e42.CUTS:
            self.assertEqual(len(job['v4_anchored'][str(k)]), k)
        scorer = Mock(side_effect=self.pointwise)
        with tempfile.TemporaryDirectory() as tmp:
            receipt, fresh = e42.score_receipt(job, job['union'], chunks, Path(tmp), scorer)
        self.assertTrue(fresh)
        scorer.assert_called_once_with('Question', [chunks[c]['content'] for c in job['union']])
        replay = e42.rankings(job, receipt)
        cached = dict(zip(receipt['candidate_ids'], receipt['logits'], strict=True))
        for k in e42.CUTS:
            for field, arm in (('rr100', 'raw_rr'), ('bge_bm25_100', 'raw_bge_bm25')):
                pool = job[field][:k]
                logits = self.pointwise('Question', [chunks[c]['content'] for c in pool])
                self.assertEqual([cached[c] for c in pool], logits)
                self.assertEqual(replay[f'{arm}_k{k}'], e42.ranked(pool, dict(zip(pool, logits)))[:10])
            for anchor in (5, 7):
                self.assertEqual(replay[f'v4_top{anchor}_rr_k{k}'][:anchor], job['v4_order'][:anchor])
        # Hybrid-only retrieval and fusion use their own pool order, including for tied logits.
        adjusted = {**job, 'v4_order': list(reversed(job['v4_order']))}
        independent = 'rrf_bge_bm25_reranker_1_1_no_e5_minilm'
        self.assertEqual(replay[independent], e42.rankings(adjusted, receipt)[independent])

    def test_limit_offset_resume_marks_complete_receipts_and_skips_model(self):
        job, chunks, qrels = self.fixture()
        jobs = [job, {**job, 'candidate_id': 'q1'}]
        qrels['q1'] = qrels['q0']
        scorer = Mock(side_effect=self.pointwise)
        factory = Mock(return_value=scorer)
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            directory = Path(tmp)
            first = e42.run(jobs, chunks, qrels, directory, factory, 1, 1)
            self.assertEqual(first['completed'], 1)
            self.assertFalse((directory / 'q0.json').exists())
            original = (directory / 'q1.json').read_bytes()
            final = e42.run(jobs, chunks, qrels, directory, factory, 2, 0)
            self.assertEqual(final['completed'], 2)
            self.assertEqual((directory / 'q1.json').read_bytes(), original)
            cached_factory = Mock()
            e42.run(jobs, chunks, qrels, directory, cached_factory, 2, 0)
            cached_factory.assert_not_called()
        self.assertEqual(scorer.call_count, 2)
        self.assertEqual(final['arms']['frozen_v4']['ndcg_at_10'], e42.evaluate(job['v4_order'][:10], qrels['q0'][0])['ndcg_at_10'])

    def test_profile_scores_requested_pair_counts_independently(self):
        job, chunks, qrels = self.fixture()
        scorer = Mock(side_effect=self.pointwise)
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            out = e42.run([job], chunks, qrels, Path(tmp), lambda: scorer, 1, 0, profile=True)
        self.assertEqual([len(c.args[1]) for c in scorer.call_args_list], [40, 60, 100])
        self.assertTrue(all(v['n'] == 1 for v in out['profile_by_pair_count'].values()))

    def test_scorer_pads_sorted_batches_and_restores_input_order(self):
        tokenizer = MagicMock(return_value={'input_ids': [[i] * n for i, n in enumerate((5, 2, 4, 3))]})
        model = MagicMock()
        model.eval.return_value.to.return_value = model
        torch = SimpleNamespace(no_grad=nullcontext, float32='float32')

        class Tokens(dict):
            def to(self, _device):
                return self

        def pad(features, padding, return_tensors):
            rows = [f['input_ids'] for f in features]
            width = max(map(len, rows))
            return Tokens(input_ids=[row + [0] * (width - len(row)) for row in rows])

        def forward(input_ids):
            logits = Mock()
            logits.reshape.return_value.cpu.return_value.tolist.return_value = [float(row[0]) for row in input_ids]
            return SimpleNamespace(logits=logits)

        tokenizer.pad.side_effect = pad
        model.side_effect = forward
        transformers = SimpleNamespace(
            AutoTokenizer=SimpleNamespace(from_pretrained=Mock(return_value=tokenizer)),
            AutoModelForSequenceClassification=SimpleNamespace(from_pretrained=Mock(return_value=model)))
        with patch.dict('sys.modules', {'transformers': transformers}):
            scorer = e42.local_scorer(torch, 'cpu', 2, 512)
            self.assertEqual(scorer('Question', ['a', 'b', 'c', 'd']), [0.0, 1.0, 2.0, 3.0])
        self.assertEqual([len(c.kwargs['input_ids'][0]) for c in model.call_args_list], [3, 5])
        self.assertEqual([c.kwargs['input_ids'][0][0] for c in model.call_args_list], [1, 2])
        self.assertTrue(transformers.AutoTokenizer.from_pretrained.call_args.kwargs['local_files_only'])

    def test_prior_cache_binding_preserves_original_plan_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'plan.json'
            source = {'runner_sha256': 'current', 'batch_size': 16}
            e42.save(path, {**source, 'runner_sha256': e42.PRIOR_RUNNER_SHA})
            previous = path.read_bytes()
            e42.bind_cache(path, source)
            self.assertEqual(path.read_bytes(), previous)
            with self.assertRaises(ValueError):
                e42.bind_cache(path, {**source, 'batch_size': 8})

    def test_dev_bindings_and_frozen_hashes_without_opening_holdout(self):
        with patch.object(e42.e34, 'load_holdout', side_effect=AssertionError('holdout touched')):
            jobs, _, qrels, source = e42.prepare('n100')
        self.assertEqual(source['cohort'], 'n100')
        self.assertEqual(len(jobs), 100)
        self.assertEqual(sum(j['healthy'] for j in jobs), 59)
        pilot = e42.stratified_20(jobs)
        self.assertEqual(len(pilot), 20)
        self.assertEqual(sum(j['healthy'] for j in pilot), 10)
        observed = e42.statistics.mean(e42.evaluate(j['v4_order'][:10], qrels[j['candidate_id']][0])['recall_at_10']
                                      for j in jobs)
        self.assertAlmostEqual(observed, 0.729)
        e42.verify_frozen()


if __name__ == '__main__':
    unittest.main()
