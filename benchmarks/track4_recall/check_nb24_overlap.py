"""Verify NB24 blind checkpoint identity and overlap without changing frozen qrels."""
import argparse
from collections import Counter, defaultdict
import csv
import io
from pathlib import Path
import zipfile

from run_spec03c import BASE, GOLD, HERE, ROOT, canonical, checked, dump, inputs, load, read_rows, sha

OUT=HERE/"nb24_c017_overlap.json"
REPORT=ROOT/"docs/track4/NB24_C017_OVERLAP_CHECK.md"
DOWNLOADS=Path.home()/"Downloads"
A=DOWNLOADS/"NB24_Golden_A_500_QUEUE_SEMANTIC_CHECKPOINT.zip"
B=DOWNLOADS/"NB24_C017_DEV_00354_FIRST500_Blind_B_SEMANTIC.zip"
QUEUE=DOWNLOADS/"queue_ids.csv"
NOTEBOOK=ROOT/"notebooks/phase2/24_golden_reference_and_retrieval_metrics_audit.ipynb"
RERANK=ROOT/"data/phase2/retrieval/reranker_v1/reranked_candidates_v1.jsonl"
ZIP_DIR=DOWNLOADS/"NB24_C011_review_handoff"
RAW=ZIP_DIR/"NB24_C017_DEV_ALL_BLIND_ONE_FILE.zip"
SOURCE_SHA="dc4144177d26794605ea40cbd3aee4215cc61acb7b7ae1fc16109799c1e2e7b3"
LABELS={"SUFFICIENT","PARTIAL","CONTEXT_ONLY","NONE"}


def unlocked(path):
    if path.stat().st_mode&511==384:
        raise PermissionError(f"Protected input {path}")
    return path.read_bytes()


def csv_rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def file_info(path):
    exists=path.is_file()
    return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                exists=exists,bytes=path.stat().st_size if exists else None)


def checkpoint(path):
    import json
    with zipfile.ZipFile(io.BytesIO(unlocked(path))) as archive:
        for item in archive.infolist():
            if (item.external_attr>>16)&511==384:
                raise PermissionError(f"Protected archive entry {item.filename}")
        raw=archive.read("votes.csv")
        receipt=json.loads(archive.read("receipt.json"))
        assert sha(raw)==receipt["votes_csv_sha256"] and receipt["raw_zip_sha256"]==SOURCE_SHA
        members={item.filename:item.file_size for item in archive.infolist()}
        queue=archive.read("queue_ids.csv") if "queue_ids.csv" in members else None
    rows=csv_rows(raw)
    return rows, receipt, queue, members


def queue_keys(rows):
    return [dict(raw_pair_row=int(r["raw_pair_row"]),job_id=r["job_id"],
                 case_id=r["case_id"],evidence_id=r["evidence_id"]) for r in rows]


def collect():
    manifest,chunks,qrels=inputs()
    a,ra,embedded,ma=checkpoint(A)
    b,rb,_,mb=checkpoint(B)
    queue=unlocked(QUEUE)
    assert queue==embedded and sha(queue)==ra["queue_identity_sha256"]
    keys=queue_keys(csv_rows(queue))
    assert keys==queue_keys(a)==queue_keys(b) and len(keys)==500
    assert len({(r["case_id"],r["evidence_id"]) for r in keys})==500
    assert sha(canonical(keys))==rb["queue_hash_canonical_sha256"]
    aliases={"Q-"+sha(k.encode())[:16]:k for k in qrels}
    assert len(aliases)==len(qrels)
    cases={aliases[r["case_id"]] for r in keys}
    pair_map={("Q-"+sha(q.encode())[:16],"EV-"+sha(f"{q}|{cid}".encode())[:20]):(q,cid)
              for q in cases for cid in chunks}
    assert len(pair_map)==len(cases)*len(chunks)
    matching={}
    for row_a,row_b in zip(a,b,strict=True):
        q,cid=pair_map[row_a["case_id"],row_a["evidence_id"]]
        for row in (row_a,row_b):
            assert sha(row["question_text"].encode())==qrels[q][1]
            assert row["chunk_text"]==chunks[cid]["content"]
            label=row["sufficiency"]
            assert (label in LABELS) if row["review_status"]=="SEMANTIC_COMPLETE" else not label
        assert row_a["vote"]==row_a["sufficiency"]
        matching[q,cid]=(row_a["sufficiency"],row_b["sufficiency"])
    rerank_meta=load(HERE/"nb22_nb12_audit.json")["split"]["recomputed_from"]["reranker"]
    rerank={r["candidate_id"]:r for r in read_rows(checked(RERANK,rerank_meta["sha256"]))}
    assert all(rerank[q]["split"]=="development" for q in cases)
    rerank_pairs={(q,c["chunk_id"]) for q,r in rerank.items() for c in r["candidates"]}

    def labels(pairs):
        votes=[matching[p] for p in pairs]
        return dict(A=dict(Counter(a or "UNRESOLVED" for a,_ in votes)),
                    B=dict(Counter(b or "UNRESOLVED" for _,b in votes)),
                    agreements=sum(bool(a) and a==b for a,b in votes),
                    conflicts=sum(bool(a and b) and a!=b for a,b in votes),
                    unresolved=sum(not(a and b) for a,b in votes),
                    cross_tab={f"{a or 'UNRESOLVED'} → {b or 'UNRESOLVED'}":n
                               for (a,b),n in Counter(votes).items()})

    scopes={}
    for suffix,n in (("",100),("_completed",399)):
        name=f"results_per_query{suffix}.jsonl"
        rows=read_rows(checked(BASE/name,manifest["frozen_sha256"][name]))
        ids={r["candidate_id"] for r in rows}
        gold={(q,cid) for q in ids for cid in qrels[q][0]}
        ranks={stage:{(r["candidate_id"],cid) for r in rows for cid in r[stage]["top10"]}
               for stage in ("pre_rerank","post_rerank","final")}
        votes={pair for pair in matching if pair[0] in ids}
        scopes[str(n)]=dict(queries=len(ids),golden_queries=len(ids&qrels.keys()),
            reranker_queries=len(ids&rerank.keys()),checkpoint_queries=sorted(ids&cases),
            checkpoint_pairs=len(votes),frozen_gold_pairs=len(gold),
            frozen_gold_pairs_in_reranker=len(gold&rerank_pairs),
            checkpoint_gold_pairs=len(votes&gold),
            checkpoint_top10_pairs={s:len(votes&v) for s,v in ranks.items()},
            labels=labels(votes),gold_pair_labels=labels(votes&gold),
            final_top10_labels=labels(votes&ranks["final"]))
    miss_rows=load(HERE/"spec03d_coverage_audit.json")["outside_pairs"]
    miss={(r["candidate_id"],r["chunk_id"]) for r in miss_rows}
    miss_ids={q for q,_ in miss}
    assert len(miss)==30 and len(miss_ids)==21
    assert all(c in qrels[q][0] for q,c in miss)
    scopes["spec03d"]=dict(queries=len(miss_ids),pairs=len(miss),
        golden_queries=len(miss_ids&qrels.keys()),golden_locator_pairs=len(miss),
        reranker_queries=len(miss_ids&rerank.keys()),reranker_pairs=len(miss&rerank_pairs),
        checkpoint_queries=sorted(miss_ids&cases),checkpoint_pairs=len(miss&matching.keys()),
        labels=labels(miss&matching.keys()))

    q_by_hash=defaultdict(set)
    for key,(_,digest) in qrels.items():
        q_by_hash[digest].add(key)
    c_by_hash=defaultdict(set)
    for cid, chunk in chunks.items():
        c_by_hash[sha(chunk["content"].encode())].add(cid)
    forms={}
    for name,field in (("EVIDENCE","answer_support"),("SCOPE","scope_verdict")):
        path=DOWNLOADS/f"NB24_C009_{name}_FORM_CSV.csv"
        rows=csv_rows(unlocked(path))
        exact=set()
        ambiguous=0
        exact_pairs=set()
        for row in rows:
            ids=q_by_hash[sha(row["question"].encode())]
            if len(ids)==1:
                exact.update(ids)
                if name=="EVIDENCE":
                    chunk_ids=c_by_hash[sha(row["chunk_text"].encode())]
                    if len(chunk_ids)==1:
                        exact_pairs.add((next(iter(ids)),next(iter(chunk_ids))))
            elif len(ids)>1:
                ambiguous+=1
        cohorts = {}
        for suffix,n in (("",100),("_completed",399)):
            cohort=read_rows((BASE/f"results_per_query{suffix}.jsonl").read_bytes())
            cohorts[str(n)]=len(exact&{r["candidate_id"] for r in cohort})
        forms[name]=dict(file=file_info(path),rows=len(rows),filled=sum(bool(r[field]) for r in rows),
                         uniquely_bound_questions=len(exact),ambiguous_rows=ambiguous,
                         cohort_matches=cohorts,spec03d_queries=len(exact&miss_ids),
                         uniquely_bound_pairs=len(exact_pairs),spec03d_pairs=len(exact_pairs&miss))
    paths=[NOTEBOOK,ROOT/GOLD,RERANK,RAW,DOWNLOADS/"NB24_C017_DEV_ALL_BLIND_ONE_FILE(1).zip",
           ZIP_DIR/"NB24_C016_FULL_RAW_QUEUE/NB24_C016_MANIFEST.json",
           ZIP_DIR/"NB24_C015_FULL_GOLDEN_COVERAGE/NB24_C015_MANIFEST.json",
           A,B,QUEUE,DOWNLOADS/"votes.csv"]
    return dict(files=[file_info(p) for p in paths],checkpoint_members={"A":ma,"B":mb},
                notebook_c017_saved_output=dict(questions=2652,pairs=263475,zip_bytes=20982100,
                                                raw_zip_sha256=SOURCE_SHA),
                joined_queue_rows=len(matching),joined_queue_queries=len(cases),
                joined_exact_text_rows=len(matching),queue_labels=labels(matching),cohorts=scopes,
                forms=forms,final_adjudication_observed=False,
                spec03e_verdict=load(HERE/"spec03e_results.json")["verdict"])


def counts(entry):
    return ", ".join(f"{k} {v}" for k,v in entry.items()) or "none"


def render(out):
    lines=["# NB24/C017 overlap with the Track 4 locked cohorts","",
           "Discovery covered the engine repository, its RAG-projects workspace siblings, "
           "and the notebook’s recorded Downloads location and nearby NB24 files. "
           "The notebook shows that C017 packaged a blind review queue. "
           "Its saved output lists 2,652 Development jobs and 263,475 pairs in a 20,982,100-byte ZIP. "
           "That full ZIP and the local C015/C016 manifests were missing at their recorded paths.", "",
           "| File | Size in bytes | State |","|---|---:|---|"]
    for source in out["files"]:
        lines.append(f"| `{source['path']}` | {source['bytes'] if source['exists'] else '—'} | "
                     f"{'Found' if source['exists'] else 'Missing'} |")
    lines.extend(["", "Both reviewer ZIPs contain `votes.csv` and receipts. Reviewer A also "
                  "contains `queue_ids.csv`, identical to the loose CSV. The two receipts "
                  "bind the same raw ZIP SHA-256 and the same ordered 500-row queue. "
                  "Five blind cases and all 500 pairs were joined using notebook C017’s "
                  "`Q- + SHA256(candidate_id)[:16]` and "
                  "`EV- + SHA256(candidate_id + '|' + chunk_id)[:20]`, with an exact question "
                  "hash and exact chunk text check. The receipts’ raw ZIP hash claim could "
                  "not be independently rechecked without the full raw ZIP.", "",
                  "| Cohort | Golden query IDs | Reranker query IDs | Checkpoint query IDs | Exact checkpoint pairs | Exact checkpoint gold pairs |",
                  "|---|---:|---:|---:|---:|---:|"])
    for n,c in out["cohorts"].items():
        lines.append(f"| {n} | {c['golden_queries']} | {c['reranker_queries']} | {len(c['checkpoint_queries'])} | "
                     f"{c['checkpoint_pairs']} | {c.get('checkpoint_gold_pairs',0)} |")
    miss=out["cohorts"]["spec03d"]
    n399=out["cohorts"]["399"]
    n100=out["cohorts"]["100"]
    lines.extend(["", f"All {miss['pairs']} SPEC-03D outside-channel pairs match the frozen exact-Locator qrels. "
                  f"{miss['reranker_pairs']} of those pairs occur in the legacy reranker export. "
                  f"None occur in the two reviewer checkpoints. The legacy export is a ranking artifact "
                  "with a different route, so membership does not imply live V4 retrieval or evidence sufficiency.", "",
                  f"Frozen gold pair coverage in the legacy reranker export is "
                  f"{n100['frozen_gold_pairs_in_reranker']}/{n100['frozen_gold_pairs']} at N=100 and "
                  f"{n399['frozen_gold_pairs_in_reranker']}/{n399['frozen_gold_pairs']} at N=399.", "",
                  f"The matching N=399 question is `{n399['checkpoint_queries'][0]}`. Among its "
                  f"{n399['checkpoint_pairs']} checkpoint pairs, {n399['checkpoint_gold_pairs']} "
                  f"are exact locked qrels pairs. Exact Top-10 intersections are "
                  f"{counts(n399['checkpoint_top10_pairs'])}.", "",
                  "| Population | A labels | B labels | Agreements | Conflicts | Unresolved |",
                  "|---|---|---|---:|---:|---:|"])
    for label,v in (("Checkpoint queue",out["queue_labels"]),("N=399 question's checkpoint pairs",n399["labels"]),
                    ("Exact N=399 frozen gold pairs",n399["gold_pair_labels"]),
                    ("Exact N=399 Final Top-10 pairs",n399["final_top10_labels"])):
        lines.append(f"| {label} | {counts(v['A'])} | {counts(v['B'])} | "
                     f"{v['agreements']} | {v['conflicts']} | {v['unresolved']} |")
    lines.extend(["", "Agreement here means equal nonblank sufficiency votes. Conflicts are differing "
                  "nonblank sufficiency votes. Blank rows are unresolved. No final adjudication receipt "
                  "was available, so even agreement is recorded as paired reviewer evidence.", "",
                  "| C009 form | Bytes | Rows | Filled verdicts | Uniquely linked questions | N=100 / N=399 exact question matches |",
                  "|---|---:|---:|---:|---:|---:|"])
    for name,v in out["forms"].items():
        lines.append(f"| {name} | {v['file']['bytes']} | {v['rows']} | {v['filled']} | "
                     f"{v['uniquely_bound_questions']} | {v['cohort_matches']['100']} / {v['cohort_matches']['399']} |")
    lines.extend(["", "Use NB24 as a parallel evidence-sufficiency audit, with separate fields for "
                  "retrieval relevance, standalone support and scope ambiguity. Prioritize blind "
                  "review of the 12 SPEC-03D weak same-Locator pairs and five boundary pairs. "
                  "The discovered checkpoints do not label those 30 pairs. Preserve the locked "
                  "N=100 and N=399 qrels and report SPEC-03E separately under its frozen metrics.", "",
                  f"SPEC-03E completed with verdict `{out['spec03e_verdict']}`. "
                  "Its candidate-track decision uses frozen Recall metrics. NB24 votes did not "
                  "enter parameter selection, qrels or the adoption gate.", "",
                  "Verify with `python3 -B benchmarks/track4_recall/check_nb24_overlap.py --check` "
                  "while the referenced local checkpoint files are available.", ""])
    return "\n".join(lines)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    data=collect()
    if not args.check:
        dump(OUT,data)
        REPORT.write_text(render(data),encoding="utf-8")
    reloaded=load(OUT)
    if canonical(data)!=canonical(reloaded) or REPORT.read_text(encoding="utf-8")!=render(reloaded):
        raise ValueError("NB24 report or JSON failed reload verification")
    print("Verified checkpoint identities, overlap JSON and report")
