"""One-shot locked V5 evaluation. Dry-run checks tooling and integrity with zero holdout access."""
import argparse
import fcntl
import json
from pathlib import Path

from cache_v5_onnx import INT8, digest, host_features, model_hashes, scorer
from run_e32b_pilot import load, save
from run_e35_standalone_anchored import hygiene
from run_e42b_onnx_int8_parity import METRICS, e42, rollup
from run_spec03c import canonical, sha

OUTPUT = e42.ROOT / 'tmp/track5_e43_v5_n297'
PRIMARY = 'v5_k60_rrf_1_4'
REFERENCES = ('frozen_v4', 'gemini_e34_top7')
ARMS = (PRIMARY, 'v5_k40_rrf_1_4', 'raw_int8_k60', 'raw_int8_k40')
INTEGRITY = '17/17 Frozen V4 and Golden v1 byte hash matched'
TOKENIZER_FILES = tuple(name for name in e42.MODEL_FILES if name != 'model.safetensors')


def cohort_slices(jobs, context_ids=None):
    ids = {j['candidate_id'] for j in jobs}
    if len(jobs) != 297 or len(ids) != 297 or ids.intersection(e42.e34.EXCLUDED):
        raise ValueError('Expected exactly 297 unique clean holdout IDs')
    if context_ids is None:
        context_ids = [j['candidate_id'] for j in jobs if hygiene(j['question']) == 'context_dependent']
    if len(context_ids) != 9 or len(set(context_ids)) != 9 or not set(context_ids) <= ids:
        raise ValueError('Expected nine context-dependent holdout IDs')
    excluded = set(context_ids)
    return {'full': jobs, 'standalone': [j for j in jobs if j['candidate_id'] not in excluded]}


def rankings(job, receipt):
    pool = job['bge_bm25_100'][:60]
    if receipt['candidate_ids'] != pool:
        raise ValueError('Expected the locked BGE+BM25 K=60 pool')
    logits = dict(zip(pool, receipt['logits'], strict=True))
    heads = {}
    for k in (60, 40):
        prefix = pool[:k]
        order = e42.ranked(prefix, logits)
        heads[f'v5_k{k}_rrf_1_4'] = e42.rrf(prefix, order, 1, 4)[:10]
        heads[f'raw_int8_k{k}'] = order[:10]
    return heads


def wilcoxon_exact(delta):
    """Two-sided signed-rank test with average ties, zero omission and exact sign counts."""
    from scipy.stats import rankdata

    nonzero = [d for d in delta if d != 0]
    if not nonzero:
        return 1.0
    ranks = [int(2 * r) for r in rankdata([abs(d) for d in nonzero])]
    total = sum(ranks)
    observed = sum(r for r, d in zip(ranks, nonzero, strict=True) if d > 0)
    cutoff = min(observed, total - observed)
    counts = [1] + [0] * cutoff
    for rank in ranks:
        for index in range(cutoff, rank - 1, -1):
            counts[index] += counts[index - rank]
    return min(1.0, 2 * sum(counts) / (1 << len(ranks)))


def paired(ids, arm, reference, indices):
    import numpy as np

    result = {}
    for metric in METRICS:
        # Remove floating subtraction noise from mathematically equal signed ranks.
        delta = np.round([arm[q][metric] - reference[q][metric] for q in ids], 14)
        ci = np.percentile(delta[indices].mean(axis=1), (2.5, 97.5))
        result[metric] = {'mean_delta': float(delta.mean()), 'bootstrap_95_ci': ci.tolist(),
                          'wilcoxon_p': wilcoxon_exact(delta),
                          'win': int((delta > 0).sum()), 'tie': int((delta == 0).sum()),
                          'loss': int((delta < 0).sum())}
    return result


def report(slices, receipts, qrels, gemini):
    import numpy as np

    by_id = {j['candidate_id']: j for j in slices['full']}
    per_arm = {arm: {} for arm in (*REFERENCES, *ARMS)}
    for q, receipt in receipts.items():
        job = by_id[q]
        tops = dict(frozen_v4=job['v4_order'][:10], gemini_e34_top7=gemini[q], **rankings(job, receipt))
        for arm, top in tops.items():
            per_arm[arm][q] = e42.evaluate(top, qrels[q][0])
    summaries = {}
    for label, jobs in slices.items():
        ids = [j['candidate_id'] for j in jobs if j['candidate_id'] in receipts]
        indices = np.random.default_rng(430297).integers(len(ids), size=(10000, len(ids))) if ids else None
        summaries[label] = {'expected': len(jobs), 'complete': len(ids),
                            'healthy_total': sum(j['healthy'] for j in jobs),
                            'metrics': {arm: rollup(ids, rows, by_id) for arm, rows in per_arm.items()},
                            'paired': {arm: {ref: paired(ids, per_arm[arm], per_arm[ref], indices)
                                             for ref in REFERENCES} for arm in ARMS} if ids else {}}
    return {'primary': PRIMARY, 'diagnostic_arms': list(ARMS[1:]), 'slices': summaries,
            'bootstrap_resamples': 10000, 'bootstrap_seed': 430297, 'integrity': INTEGRITY}


def prepare(context_manifest):
    jobs, chunks, qrels, source = e42.prepare('n297')
    context_ids = load(context_manifest) if context_manifest else None
    if context_manifest and (not isinstance(context_ids, list) or not all(isinstance(q, str) for q in context_ids)):
        raise ValueError('Context manifest must be a JSON array of nine query IDs')
    slices = cohort_slices(jobs, context_ids)
    plan = load(e42.e34.OUTPUT / 'plan.json')
    planned = {j['candidate_id']: j for j in plan['jobs']}
    if plan['excluded_ids'] != list(e42.e34.EXCLUDED) or len(planned) != 297:
        raise ValueError('E3.4 comparator plan differs')
    gemini = {}
    for j in jobs:
        q = j['candidate_id']
        old = planned[q]
        if any(old[key] != j[key] for key in ('question', 'v4_order', 'rr100')):
            raise ValueError(f'E3.4 comparator job differs: {q}')
        record = load(e42.e34.OUTPUT / f'{q}.result.json')
        gemini[q] = e42.e34.evaluate(record, old)[0][e42.e34.PRIMARY]
    for label, expected in {'full': (67.53, 72.43), 'standalone': (68.26, 73.30)}.items():
        scope = slices[label]
        v4 = sum(e42.evaluate(j['v4_order'][:10], qrels[j['candidate_id']][0])['recall_at_10'] for j in scope)
        g = sum(e42.evaluate(gemini[j['candidate_id']], qrels[j['candidate_id']][0])['recall_at_10'] for j in scope)
        if tuple(round(100 * total / len(scope), 2) for total in (v4, g)) != expected:
            raise ValueError(f'{label} cohort failed published comparator check; verify the nine-ID context manifest')
    if sum(j['healthy'] for j in jobs) != 152 or sum(
            j['healthy'] and qrels[j['candidate_id']][0] <= set(gemini[j['candidate_id']]) for j in jobs) != 150:
        raise ValueError('E3.4/V4 healthy counts differ from the published results')
    return slices, chunks, qrels, gemini, source


def run(slices, chunks, qrels, gemini, directory, scorer_factory, limit=None, offset=0):
    jobs = slices['full']
    pending = [j['candidate_id'] for j in jobs[offset:]
               if not (directory / f'{j["candidate_id"]}.json').exists()]
    selected = set(pending[:limit])
    model = None
    receipts = {}
    for j in jobs:
        q = j['candidate_id']
        exists = (directory / f'{q}.json').exists()
        if not exists and q not in selected:
            continue
        if not exists and model is None:
            model = scorer_factory()
        receipts[q], fresh = e42.score_receipt(j, j['bge_bm25_100'][:60], chunks, directory, model)
        if fresh:
            print(f'{len(receipts)}/{len(jobs)} scored or resumed', flush=True)
    return report(slices, receipts, qrels, gemini)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--dry-run', action='store_true')
    action.add_argument('--run', action='store_true')
    parser.add_argument('--threads', type=int, default=3)
    parser.add_argument('--batch-size', type=int, default=16)
    parser.add_argument('--limit', type=int, help='Maximum new queries, skipping saved receipts')
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--context-manifest', type=Path, help='Optional original nine-ID JSON context exclusion array')
    args = parser.parse_args()
    if min(args.threads, args.batch_size) < 1 or not 0 <= args.offset < 297 or (args.limit is not None and args.limit < 1):
        parser.error('Invalid threads, batch size, offset or limit')
    e42.verify_frozen()
    if args.dry_run:
        from importlib.metadata import version
        print(json.dumps({'mode': 'dry_run', 'primary': PRIMARY, 'expected': [297, 288],
                          'holdout_loaded': False, 'model_loaded': False, 'integrity': INTEGRITY,
                          'ort': version('onnxruntime'), 'onnx_model_present': INT8.is_file(),
                          'tokenizer_present': all((e42.SNAPSHOT / name).is_file() for name in TOKENIZER_FILES)}))
        return
    from importlib.metadata import version

    slices, chunks, qrels, gemini, source = prepare(args.context_manifest)
    OUTPUT.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (OUTPUT / 'worker.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        save(OUTPUT / 'plan.json', {**source, 'model': model_hashes(INT8), 'primary': PRIMARY,
                                   'tokenizer': {name: digest(e42.SNAPSHOT / name) for name in TOKENIZER_FILES},
                                   'gemini_top10_sha256': sha(canonical(gemini)), 'cpu_features': host_features(),
                                   'job_sha256': sha(canonical(slices)), 'threads': args.threads,
                                   'batch_size': args.batch_size, 'ort': version('onnxruntime')})
        result = run(slices, chunks, qrels, gemini, OUTPUT, lambda: scorer(args.threads, args.batch_size),
                     args.limit, args.offset)
        e42.verify_frozen()
        if result['slices']['full']['complete'] == 297:
            save(OUTPUT / 'summary.json', result)
        print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
