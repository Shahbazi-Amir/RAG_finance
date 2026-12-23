"""Warm CPU-only, open-loop V5 load test on N=100 development data."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from importlib.util import module_from_spec, spec_from_file_location
import json
import math
from pathlib import Path
import time

from cache_v5_onnx import host_features, scorer
from run_e42b_onnx_int8_parity import e42
from run_e32b_pilot import save

DEPTHS = (40, 60, 56, 76)
MODES = (1, 2)


def nonnegative(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def validate_measurements(measurements):
    """Match the numeric and eligibility contract of phase4.release.gpu_break_even."""
    target = measurements['target_p95_ms']
    acceptance = measurements['min_acceptance']
    samples = measurements['samples']
    if (not nonnegative(target) or target == 0 or not nonnegative(acceptance) or not 0 < acceptance <= 1
            or not isinstance(samples, list) or not samples):
        raise ValueError('Expected positive p95 target, valid acceptance and nonempty samples')
    seen = set()
    for sample in samples:
        load = sample['request_rps']
        if not nonnegative(load) or load == 0 or load in seen or type(sample['parity']) is not bool:
            raise ValueError('Expected unique positive loads and boolean parity')
        seen.add(load)
        for side in ('cpu', 'gpu'):
            row = sample[side]
            accepted, p95 = row['accepted_rps'], row['p95_ms']
            if (not nonnegative(row['hourly_cost']) or not nonnegative(accepted) or accepted > load
                    or (p95 is None and accepted > 0) or (p95 is not None and not nonnegative(p95))):
                raise ValueError(f'Inconsistent {side} sample at {load} rps')
    return measurements


def p7a(opts, samples):
    return validate_measurements({
        'target_p95_ms': opts.target_p95_ms, 'min_acceptance': opts.min_acceptance,
        'samples': [{'request_rps': rate, 'parity': False,
                     'cpu': {'p95_ms': row['p95_ms'], 'accepted_rps': row['accepted_rps'],
                             'hourly_cost': opts.cpu_hourly_cost},
                     'gpu': {'p95_ms': None, 'accepted_rps': 0, 'hourly_cost': opts.gpu_hourly_cost}}
                    for rate, row in samples]})


def run_load(work, offered_rps, requests, workers):
    """Offer one request per interval. Admit only when a worker is free, and drain at the end."""
    def measure(index, scheduled):
        work(index)
        return time.perf_counter() - scheduled

    active, completed = set(), []
    with ThreadPoolExecutor(max_workers=workers) as executor:
        start = time.perf_counter()
        for index in range(requests):
            scheduled = start + index / offered_rps
            delay = scheduled - time.perf_counter()
            if delay > 0:
                time.sleep(delay)
            done = {future for future in active if future.done()}
            completed.extend(future.result() for future in done)
            active.difference_update(done)
            if len(active) < workers:
                active.add(executor.submit(measure, index, scheduled))
        completed.extend(future.result() for future in active)
    times = e42.e34.latency(completed)
    return {f'{key.removesuffix("_s")}_ms': value * 1000 if value is not None else None
            for key, value in times.items()} | {
                'offered': requests, 'accepted': len(completed), 'rejected': requests - len(completed),
                'accepted_rps': (len(completed) / requests) * offered_rps,
                'arrival_window_s': requests / offered_rps, 'peak_rss_mib': e42.peak_rss_mib()}


def request_work(jobs, chunks, score, depth, mode, encoder_ms):
    def work(index):
        for part in range(mode):
            job = jobs[(index * mode + part) % len(jobs)]
            pool = job['bge_bm25_100'][:depth]
            if encoder_ms:
                time.sleep(encoder_ms / 1000)
            logits = score(job['question'], [chunks[cid]['content'] for cid in pool])
            order = e42.ranked(pool, dict(zip(pool, logits, strict=True)))
            e42.rrf(pool, order, 1, 4)[:10]
    return work


def app_validator(path):
    spec = spec_from_file_location('p7a_break_even_contract', path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.evaluate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--threads', type=int, default=3)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--batch-size', type=int, default=16)
    parser.add_argument('--offered-rps', type=float, nargs='+', required=True)
    parser.add_argument('--target-p95-ms', type=float, required=True)
    parser.add_argument('--min-acceptance', type=float, default=.95)
    parser.add_argument('--cpu-hourly-cost', type=float, required=True)
    parser.add_argument('--gpu-hourly-cost', type=float, default=0,
                        help='Same currency as CPU. Zero is a placeholder for unmeasured GPU')
    parser.add_argument('--bge-m3-query-ms', type=float, default=0, help='Simulated encoder wall time per sub-query')
    parser.add_argument('--requests-per-load', type=int, default=12)
    parser.add_argument('--depths', type=int, nargs='+', choices=DEPTHS, default=DEPTHS)
    parser.add_argument('--query-modes', type=int, nargs='+', choices=MODES, default=MODES)
    parser.add_argument('--output-dir', type=Path, default=e42.ROOT / 'tmp/track5_v5_avx2_p7a')
    parser.add_argument('--gpu-break-even', type=Path, help='Optional path to the app validator')
    args = parser.parse_args()
    if (min(args.threads, args.workers, args.batch_size, args.requests_per_load) < 1
            or not nonnegative(args.bge_m3_query_ms)):
        parser.error('Invalid threads, workers, batch size, request count or encoder overhead')
    p7a(args, [(rate, {'p95_ms': None, 'accepted_rps': 0}) for rate in args.offered_rps])
    if 'avx2' not in {flag.lower() for flag in host_features()}:
        parser.error('AVX2 was not detected')
    evaluate = app_validator(args.gpu_break_even) if args.gpu_break_even else None
    jobs, chunks, _, _ = e42.prepare('n100')
    args.output_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    stem = f'{time.time_ns()}'
    boot = time.perf_counter()
    score = scorer(args.threads, args.batch_size)
    startup = time.perf_counter() - boot
    request_work(jobs, chunks, score, max(args.depths), 1, 0)(0)
    for depth in args.depths:
        for mode in args.query_modes:
            work = request_work(jobs, chunks, score, depth, mode, args.bge_m3_query_ms)
            values = []
            for rate in args.offered_rps:
                measured = run_load(work, rate, args.requests_per_load, args.workers)
                values.append((rate, measured))
                print(json.dumps({'depth': depth, 'mode': mode, 'request_rps': rate, **measured}), flush=True)
            contract = p7a(args, values)
            if evaluate:
                evaluate(contract)
            key = args.output_dir / f'{stem}-k{depth}-{mode}x'
            save(key.with_suffix('.p7a.json'), contract)
            save(key.with_suffix('.metrics.json'), {
                'cohort': 'n100', 'depth': depth, 'subqueries': mode, 'threads': args.threads,
                'workers': args.workers, 'batch_size': args.batch_size, 'startup_s': startup,
                'bge_m3_query_ms_simulated': args.bge_m3_query_ms, 'gpu_measured': False,
                'rss_scope': 'cumulative process peak in this run',
                'retrieval_scope': 'cached hybrid ranks; enrichment simulated by depth; no BM25 or ANN timing',
                'samples': [{'request_rps': rate, **row} for rate, row in values]})
    e42.verify_frozen()


if __name__ == '__main__':
    main()
