"""Reproject the pinned, local historical vote audit into a metadata-only pool.

Run from the repo root with Python 3.11+. The original scratch scripts and
archive remain read-only. No model or API is used.
"""

import hashlib
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path


WORK = Path("tmp/golden-historical")
OUTPUT = Path("tmp/golden-research-pool-v1")
PINS = {
    "audit.py": "327aaab9ad2a34b88ed964c2663a5f6d02040f1e76e4fee3bb316a4ea5d07bb4",
    "scan.py": "b7bd86d06d358770bf8335c557a2ffb5604a500cca181e34a90d0d28a21f9ddb",
    "catalog.json": "e5c27fb6e09c8a621d97a3c75c7d0bc6247b956be7be528165f885c561585852",
    "headers.json": "e101ad07551e908db1fda28ec5228f1813da0a18cd4e04c20c0fcd7ae8cb6e52",
    "result.json": "0dae7de4cf732a80cf23aed26f27bcccc86160e4d09ba8565f2ba9112cdc84f5",
}


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def jsonl(path):
    with Path(path).open(encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def question_key(row):
    question = row["evaluation_content"]["question"]
    question = unicodedata.normalize("NFKC", question).casefold()
    question = question.translate(str.maketrans("يىك", "ییک")).replace("\u200c", "")
    return " ".join(question.split())


def locator_key(locator):
    return json.dumps(locator, ensure_ascii=False, sort_keys=True)


def main():
    if OUTPUT.exists():
        raise SystemExit(f"Use a fresh output directory instead of {OUTPUT}")
    for name, expected in PINS.items():
        if sha(WORK / name) != expected:
            raise SystemExit(f"Input pin mismatch: {name}")
    sys.path.insert(0, str(WORK.resolve()))
    # The pinned audit keeps the pair ledger in memory and only persists aggregates.
    # Run its read-only prefix and leave its historical output byte-for-byte intact.
    audit = WORK / "audit.py"
    source, separator, _ = audit.read_text(encoding="utf-8").partition(
        "\n(S/'result.json').write_text("
    )
    if not separator:
        raise SystemExit("Pinned audit output boundary missing")
    state = {}
    exec(compile(source, str(audit), "exec"), state)
    historical = json.loads((WORK / "result.json").read_bytes())
    for key in ("all_semantic", "raw_summary", "cohorts", "asset_receipts"):
        if state["result"][key] != historical[key]:
            raise SystemExit(f"Historical audit diverged at {key}")
    if state["rawsha"] != historical["raw_sha"]:
        raise SystemExit("Reference ZIP hash mismatch")

    golden = {row["candidate_id"]: row for row in jsonl(state["gp"])}
    chunks = {row["chunk_id"]: row for row in jsonl(state["cp"])}
    development = state["splits"]
    locked = set(state["locked"]) | {qid for qid, split in development.items() if split == "test"}
    held_questions = {question_key(golden[qid]) for qid in locked}
    held_claims = {golden[qid]["claim_id"] for qid in locked if golden[qid]["claim_id"]}
    held_sources = {source for qid in locked for source in golden[qid]["source_ids"]}
    held_documents = {doc for qid in locked for doc in golden[qid]["document_ids"]}
    held_locators = {locator_key(loc["source_locator"]) for qid in locked
                     for loc in golden[qid]["evidence_locators"]}
    seen_locators = state["goldloc"]

    counts = Counter()
    snapshot = defaultdict(list)
    for (qid, cid), lanes in sorted(state["semantic"].items()):
        labels = set().union(*lanes.values())
        grd, chunk = golden[qid], chunks[cid]
        if len(labels) != 1:
            counts["conflicting_labels"] += 1
        elif qid in locked or development[qid] != "development":
            counts["heldout_id_or_split"] += 1
        else:
            counts["after_id_and_agreement"] += 1
            query_locators = seen_locators[qid]
            chunk_locators = state["chunkloc"][cid]
            source = chunk["source_id"]
            if question_key(grd) in held_questions or grd["claim_id"] in held_claims:
                counts["heldout_question_text_or_claim"] += 1
            elif not source or not chunk["member_document_ids"] or not chunk_locators:
                counts["missing_chunk_source_identity"] += 1
            elif (set(grd["source_ids"]) & held_sources or source in held_sources
                  or set(grd["document_ids"]) & held_documents
                  or set(chunk["member_document_ids"]) & held_documents
                  or (query_locators | chunk_locators) & held_locators):
                counts["heldout_source_document_or_locator"] += 1
            else:
                label = next(iter(labels))
                if label == "NONE" and query_locators & chunk_locators:
                    counts["none_overlaps_frozen_qrels"] += 1
                else:
                    counts["retained_" + label] += 1
                    snapshot[qid].append({
                        "candidate_id": qid, "chunk_id": cid, "label": label,
                        "question_sha256": state["questions"][qid],
                        "chunk_sha256": state["chunkhash"][cid],
                        "lanes": sorted(lanes),
                        "multi_lane_agreement": "A" in lanes and "B" in lanes,
                    })

    OUTPUT.mkdir(mode=0o700)
    pair_file = OUTPUT / "pairs.jsonl"
    eligible = 0
    with pair_file.open("x", encoding="utf-8") as stream:
        for rows in snapshot.values():
            paired = {"SUFFICIENT", "NONE"} <= {row["label"] for row in rows}
            eligible += paired
            for row in rows:
                row["within_query_binary_candidate"] = paired and row["label"] in ("SUFFICIENT", "NONE")
                if row["within_query_binary_candidate"]:
                    counts["paired_" + row["label"]] += 1
                stream.write(json.dumps(row, sort_keys=True) + "\n")

    summary = {
        "counts": dict(counts), "input_pairs": len(state["semantic"]),
        "retained_questions": len(snapshot), "retained_rows": sum(map(len, snapshot.values())),
        "questions_with_positive_and_negative": eligible,
        "pair_file_sha256": sha(pair_file), "label_provenance": "historical_weak_labels",
        "training_approved": False,
        "heldout_questions": len(locked), "heldout_sources": len(held_sources),
    }
    (OUTPUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
