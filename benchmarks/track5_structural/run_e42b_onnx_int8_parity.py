"""Offline E4.2b INT8 scoring on BGE-M3 + BM25 K=60, N=100 development only."""
import argparse
import fcntl
import json
import math
import os
from pathlib import Path
import statistics
from threading import Lock
import time

import run_e42_local_bge_reranker as e42
from build_isolated_index import file_hash
from export_bge_reranker_onnx_int8 import INT8, IO_NAMES, artifact_files, session
from run_e32b_pilot import load, save
from run_e35_standalone_anchored import spearman
from run_spec03c import canonical, sha

OUTPUT = e42.ROOT / 'tmp/track5_e42b_onnx_int8'
FP32_CACHE = e42.OUTPUT / 'n100/cpu-b16-l512-t3'
GEMINI_CACHE = e42.ROOT / 'tmp/track5_e33'
PRIOR_RUNNER_SHA = '8dc4fddc1b0d91e5ea3951eb6047ec75b775b92c3bf0bf474ce9216c9af4c4da'
REPORT_ONLY_RUNNER_SHA = '95a41bf17d2c040831d3b2d9d04e5d9ff2fdfa32e821c45c6287b58b498b58fa'
METRICS = ('recall_at_10', 'mrr_at_10', 'ndcg_at_10')


def local_scorer(threads, batch_size, session_factory=None):
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1',
                      TOKENIZERS_PARALLELISM='false', USE_TORCH='0', USE_TF='0', USE_FLAX='0')
    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(e42.SNAPSHOT, local_files_only=True, trust_remote_code=False)
    runner = session_factory() if session_factory else session(INT8, threads)
    names = {value.name for value in runner.get_inputs()}
    if names != set(IO_NAMES):
        raise ValueError(f'Unexpected INT8 model inputs: {sorted(names)}')
    tokenize_lock = Lock()

    def score(question, passages):
        with tokenize_lock:
            tokens = tokenizer([question] * len(passages), passages, padding=False, truncation=True, max_length=512)
        indices = sorted(range(len(passages)), key=lambda i: len(tokens['input_ids'][i]))
        logits = [None] * len(passages)
        for start in range(0, len(indices), batch_size):
            group = indices[start:start + batch_size]
            features = [{field: tokens[field][i] for field in IO_NAMES} for i in group]
            padded = tokenizer.pad(features, padding=True, return_tensors='np')
            values = runner.run(['logits'], {field: padded[field] for field in IO_NAMES})[0].reshape(-1).tolist()
            if len(values) != len(group) or not all(math.isfinite(x) for x in values):
                raise ValueError('Expected one finite INT8 logit per pair')
            for i, value in zip(group, values, strict=True):
                logits[i] = value
        return logits

    return score


def fp32_references(jobs, source, directory=FP32_CACHE):
    path = directory / 'plan.json'
    if not path.exists():
        if any(directory.glob('golden*.json')):
            raise ValueError('FP32 results exist without their scoring plan')
        return {}
    plan = load(path)
    if (plan['job_sha256'] != sha(canonical(jobs)) or plan['dtype'] != 'float32'
            or any(plan.get(field) != value for field, value in source.items())):
        raise ValueError('FP32 receipts do not bind to the N=100 pool and Golden')
    receipts = {}
    for j in jobs:
        path = directory / f'{j["candidate_id"]}.json'
        if path.exists():
            receipts[j['candidate_id']], _ = e42.score_receipt(j, j['union'], None, directory, None)
    return receipts


def gemini_references(jobs, directory=GEMINI_CACHE):
    tops = {}
    for j in jobs:
        q = j['candidate_id']
        path = directory / f'{q}.result.json'
        if path.exists():
            record = load(path)
            v4 = j['v4_order']
            ordered, scores = e42.e34.scored.merge_scores(record['batches'], j['rr100'], v4)
            if (ordered, scores) != (record['ordered'], record['scores']):
                raise ValueError(f'Gemini cached merge differs: {q}')
            tops[q] = e42.e34.fill(v4[:10], ordered, 7)
    return tops


def bind_cache(path, source):
    # Only reporting and selection changed. The ONNX scoring and receipt format are the same.
    if path.exists() and load(path) in (
            {**source, 'runner_sha256': digest} for digest in (PRIOR_RUNNER_SHA, REPORT_ONLY_RUNNER_SHA)):
        return
    save(path, source)


def rank_prefix(job, receipt, k):
    logits = dict(zip(receipt['candidate_ids'], receipt['logits'], strict=True))
    return e42.ranked(job['bge_bm25_100'][:k], logits)[:10]


def rollup(ids, metrics, jobs):
    healthy = [q for q in ids if jobs[q]['healthy']]
    return {'n': len(ids), 'healthy_n': len(healthy),
            **{field: statistics.mean(metrics[q][field] for q in ids) if ids else None for field in METRICS},
            'healthy_preserved': sum(metrics[q]['recall_at_10'] == 1 for q in healthy)}


def win_tie_loss(candidate, reference):
    common = [q for q in candidate if q in reference]
    outcome = {'n': len(common)}
    for field in METRICS:
        delta = [candidate[q][field] - reference[q][field] for q in common]
        outcome[field] = {'win': sum(d > 0 for d in delta), 'tie': delta.count(0),
                          'loss': sum(d < 0 for d in delta)}
    return outcome


def ranking_report(jobs, receipts, refs, qrels, gemini):
    by_id = {j['candidate_id']: j for j in jobs}
    complete = [q for q in by_id if q in receipts]
    metrics = {arm: {} for arm in ('frozen_v4', 'gemini_top7', 'int8_k40', 'int8_k60', 'fp32_k40', 'fp32_k60')}
    for q in complete:
        job = by_id[q]
        gold = qrels[q][0]
        metrics['frozen_v4'][q] = e42.evaluate(job['v4_order'][:10], gold)
        if q in gemini:
            metrics['gemini_top7'][q] = e42.evaluate(gemini[q], gold)
        for k in (40, 60):
            metrics[f'int8_k{k}'][q] = e42.evaluate(rank_prefix(job, receipts[q], k), gold)
            if q in refs:
                metrics[f'fp32_k{k}'][q] = e42.evaluate(rank_prefix(job, refs[q], k), gold)
    standalone = {arm: rollup(list(values), values, by_id)
                  for arm, values in metrics.items() if not arm.startswith('fp32_')}
    standalone['win_tie_loss'] = {
        f'int8_k{k}': {arm: win_tie_loss(metrics[f'int8_k{k}'], metrics[arm])
                       for arm in ('frozen_v4', 'gemini_top7')} for k in (40, 60)}
    standalone['baseline_healthy_total'] = sum(j['healthy'] for j in jobs)
    standalone['missing_gemini_ids'] = [q for q in complete if q not in gemini]
    paired = {}
    for k in (40, 60):
        baseline = metrics[f'fp32_k{k}']
        candidate = metrics[f'int8_k{k}']
        common = list(baseline)
        paired[f'k{k}'] = {'fp32': rollup(common, baseline, by_id),
                           'int8': rollup(common, candidate, by_id),
                           'win_tie_loss': win_tie_loss(candidate, baseline)}
    return standalone, paired


def correlations(x, y):
    pearson = statistics.correlation(x, y) if min(len(set(x)), len(set(y))) > 1 else None
    return {'pearson': pearson, 'spearman': spearman(x, y)}


def compare(job, int8, fp32):
    members = job['bge_bm25_100'][:60]
    if int8['candidate_ids'] != members:
        raise ValueError('INT8 candidate order does not match the BGE+BM25 K=60 prefix')
    table = dict(zip(fp32['candidate_ids'], fp32['logits'], strict=True))
    ref = [table[cid] for cid in members]
    got = int8['logits']
    errors = [abs(a - b) for a, b in zip(ref, got, strict=True)]
    top8 = e42.ranked(members, dict(zip(members, got, strict=True)))[:10]
    top32 = e42.ranked(members, dict(zip(members, ref, strict=True)))[:10]
    info = {**correlations(ref, got), 'max_abs_diff': max(errors), 'mean_abs_diff': statistics.mean(errors),
            'top10_overlap': len(set(top32) & set(top8)), 'top10_exact_order': top32 == top8,
            'fp32_wall_s_scaled_to_k60': fp32['wall_s'] * 60 / len(fp32['candidate_ids']),
            'int8_wall_s': int8['wall_s']}
    return info, ref, got, top32, top8


def report(jobs, receipts, refs, qrels, gemini=None):
    standalone, paired = ranking_report(jobs, receipts, refs, qrels, gemini or {})
    rows = {}
    x, y = [], []
    frozen_health = {'fp32': 0, 'int8': 0, 'baseline_healthy_paired_n': 0}
    recall = {'fp32': [], 'int8': []}
    for job in jobs:
        q = job['candidate_id']
        if q not in receipts or q not in refs:
            continue
        row, scores32, scores8, top32, top8 = compare(job, receipts[q], refs[q])
        rows[q] = row
        x.extend(scores32)
        y.extend(scores8)
        frozen_health['baseline_healthy_paired_n'] += job['healthy']
        for label, top in (('fp32', top32), ('int8', top8)):
            metric = e42.evaluate(top, qrels[q][0])['recall_at_10']
            recall[label].append(metric)
            frozen_health[label] += job['healthy'] and metric == 1
    values = list(rows.values())
    duration = e42.e34.latency([rec['wall_s'] for rec in receipts.values()])
    scaled = e42.e34.latency([row['fp32_wall_s_scaled_to_k60'] for row in values])
    paired_int8 = e42.e34.latency([row['int8_wall_s'] for row in values])
    return {'expected': len(jobs), 'completed': len(receipts), 'paired_n': len(rows),
            'missing_fp32_ids': [j['candidate_id'] for j in jobs if j['candidate_id'] in receipts and j['candidate_id'] not in refs],
            'compared_pairs': len(x), 'paired_logits': correlations(x, y) if values else None,
            'max_abs_diff': max((r['max_abs_diff'] for r in values), default=None),
            'mean_abs_diff': statistics.mean(r['mean_abs_diff'] for r in values) if values else None,
            'mean_top10_overlap': statistics.mean(r['top10_overlap'] for r in values) if values else None,
            'exact_top10_order_count': sum(r['top10_exact_order'] for r in values),
            'paired_recall_at_10': {k: statistics.mean(v) if v else None for k, v in recall.items()},
            'healthy_preserved': frozen_health, 'query_s': duration, 'paired_int8_s': paired_int8,
            'fp32_scaled_k60_s': scaled,
            'paired_speedup_mean': scaled['mean_s'] / paired_int8['mean_s'] if values else None,
            'peak_rss_mib': max((r['peak_rss_mib'] for r in receipts.values()), default=None),
            'projected_scoring_s': {str(n): duration['mean_s'] * n for n in (20, 100)} if receipts else None,
            'rows': rows, 'standalone': standalone, 'paired_vs_fp32': paired}


def run(jobs, chunks, refs, qrels, directory, scorer_factory, limit, offset, gemini=None):
    existing = {j['candidate_id'] for j in jobs if (directory / f'{j["candidate_id"]}.json').exists()}
    pending = [j['candidate_id'] for j in jobs[offset:] if j['candidate_id'] not in existing]
    selected = set(pending[:limit])
    receipts = {}
    scorer = None
    startup_s = None
    for job in jobs:
        q = job['candidate_id']
        if q not in existing:
            if q not in selected:
                continue
            if scorer is None:
                start = time.perf_counter()
                scorer = scorer_factory()
                startup_s = time.perf_counter() - start
        receipt, fresh = e42.score_receipt(job, job['bge_bm25_100'][:60], chunks, directory, scorer)
        receipts[q] = receipt
        if fresh:
            print(f'{q} pairs=60 wall={receipt["wall_s"]:.3f}s rss={receipt["peak_rss_mib"]:.1f}MiB', flush=True)
    return {**report(jobs, receipts, refs, qrels, gemini), 'model_load_s_this_run': startup_s,
            'cached_reused': len(existing), 'newly_scored': len(receipts) - len(existing),
            'remaining': len(jobs) - len(receipts)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--threads', type=int, default=3)
    parser.add_argument('--batch-size', type=int, default=16)
    parser.add_argument('--pool-k', type=int, choices=(60,), default=60)
    parser.add_argument('--cohort', choices=('n100',), default='n100')
    parser.add_argument('--stratified-20', action='store_true')
    parser.add_argument('--limit', type=int, help='Maximum new queries to score, skipping saved receipts')
    parser.add_argument('--offset', type=int, default=0, help='Zero-based offset into the selected cohort')
    args = parser.parse_args()
    size = 20 if args.stratified_20 else 100
    if (min(args.threads, args.batch_size) < 1 or not 0 <= args.offset < size
            or (args.limit is not None and args.limit < 0)):
        parser.error('Invalid threads, batch size, offset or limit')
    import onnxruntime

    jobs, chunks, qrels, source = e42.prepare('n100')
    refs = fp32_references(jobs, source)
    gemini = gemini_references(jobs)
    source.update(model_sha256={f.name: file_hash(f) for f in artifact_files(INT8)},
                  job_sha256=sha(canonical(jobs)), threads=args.threads, batch_size=args.batch_size,
                  pool_k=args.pool_k, max_length=512, onnxruntime=onnxruntime.__version__,
                  runner_sha256=sha(Path(__file__).read_bytes()))
    scope = e42.stratified_20(jobs) if args.stratified_20 else jobs
    directory = OUTPUT / args.cohort / f'cpu-t{args.threads}-b{args.batch_size}-k60'
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (directory / 'worker.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        bind_cache(directory / 'plan.json', source)
        result = run(scope, chunks, refs, qrels, directory,
                     lambda: local_scorer(args.threads, args.batch_size), args.limit, args.offset, gemini)
        e42.verify_frozen()
        result.update(device='cpu', threads=args.threads, integrity='17/17 and Golden v1 matched')
        print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
