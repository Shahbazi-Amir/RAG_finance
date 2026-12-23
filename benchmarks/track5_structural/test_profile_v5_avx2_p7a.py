"""Offline P7-A schema, workload and model-cache checks."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import os
import unittest
from unittest.mock import patch

import cache_v5_onnx as cache
import profile_v5_avx2_p7a as profile


class ProfilerTests(unittest.TestCase):
    def report(self):
        opts = SimpleNamespace(target_p95_ms=1000, min_acceptance=.9, cpu_hourly_cost=.3, gpu_hourly_cost=.8)
        return profile.p7a(opts, [(.1, {'p95_ms': 100, 'accepted_rps': .095})])

    def test_exact_schema_and_unmeasured_gpu(self):
        payload = self.report()
        self.assertEqual(set(payload), {'target_p95_ms', 'min_acceptance', 'samples'})
        row, = payload['samples']
        self.assertEqual(set(row), {'request_rps', 'parity', 'cpu', 'gpu'})
        self.assertEqual(set(row['cpu']), {'p95_ms', 'accepted_rps', 'hourly_cost'})
        self.assertEqual(row['gpu'], {'p95_ms': None, 'accepted_rps': 0, 'hourly_cost': .8})
        self.assertIs(row['parity'], False)
        external = os.environ.get('P7A_APP_VALIDATOR')
        if external:
            verdict = profile.app_validator(Path(external))(payload)
            self.assertIsNone(verdict['break_even_rps'])
            self.assertTrue(verdict['samples'][0]['cpu_meets_slo'])

    def test_invalid_load_and_slo_contracts(self):
        def changed(payload):
            mutations = [
                (payload, 'target_p95_ms', 0), (payload, 'min_acceptance', True),
                (payload, 'min_acceptance', 1.1), (payload, 'samples', [payload['samples'][0]] * 2),
                (payload['samples'][0], 'parity', 0),
                (payload['samples'][0]['gpu'], 'accepted_rps', .001),
                (payload['samples'][0]['cpu'], 'accepted_rps', .101),
                (payload['samples'][0]['cpu'], 'p95_ms', float('nan')),
                (payload['samples'][0]['cpu'], 'hourly_cost', -1),
            ]
            return mutations

        external = os.environ.get('P7A_APP_VALIDATOR')
        payload = self.report()
        for row, key, value in changed(payload):
            with self.subTest(key=key, value=value):
                original = row[key]
                row[key] = value
                try:
                    with self.assertRaises(ValueError):
                        profile.validate_measurements(payload)
                    if external:
                        with self.assertRaises(ValueError):
                            profile.app_validator(Path(external))(payload)
                finally:
                    row[key] = original

    def test_two_distinct_inputs_at_every_candidate_depth(self):
        pool = [str(i) for i in range(100)]
        jobs = [{'question': q, 'bge_bm25_100': pool} for q in ('one', 'two')]
        chunks = {c: {'content': c} for c in pool}
        for depth in profile.DEPTHS:
            for mode in profile.MODES:
                calls = []

                def score(q, passages):
                    calls.append((q, passages))
                    return [1.0] * len(passages)

                work = profile.request_work(jobs, chunks, score, depth, mode, 11)
                with patch.object(profile.time, 'sleep') as sleep:
                    work(0)
                self.assertEqual(calls, [(j['question'], pool[:depth]) for j in jobs[:mode]])
                self.assertEqual(sleep.call_count, mode)

    def test_open_loop_capacity_and_rss(self):
        from threading import Event
        release = Event()

        def work(index):
            release.wait(.1)

        row = profile.run_load(work, 1000, 5, 1)
        self.assertEqual((row['accepted'], row['rejected']), (1, 4))
        self.assertEqual(row['accepted_rps'], 200)
        self.assertGreater(row['peak_rss_mib'], 0)
        self.assertGreater(row['p95_ms'], 0)

    def test_model_cache_builds_once_per_host_identity(self):
        with TemporaryDirectory() as tmp, patch.object(cache, 'model_hashes', return_value={'source': 'pinned'}), \
                patch.object(cache, 'host_features', return_value=['avx2']) as features, \
                patch.object(cache, 'artifact_files', return_value=[]), patch.object(cache, 'cpu_session') as session:
            directory = Path(tmp) / 'optimized'

            def build(path, threads, *, optimized=False, save_to=None):
                if save_to:
                    save_to.touch()
                return 'disabled' if optimized else 'enabled'

            session.side_effect = build
            first = cache.cached_session(3, cache=directory)
            self.assertEqual(first[0], 'disabled')
            self.assertEqual(cache.cached_session(3, cache=directory), first)
            self.assertEqual(session.call_count, 3)
            features.return_value = ['avx2', 'fma']
            self.assertNotEqual(cache.cached_session(3, cache=directory)[1], first[1])
            self.assertEqual(session.call_count, 5)

    def test_frozen_hashes(self):
        profile.e42.verify_frozen()


if __name__ == '__main__':
    unittest.main()
