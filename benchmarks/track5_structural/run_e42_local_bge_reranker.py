"""E4.2a local pointwise reranker. The default experiment uses N=100 development only."""
import argparse
import fcntl
from fractions import Fraction
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import platform
import resource
import statistics
import sys
import time

import run_e34_n297_holdout as e34
from build_isolated_index import file_hash, fingerprint
from run_e32b_pilot import ROOT, frozen_order, interleave, load, save
from run_spec03c import BASE, GOLD, canonical, checked, inputs, read_rows, sha
from run_spec03d import validate_row

HERE = Path(__file__).resolve().parent
OUTPUT = ROOT / 'tmp/track5_e42_bge_reranker'
MODEL_ID = 'BAAI/bge-reranker-v2-m3'
REVISION = '953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e'
SNAPSHOT = Path.home() / '.cache/huggingface/hub/models--BAAI--bge-reranker-v2-m3/snapshots' / REVISION
MODEL_FILES = ('config.json', 'tokenizer.json', 'tokenizer_config.json', 'special_tokens_map.json',
               'sentencepiece.bpe.model', 'model.safetensors')
N100_TRACE = HERE.parent / 'track4_recall/n100_full_rank_trace.jsonl'
N100_TRACE_SHA = 'e11e82992db9787f6e797f01f0f9e9f53b25140f04e2d7bd3c93aa1c71cc01a9'
CUTS = (40, 60, 80, 100)
CPU_THREADS = 4
PRIOR_RUNNER_SHA = '5212581dd3c13f3da3eefcbff76c1f8aae1d219eca0c8a9dfa5fa162bb1064da'


def verify_frozen(manifest=None):
    before = load(HERE / 'spec04b_rollback_receipt.json')['before']
    if len(before) != 17 or fingerprint() != before:
        raise ValueError('Frozen V4 fingerprints differ from the 17 pinned files')
    if manifest is None:
        manifest = load(BASE / 'baseline_manifest.json')
    checked(ROOT / GOLD, manifest['dataset']['golden']['file_bytes_sha256'])


def rrf(first, second, first_weight=1, second_weight=1):
    fused = {}
    for ranks, weight in ((first, first_weight), (second, second_weight)):
        for i, cid in enumerate(ranks, 1):
            fused[cid] = fused.get(cid, Fraction()) + Fraction(weight, 60 + i)
    return sorted(fused, key=lambda cid: (-fused[cid], cid))


def build_job(row, bge, question, gold):
    v4 = frozen_order(row)
    dense, sparse = row['dense100'], row['sparse100']
    rr = interleave((dense, sparse, bge))[:100]
    hybrid = rrf(bge, sparse)[:100]
    anchored = interleave((bge, dense, sparse), v4[:30])[:100]
    if any(len(set(pool)) != 100 for pool in (rr, hybrid, anchored)):
        raise ValueError('Candidate pool is incomplete')
    return {'candidate_id': row['candidate_id'], 'question': question, 'v4_order': v4,
            'healthy': gold <= set(v4[:10]), 'rr100': rr, 'bge_bm25_100': hybrid,
            'v4_anchored': {str(k): anchored[:k] for k in CUTS},
            'union': list(dict.fromkeys(rr + hybrid))}


def prepare(cohort):
    if cohort == 'n100':
        manifest, chunks, qrels = inputs()
        verify_frozen(manifest)
        gold = checked(ROOT / GOLD, manifest['dataset']['golden']['file_bytes_sha256'])
        questions = {r['candidate_id']: r['evaluation_content']['question'] for r in read_rows(gold)}
        trace = read_rows(checked(N100_TRACE, N100_TRACE_SHA))
        reference = read_rows(checked(BASE / 'results_per_query.jsonl',
                                      manifest['frozen_sha256']['results_per_query.jsonl']))
        for row, frozen in zip(trace, reference, strict=True):
            validate_row(row, frozen, qrels[row['candidate_id']][0])
        bge_path = e34.N100_CACHE / 'rankings_locked.jsonl'
        bge_sha = load(ROOT / 'tmp/track5-e2-clean-n100/config.json')['e1_sha256']
        bge_rows = read_rows(checked(bge_path, bge_sha))
        ranks = {r['candidate_id']: r['rankings']['dense_bge'] for r in bge_rows}
        source = load(ROOT / 'tmp/track5_e33/plan.json')
        saved_rr = {j['candidate_id']: [c['chunk_id'] for c in j['candidates']] for j in source['jobs']}
        trace_sha = N100_TRACE_SHA
        expected_n, expected_healthy = 100, 59
    else:
        manifest, chunks, qrels, questions, trace = e34.load_holdout()
        source = load(e34.OUTPUT / 'plan.json')
        bge_sha = source['bge_rank_sha256']
        ranks = json.loads(checked(e34.OUTPUT / 'bge_ranks.json', bge_sha))
        saved_rr = {j['candidate_id']: j['rr100'] for j in source['jobs']}
        trace_sha = e34.TRACE_SHA
        expected_n, expected_healthy = 297, 152
    ids = {row['candidate_id'] for row in trace}
    if len(ids) != expected_n or ids != ranks.keys() or ids != saved_rr.keys():
        raise ValueError('Saved ranks or RR pools do not match the cohort')
    jobs = []
    for row in trace:
        q = row['candidate_id']
        gold, question_hash = qrels[q]
        if sha(questions[q].encode()) != question_hash or row['question_sha256'] != question_hash:
            raise ValueError(f'Question identity differs: {q}')
        job = build_job(row, ranks[q], questions[q], gold)
        if job['rr100'] != saved_rr[q] or not set(job['union']) <= chunks.keys():
            raise ValueError(f'Candidate pool binding differs: {q}')
        jobs.append(job)
    if sum(job['healthy'] for job in jobs) != expected_healthy:
        raise ValueError('Frozen baseline healthy count differs')
    return jobs, chunks, qrels, {'cohort': cohort, 'trace_sha256': trace_sha,
                                'bge_ranks_sha256': bge_sha,
                                'golden_sha256': manifest['dataset']['golden']['file_bytes_sha256'],
                                'qrels_sha256': manifest['dataset']['gold_mapping_sha256']}


def runtime(requested, threads=CPU_THREADS):
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1',
                      HF_HUB_DISABLE_TELEMETRY='1', TOKENIZERS_PARALLELISM='false')
    import torch

    available = torch.backends.mps.is_available()
    if requested == 'mps' and not available:
        raise ValueError('MPS is unavailable in this PyTorch runtime')
    device = ('mps' if available else 'cpu') if requested == 'auto' else requested
    torch.set_num_threads(threads)
    torch.set_num_interop_threads(1)
    return torch, device


def stratified_20(jobs):
    pilot = set(load(ROOT / 'tmp/track5_e33/plan.json')['pilot_ids'])
    selected = [job for job in jobs if job['candidate_id'] in pilot]
    if len(selected) != 20 or sum(job['healthy'] for job in selected) != 10:
        raise ValueError('The fixed E3.3 pilot does not match the N=100 cohort')
    return selected


def bind_cache(path, source):
    # The previous runner used the same tokenizer, padding, precision and pair ordering.
    # Keep that plan and its per-query receipts byte-identical.
    legacy = {**source, 'runner_sha256': PRIOR_RUNNER_SHA}
    if not path.exists() or load(path) != legacy:
        save(path, source)


def local_scorer(torch, device, batch_size, max_length):
    import transformers

    tokenizer = transformers.AutoTokenizer.from_pretrained(
        SNAPSHOT, local_files_only=True, trust_remote_code=False)
    model = transformers.AutoModelForSequenceClassification.from_pretrained(
        SNAPSHOT, local_files_only=True, use_safetensors=True, trust_remote_code=False,
        torch_dtype=torch.float32).eval().to(device)

    def evaluate(question, passages):
        tokens = tokenizer([question] * len(passages), passages, padding=False,
                           truncation=True, max_length=max_length)
        # Bucket by real token length to avoid padding short passages up to unrelated long ones.
        indices = sorted(range(len(passages)), key=lambda i: len(tokens['input_ids'][i]))
        logits = [None] * len(passages)
        with torch.no_grad():
            for offset in range(0, len(indices), batch_size):
                group = indices[offset:offset + batch_size]
                features = [{name: column[i] for name, column in tokens.items()} for i in group]
                batch = tokenizer.pad(features, padding=True, return_tensors='pt').to(device)
                values = model(**batch).logits.reshape(-1).cpu().tolist()
                if len(values) != len(group) or not all(math.isfinite(x) for x in values):
                    raise ValueError('Expected one finite classification logit per pair')
                for i, value in zip(group, values, strict=True):
                    logits[i] = value
        return logits

    return evaluate


def peak_rss_mib():
    raw = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return raw / (2**20 if sys.platform == 'darwin' else 2**10)


def score_receipt(job, pool, chunks, directory, scorer, profile_k=None):
    q = job['candidate_id']
    path = directory / (f'{q}.json' if profile_k is None else f'{q}.k{profile_k}.json')
    if path.exists():
        receipt = load(path)
        if (receipt['candidate_id'] != q or receipt['candidate_ids'] != pool
                or len(receipt['logits']) != len(pool)
                or not all(math.isfinite(value) for value in receipt['logits'])):
            raise ValueError(f'Logit receipt differs: {path.name}')
        return receipt, False
    started = time.perf_counter()
    logits = list(scorer(job['question'], [chunks[cid]['content'] for cid in pool]))
    elapsed = time.perf_counter() - started
    if len(logits) != len(pool) or not all(math.isfinite(value) for value in logits):
        raise ValueError(f'Expected {len(pool)} finite logits: {q}')
    receipt = {'candidate_id': q, 'candidate_ids': pool, 'logits': logits,
               'wall_s': elapsed, 'peak_rss_mib': peak_rss_mib()}
    save(path, receipt)
    return receipt, True


def ranked(pool, logits):
    return sorted(pool, key=lambda cid: -logits[cid])


def rankings(job, receipt):
    logits = dict(zip(receipt['candidate_ids'], receipt['logits'], strict=True))
    v4 = job['v4_order']
    frozen = v4[:10]
    rr, hybrid = job['rr100'], job['bge_bm25_100']
    out = {'frozen_v4': frozen}
    for k in CUTS:
        reranked_rr = ranked(rr[:k], logits)
        reranked_hybrid = ranked(hybrid[:k], logits)
        out[f'raw_rr_k{k}'] = reranked_rr[:10]
        out[f'raw_bge_bm25_k{k}'] = reranked_hybrid[:10]
        for anchor in (5, 7):
            out[f'v4_top{anchor}_rr_k{k}'] = e34.fill(frozen, reranked_rr, anchor)
    out['rrf_v4_reranker_1_1'] = rrf(v4, reranked_rr)[:10]
    out['rrf_v4_reranker_1_2'] = rrf(v4, reranked_rr, 1, 2)[:10]
    out['rrf_bge_bm25_reranker_1_1_no_e5_minilm'] = rrf(hybrid, reranked_hybrid)[:10]
    return out


def evaluate(top, gold):
    hits = [i for i, cid in enumerate(top[:10], 1) if cid in gold]
    dcg = sum(1 / math.log2(rank + 1) for rank in hits)
    ideal = sum(1 / math.log2(rank + 1) for rank in range(1, min(10, len(gold)) + 1))
    return {'recall_at_10': len(hits) / len(gold), 'mrr_at_10': 1 / hits[0] if hits else 0,
            'ndcg_at_10': dcg / ideal}


def summary(jobs, receipts, qrels):
    checked_jobs = [j for j in jobs if j['candidate_id'] in receipts]
    by_arm = {}
    for job in checked_jobs:
        q = job['candidate_id']
        for arm, top in rankings(job, receipts[q]).items():
            by_arm.setdefault(arm, []).append((evaluate(top, qrels[q][0]), job['healthy']))
    metrics = {}
    for arm, observations in by_arm.items():
        metrics[arm] = {field: statistics.mean(m[field] for m, _ in observations)
                        for field in ('recall_at_10', 'mrr_at_10', 'ndcg_at_10')}
        metrics[arm]['healthy_preserved'] = sum(h and m['recall_at_10'] == 1 for m, h in observations)
    observed = [r for r in receipts.values()]
    times = e34.latency([r['wall_s'] for r in observed])
    return {'completed': len(observed), 'expected': len(jobs),
            'healthy_completed': sum(j['healthy'] for j in checked_jobs),
            'healthy_total': sum(j['healthy'] for j in jobs), 'arms': metrics, 'query_s': times,
            'mean_unique_candidates': statistics.mean(len(r['logits']) for r in observed) if observed else None,
            'peak_rss_mib': max((r['peak_rss_mib'] for r in observed), default=None),
            'projected_full_scoring_s': times['mean_s'] * len(jobs) if observed else None}


def run(jobs, chunks, qrels, directory, scorer_factory, limit, offset, profile=False):
    selected = jobs[offset:offset + limit] if limit is not None else jobs[offset:]
    scorer = None
    startup_s = None
    receipts = {}
    pool_sizes = (40, 60, 100) if profile else (None,)
    for job in (selected if profile else jobs):
        q = job['candidate_id']
        for k in pool_sizes:
            pool = job['rr100'][:k] if profile else job['union']
            path = directory / (f'{q}.k{k}.json' if profile else f'{q}.json')
            if not path.exists():
                if job not in selected:
                    continue
                if scorer is None:
                    start = time.perf_counter()
                    scorer = scorer_factory()
                    startup_s = time.perf_counter() - start
                    print(f'Loaded local model in {startup_s:.2f} s', flush=True)
            receipt, fresh = score_receipt(job, pool, chunks, directory, scorer, k)
            receipts[q, k] = receipt
            if fresh:
                values = receipt['logits']
                print(f'{q} pairs={len(values)} wall={receipt["wall_s"]:.3f}s '
                      f'rss={receipt["peak_rss_mib"]:.1f}MiB logits_min/max={min(values):.5f}/{max(values):.5f}', flush=True)
    if not profile:
        return {'model_load_s_this_run': startup_s,
                **summary(jobs, {q: r for (q, _), r in receipts.items()}, qrels)}
    profiles = {}
    for k in pool_sizes:
        rows = [r for (_, size), r in receipts.items() if size == k]
        profiles[str(k)] = {'n': len(rows), **e34.latency([r['wall_s'] for r in rows]),
                            'peak_rss_mib': max((r['peak_rss_mib'] for r in rows), default=None)}
    return {'model_load_s_this_run': startup_s, 'profile_by_pair_count': profiles,
            'rss_scope': 'Process high water mark, including model and prior scoring within this invocation.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--device', choices=('auto', 'cpu', 'mps'), default='auto')
    parser.add_argument('--batch-size', type=int, default=16)
    parser.add_argument('--max-length', type=int, default=512)
    parser.add_argument('--threads', type=int, default=CPU_THREADS, help='PyTorch intra-op CPU thread count')
    parser.add_argument('--cohort', choices=('n100', 'n297'), default='n100',
                        help='N=100 development by default. N=297 is reserved for later validation.')
    parser.add_argument('--limit', type=int)
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--stratified-20', action='store_true',
                        help='Use the fixed E3.3 pilot IDs, 10 healthy and 10 rescue, in N=100 order')
    parser.add_argument('--profile-cpu-k', action='store_true',
                        help='Profile RR prefixes K=40/60/100 on CPU, first five queries by default')
    args = parser.parse_args()
    if args.stratified_20 and (args.cohort != 'n100' or args.profile_cpu_k):
        parser.error('--stratified-20 is for the N=100 scoring gate')
    size = 20 if args.stratified_20 else 100 if args.cohort == 'n100' else 297
    if (min(args.batch_size, args.max_length, args.threads) < 1 or not 0 <= args.offset < size
            or (args.limit is not None and args.limit < 0)):
        parser.error('Invalid batch size, max length, threads, limit or offset')
    if args.profile_cpu_k and args.device != 'cpu':
        parser.error('--profile-cpu-k requires --device cpu')
    jobs, chunks, qrels, source = prepare(args.cohort)
    torch, device = runtime(args.device, args.threads)
    model_hashes = {name: file_hash((SNAPSHOT / name).resolve(strict=True)) for name in MODEL_FILES}
    previous = load(HERE / 'spec04e1b_results.json')['part_b']['checkpoint_identity']['model_sha256']
    if model_hashes != previous:
        raise ValueError('Cached reranker asset digests differ from the pinned checkpoint')
    source.update(model_id=MODEL_ID, revision=REVISION, model_hashes=model_hashes,
                  job_sha256=sha(canonical(jobs)), runner_sha256=sha(Path(__file__).read_bytes()),
                  device=device, torch_version=str(torch.__version__), transformers_version=version('transformers'),
                  machine=platform.machine(),
                  batch_size=args.batch_size, max_length=args.max_length, cpu_threads=torch.get_num_threads(),
                  cpu_interop_threads=torch.get_num_interop_threads(), dtype='float32')
    settings = f'{device}-b{args.batch_size}-l{args.max_length}'
    if source['cpu_threads'] != CPU_THREADS:
        settings += f'-t{source["cpu_threads"]}'
    directory = OUTPUT / args.cohort / settings
    if args.profile_cpu_k:
        directory /= 'cpu_profile'
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    limit = 5 if args.profile_cpu_k and args.limit is None else args.limit
    with (directory / 'worker.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        bind_cache(directory / 'plan.json', source)
        save(directory / 'pools.json', [
            {field: j[field] for field in ('candidate_id', 'rr100', 'bge_bm25_100', 'v4_anchored', 'union')}
            for j in jobs])
        print(json.dumps({'cohort': args.cohort, 'stratified_20': args.stratified_20, 'device': device,
                          'cpu_threads': source['cpu_threads'],
                          'batch_size': args.batch_size, 'max_length': args.max_length}), flush=True)
        scope = stratified_20(jobs) if args.stratified_20 else jobs
        result = run(scope, chunks, qrels, directory,
                     lambda: local_scorer(torch, device, args.batch_size, args.max_length),
                     limit, args.offset, profile=args.profile_cpu_k)
        verify_frozen()
        result.update(device=device, cpu_threads=source['cpu_threads'], integrity='17/17 and Golden v1 matched')
        print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
