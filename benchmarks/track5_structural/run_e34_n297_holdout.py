"""E3.4 preregistration. Only --run can send scoring requests.

Primary: frozen V4 versus RR-100 + V4-Top7, threshold-free scoring.
Preparation: --prepare-pools uses the pinned local BGE-M3 CPU encoder for
holdout questions only. It reads the 3,488 passage vectors from E3.3's
compatible N=100 side-channel cache and checkpoints only under tmp/track5_e34.
"""
import argparse
import fcntl
import json
import os
from pathlib import Path
import platform
import re
import statistics
import time
import unicodedata
from urllib.parse import urlsplit

from build_isolated_index import fingerprint
import run_e32g_scored_pilot as scored
from run_e32b_pilot import ROOT, compact_locator, frozen_order, gateway, interleave, load, save
from run_e33_n100_scored import archive_http_failures
from run_spec03c import BASE, GOLD, canonical, checked, inputs, read_rows, score, sha
from run_spec03d import validate_row

HERE = Path(__file__).resolve().parent
OUTPUT = ROOT / 'tmp/track5_e34'
N100_CACHE = ROOT / 'tmp/track5-bge-m3-n100'
MODEL_DIR = ROOT / 'tmp/track5-bge-m3-model'
TRACE = ROOT / 'benchmarks/track4_recall/spec03e_n299_rank_trace.jsonl'
TRACE_SHA = '97e0ad5a227eba40c844e6a4245e0ec09e5394e42654ed181f5f0722e97df02b'
BGE_CONFIG_SHA = 'c5d534454449b8cd9e6a59db81ae8393186d7eef53585da234edb15df2dc5407'
DOCUMENTS = ROOT / 'data/phase2/processed/documents_unified_v1.jsonl'
DOCUMENTS_SHA = '4ad6c3bcb1580d49f692e1d8a0406ee4c08bbf580cbb473e37baa107e89f5f04'
EXCLUDED = ('golden_v2_candidate_1256f0208893f7e022c4e481',
            'golden_v2_candidate_1668700fe05e5ac3f90a75f6')
DUPLICATE_N100 = 'golden_v2_candidate_01a767445da0a5860422cdd9'
PRIMARY = 'v4_top7_score_fill'
SECONDARY = ('v4_top5_score_fill', 'raw_k0', 'rrf_v4_2_gemini_1',
             'simulated_v4_anchored_k60', 'simulated_v4_anchored_k80')
GATEWAY_HOST = 'ai-diag.ragfinance.ir'
WORKERS = BATCHES = 4
PROMPT_RATE, COMPLETION_RATE = 32000, 128000
PERSIAN_NORMALIZATION = str.maketrans({'ي': 'ی', 'ك': 'ک', '\u200c': ' '})
FRAGMENT = re.compile(r'(?:چرا|چطور|چگونه|کدام|چه چیزی|چه اتفاقی|'
                      r'چه چیزی می تواند اتفاق بیفتد|چه اتفاقی می افتد)')
CONTEXT_REFERENCE = re.compile(r'(?<!\w)(?:مورد|موارد|بحث|موضوع|مثال|متن|سؤال|سوال|پاسخ)'
                               r'\s+(?:قبلی|بالا|فوق|مذکور|یادشده)(?!\w)')


def hygiene(question):
    text = unicodedata.normalize('NFKC', question).translate(PERSIAN_NORMALIZATION)
    text = ' '.join(text.split()).strip('؟?! .،«»')
    return ('context_dependent' if not text or FRAGMENT.fullmatch(text)
            or CONTEXT_REFERENCE.search(text) else 'self_contained')


def load_holdout():
    manifest, chunks, qrels = inputs()
    expected = load(HERE / 'spec04b_rollback_receipt.json')['before']
    if len(expected) != 17 or fingerprint() != expected:
        raise ValueError('Frozen V4 fingerprints differ from the 17 pinned files')
    gold_sha = manifest['dataset']['golden']['file_bytes_sha256']
    gold_rows = read_rows(checked(ROOT / GOLD, gold_sha))
    questions = {r['candidate_id']: r['evaluation_content']['question'] for r in gold_rows}
    snapshot = read_rows(checked(BASE / 'results_per_query_completed.jsonl',
                                 manifest['frozen_sha256']['results_per_query_completed.jsonl']))
    ids = [r['candidate_id'] for r in snapshot]
    trace = read_rows(checked(TRACE, TRACE_SHA))
    if len(ids) != 399 or len(set(ids)) != 399 or [r['candidate_id'] for r in trace] != ids[100:]:
        raise ValueError('Frozen N=100/N=299 split differs')
    n100_text = {questions[q] for q in ids[:100]}
    excluded = tuple(q for q in ids[100:] if questions[q] in n100_text)
    if excluded != EXCLUDED or [q for q in ids[:100] if questions[q] == questions[EXCLUDED[0]]] != [DUPLICATE_N100]:
        raise ValueError('Exact-text exclusion differs from the preregistered IDs')
    holdout = []
    for row, old in zip(trace, snapshot[100:], strict=True):
        q = row['candidate_id']
        validate_row(row, old, qrels[q][0])
        if sha(questions[q].encode()) != row['question_sha256']:
            raise ValueError(f'Question hash differs: {q}')
        if q not in EXCLUDED:
            holdout.append(row)
    if len(holdout) != 297:
        raise ValueError('Expected exactly 297 holdout queries')
    return manifest, chunks, qrels, questions, holdout


def baseline_metrics(trace, qrels):
    metrics = [score(row['final']['top10'], qrels[row['candidate_id']][0]) for row in trace]
    healthy = sum(m['Recall@10'] == 1 for m in metrics)
    return {'n': len(trace), 'recall_at_10': statistics.mean(m['Recall@10'] for m in metrics),
            'mrr_at_10': statistics.mean(m['MRR@10'] for m in metrics),
            'healthy': healthy, 'rescue': len(trace) - healthy, 'max_healthy_drops': healthy * 2 // 100}


def build_bge_ranks(directory, trace, questions, chunks):
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', TOKENIZERS_PARALLELISM='false')
    import numpy as np
    import onnxruntime
    import transformers
    import run_bge_m3_coverage as bge

    config = json.loads(checked(N100_CACHE / 'config.json', BGE_CONFIG_SHA))
    runtime = {'machine': platform.machine(), 'numpy': np.__version__,
               'onnxruntime': onnxruntime.__version__, 'transformers': transformers.__version__}
    if (any(config[field] != value for field, value in runtime.items())
            or (bge.LIMIT, bge.BATCH, bge.THREADS) != (config['max_tokens'], config['batch_size'], config['intra_threads'])
            or bge.hash_file(Path(bge.__file__)) != config['runner_sha256']):
        raise ValueError(f'Local BGE runtime or encoder differs from the pinned cache: {runtime}')
    if {name: bge.hash_file(MODEL_DIR / name) for name in bge.ASSETS} != config['model_sha256']:
        raise ValueError('BGE-M3 model assets differ from the pinned passage encoder')
    passage_ids = sorted(chunks)
    if len(passage_ids) != 3488 or not (N100_CACHE / 'chunks').is_dir():
        raise ValueError('Pinned passage checkpoints are missing')
    missing = [i for i in range(0, len(passage_ids), bge.BATCH)
               if not (N100_CACHE / 'chunks' / f'{i:05d}.npz').is_file()]
    if missing:
        raise ValueError('Passage checkpoints are incomplete')

    def require_cached(_texts):
        raise ValueError('Only existing passage vectors may be loaded')

    vectors, _ = bge.matrix('chunks', [(c, chunks[c]['content']) for c in passage_ids],
                            N100_CACHE, require_cached)
    query_rows = [(r['candidate_id'], questions[r['candidate_id']]) for r in trace]
    save(directory / 'local_encoder_binding.json', {
        'config_sha256': BGE_CONFIG_SHA, 'trace_sha256': TRACE_SHA,
        'passage_vectors_sha256': sha(vectors.tobytes()), 'query_ids': [q for q, _ in query_rows]})
    query_files = (directory / 'queries').glob('*.npz')
    complete = len(list(query_files)) == (len(query_rows) + bge.BATCH - 1) // bge.BATCH
    encode = require_cached if complete else bge.encoder(MODEL_DIR)
    query_vectors, _ = bge.matrix('queries', query_rows, directory, encode)
    ranks = bge.rank(trace, query_vectors, vectors, passage_ids)
    return {r['candidate_id']: r['rankings']['dense_bge'] for r in ranks}


def make_pools(trace, bge_ranks, chunks):
    if set(bge_ranks) != {row['candidate_id'] for row in trace}:
        raise ValueError('BGE-M3 ranks do not cover the exact N=297 population')
    pools = {}
    for row in trace:
        q = row['candidate_id']
        dense, sparse, bge = row['dense100'], row['sparse100'], bge_ranks[q]
        if len(set(bge)) != 100 or not set(bge) <= chunks.keys():
            raise ValueError(f'Invalid BGE-M3 ranks: {q}')
        rr = interleave((dense, sparse, bge))[:100]
        anchored = interleave((bge, dense, sparse), frozen_order(row)[:30])[:80]
        if len(rr) != 100 or len(anchored) != 80 or not set(rr + anchored) <= chunks.keys():
            raise ValueError(f'Incomplete candidate pools: {q}')
        pools[q] = {'rr100': rr, 'v4_anchored80': anchored}
    return pools


def candidates(ids, chunks, documents):
    rows = []
    for cid in ids:
        chunk = chunks[cid]
        doc = documents[chunk['member_document_ids'][0]]
        title = doc.get('title') or doc.get('metadata', {}).get('title') or ''
        locator = compact_locator(chunk['member_locators'][0]['locator'])
        if len(chunk['content']) > scored.SNIPPET_CAP:
            raise ValueError(f'Chunk exceeds the E3.3 snippet contract: {cid}')
        rows.append({'chunk_id': cid, 'title': ' '.join(str(title).split())[:32],
                     'locator': locator[:24], 'text': chunk['content']})
    return rows


def fill(frozen, ordered, k):
    return list(dict.fromkeys(frozen[:k] + ordered + frozen[k:]))[:10]


def rrf_2_to_1(v4, gemini):
    ranks_v4 = {cid: i for i, cid in enumerate(v4, 1)}
    ranks_gemini = {cid: i for i, cid in enumerate(gemini, 1)}

    def sort_key(cid):
        v, g = ranks_v4.get(cid), ranks_gemini.get(cid)
        value = (2 / (60 + v) if v else 0) + (1 / (60 + g) if g else 0)
        return -value, v or len(v4) + 1, g or len(gemini) + 1

    return sorted(ranks_v4.keys() | ranks_gemini.keys(), key=sort_key)[:10]


def evaluate(record, job):
    v4, rr = job['v4_order'], job['rr100']
    frozen = v4[:10]
    ordered, scores = scored.merge_scores(record['batches'], rr, v4)
    if ordered != record['ordered'] or scores != record['scores']:
        raise ValueError('Saved score order differs from the E3.3 merge')
    rankings = {'frozen': frozen, PRIMARY: fill(frozen, ordered, 7),
                SECONDARY[0]: fill(frozen, ordered, 5), SECONDARY[1]: ordered[:10],
                SECONDARY[2]: rrf_2_to_1(v4, ordered)}
    overlaps = {}
    for k, arm in zip((60, 80), SECONDARY[3:], strict=True):
        pool = set(job['v4_anchored80'][:k])
        # Counterfactual pool eligibility only. Unscored entries receive no score.
        rankings[arm] = fill(frozen, [cid for cid in ordered if cid in pool], 7)
        overlaps[arm] = {'rr100_overlap': len(pool.intersection(rr)),
                         'scored_overlap': len(pool.intersection(scores)), 'pool_size': k}
    return rankings, overlaps


def summarize(jobs, results, qrels):
    finished = [q for q in jobs if q in results]
    healthy = [q for q in finished if jobs[q]['healthy']]
    rescue = [q for q in finished if not jobs[q]['healthy']]
    arms = {}
    for arm in ('frozen', PRIMARY, *SECONDARY):
        metrics = {q: score(results[q]['rankings'][arm], qrels[q][0]) for q in finished}
        get = lambda ids, key: statistics.mean(metrics[q][key] for q in ids) if ids else None
        arms[arm] = {'recall_at_10': get(finished, 'Recall@10'), 'healthy_recall': get(healthy, 'Recall@10'),
                     'rescue_recall': get(rescue, 'Recall@10'), 'mrr_at_10': get(finished, 'MRR@10'),
                     'healthy_preserved': sum(metrics[q]['Recall@10'] == 1 for q in healthy)}
    return {'n': len(jobs), 'scored': len(finished), 'healthy_n': len(healthy), 'rescue_n': len(rescue),
            'arms': arms}


def latency(values):
    if not values:
        return {'median_s': None, 'p95_s': None, 'mean_s': None}
    values = sorted(values)
    position = .95 * (len(values) - 1)
    lo = int(position)
    p95 = values[lo] + (position - lo) * (values[min(lo + 1, len(values) - 1)] - values[lo])
    return {'median_s': statistics.median(values), 'p95_s': p95, 'mean_s': statistics.mean(values)}


def report(plan, results, qrels, directory):
    jobs = {j['candidate_id']: j for j in plan['jobs']}
    slices = {'full': summarize(jobs, results, qrels)}
    for stratum in ('self_contained', 'context_dependent'):
        slices[stratum] = summarize({q: j for q, j in jobs.items() if j['hygiene'] == stratum}, results, qrels)
    attempts = [load(path) for path in directory.glob('*.batch*.attempt*.json')]
    archived = [load(path) for path in (directory / 'http_failures').glob('*/*.json')]
    attempts.extend(archived)
    api = {'attempts': len(attempts), 'blocking_429s': sum(a['status'] == 429 for a in attempts),
           'other_transport_errors': sum(a['status'] not in (200, 429) for a in attempts),
           'invalid': sum(not r['response']['valid'] for r in results.values()),
           'invalid_rate': sum(not r['response']['valid'] for r in results.values()) / len(results) if results else None,
           'query_latency': latency([r['response']['latency_s'] for r in results.values()]),
           'batch_latency': latency([sum(a['latency_s'] for a in b['attempts'])
                                     for r in results.values() for b in r['response']['batches']])}
    usage_records = [a['usage'] for a in attempts if isinstance(a.get('usage'), dict)]
    for field in ('prompt_tokens', 'completion_tokens'):
        known = [usage[field] for usage in usage_records if type(usage.get(field)) is int]
        api[field] = sum(known)
        api[f'{field}_missing_attempts'] = len(attempts) - len(known)
    api['known_cost_toman'] = (api['prompt_tokens'] * PROMPT_RATE
                               + api['completion_tokens'] * COMPLETION_RATE) / 1_000_000
    api['cost_complete'] = not (api['prompt_tokens_missing_attempts'] or api['completion_tokens_missing_attempts'])
    full = slices['full']
    complete = len(results) == len(jobs)
    frozen, primary = [full['arms'][arm] for arm in ('frozen', PRIMARY)]
    drops = [q for q, r in results.items() if jobs[q]['healthy']
             and not qrels[q][0] <= set(r['rankings'][PRIMARY])]
    gates = None
    if complete:
        gates = {'invalid_at_most_5_percent': api['invalid'] * 100 <= len(jobs) * 5,
                 'zero_blocking_429': api['blocking_429s'] == 0,
                 'recall_beats_frozen': primary['recall_at_10'] > frozen['recall_at_10'],
                 'healthy_drop_at_most_2_percent': len(drops) * 100 <= full['healthy_n'] * 2,
                 'mrr_at_least_frozen': primary['mrr_at_10'] >= frozen['mrr_at_10']}
    overlap = {arm: {field: sum(r['overlaps'][arm][field] for r in results.values())
                     for field in ('rr100_overlap', 'scored_overlap', 'pool_size')}
               for arm in SECONDARY[3:]}
    return {'status': 'PASS' if gates and all(gates.values()) else 'FAIL' if complete else 'INCOMPLETE',
            'gates': gates, 'primary': PRIMARY, 'diagnostic_arms': SECONDARY,
            'slices': slices, 'healthy_drops': drops, 'api': api, 'simulated_pool_overlaps': overlap}


def run(plan, chunks, documents, qrels, directory, *, live=False, limit=None, offset=0):
    results = {}
    jobs = plan['jobs']
    pending = []
    for index, job in enumerate(jobs):
        q = job['candidate_id']
        path = directory / f'{q}.result.json'
        if path.exists():
            response = load(path)
            rankings, overlaps = evaluate(response, job)
            results[q] = {'response': response, 'rankings': rankings, 'overlaps': overlaps}
        elif index >= offset:
            pending.append(job)
    pending = pending[:limit] if live else []
    blocked = False
    if pending:
        endpoint, key = gateway()
        url = urlsplit(endpoint)
        if url.scheme != 'https' or url.hostname != GATEWAY_HOST or url.port not in (None, 443):
            raise ValueError(f'E3.4 requires the pinned HTTPS gateway {GATEWAY_HOST}')
    for index, job in enumerate(pending, 1):
        q = job['candidate_id']
        request_job = {'candidate_id': q, 'question': job['question'],
                       'candidates': candidates(job['rr100'], chunks, documents)}
        response = scored.parallel_query(request_job, WORKERS, BATCHES, job['v4_order'], endpoint, key, directory)
        if response['errors']:
            archive_http_failures(q, response, directory)
            blocked = True
            print(f'new {index}/{len(pending)} blocked: {", ".join(response["errors"])}', flush=True)
            break
        save(directory / f'{q}.result.json', response)
        rankings, overlaps = evaluate(response, job)
        results[q] = {'response': response, 'rankings': rankings, 'overlaps': overlaps}
        print(f'new {index}/{len(pending)} valid={response["valid"]} scored={len(response["scores"])}/100 '
              f'latency={response["latency_s"]:.2f}s', flush=True)
    summary = report(plan, results, qrels, directory)
    if len(results) == len(jobs):
        save(directory / 'summary.json', summary)
    print(json.dumps(summary, indent=2), flush=True)
    if blocked:
        raise RuntimeError('Gateway transport error; receipts archived, resume explicitly')
    return summary


def make_plan(trace, pools, questions, qrels, baseline, manifest):
    jobs = []
    for row in trace:
        q = row['candidate_id']
        order = frozen_order(row)
        jobs.append({'candidate_id': q, 'question': questions[q], 'hygiene': hygiene(questions[q]),
                     'healthy': qrels[q][0] <= set(order[:10]), 'v4_order': order, **pools[q]})
    return {'trace_sha256': TRACE_SHA, 'excluded_ids': list(EXCLUDED), 'baseline': baseline,
            'golden_sha256': manifest['dataset']['golden']['file_bytes_sha256'],
            'qrels_sha256': manifest['dataset']['gold_mapping_sha256'],
            'document_sha256': DOCUMENTS_SHA, 'bge_config_sha256': BGE_CONFIG_SHA,
            'scored_runner_sha256': sha(Path(scored.__file__).read_bytes()),
            'e34_runner_sha256': sha(Path(__file__).read_bytes()),
            'model': scored.MODEL, 'system': scored.SYSTEM, 'workers': WORKERS, 'batches': BATCHES,
            'batching': 'stratified_modulo', 'max_tokens': 450, 'temperature': 0, 'max_parse_retries': 1,
            'gateway_host': GATEWAY_HOST, 'primary': PRIMARY, 'secondary_diagnostic': list(SECONDARY),
            'invalid_max_percent': 5, 'blocking_429_max': 0, 'healthy_drop_max_percent': 2,
            'recall_gate': 'strictly_higher', 'mrr_gate': 'at_least_baseline', 'jobs': jobs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--run', action='store_true', help='Explicitly enable live scoring after pool preparation')
    mode.add_argument('--prepare-pools', action='store_true', help='Encode holdout questions on local CPU only')
    parser.add_argument('--limit', type=int, help='Maximum new queries to attempt after --offset')
    parser.add_argument('--offset', type=int, default=0, help='Zero-based offset into the fixed 297-query order')
    parser.add_argument('--workers', type=int, choices=[WORKERS], default=WORKERS)
    parser.add_argument('--batches', type=int, choices=[BATCHES], default=BATCHES)
    args = parser.parse_args()
    if not 0 <= args.offset < 297 or (args.limit is not None and args.limit < 0):
        parser.error('--offset must be in [0, 296] and --limit must be nonnegative')

    started = time.monotonic()
    manifest, chunks, qrels, questions, trace = load_holdout()
    baseline = baseline_metrics(trace, qrels)
    print(json.dumps({'baseline': baseline, 'duplicate_ids_excluded': list(EXCLUDED),
                      'n100_exact_text_overlap_remaining': 0}), flush=True)
    OUTPUT.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (OUTPUT / 'worker.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        path = OUTPUT / 'bge_ranks.json'
        if args.prepare_pools:
            save(path, build_bge_ranks(OUTPUT, trace, questions, chunks))
        if not path.is_file():
            parser.error('Local BGE ranks are missing; first run with --prepare-pools')
        bge_ranks = load(path)
        pools = make_pools(trace, bge_ranks, chunks)
        plan = make_plan(trace, pools, questions, qrels, baseline, manifest)
        healthy = [j['candidate_id'] for j in plan['jobs'] if j['healthy']]
        pool_sets = {q: set(pool['rr100']) for q, pool in pools.items()}
        plan['rr100_coverage_ceiling'] = statistics.mean(
            len(qrels[q][0] & pool) / len(qrels[q][0]) for q, pool in pool_sets.items())
        plan['rr100_healthy_preserved'] = sum(qrels[q][0] <= pool_sets[q] for q in healthy)
        plan['bge_rank_sha256'] = sha(path.read_bytes())
        save(OUTPUT / 'plan.json', plan)
        print(json.dumps({'rr100_coverage_ceiling': plan['rr100_coverage_ceiling'],
                          'rr100_healthy_preserved': plan['rr100_healthy_preserved'],
                          'context_dependent': sum(j['hygiene'] == 'context_dependent' for j in plan['jobs']),
                          'prepare_seconds': round(time.monotonic() - started, 2)}), flush=True)
        if not args.prepare_pools:
            documents = {d['document_id']: d for d in read_rows(checked(DOCUMENTS, DOCUMENTS_SHA))}
            run(plan, chunks, documents, qrels, OUTPUT, live=args.run, limit=args.limit, offset=args.offset)


if __name__ == '__main__':
    main()
