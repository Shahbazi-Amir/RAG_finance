"""One fixed N=100 structural retrieval screen using only local text and rank traces."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import statistics
import subprocess
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "track4_recall"))

from run_spec03c import BASE, CHUNKS, CHUNKS_SHA, GOLD, ROOT, canonical, checked, load, read_rows, score, sha
from run_spec03d import TRACE

OUT = HERE / "title_passage_n100_diagnostic.json"
DOCUMENTS = ROOT / "data/phase2/processed/documents_unified_v1.jsonl"
DOCUMENTS_SHA = "4ad6c3bcb1580d49f692e1d8a0406ee4c08bbf580cbb473e37baa107e89f5f04"
AUDIT = TRACE.with_name("spec03d_coverage_audit.json")
RULE = {"window_words": 48, "step_words": 32, "title_weight": .25, "k1": 1.2, "b": .75,
        "max_new": 4, "min_passage_terms": 2, "parent_score": "MAX_CHILD_SCORE",
        "tie_break": "PARENT_ID_THEN_CHILD_START",
        "merge": "REPLACE_ONLY_MATCHING_NUMBER_OF_HYBRID100_TAIL_SLOTS"}
WORDS = re.compile(r"\w+(?:\u200c\w+)*")
PERSIAN = str.maketrans("يىكة٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "ییکه01234567890123456789")


def term(text):
    return unicodedata.normalize("NFKC", text).casefold().translate(PERSIAN).replace("\u200c", "")


def tokens(text):
    return [term(match.group()) for match in WORDS.finditer(text)]


@dataclass
class Child:
    parent: str
    start: int
    end: int
    terms: Counter
    length: int


def verify_parent(chunk, documents):
    members = chunk["member_locators"]
    if not members or {m["document_id"] for m in members} != set(chunk["member_document_ids"]):
        raise ValueError(f"Unmapped parent locator: {chunk['chunk_id']}")
    headings = set()
    for member in members:
        doc = documents.get(member["document_id"])
        locator = member["locator"]
        if (doc is None or doc["locator"] != locator or doc["source_id"] != chunk["source_id"]
                or doc["source_type"] != chunk["source_type"]):
            raise ValueError(f"Parent has unverified NB07 locator: {chunk['chunk_id']}")
        headings.update(tokens(doc.get("title") or ""))
        for heading in locator.get("heading_path") or ():
            headings.update(tokens(heading))
    return headings, sha(canonical(members))


def build_corpus(chunks, documents):
    children, titles, locator_hashes = [], {}, {}
    child_df, parent_title_df = Counter(), Counter()
    empty_parents = 0
    for parent, chunk in chunks.items():
        titles[parent], locator_hashes[parent] = verify_parent(chunk, documents)
        parent_title_df.update(titles[parent])
        words = list(WORDS.finditer(chunk["content"]))
        if not words:
            empty_parents += 1
        for start in range(0, len(words), RULE["step_words"]):
            end = min(start + RULE["window_words"], len(words))
            left, right = words[start].start(), words[end - 1].end()
            terms = Counter(term(word.group()) for word in words[start:end])
            if Counter(tokens(chunk["content"][left:right])) != terms:
                raise ValueError(f"Child offset does not round-trip: {parent}")
            children.append(Child(parent, left, right, terms, end - start))
            child_df.update(terms.keys())
            if end == len(words):
                break
    if len({(c.parent, c.start, c.end) for c in children}) != len(children):
        raise ValueError("Duplicate child identity")

    def idf(freq, n):
        return {key: math.log1p((n - count + .5) / (count + .5))
                for key, count in freq.items()}

    return (children, titles, locator_hashes, idf(child_df, len(children)),
            idf(parent_title_df, len(chunks)), statistics.mean(c.length for c in children),
            empty_parents)


def rank_parents(question, corpus):
    children, titles, locators, passage_idf, title_idf, avg_length, _ = corpus
    query = set(tokens(question))
    if not query:
        return []
    title_scores = {parent: math.fsum(title_idf[t] for t in sorted(query & title))
                    for parent, title in titles.items()}
    ranked = {}
    for child in children:
        shared = sorted(query & child.terms.keys())
        if len(shared) < min(len(query), RULE["min_passage_terms"]):
            continue
        norm = RULE["k1"] * (1 - RULE["b"] + RULE["b"] * child.length / avg_length)
        passage = math.fsum(passage_idf[t] * child.terms[t] * (1 + RULE["k1"])
                            / (child.terms[t] + norm) for t in shared)
        title = title_scores[child.parent]
        combined = passage + RULE["title_weight"] * title
        item = {"parent": child.parent, "start": child.start, "end": child.end,
                "passage_score": passage, "title_score_unweighted": title,
                "score": combined, "member_locators_sha256": locators[child.parent]}
        old = ranked.get(child.parent)
        if old is None or (-combined, child.start) < (-old["score"], old["start"]):
            ranked[child.parent] = item
    return sorted(ranked.values(), key=lambda item: (-item["score"], item["parent"]))


def select(question, hybrid, corpus, chunks):
    ranking = rank_parents(question, corpus)  # No baseline anchor is supplied to retrieval.
    occupied = set(hybrid)
    inserted = [item for item in ranking if item["parent"] not in occupied][:RULE["max_new"]]
    for item in inserted:
        chunk = chunks[item["parent"]]
        item["passage_sha256"] = sha(chunk["content"][item["start"]:item["end"]].encode())
        item["source_type"] = chunk["source_type"]
    n = len(inserted)
    merged = hybrid[:100-n] + [item["parent"] for item in inserted]
    if len(merged) != 100 or len(set(merged)) != 100:
        raise ValueError("Structural merge violates the 100-pair budget")
    return {"independent_rank": [item["parent"] for item in ranking],
            "inserted": inserted, "displaced": hybrid[100-n:], "proposed_hybrid100": merged}


def evaluate(trace, selection, gold, labels):
    dense, sparse, hybrid = (set(trace[name]) for name in ("dense100", "sparse100", "hybrid100"))
    outside = gold - (dense | sparse)
    fusion = (gold & (dense | sparse)) - hybrid
    rank = {parent: i for i, parent in enumerate(selection["independent_rank"], 1)}
    added = {item["parent"] for item in selection["inserted"]}
    displaced = set(selection["displaced"])
    proposed = set(selection["proposed_hybrid100"])
    final = trace["final"]["top10"]
    if score(final, gold) != trace["final"]["metrics"]:
        raise ValueError("N=100 qrels do not reproduce the archived V4 scores")
    removed_final = set(final) & displaced
    target_pairs = []
    for group, targets in (("outside_both", outside), ("fusion_excluded", fusion)):
        for parent in sorted(targets):
            target_pairs.append({
                "parent": parent, "group": group,
                "category_03d": labels.get((trace["candidate_id"], parent)),
                "dense_rank": trace["dense100"].index(parent) + 1 if parent in dense else None,
                "sparse_rank": trace["sparse100"].index(parent) + 1 if parent in sparse else None,
                "character_rank": trace["character800"].index(parent) + 1
                if parent in trace["character800"] else None,
                "structural_rank": rank.get(parent), "selected": parent in added,
                "present_in_archived_final": parent in final})
    baseline_coverage = len(gold & hybrid) / len(gold)
    proposed_coverage = len(gold & proposed) / len(gold)
    return {
        "candidate_id": trace["candidate_id"],
        "independent_rank_count": len(rank), "independent_top100": selection["independent_rank"][:100],
        "inserted": selection["inserted"], "displaced": selection["displaced"],
        "target_pairs": target_pairs, "gold_count": len(gold),
        "baseline_hybrid_recall": baseline_coverage, "proposed_pool_recall": proposed_coverage,
        "proposed_pool_oracle_top10_ceiling": min(10, len(gold & proposed)) / len(gold),
        "new_gold": sorted(gold & added), "displaced_gold": sorted(gold & displaced),
        "healthy_v4": trace["final"]["metrics"]["Recall@10"] == 1,
        "displaced_v4_top10": sorted(removed_final), "displaced_v4_top10_gold": sorted(removed_final & gold),
        "v4_final_gold_absent_proposed_pool": sorted((set(final) & gold) - proposed),
    }


def summarize(rows, chunks):
    targets = [pair for row in rows for pair in row["target_pairs"]]
    groups = {}
    for name in ("outside_both", "fusion_excluded"):
        pairs = [p for p in targets if p["group"] == name]
        groups[name] = {"total": len(pairs), "ranked": sum(p["structural_rank"] is not None for p in pairs),
                        "top100": sum(p["structural_rank"] is not None and p["structural_rank"] <= 100
                                      for p in pairs),
                        "selected": sum(p["selected"] for p in pairs),
                        "already_in_v4_final": sum(p["present_in_archived_final"] for p in pairs)}
    if [v["total"] for v in groups.values()] != [30, 5]:
        raise ValueError("Frozen outside-channel/Fusion pair census differs")
    healthy = [row for row in rows if row["healthy_v4"]]
    if len(healthy) != 59:
        raise ValueError("V4 healthy-question census differs")
    return {
        "queries": len(rows),
        "parent_count": len(chunks), "target_groups": groups,
        "mean_baseline_hybrid_recall": statistics.mean(r["baseline_hybrid_recall"] for r in rows),
        "mean_proposed_pool_recall": statistics.mean(r["proposed_pool_recall"] for r in rows),
        "mean_oracle_top10_ceiling_from_proposed_pool": statistics.mean(
            r["proposed_pool_oracle_top10_ceiling"] for r in rows),
        "queries_pool_improved": sum(r["proposed_pool_recall"] > r["baseline_hybrid_recall"] for r in rows),
        "queries_pool_regressed": sum(r["proposed_pool_recall"] < r["baseline_hybrid_recall"] for r in rows),
        "new_gold_count": sum(len(r["new_gold"]) for r in rows),
        "displaced_gold_count": sum(len(r["displaced_gold"]) for r in rows),
        "healthy_count": len(healthy),
        "healthy_displaced_gold_ids": [r["candidate_id"] for r in healthy if r["displaced_gold"]],
        "healthy_displaced_v4_top10_ids": [r["candidate_id"] for r in healthy if r["displaced_v4_top10"]],
        "healthy_displaced_v4_top10_gold_ids": [r["candidate_id"] for r in healthy
                                               if r["displaced_v4_top10_gold"]],
        "healthy_v4_final_gold_absent_ids": [r["candidate_id"] for r in healthy
                                             if r["v4_final_gold_absent_proposed_pool"]],
        "actual_final_recall_and_healthy_regressions": None,
    }


def compute():
    manifest = load(BASE / "baseline_manifest.json")
    audit = load(AUDIT)
    trace = read_rows(checked(TRACE, audit["trace_sha256"]))
    lock_path = BASE / "locked_gate_100_ids.json"
    locked = json.loads(checked(lock_path, manifest["frozen_sha256"][lock_path.name]))["candidate_ids"]
    if len(locked) != 100 or len(set(locked)) != 100 or [r["candidate_id"] for r in trace] != locked:
        raise ValueError("N=100 locked roster differs")
    locked_set = set(locked)
    chunk_rows = read_rows(checked(CHUNKS, CHUNKS_SHA))
    chunks = {r["chunk_id"]: r for r in chunk_rows}
    if len(chunk_rows) != len(chunks) or len(chunks) != 3488:
        raise ValueError("Frozen chunk identities differ")
    needed_docs = {key for chunk in chunks.values() for key in chunk["member_document_ids"]}
    documents = {}
    documents_raw = checked(DOCUMENTS, DOCUMENTS_SHA)
    for line in documents_raw.splitlines():
        doc = json.loads(line)
        if doc["document_id"] in needed_docs:
            if doc["document_id"] in documents:
                raise ValueError("Ambiguous NB07 document identity")
            documents[doc["document_id"]] = doc
    corpus = build_corpus(chunks, documents)
    golden_sha = manifest["dataset"]["golden"]["file_bytes_sha256"]
    golden = {r["candidate_id"]: r for r in read_rows(checked(ROOT / GOLD, golden_sha))
              if r["candidate_id"] in locked_set}
    selected = []
    for row in trace:
        question = golden[row["candidate_id"]]["evaluation_content"]["question"]
        if sha(question.encode()) != row["question_sha256"]:
            raise ValueError("Question identity differs")
        selected.append(select(question, row["hybrid100"], corpus, chunks))

    # Labels and 03D categories are accessed after the complete selection is bound.
    selection_sha = sha(canonical(selected))
    locators = defaultdict(set)
    for parent, chunk in chunks.items():
        for member in chunk["member_locators"]:
            locators[canonical(member["locator"])].add(parent)
    labels = {(p["candidate_id"], p["chunk_id"]): p["category"] for p in audit["outside_pairs"]}
    rows = []
    for row, selection in zip(trace, selected, strict=True):
        key = row["candidate_id"]
        gold = set().union(*(locators[canonical(e["source_locator"])]
                             for e in golden[key]["evidence_locators"]))
        rows.append(evaluate(row, selection, gold, labels))
    observed_outside = {(r["candidate_id"], p["parent"]) for r in rows for p in r["target_pairs"]
                        if p["group"] == "outside_both"}
    if observed_outside != labels.keys():
        raise ValueError("Target pairs disagree with the original 03D audit")
    summary = summarize(rows, chunks)
    summary.update(children=len(corpus[0]), parents_without_tokens=corpus[-1],
                   mapping_errors=0, source_validation="PINNED_NB07_ID_TYPE_LOCATOR_ONLY")
    return {
        "decision": "HOLD_BASELINE", "scope": "N100_POOL_FEASIBILITY_ONLY",
        "rule": RULE, "selection_sha256_before_label_scoring": selection_sha,
        "input_sha256": {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in
                         (TRACE, AUDIT, lock_path, CHUNKS, DOCUMENTS, ROOT / GOLD,
                          BASE / "baseline_manifest.json", Path(__file__))},
        "summary": summary, "rows": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT, text=True).strip()
    if branch != "feat/track5-structural-recall-85":
        raise SystemExit("Incorrect branch")
    result = compute()
    rows = result.pop("rows")
    header = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False).removesuffix("\n}")
    payload = (header + ',\n  "rows": [\n' +
               ",\n".join("    " + canonical(row).decode() for row in rows) + "\n  ]\n}\n").encode()
    if args.check:
        if OUT.read_bytes() != payload:
            raise SystemExit("Stored diagnostic differs")
    else:
        with OUT.open("xb") as stream:
            stream.write(payload)
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
