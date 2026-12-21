"""E3.5 standalone anchored-pool comparison on the already observed N=297.

Only --run enables a request. K=40 and K=60 use 2 and 3 concurrent
stratified batches of 20. The fixed, hash-sampled 60-query cohort can be
extended to the full 297 with the same per-query receipts for that pool.
"""
import argparse
import fcntl
import json
from pathlib import Path
import re
import statistics
import unicodedata
from urllib.parse import urlsplit

import run_e34_n297_holdout as e34
from run_e32b_pilot import gateway, load, save
from run_e33_n100_scored import archive_http_failures
from run_spec03c import canonical, checked, read_rows, score, sha

OUTPUT = e34.ROOT / 'tmp/track5_e35_k'
STRATA = ((True, 31), (False, 29))
SAMPLE_SEED = 'track5-e35-stratified60-v1'
HOLDOUT_LATENCY = e34.OUTPUT / 'summary.json'
ORDINAL = r'(?:اول|دوم|سوم|چهارم|پنجم|بعدی|قبلی|آخر|نخست)'
BARE_ORDINAL = re.compile(
    rf'(?:(?:گام|مرحله|قدم)\s+{ORDINAL}|(?:اولین|دومین|سومین|آخرین|نخستین)\s+(?:گام|مرحله|قدم))'
    r'\s+(?:چیست|کدام است|چه بود|چه می شود)')
BARE_REFERENCE = re.compile(
    r'(?:این\s*ها|آن\s*ها|آن|این|عامل مؤثر|عامل موثر|مرز اصلی|دلیل اصلی|هدف اصلی)\s+(?:چیست|چه بود|چه هستند)')
DEMONSTRATIVE = re.compile(
    r'^(?:(?:این|آن)\s+(?:حالت|خرید|حوزه|روش|موضوع|مسئله|مسأله|مرحله|رویکرد|اتفاق)'
    r'\s+(?:مادی\s+)?(?:چقدر|چگونه|چرا|چه|به چند|شامل چه)|'
    r'در (?:این|آن)\s+(?:حالت|مورد|مرحله|روش|رویکرد)\s+(?:چه|چگونه|چرا))')


def hygiene(question):
    text = unicodedata.normalize('NFKC', question).translate(e34.PERSIAN_NORMALIZATION)
    text = ' '.join(text.split()).strip('؟?! .،«»')
    if (e34.hygiene(question) == 'context_dependent' or BARE_ORDINAL.fullmatch(text)
            or BARE_REFERENCE.fullmatch(text) or DEMONSTRATIVE.match(text)):
        return 'context_dependent'
    return 'self_contained'


def stratified_ids(jobs):
    selected = set()
    for healthy, size in STRATA:
        ids = [job['candidate_id'] for job in jobs if job['healthy'] == healthy]
        if len(set(ids)) != len(ids) or len(ids) < size:
            raise ValueError('Insufficient unique queries for the fixed 60-query cohort')
        order = sorted(ids, key=lambda q: (sha(f'{SAMPLE_SEED}|{q}'.encode()), q))
        selected.update(order[:size])
    return [job['candidate_id'] for job in jobs if job['candidate_id'] in selected]


def prepare(pool_k):
    manifest, chunks, qrels, questions, trace = e34.load_holdout()
    plan_path = e34.OUTPUT / 'plan.json'
    source = plan_path.read_bytes()
    e34_plan = json.loads(source)
    if (e34_plan['e34_runner_sha256'] != sha(Path(e34.__file__).read_bytes())
            or e34_plan['scored_runner_sha256'] != sha(Path(e34.scored.__file__).read_bytes())
            or e34_plan['golden_sha256'] != manifest['dataset']['golden']['file_bytes_sha256']
            or e34_plan['qrels_sha256'] != manifest['dataset']['gold_mapping_sha256']
            or e34_plan['trace_sha256'] != e34.TRACE_SHA
            or e34_plan['excluded_ids'] != list(e34.EXCLUDED)):
        raise ValueError('E3.4 source contract differs')
    ranks = json.loads(checked(e34.OUTPUT / 'bge_ranks.json', e34_plan['bge_rank_sha256']))
    pools = e34.make_pools(trace, ranks, chunks)
    if [job['candidate_id'] for job in e34_plan['jobs']] != [r['candidate_id'] for r in trace]:
        raise ValueError('E3.4 holdout order differs')
    documents = {row['document_id']: row for row in read_rows(checked(e34.DOCUMENTS, e34.DOCUMENTS_SHA))}
    jobs, reference, bindings = [], {}, []
    for row, job in zip(trace, e34_plan['jobs'], strict=True):
        q = job['candidate_id']
        v4 = e34.frozen_order(row)
        healthy = qrels[q][0] <= set(v4[:10])
        if (job['v4_order'] != v4 or job['healthy'] != healthy or job['question'] != questions[q]
                or any(job[name] != items for name, items in pools[q].items())):
            raise ValueError(f'E3.4 query or pool contract differs: {q}')
        anchored = job['v4_anchored80'][:pool_k]
        raw = (e34.OUTPUT / f'{q}.result.json').read_bytes()
        record = json.loads(raw)
        saved, _ = e34.evaluate(record, job)
        members = set(anchored)
        simulation = e34.fill(saved['frozen'], [cid for cid in record['ordered'] if cid in members], 7)
        if pool_k == 60 and simulation != saved['simulated_v4_anchored_k60']:
            raise ValueError(f'E3.4 K=60 replay differs: {q}')
        reference[q] = {'frozen': saved['frozen'], 'simulation': simulation, 'response': record}
        bindings.append((q, sha(raw)))
        jobs.append({'candidate_id': q, 'question': questions[q], 'healthy': healthy,
                     'hygiene': hygiene(questions[q]), 'v4_order': v4, 'pool': anchored})
    latency_reference = load(HOLDOUT_LATENCY)
    if latency_reference['status'] != 'PASS' or latency_reference['slices']['full']['scored'] != len(jobs):
        raise ValueError('The E3.4 comparison must be complete')
    registration = {
        'pool_k': pool_k, 'batches': pool_k // 20, 'batch_size': 20, 'anchor_k': 7,
        'model': e34.scored.MODEL, 'system': e34.scored.SYSTEM, 'temperature': 0,
        'max_tokens': 450, 'thinking': 'disabled', 'batching': 'stratified_modulo',
        'parse_retries': 1, 'gateway_host': e34.GATEWAY_HOST,
        'technical_gates': {'invalid_max_percent': 5, 'blocking_429_max': 0},
        'cost_toman_per_million': [e34.PROMPT_RATE, e34.COMPLETION_RATE],
        'parity': 'paired descriptive comparison to cached simulation; no tolerance gate',
        'sample_seed': SAMPLE_SEED, 'stratified_60_ids': stratified_ids(jobs), 'jobs': jobs,
        'e34_baseline_latency': latency_reference['api']['query_latency'],
        'e34_plan_sha256': sha(source), 'e34_results_sha256': sha(canonical(bindings)),
        'e34_summary_sha256': sha(HOLDOUT_LATENCY.read_bytes()),
        'e35_runner_sha256': sha(Path(__file__).read_bytes()),
    }
    return registration, reference, chunks, documents, qrels


def standalone(record, job):
    order, scores = e34.scored.merge_scores(record['batches'], job['pool'], job['v4_order'])
    if order != record['ordered'] or scores != record['scores']:
        raise ValueError(f'Standalone score merge differs: {job["candidate_id"]}')
    return e34.fill(job['v4_order'][:10], order, 7)


def quality(jobs, qrels, tops):
    metrics = [score(tops[job['candidate_id']], qrels[job['candidate_id']][0]) for job in jobs]
    return {
        'n': len(jobs),
        'recall_at_10': statistics.mean(m['Recall@10'] for m in metrics) if metrics else None,
        'mrr_at_10': statistics.mean(m['MRR@10'] for m in metrics) if metrics else None,
        'healthy_n': sum(job['healthy'] for job in jobs),
        'healthy_preserved': sum(job['healthy'] and m['Recall@10'] == 1
                                 for job, m in zip(jobs, metrics, strict=True)),
    }


def average_ranks(values):
    positions = {}
    ordered = sorted(values)
    start = 0
    while start < len(values):
        end = start + 1
        while end < len(values) and ordered[end] == ordered[start]:
            end += 1
        positions[ordered[start]] = (start + 1 + end) / 2
        start = end
    return [positions[x] for x in values]


def spearman(xs, ys):
    if len(set(xs)) < 2 or len(set(ys)) < 2:
        return None
    return statistics.correlation(average_ranks(xs), average_ranks(ys))


def comparison(jobs, records, reference, qrels):
    matched = [j for j in jobs if j['candidate_id'] in records]
    ids = [j['candidate_id'] for j in matched]
    old = {q: reference[q]['simulation'] for q in ids}
    live = {j['candidate_id']: standalone(records[j['candidate_id']], j) for j in matched}
    before = quality(matched, qrels, old)
    after = quality(matched, qrels, live)
    paired_x, paired_y, per_query = [], [], []
    for q in ids:
        cached_scores = reference[q]['response']['scores']
        scores = records[q]['scores']
        shared = sorted(scores.keys() & cached_scores.keys())
        xs, ys = [cached_scores[c] for c in shared], [scores[c] for c in shared]
        paired_x.extend(xs)
        paired_y.extend(ys)
        correlation = spearman(xs, ys)
        if correlation is not None:
            per_query.append(correlation)
    fields = ('recall_at_10', 'mrr_at_10', 'healthy_preserved')
    return {
        'cached_simulation': before, 'standalone': after,
        'standalone_minus_simulation': {field: after[field] - before[field] for field in fields} if ids else None,
        'exact_top10_agreement': sum(live[q] == old[q] for q in ids),
        'score_pairs': len(paired_x), 'pooled_score_spearman': spearman(paired_x, paired_y),
        'mean_query_score_spearman': statistics.mean(per_query) if per_query else None,
        'query_score_spearman_n': len(per_query),
    }


def report(jobs, records, reference, qrels, directory, full_latency):
    ids = {j['candidate_id'] for j in jobs}
    attempts = [load(p) for p in directory.glob('*.batch*.attempt*.json')
                if p.name.split('.batch', 1)[0] in ids]
    attempts.extend(load(p) for p in (directory / 'http_failures').glob('*/*.json') if p.parent.name in ids)
    usage = [a['usage'] for a in attempts if isinstance(a.get('usage'), dict)]
    totals = {}
    for field in ('prompt_tokens', 'completion_tokens'):
        known = [row[field] for row in usage if type(row.get(field)) is int]
        totals[field] = sum(known)
        totals[f'{field}_missing_attempts'] = len(attempts) - len(known)
    invalid = sum(not r['valid'] for r in records.values())
    rate_limited = sum(a['status'] == 429 for a in attempts)
    complete = len(records) == len(jobs)
    gates = {'invalid_at_most_5_percent': invalid * 100 <= len(jobs) * 5,
             'zero_blocking_429': rate_limited == 0} if complete else None
    elapsed = e34.latency([r['latency_s'] for r in records.values()])
    paired_latency = e34.latency([reference[q]['response']['latency_s'] for q in records])
    strata = {tag: comparison([j for j in jobs if j['hygiene'] == tag], records, reference, qrels)
              for tag in ('self_contained', 'context_dependent')}
    baseline = quality(jobs, qrels, {q: reference[q]['frozen'] for q in ids})
    simulation = quality(jobs, qrels, {q: reference[q]['simulation'] for q in ids})
    return {
        'status': 'PASS' if gates and all(gates.values()) else 'FAIL' if complete else 'INCOMPLETE',
        'technical_gates': gates, 'expected': len(jobs), 'completed': len(records),
        'context_dependent': sum(j['hygiene'] == 'context_dependent' for j in jobs),
        'frozen_v4': baseline, 'full_scope_cached_simulation': simulation,
        'paired': comparison(jobs, records, reference, qrels), 'hygiene_strata': strata,
        'attempts': len(attempts), 'blocking_429s': rate_limited,
        'other_transport_errors': sum(a['status'] not in (200, 429) for a in attempts),
        'invalid': invalid, 'invalid_rate': invalid / len(records) if records else None,
        'query_latency': elapsed, 'e34_query_latency_same_completed_ids': paired_latency,
        'e34_query_latency_full_297': full_latency,
        'latency_delta_vs_same_ids': {key: elapsed[key] - paired_latency[key] for key in elapsed} if records else None,
        'batch_latency': e34.latency([sum(a['latency_s'] for a in batch['attempts'])
                                      for rec in records.values() for batch in rec['batches']]),
        **totals,
        'known_cost_toman': (totals['prompt_tokens'] * e34.PROMPT_RATE
                             + totals['completion_tokens'] * e34.COMPLETION_RATE) / 1_000_000,
        'cost_complete': not (totals['prompt_tokens_missing_attempts'] or totals['completion_tokens_missing_attempts']),
    }


def run(plan, jobs, reference, chunks, documents, qrels, directory, *, live=False, limit=None, offset=0):
    records, pending = {}, []
    for index, job in enumerate(jobs):
        q = job['candidate_id']
        path = directory / f'{q}.result.json'
        if path.exists():
            records[q] = load(path)
        elif index >= offset:
            pending.append(job)
    pending = pending[:limit] if live else []
    blocked = False
    if pending:
        endpoint, key = gateway()
        url = urlsplit(endpoint)
        if url.scheme != 'https' or url.hostname != e34.GATEWAY_HOST or url.port not in (None, 443):
            raise ValueError(f'E3.5 requires the pinned HTTPS gateway {e34.GATEWAY_HOST}')
    for index, job in enumerate(pending, 1):
        q = job['candidate_id']
        request_job = {'candidate_id': q, 'question': job['question'],
                       'candidates': e34.candidates(job['pool'], chunks, documents)}
        count = plan['batches']
        if len(request_job['candidates']) != count * 20:
            raise ValueError('Each request must have exactly 20 candidates per batch')
        response = e34.scored.parallel_query(request_job, count, count, job['v4_order'], endpoint, key, directory)
        if response['errors']:
            archive_http_failures(q, response, directory)
            blocked = True
            print(f'new {index}/{len(pending)} blocked: {", ".join(response["errors"])}', flush=True)
            break
        standalone(response, job)
        save(directory / f'{q}.result.json', response)
        records[q] = response
        print(f'new {index}/{len(pending)} valid={response["valid"]} scored={len(response["scores"])} '
              f'latency={response["latency_s"]:.2f}s', flush=True)
    summary = report(jobs, records, reference, qrels, directory, plan['e34_baseline_latency'])
    print(json.dumps(summary, indent=2), flush=True)
    if blocked:
        raise RuntimeError('Gateway transport error; receipts archived, resume explicitly')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pool-k', required=True, type=int, choices=(40, 60))
    parser.add_argument('--stratified-60', action='store_true', help='Use the fixed 31 healthy / 29 rescue subset')
    parser.add_argument('--run', action='store_true', help='Send requests for missing query receipts')
    parser.add_argument('--limit', type=int, help='Maximum new queries after the offset')
    parser.add_argument('--offset', type=int, default=0, help='Zero-based offset within the selected cohort')
    args = parser.parse_args()
    size = 60 if args.stratified_60 else 297
    if not 0 <= args.offset < size or (args.limit is not None and args.limit < 0):
        parser.error(f'--offset must be in [0, {size - 1}] and --limit must be nonnegative')

    plan, reference, chunks, docs, qrels = prepare(args.pool_k)
    ids = set(plan['stratified_60_ids'])
    jobs = [j for j in plan['jobs'] if not args.stratified_60 or j['candidate_id'] in ids]
    directory = OUTPUT.with_name(f'{OUTPUT.name}{args.pool_k}')
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (directory / 'worker.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        path = directory / 'plan.json'
        if not path.exists() and (any(directory.glob('*.batch*.attempt*.json'))
                                  or any(directory.glob('*.result.json'))
                                  or (directory / 'http_failures').exists()):
            raise ValueError('Cannot bind existing receipts without the original plan')
        save(path, plan)
        summary = run(plan, jobs, reference, chunks, docs, qrels, directory,
                      live=args.run, limit=args.limit, offset=args.offset)
        if summary['completed'] == len(jobs):
            save(directory / f'summary_n{size}.json', summary)


if __name__ == '__main__':
    main()
