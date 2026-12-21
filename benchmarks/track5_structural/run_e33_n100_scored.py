"""E3.3: expand the unchanged E3.2g scoring contract to the locked N=100."""
import argparse
import collections
import fcntl
import json
from pathlib import Path
import statistics
import urllib.parse

import run_e32g_scored_pilot as scored
from run_e32b_pilot import ROOT, compact_locator, frozen_order, gateway, load, save, search
from run_spec03c import GOLD, canonical, checked, inputs, read_rows, score, sha

OUTPUT = ROOT / 'tmp/track5_e33'
PILOT = ROOT / 'tmp/track5_e32g'
ARMS = ('frozen', 'raw_k0', 'v4_top3_score_fill_ge6', 'v4_top5_score_fill_ge6')


def prepare(workers=4, batches=4):
    manifest, chunks, qrels = inputs()
    trace = {r['candidate_id']: r for r in read_rows(checked(
        ROOT / 'benchmarks/track4_recall/n100_full_rank_trace.jsonl',
        'e11e82992db9787f6e797f01f0f9e9f53b25140f04e2d7bd3c93aa1c71cc01a9'))}
    _, method, k, rankings, healthy, qualified = search(trace, qrels, chunks)
    assert (method, k, qualified) == ('round_robin', 100, False)
    assert len(trace) == 100 and len(healthy) == 59
    questions = {r['candidate_id']: r['evaluation_content']['question'] for r in read_rows(
        checked(ROOT / GOLD, manifest['dataset']['golden']['file_bytes_sha256']))}
    documents = {r['document_id']: r for r in read_rows(checked(
        ROOT / 'data/phase2/processed/documents_unified_v1.jsonl',
        '4ad6c3bcb1580d49f692e1d8a0406ee4c08bbf580cbb473e37baa107e89f5f04'))}
    pilot_plan = load(PILOT / 'plan.json')
    pilot_summary = load(PILOT / 'summary.json')
    contract = {'model': scored.MODEL, 'method': method, 'k': k, 'qualified': qualified,
                'workers': workers, 'batches': batches, 'snippet_cap': scored.SNIPPET_CAP,
                'max_tokens': 450, 'temperature': 0, 'system': scored.SYSTEM,
                'batching': 'stratified_modulo', 'anchor_thresholds': {'3': [6, 4], '5': [6]}}
    assert all(pilot_plan[key] == value for key, value in contract.items()), 'Pilot scoring contract mismatch'
    prior_jobs = {j['candidate_id']: j for j in pilot_plan['jobs']}
    prior_rows = {r['candidate_id']: r for r in pilot_summary['rows']}
    assert len(prior_jobs) == len(prior_rows) == pilot_summary['n'] == 20
    assert set(prior_jobs) == set(prior_rows) <= trace.keys()
    assert pilot_summary['model'] == scored.MODEL
    jobs = []
    records = {}
    for q in trace:
        question = questions[q]
        assert sha(question.encode()) == qrels[q][1]
        candidates = []
        for cid in rankings[q][:k]:
            c = chunks[cid]
            doc = documents[c['member_document_ids'][0]]
            title = doc.get('title') or doc.get('metadata', {}).get('title') or ''
            locator = compact_locator(c['member_locators'][0]['locator'])
            assert len(c['content']) <= scored.SNIPPET_CAP
            candidates.append({'chunk_id': cid, 'title': ' '.join(str(title).split())[:32],
                               'locator': locator[:24], 'text': c['content']})
        job = {'candidate_id': q, 'group': 'healthy' if q in healthy else 'rescue',
               'question': question, 'candidates': candidates}
        jobs.append(job)
        if q not in prior_jobs:
            continue
        # All candidate contents, ordering, question, title and locator must match.
        assert job == prior_jobs[q], f'Pilot prompt/pool mismatch: {q}'
        row = prior_rows[q]
        record = load(PILOT / f'{q}.result.json')
        assert record == row['response'] and not record['errors']
        assert row['rankings']['frozen'] == trace[q]['final']['top10']
        parts = scored.split_batches(candidates, batches)
        old_parts = scored.split_batches(prior_jobs[q]['candidates'], batches)
        assert len(record['batches']) == batches
        for number, (part, previous, batch) in enumerate(zip(parts, old_parts, record['batches'], strict=True), 1):
            mapping, messages = scored.batch_prompt(job, part)
            assert (mapping, messages) == scored.batch_prompt(prior_jobs[q], previous)
            assert batch['batch'] == number and batch['mapping'] == mapping
            assert 1 <= len(batch['attempts']) <= 2
            for attempt_number, attempt in enumerate(batch['attempts'], 1):
                assert attempt == load(PILOT / f'{q}.batch{number}.attempt{attempt_number}.json')
                assert attempt['status'] == 200
                if attempt['valid']:
                    assert set(attempt['scores']) == set(mapping.values())
                    assert all(type(v) is int and 0 <= v <= 10 for v in attempt['scores'].values())
            assert batch['valid'] == batch['attempts'][-1]['valid']
            assert batch['scores'] == batch['attempts'][-1]['scores']
        order, scores = scored.merge_scores(record['batches'], [c['chunk_id'] for c in candidates], frozen_order(trace[q]))
        assert order == record['ordered'] and scores == record['scores']
        assert row['rankings']['raw_k0'] == order[:10]
        assert scored.evaluate(job, record, trace[q]['final']['top10'], qrels[q][0]) == row
        records[q] = record
    assert len(records) == 20
    baseline = {'recall': statistics.mean(score(r['final']['top10'], qrels[q][0])['Recall@10'] for q, r in trace.items()),
                'hybrid100': statistics.mean(len(qrels[q][0] & set(r['hybrid100'])) / len(qrels[q][0]) for q, r in trace.items()),
                'healthy': len(healthy),
                'rr100': statistics.mean(len(qrels[q][0] & set(rankings[q][:100])) / len(qrels[q][0]) for q in trace),
                'rr_healthy': sum(qrels[q][0] <= set(rankings[q][:100]) for q in healthy)}
    assert abs(baseline['recall'] - .729) < 1e-12 and abs(baseline['hybrid100'] - .845) < 1e-12
    assert abs(baseline['rr100'] - .8766666666666667) < 1e-12 and baseline['rr_healthy'] == 59
    plan = {**contract, 'n': 100, 'pilot_ids': [j['candidate_id'] for j in pilot_plan['jobs']],
            'pilot_plan_sha256': sha((PILOT / 'plan.json').read_bytes()),
            'pilot_summary_sha256': sha((PILOT / 'summary.json').read_bytes()),
            'scored_runner_sha256': sha(Path(scored.__file__).read_bytes()),
            'baseline': baseline, 'jobs': jobs}
    return plan, trace, qrels, chunks, records


def import_pilot(records, directory):
    for q, record in records.items():
        for batch in record['batches']:
            for i, attempt in enumerate(batch['attempts'], 1):
                save(directory / f'{q}.batch{batch["batch"]}.attempt{i}.json', attempt)
        save(directory / f'{q}.result.json', record)


def archive_http_failures(q, record, directory):
    """Preserve failed attempts, allowing an explicit later invocation to resume."""
    failures = directory / 'http_failures' / q
    failures.mkdir(parents=True, exist_ok=True)
    for batch in record['batches']:
        for i, attempt in enumerate(batch['attempts'], 1):
            if attempt['status'] == 200:
                continue
            name = f'{q}.batch{batch["batch"]}.attempt{i}.json'
            path = directory / name
            receipt = failures / f'{name}.{sha(canonical(attempt))}.json'
            save(receipt, attempt)
            if path.exists():
                assert load(path) == attempt
                path.unlink()


def summarize_slice(rows, expected, archived):
    output = {'completed_n': len(rows), 'expected_n': expected, 'complete': len(rows) == expected,
              'healthy_n': sum(r['group'] == 'healthy' for r in rows),
              'rescue_n': sum(r['group'] == 'rescue' for r in rows)}
    if not rows:
        output['api'] = {'invalid': 0, 'http_429': sum(a['status'] == 429 for a in archived),
                         'other_http_or_network_errors': sum(a['status'] not in (200, 429) for a in archived),
                         'attempts': len(archived), 'median_s': None, 'p95_s': None, 'mean_s': None,
                         'prompt_tokens': None, 'completion_tokens': None}
        return output
    for arm in ARMS:
        values = {group: [r['results'][arm]['Recall@10'] for r in rows if group == 'overall' or r['group'] == group]
                  for group in ('overall', 'healthy', 'rescue')}
        output[arm] = {group: statistics.mean(v) if v else None for group, v in values.items()}
        output[arm].update(mrr=statistics.mean(r['results'][arm]['MRR@10'] for r in rows),
                           healthy_preserved=sum(v == 1 for v in values['healthy']))
    responses = [r['response'] for r in rows]
    times = sorted(r['latency_s'] for r in responses)
    # Linear-interpolated p95, defined even for a single completed query.
    position = .95 * (len(times) - 1)
    lo = int(position)
    p95 = times[lo] + (position - lo) * (times[min(lo + 1, len(times) - 1)] - times[lo])
    attempts = [a for r in rows for b in r['response']['batches'] for a in b['attempts']] + archived
    output['api'] = {'invalid': sum(not r['valid'] for r in responses),
                     'http_429': sum(a['status'] == 429 for a in attempts),
                     'other_http_or_network_errors': sum(a['status'] not in (200, 429) for a in attempts),
                     'attempts': len(attempts), 'median_s': statistics.median(times),
                     'p95_s': p95, 'mean_s': statistics.mean(times)}
    for field in ('prompt_tokens', 'completion_tokens'):
        values = [r['usage'][field] for r in responses]
        output['api'][field] = statistics.mean(values) if all(v is not None for v in values) else None
    return output


def reports(plan, rows, directory):
    pilot_ids = set(plan['pilot_ids'])
    groups = {'N20_reused': ([r for r in rows if r['candidate_id'] in pilot_ids], 20),
              'N80_unseen': ([r for r in rows if r['candidate_id'] not in pilot_ids], 80),
              'N100_full': (rows, 100)}
    archived = collections.defaultdict(list)
    for path in (directory / 'http_failures').glob('*/*.json'):
        archived[path.parent.name].append(load(path))
    output = {}
    for name, (subset, expected) in groups.items():
        # Include archived HTTP attempts for all queries belonging to the slice,
        # including a currently incomplete query that triggered a stopped run.
        ids = pilot_ids if name == 'N20_reused' else set(archived) - pilot_ids if name == 'N80_unseen' else set(archived)
        failures = [a for q in ids for a in archived[q]]
        output[name] = summarize_slice(subset, expected, failures)
    return output


def export_disagreements(plan, rows, qrels, chunks, directory):
    assert len(rows) == 100 and {r['candidate_id'] for r in rows} == {j['candidate_id'] for j in plan['jobs']}
    jobs = {j['candidate_id']: j for j in plan['jobs']}
    blind, key = [], []
    for row in rows:
        q = row['candidate_id']
        frozen = row['rankings']['frozen']
        raw = row['rankings']['raw_k0']
        # Symmetric difference: include either system's exclusive non-gold hits.
        disagreement = (set(frozen) ^ set(raw)) - qrels[q][0]
        if not disagreement:
            continue
        case_id = 'Q-' + sha(('E33-case|' + q).encode())[:16]
        candidates, mapping = [], []
        for cid in sorted(disagreement, key=lambda c: sha(('E33-shuffle|' + q + '|' + c).encode())):
            evidence_id = 'EV-' + sha(('E33-evidence|' + q + '|' + cid).encode())[:20]
            c = chunks[cid]
            candidates.append({'evidence_id': evidence_id, 'text': c['content']})
            mapping.append({'evidence_id': evidence_id, 'chunk_id': cid, 'source_id': c['source_id'],
                            'locators': c['member_locators'], 'v1_gold': False,
                            'frozen_rank': frozen.index(cid) + 1 if cid in frozen else None,
                            'gemini_rank': raw.index(cid) + 1 if cid in raw else None})
        blind.append({'case_id': case_id, 'question': jobs[q]['question'], 'candidates': candidates})
        key.append({'case_id': case_id, 'candidate_id': q, 'candidates': mapping})
    order = sorted(range(len(blind)), key=lambda i: sha(('E33-case-order|' + blind[i]['case_id']).encode()))
    blind = [blind[i] for i in order]
    key = [key[i] for i in order]
    save(directory / 'disagreement_pool.json', {'cases': blind})
    save(directory / 'disagreement_key.json', {'cases': key})
    return {'queries': len(blind), 'pairs': sum(len(case['candidates']) for case in blind)}


def run(plan, trace, qrels, chunks, run_live=False, limit=None, directory=OUTPUT):
    rows = []
    pending = [j for j in plan['jobs'] if not (directory / f'{j["candidate_id"]}.result.json').exists()]
    budget = len(pending) if limit is None else min(limit, len(pending))
    if run_live and budget:
        endpoint, key = gateway()
        if urllib.parse.urlsplit(endpoint).hostname != 'ai-diag.ragfinance.ir':
            raise ValueError('E3.3 requires the rag-finance-diag gateway host')
    else:
        budget = 0
    attempted = 0
    blocked = False
    for job in pending[:budget]:
        q = job['candidate_id']
        record = scored.parallel_query(job, plan['workers'], plan['batches'], frozen_order(trace[q]), endpoint, key, directory)
        attempted += 1
        if record['errors']:
            archive_http_failures(q, record, directory)
            blocked = True
            print(f'{q}: {", ".join(record["errors"])}; stopped, failed attempts archived', flush=True)
            break
        save(directory / f'{q}.result.json', record)
        print(f'new {attempted}/{budget} valid={record["valid"]} scored={len(record["scores"])}/100 latency={record["latency_s"]:.2f}s', flush=True)
    for job in plan['jobs']:
        q = job['candidate_id']
        path = directory / f'{q}.result.json'
        if not path.exists():
            continue
        record = load(path)
        row = scored.evaluate(job, record, trace[q]['final']['top10'], qrels[q][0])
        rows.append(row)
    output = reports(plan, rows, directory)
    print(json.dumps({'new_queries_attempted': attempted, 'completed': len(rows), 'pending': 100-len(rows),
                      'slices': output}, indent=2), flush=True)
    if len(rows) == 100:
        counts = export_disagreements(plan, rows, qrels, chunks, directory)
        save(directory / 'summary.json', {'n': 100, 'model': scored.MODEL, 'method': plan['method'],
                                          'k': plan['k'], 'v1_strict': True, 'slices': output,
                                          'disagreement_export': counts, 'rows': rows})
        print(json.dumps({'disagreement_export': counts}), flush=True)
    if blocked:
        raise RuntimeError('Gateway HTTP/network failure; inspect archived receipts and resume explicitly')
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', action='store_true', help='Opt in to live Gateway calls for unseen queries')
    parser.add_argument('--limit', type=int, default=None, help='Maximum unseen queries to attempt in this invocation')
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--batches', type=int, default=4)
    args = parser.parse_args()
    if args.workers != 4 or args.batches != 4:
        parser.error('E3.3 must retain the four-batch E3.2g scoring contract')
    if args.limit is not None and args.limit < 0:
        parser.error('--limit must be nonnegative')
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with (OUTPUT / 'worker.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        plan, trace, qrels, chunks, records = prepare(args.workers, args.batches)
        save(OUTPUT / 'plan.json', plan)
        import_pilot(records, OUTPUT)
        print(json.dumps({'pilot_reused': len(records), 'baseline': plan['baseline'],
                          'unseen_total': 100-len(records), 'rescue_definition': 'all V4 Recall@10 < 1'}), flush=True)
        run(plan, trace, qrels, chunks, args.run, args.limit, OUTPUT)


if __name__ == '__main__':
    main()
