"""SPEC-03B development-only retrieval diagnosis and bounded V4 ablations."""
import argparse
from collections import Counter
from contextlib import ExitStack
import json
import os
from pathlib import Path
import statistics as stat
import sys
import unicodedata
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "speed_exp_v1"))
import run_qdrant_reuse_exp as exp

b = exp.baseline
RANKINGS = exp.RANKINGS
ALIASES = {"واریس": "واریز", "واریز": "واریس"}
DEPTH = 150
WEIGHTS = (.25, .35, .4, .45, .55)


class RetrievalCaptured(Exception):
    pass


def expand(counts):
    for term, count in list(counts.items()):
        alias = ALIASES.get(unicodedata.normalize("NFKC", term))
        if alias:
            counts[alias] = max(counts.get(alias, 0), count)


def prepare(stack, capture, mode, depth=100, weight=.4):
    pinned = b.pinned

    def instrument(path, expected):
        raw = pinned(path, expected)
        if path != b.ENGINE:
            return raw
        replacements = {
            b'normalized = unicodedata.normalize(analyzer["unicode_form"], question)':
                b'normalized = unicodedata.normalize(analyzer["unicode_form"], _track4_sparse_question(question))',
            b"    documents = list(rows(docs_path))":
                b"    documents = list(rows(docs_path)); _track4_expand(query_counts)",
            b'query=vector.tolist(), limit=100,': f'query=vector.tolist(), limit={depth},'.encode(),
            b"len(dense_ids) == len(set(dense_ids)) == 100":
                f"len(dense_ids) == len(set(dense_ids)) == {depth}".encode(),
            b"np.lexsort((positive, -sparse_scores[positive]))][:100]":
                f"np.lexsort((positive, -sparse_scores[positive]))][:{depth}]".encode(),
            b"(dense_ids, dense_scores, 0.4),": f"(dense_ids, dense_scores, {weight!r}),".encode(),
            b"([doc_ids[i] for i in chosen], sparse_scores[chosen], 0.6),":
                f"([doc_ids[i] for i in chosen], sparse_scores[chosen], {1-weight!r}),".encode(),
        }
        if mode == "capture":
            replacements[b"    pool = set(hybrid[:50])"] = (
                b"    _track4_capture(dense_ids, dense_scores, doc_ids, sparse_scores); pool = set(hybrid[:50])")
        for old, new in replacements.items():
            if raw.count(old) != 1:
                raise ValueError(f"Missing verified source anchor {old!r}")
            raw = raw.replace(old, new)
        return raw

    calls = {}
    with patch.object(b, "pinned", instrument):
        retrieve, lines, _, _ = exp.prepare_worker(stack, calls)

    def record(dense_ids, dense_scores, doc_ids, sparse_scores):
        sparse = sorted((i for i,v in enumerate(sparse_scores) if v > 0),
                        key=lambda i: (-sparse_scores[i], i))
        capture.update(dense=list(zip(dense_ids,dense_scores)),
                       sparse=[(doc_ids[i],float(sparse_scores[i])) for i in sparse])
        raise RetrievalCaptured

    retrieve.__globals__.update(_track4_expand=expand if mode=="orthography" else lambda counts: None,
        _track4_sparse_question=(lambda text: unicodedata.normalize("NFKC", text))
        if mode == "orthography" else lambda text: text, _track4_capture=record)
    return retrieve, lines, calls


def fuse(dense, sparse, depth, weight):
    import numpy as np
    from collections import defaultdict
    fused = defaultdict(float)
    for items, w in ((dense[:depth],weight),(sparse[:depth],1-weight)):
        if items:
            lo, hi = items[-1][1], items[0][1]
            for cid, score in items:
                fused[cid] += w * (1 if np.isclose(lo,hi) else (score-lo)/(hi-lo))
    return sorted(fused, key=lambda cid:(-fused[cid],cid))[:100]


def corpus_and_golden(manifest):
    golden_pin = manifest["dataset"]["golden"]
    golden = {r["candidate_id"]: r for r in b.jsonl(b.pinned(
        b.ROOT/golden_pin["path"],golden_pin["file_bytes_sha256"]))}
    c011 = json.loads(b.pinned(b.OUT/f"C011.population_boundary.{b.C011_SHA}.json", b.C011_SHA))
    pin = c011["execution_contract"]["input_pins"]["CHUNKS"]
    chunks = {r["chunk_id"]:r for r in b.jsonl(b.pinned(b.ROOT/pin["path"],pin["file_bytes_sha256"]))}
    return golden, chunks


def token_set(text):
    import re
    translated = unicodedata.normalize("NFKC",text).translate(str.maketrans("يىكة","ییکه"))
    return set(re.findall(r"\w+",translated.replace("\u200c","")))


def occurrences(text, word):
    import re
    return len(re.findall(rf"(?<!\w){word}(?!\w)", text))


def diagnose(out):
    manifest, queries, reference, _, _ = exp.load_inputs()
    golden, chunks = corpus_and_golden(manifest)
    rows = []
    orth_ids = []
    grid = {(d,w):[] for d in (100,125,150) for w in WEIGHTS}
    with ExitStack() as stack:
        capture = {}
        retrieve, _, calls = prepare(stack,capture,"capture",DEPTH)
        for query, old in zip(queries, reference, strict=True):
            key, question, gold = query
            capture.clear()
            calls.clear()
            try:
                retrieve(b.ROOT,b.OUT,question)
            except RetrievalCaptured:
                pass
            dense, sparse = capture["dense"],capture["sparse"]
            old_hybrid = fuse(dense,sparse,100,.4)
            if old_hybrid[:10] != old["pre_rerank"]["top10"]:
                raise RuntimeError(f"Reconstructed Top10 disagrees for {key}")
            for (depth,weight), values in grid.items():
                values.append(b.score(fuse(dense,sparse,depth,weight),gold))
            d_rank = {cid:i for i,(cid,_) in enumerate(dense,1)}
            s_rank = {cid:i for i,(cid,_) in enumerate(sparse,1)}
            terms = token_set(question)
            if terms & ALIASES.keys() or unicodedata.normalize("NFKC", question) != question:
                orth_ids.append(key)
            item = {"candidate_id":key, "question":question,
                    "reference_misses":{k:sorted(gold-set(old[k]["top10"])) for k in RANKINGS},
                    "relevant_chunks":[]}
            for cid in sorted(gold):
                text = chunks[cid]["content"]
                item["relevant_chunks"].append(dict(chunk_id=cid,
                    text_sha256=b.sha(text.encode()), char_count=len(text),
                    dense_rank_at_150=d_rank.get(cid), sparse_positive_rank=s_rank.get(cid),
                    hybrid_rank_at_100=old_hybrid.index(cid)+1 if cid in old_hybrid else None,
                    exact_shared_terms=len(terms & token_set(text)),
                    varis_hits=occurrences(text,"واریس"), variz_hits=occurrences(text,"واریز"),
                    has_zwnj="\u200c" in text, arabic_letter_variant=any(c in text for c in "يىكة")))
            rows.append(item)
            print(f"diagnostic {len(rows)}/100 {key}",flush=True)
    scoring = []
    for (depth,weight), values in grid.items():
        scoring.append(dict(depth=depth,dense_weight=weight,
            **{k:stat.mean(r[k] for r in values) for k in values[0]}))
    ref = next(g for g in scoring if (g["depth"],g["dense_weight"])==(100,.4))
    viable = [g for g in scoring if (g["depth"],g["dense_weight"])!=(100,.4)
              and all(g[f"Recall@{k}"] >= ref[f"Recall@{k}"] for k in b.CUTS)
              and g["Recall@10"]>ref["Recall@10"]]
    best = max(viable,key=lambda g:(g["Recall@10"],g["MRR@10"],-g["depth"])) if viable else None
    typo = {}
    for word in ALIASES:
        ch = {cid:count for cid,r in chunks.items() if (count:=occurrences(r["content"],word))}
        qs = {cid:count for cid,r in golden.items() if
              isinstance(q:=r["evaluation_content"].get("question"),str) and (count:=occurrences(q,word))}
        typo[word] = dict(chunks=ch,golden_questions=qs,
                         locked_queries={key:qs[key] for key,_,_ in queries if key in qs},
                         locked_gold_chunks=sorted({c for _,_,gold in queries for c in gold if c in ch}))
    b.dump(out,dict(rows=rows,typo=typo,orthography_eligible_ids=orth_ids,screen=scoring,selected=best,
                    baseline_sha256=manifest["frozen_sha256"]))


def read_reference(manifest, queries, frozen):
    folder = HERE.parent / "speed_exp_v1/qdrant_snapshot_reuse"
    reference_manifest = json.loads((folder/"exp_manifest.json").read_bytes())
    if reference_manifest["baseline_sha256"] != manifest["frozen_sha256"]:
        raise ValueError("SPEC-02B reference has different frozen inputs")
    rows = list(b.jsonl((folder/"results_per_query.jsonl").read_bytes()))
    steady = [r for r in rows if r["phase"] == "steady"]
    if len(steady) != 100 or [r["candidate_id"] for r in steady] != [q[0] for q in queries]:
        raise ValueError("SPEC-02B reference order differs")
    for old, new in zip(frozen, steady, strict=True):
        if any(old[k] != new[k] for k in (*RANKINGS,"context_sha256","question_sha256")):
            raise ValueError("SPEC-02B reference differs from frozen quality")
    return steady, b.sha((folder/"results_per_query.jsonl").read_bytes())


def measure_arm(out, name, queries, old, selected, eligibility):
    written = []
    mode = "orthography" if name == "orthography" else "tuning"
    depth, weight = (100,.4) if mode == "orthography" else (selected["depth"],selected["dense_weight"])
    with ExitStack() as stack, out.open("x") as stream:
        live = bool(eligibility)
        if live:
            retrieve, bounds, calls = prepare(stack,{},mode,depth,weight)
            warm = next(q for q in queries if q[0] in eligibility)
            result = exp.observation(retrieve,bounds,calls,warm,"warmup")
            stream.write(b.canonical({**result,"timing_source":"live"}).decode()+"\n")
            stream.flush()
        for index, (q, old_row) in enumerate(zip(queries,old,strict=True),1):
            if q[0] in eligibility:
                row = exp.observation(retrieve,bounds,calls,q,"steady")
                row["timing_source"] = "live"
            else:
                row = {**old_row,"timing_source":"archived_no_op"}
            stream.write(b.canonical(row).decode()+"\n")
            stream.flush()
            written.append(row)
            print(f"{name} {index}/100 {row['timing_source']} {row['t_total_ms']:.3f} ms",flush=True)
    return written


def aggregate(rows):
    stats = b.summarize(rows, len(rows), "EXPERIMENT", None, None)
    return {"quality":stats["quality"], "total_ms":stats["latency"]["t_total_ms"],
            "rerank_ms":stats["latency"]["t_rerank_ms"],
            "n":len(rows), "live":sum(r.get("timing_source")=="live" for r in rows)}


def root_causes(diagnostic):
    groups = Counter()
    queries = {}
    for row in diagnostic["rows"]:
        ids = set(row["reference_misses"]["pre_rerank"])
        if not ids:
            continue
        labels = set()
        for chunk in row["relevant_chunks"]:
            if chunk["chunk_id"] not in ids:
                continue
            d,s,h = [chunk[k] for k in ("dense_rank_at_150","sparse_positive_rank","hybrid_rank_at_100")]
            label = ("hybrid_rank_11_to_100" if h is not None else
                     "fused_outside_hybrid100" if any(v is not None and v<=100 for v in (d,s)) else
                     "outside_both_channel_top100")
            labels.add(label)
            groups[label] += 1
        queries[row["candidate_id"]] = sorted(labels)
    return dict(chunk_miss_counts=dict(groups),query_counts=dict(Counter(
        k for labels in queries.values() for k in labels)),pre_missed_queries=len(queries),
        final_missed_queries=sum(bool(r["reference_misses"]["final"]) for r in diagnostic["rows"]),
        queries=queries)


def summarize_experiment(directory, diagnostic):
    manifest, queries, frozen, _, _ = exp.load_inputs()
    old, reference_hash = read_reference(manifest,queries,frozen)
    if diagnostic["baseline_sha256"] != manifest["frozen_sha256"]:
        raise ValueError("Diagnostic inputs differ")
    arms = {"baseline":aggregate(old)}
    for name in ("orthography","tuning"):
        path = directory/f"spec03b_{name}_rows.jsonl"
        if not path.exists():
            continue
        rows = [r for r in b.jsonl(path.read_bytes()) if r["phase"]=="steady"]
        if len(rows) != 100:
            continue
        for (key, question,gold), row in zip(queries,rows,strict=True):
            if row["candidate_id"] != key or row["question_sha256"] != b.sha(question.encode()):
                raise ValueError("Experiment query identity changed")
            for rank in RANKINGS:
                if row[rank]["metrics"] != b.score(row[rank]["top10"],gold):
                    raise ValueError("Experiment metrics did not validate")
        value = aggregate(rows)
        original = arms["baseline"]
        value["delta_recall_at_10"] = {r:value["quality"][r]["Recall@10"]
            -original["quality"][r]["Recall@10"] for r in RANKINGS}
        value["mean_total_delta_ms"] = value["total_ms"]["mean"]-original["total_ms"]["mean"]
        value["mean_rerank_delta_ms"] = value["rerank_ms"]["mean"]-original["rerank_ms"]["mean"]
        value["context_exact"] = sum(r["context_sha256"]==a["context_sha256"]
                                     for r,a in zip(rows,old,strict=True))
        value["rows_sha256"] = b.sha(path.read_bytes())
        arms[name] = value
    accepted = [name for name,value in arms.items() if name!="baseline"
                and all(v>=0 for v in value["delta_recall_at_10"].values())
                and value["delta_recall_at_10"]["final"]>0
                and value["mean_rerank_delta_ms"] <= arms["baseline"]["rerank_ms"]["mean"]*.10]
    return dict(n=100,baseline_rows_sha256=reference_hash,
                selected_screen_config=diagnostic["selected"], root_causes=root_causes(diagnostic),
                arms=arms,accepted=accepted, timing_rerank_budget_pct=10)


def experiment(directory, diagnostic):
    manifest, queries, frozen, _, _ = exp.load_inputs()
    old,_ = read_reference(manifest,queries,frozen)
    eligible = set(diagnostic["orthography_eligible_ids"]) | {
        k for k,q,_ in queries if unicodedata.normalize("NFKC",q)!=q}
    measure_arm(directory/"spec03b_orthography_rows.jsonl","orthography",queries,old,None,eligible)
    if diagnostic["selected"]:
        measure_arm(directory/"spec03b_tuning_rows.jsonl","tuning",queries,old,diagnostic["selected"],
                    {q[0] for q in queries})
    b.dump(directory/"spec03b_results.json",summarize_experiment(directory,diagnostic))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=HERE/"spec03b_diagnostics.json")
    p.add_argument("--experiment",action="store_true")
    p.add_argument("--summarize",action="store_true")
    args=p.parse_args()
    os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1")
    if args.experiment or args.summarize:
        diagnostics = json.loads(args.out.read_bytes())
        if args.experiment:
            experiment(args.out.parent,diagnostics)
        else:
            b.dump(args.out.parent/"spec03b_results.json",summarize_experiment(args.out.parent,diagnostics))
    else:
        diagnose(args.out)


if __name__=="__main__":
    main()
