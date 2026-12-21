"""E3.6 fill-only single-batch scoring, primary K=37 on the fixed E3.5 cohort.

The default scope is the fixed 60 queries. --full-297 extends the same receipts.
Only --run enables a request. Each query has one scoring batch and separate
one-retry allowances for malformed responses and transient transport failures.
"""
import argparse
import fcntl
import json
from pathlib import Path
import statistics
import time
from urllib.parse import urlsplit

import run_e35_standalone_anchored as e35
from run_e32b_pilot import gateway, load, save
from run_spec03c import canonical, score, sha

e34 = e35.e34
scored = e34.scored
ROOT = e34.ROOT
E35_K40 = ROOT / 'tmp/track5_e35_k40'
BACKOFF_SECONDS = 4
TOKEN_FIELDS = ('prompt_tokens', 'completion_tokens')


def prepare(k):
    source, cached, chunks, docs, qrels = e35.prepare(40)
    source_path = E35_K40 / 'plan.json'
    if canonical(source) != source_path.read_bytes().strip():
        raise ValueError('The E3.5 K=40 plan or its fixed cohort differs')
    sample = source['stratified_60_ids']
    jobs, refs, e35_records, bindings = [], {}, {}, []
    for job in source['jobs']:
        q = job['candidate_id']
        anchor = job['v4_order'][:7]
        pool = job['pool']
        fill_pool = [c for c in pool[:k] if c not in anchor]
        if (len(anchor) != 7 or not set(anchor) <= set(pool[:k])
                or len(set(fill_pool)) != k - 7 or len(fill_pool) != k - 7):
            raise ValueError(f'Invalid fill-only candidate pool: {q}')
        record = cached[q]['response']
        refs[q] = {'frozen': cached[q]['frozen'], 'e34': record}
        for name, depth in (('cached_k37', 37), ('cached_same_k', k)):
            eligible = set(pool[:depth]) - set(anchor)
            refs[q][name] = e34.fill(job['v4_order'][:10], [c for c in record['ordered'] if c in eligible], 7)
        if q in sample:
            raw = (E35_K40 / f'{q}.result.json').read_bytes()
            prior = json.loads(raw)
            refs[q]['e35_k40'] = e35.standalone(prior, job)
            refs[q]['e35'] = e35_records[q] = prior
            bindings.append((q, sha(raw)))
        jobs.append({**job, 'pool': fill_pool})
    old_sample = [job for job in source['jobs'] if job['candidate_id'] in sample]
    summary = e35.report(old_sample, e35_records, cached, qrels, E35_K40, source['e34_baseline_latency'])
    if summary['status'] != 'PASS' or canonical(summary) != (E35_K40 / 'summary_n60.json').read_bytes().strip():
        raise ValueError('The E3.5 smoke comparison must match its completed receipts')
    plan = {
        'primary': k == 37, 'pool_k': k, 'anchor_k': 7, 'batches': 1, 'batch_size': k - 7,
        'model': scored.MODEL, 'system': scored.SYSTEM, 'temperature': 0, 'max_tokens': 450,
        'thinking': 'disabled', 'gateway_host': e34.GATEWAY_HOST,
        'tie_break': 'full V4 rank then fill-pool order', 'parse_retries': 1,
        'transport_retries': 1, 'transport_backoff_seconds': BACKOFF_SECONDS,
        'transport_retry_scope': ['HTTP 504', 'URLError'], 'blocking_429_max': 0, 'invalid_max_percent': 5,
        'cost_toman_per_million': [e34.PROMPT_RATE, e34.COMPLETION_RATE],
        'quality_references': ['frozen', 'cached_k37', 'cached_same_k', 'e35_k40'],
        'stratified_60_ids': sample, 'jobs': jobs,
        'e34_plan_sha256': source['e34_plan_sha256'], 'e34_results_sha256': source['e34_results_sha256'],
        'e35_plan_sha256': sha(source_path.read_bytes()), 'e35_results_sha256': sha(canonical(bindings)),
        'e36_runner_sha256': sha(Path(__file__).read_bytes()),
    }
    return plan, refs, chunks, docs, qrels


def attempts_for(directory, q):
    paths = sorted([*(directory / 'attempts' / q).glob('*.json'),
                    *(directory / 'http_failures' / q).glob('*.json')], key=lambda p: p.name)
    if [p.stem for p in paths] != [f'{i:05d}' for i in range(1, len(paths) + 1)]:
        raise ValueError(f'Missing or duplicate attempt receipt: {q}')
    return [load(path) for path in paths]


def score_query(job, chunks, docs, directory, endpoint_and_key):
    q = job['candidate_id']
    pool, v4 = job['pool'], job['v4_order']
    if (len(pool) not in (25, 30, 33) or len(pool) != len(set(pool))
            or set(pool).intersection(v4[:7])):
        raise ValueError(f'Invalid fill-only prompt membership: {q}')
    history = attempts_for(directory, q)
    if not history or history[-1]['disposition'] != 'complete':
        # A previous invocation's transport stop starts a fresh retry budget on explicit resume.
        start = max((i + 1 for i, a in enumerate(history) if a['disposition'] == 'blocked'), default=0)
        used = {a['disposition'] for a in history[start:]}
        indices, messages = scored.batch_prompt(job, e34.candidates(pool, chunks, docs))
        endpoint, key = endpoint_and_key()
        wait = BACKOFF_SECONDS if history and history[-1]['disposition'] == 'retry_transport' else 0
        while True:
            if wait:
                time.sleep(wait)
            attempt = scored.request(indices, messages, endpoint, key)
            status = attempt['status']
            if status == 200:
                retry = 'retry_parse' if not attempt['valid'] and attempt['retryable'] else None
                disposition = retry if retry and retry not in used else 'complete'
            else:
                transient = status == 504 or attempt.get('error') == 'network:URLError'
                disposition = 'retry_transport' if transient and 'retry_transport' not in used else 'blocked'
            usage = attempt.get('usage')
            missing = [field for field in TOKEN_FIELDS
                       if not isinstance(usage, dict) or type(usage.get(field)) is not int]
            attempt.update(disposition=disposition, backoff_before_s=wait, missing_token_fields=missing)
            archive = directory / ('attempts' if status == 200 else 'http_failures') / q
            archive.mkdir(parents=True, exist_ok=True)
            save(archive / f'{len(history) + 1:05d}.json', attempt)
            history.append(attempt)
            if disposition == 'blocked':
                return None
            if disposition == 'complete':
                break
            used.add(disposition)
            wait = BACKOFF_SECONDS if disposition == 'retry_transport' else 0
    final = history[-1]
    ordered, scores = scored.merge_scores([final], pool, v4)
    return {
        'valid': final['valid'], 'ordered': ordered, 'scores': scores, 'attempts': len(history),
        'latency_s': sum(a['latency_s'] + a['backoff_before_s'] for a in history),
    }


def ranking(job, record):
    v4 = job['v4_order']
    ordered, scores = scored.merge_scores([record], job['pool'], v4)
    if ordered != record['ordered'] or scores != record['scores']:
        raise ValueError('The cached result differs from the score merge')
    return e34.fill(v4[:10], ordered, 7)


def paired(jobs, records, tops, refs, qrels, name):
    matched = [j for j in jobs if j['candidate_id'] in tops and name in refs[j['candidate_id']]]
    ids = [j['candidate_id'] for j in matched]
    baseline = {q: refs[q][name] for q in ids}
    old = e35.quality(matched, qrels, baseline)
    new = e35.quality(matched, qrels, tops)
    fields = ('recall_at_10', 'mrr_at_10', 'healthy_preserved')
    metrics = {}
    outcomes = {}
    for field in ('Recall@10', 'MRR@10'):
        deltas = [score(tops[q], qrels[q][0])[field] - score(baseline[q], qrels[q][0])[field] for q in ids]
        metrics[field] = {'win': sum(d > 0 for d in deltas), 'tie': deltas.count(0),
                          'loss': sum(d < 0 for d in deltas)}
        outcomes[field] = {q: 'win' if d > 0 else 'loss' if d < 0 else 'tie'
                           for q, d in zip(ids, deltas, strict=True)}
    result = {'reference': old, 'standalone': new, 'win_tie_loss': metrics,
              'per_query_outcome': outcomes,
              'delta': {f: new[f] - old[f] for f in fields} if ids else None}
    if name == 'frozen':
        return result
    xs, ys, per_query = [], [], []
    source = 'e35' if name == 'e35_k40' else 'e34'
    for q in ids:
        prior, current = refs[q][source]['scores'], records[q]['scores']
        common = sorted(prior.keys() & current.keys())
        x, y = [prior[c] for c in common], [current[c] for c in common]
        xs.extend(x)
        ys.extend(y)
        correlation = e35.spearman(x, y)
        if correlation is not None:
            per_query.append(correlation)
    result.update(score_pairs=len(xs), pooled_score_spearman=e35.spearman(xs, ys),
                  mean_query_score_spearman=statistics.mean(per_query) if per_query else None,
                  query_score_spearman_n=len(per_query))
    return result


def make_report(plan, jobs, records, refs, qrels, directory):
    selected = [j['candidate_id'] for j in jobs]
    attempts = [a for q in selected for a in attempts_for(directory, q)]
    invalid = sum(not r['valid'] for r in records.values())
    rate_limited = sum(a['status'] == 429 for a in attempts)
    complete = len(records) == len(jobs)
    gates = {'invalid_at_most_5_percent': invalid * 100 <= len(jobs) * 5,
             'zero_blocking_429': rate_limited == 0} if complete else None
    usage = {}
    for field in TOKEN_FIELDS:
        known = [a['usage'][field] for a in attempts if field not in a['missing_token_fields']]
        usage[field] = sum(known)
        usage[f'{field}_missing_attempts'] = len(attempts) - len(known)
    tops = {j['candidate_id']: ranking(j, records[j['candidate_id']])
            for j in jobs if j['candidate_id'] in records}
    comparisons = ('frozen', 'cached_k37', 'e35_k40') if plan['pool_k'] == 37 else (
        'frozen', 'cached_k37', 'cached_same_k', 'e35_k40')
    slices = {}
    for tag in ('full', 'self_contained', 'context_dependent'):
        group = [j for j in jobs if tag == 'full' or j['hygiene'] == tag]
        cached = {j['candidate_id']: refs[j['candidate_id']]['cached_k37'] for j in group}
        slices[tag] = {'expected': len(group), 'cached_k37_full_scope': e35.quality(group, qrels, cached),
                       'paired': {n: paired(group, records, tops, refs, qrels, n) for n in comparisons}}
    fixed_sample = set(plan['stratified_60_ids'])
    latency = {}
    for label, scope in (('selected', selected), ('stratified_60', [q for q in selected if q in fixed_sample])):
        latency[label] = {}
        for reference in ('e34', 'e35'):
            common = [q for q in scope if q in records and reference in refs[q]]
            current = e34.latency([records[q]['latency_s'] for q in common])
            prior = e34.latency([refs[q][reference]['latency_s'] for q in common])
            latency[label][reference] = {'n': len(common), 'standalone': current, 'reference': prior,
                                         'delta': {f: current[f] - prior[f] for f in current} if common else None}
    return {
        'status': 'PASS' if gates and all(gates.values()) else 'FAIL' if complete else 'INCOMPLETE',
        'technical_gates': gates, 'expected': len(jobs), 'completed': len(records),
        'attempts': len(attempts), 'blocking_429s': rate_limited,
        'other_transport_errors': sum(a['status'] not in (200, 429) for a in attempts),
        'invalid': invalid, 'invalid_rate': invalid / len(records) if records else None,
        'transport_backoff_total_s': sum(a['backoff_before_s'] for a in attempts),
        'query_latency': e34.latency([r['latency_s'] for r in records.values()]),
        'latency_scope': 'Recorded request time plus backoff, including prior failed attempts; excludes operator pauses.',
        'paired_latency': latency, 'slices': slices, **usage,
        'known_cost_toman': (usage['prompt_tokens'] * e34.PROMPT_RATE
                             + usage['completion_tokens'] * e34.COMPLETION_RATE) / 1_000_000,
        'cost_complete': not any(usage[f'{f}_missing_attempts'] for f in TOKEN_FIELDS),
    }


def run(plan, jobs, refs, chunks, docs, qrels, directory, *, live=False, limit=None, offset=0):
    records, pending = {}, []
    for i, job in enumerate(jobs):
        q = job['candidate_id']
        path = directory / f'{q}.result.json'
        if path.exists():
            records[q] = load(path)
        elif i >= offset:
            pending.append(job)
    connection = None

    def endpoint_and_key():
        nonlocal connection
        if connection is None:
            endpoint, key = gateway()
            url = urlsplit(endpoint)
            if url.scheme != 'https' or url.hostname != e34.GATEWAY_HOST or url.port not in (None, 443):
                raise ValueError(f'E3.6 requires the pinned HTTPS gateway {e34.GATEWAY_HOST}')
            connection = endpoint, key
        return connection

    blocked = False
    if live:
        for index, job in enumerate(pending[:limit], 1):
            q = job['candidate_id']
            if len(job['pool']) != plan['batch_size']:
                raise ValueError(f'Wrong preregistered batch size: {q}')
            result = score_query(job, chunks, docs, directory, endpoint_and_key)
            if result is None:
                error = attempts_for(directory, q)[-1]['error']
                print(f'new {index} blocked: {error}', flush=True)
                blocked = True
                break
            save(directory / f'{q}.result.json', result)
            records[q] = result
            print(f'new {index} valid={result["valid"]} scored={len(result["scores"])} '
                  f'latency={result["latency_s"]:.2f}s', flush=True)
    summary = make_report(plan, jobs, records, refs, qrels, directory)
    print(json.dumps(summary, indent=2), flush=True)
    if blocked:
        raise RuntimeError('Gateway transport error; receipts archived, resume explicitly')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pool-k', type=int, choices=(32, 37, 40), default=37)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument('--stratified-60', action='store_true', help='Fixed E3.5 cohort (default)')
    scope.add_argument('--full-297', action='store_true', help='Extend the same receipts to N=297')
    parser.add_argument('--run', action='store_true', help='Send requests for missing results')
    parser.add_argument('--limit', type=int, help='Maximum new queries after the offset')
    parser.add_argument('--offset', type=int, default=0, help='Zero-based offset into the selected cohort')
    args = parser.parse_args()
    size = 297 if args.full_297 else 60
    if not 0 <= args.offset < size or (args.limit is not None and args.limit < 0):
        parser.error(f'--offset must be in [0, {size - 1}] and --limit must be nonnegative')

    plan, refs, chunks, docs, qrels = prepare(args.pool_k)
    sample = set(plan['stratified_60_ids'])
    jobs = [j for j in plan['jobs'] if args.full_297 or j['candidate_id'] in sample]
    directory = ROOT / f'tmp/track5_e36_k{args.pool_k}'
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (directory / 'worker.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        path = directory / 'plan.json'
        if not path.exists() and (any(directory.glob('*.result.json'))
                                  or any((directory / 'attempts').glob('*/*.json'))
                                  or any((directory / 'http_failures').glob('*/*.json'))):
            raise ValueError('Cannot bind existing receipts without the original plan')
        save(path, plan)
        summary = run(plan, jobs, refs, chunks, docs, qrels, directory,
                      live=args.run, limit=args.limit, offset=args.offset)
        if summary['completed'] == len(jobs):
            save(directory / f'summary_n{size}.json', summary)


if __name__ == '__main__':
    main()
