"""N=100 source-boundary retrieval and a separate, label-aware review queue."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import statistics
import subprocess

from bs4 import BeautifulSoup
from run_title_passage_diagnostic import (
    AUDIT, DOCUMENTS, DOCUMENTS_SHA, HERE, RULE as PREVIOUS_RULE, evaluate, summarize,
    tokens, verify_parent,
)
from run_spec03c import BASE, CHUNKS, CHUNKS_SHA, GOLD, ROOT, canonical, checked, load, read_rows, sha
from run_spec03d import TRACE

OLD = HERE / "title_passage_n100_diagnostic.json"
RESULT = HERE / "source_boundary_n100_diagnostic.json"
REVIEW = HERE / "source_boundary_human_review.jsonl"
RULE = {key: PREVIOUS_RULE[key] for key in ("title_weight", "k1", "b", "max_new", "min_passage_terms")}
RULE.update(boundaries="NB07_BOOK_AND_UTTERANCE;PINNED_WEB_DOM_BLOCKS",
            projection="UNIQUE_NORMALIZED_PARENT_SPAN_CLIPPED_TO_SOURCE_UNIT",
            pooling="MAX_CHILD_SCORE;REPLACE_HYBRID_TAIL")
DOM_TAGS = ["p", "li", "blockquote", "td", "th", "h1", "h2", "h3", "h4", "h5", "h6"]


def text_key(text):
    return " ".join(text.replace("\u00ad", "").replace("\ufeff", "").split())


@dataclass
class SourceUnit:
    start: int
    end: int
    kind: str
    heading: tuple


def unique_start(haystack, needle):
    if not needle:
        return None
    pos = haystack.find(needle)
    return pos if pos >= 0 and haystack.find(needle, pos + 1) == -1 else None


def units_for(doc, html_pins, counters):
    normalized = text_key(doc["text"])
    if doc["source_type"] != "website":
        kind = ("transcript_utterance_record" if doc["source_type"] == "transcript"
                else doc["source_metadata"].get("book_unit_type") or "book_record")
        return [SourceUnit(0, len(normalized), kind, tuple(doc["locator"].get("heading_path") or ()))]
    path = ROOT / doc["lineage"]["raw_source_path"]
    if not path.resolve().is_relative_to(ROOT) or not path.is_file():
        counters["website_html_missing"] += 1
        return []
    raw = checked(path, doc["raw_content_hash"])
    html_pins[str(path.relative_to(ROOT))] = sha(raw)
    soup = BeautifulSoup(raw, "html.parser")
    containers = soup.select(".blog-post-body-container")
    if not containers:
        counters["website_no_body_container"] += 1
        return []
    body = max(containers, key=lambda node: len(node.get_text("\n", strip=True)))
    heading, units = (), []
    for element in body.find_all(DOM_TAGS):
        # A wrapper and its child block would describe overlapping source units.
        if element.find(DOM_TAGS):
            continue
        block = text_key(element.get_text("\n", strip=True))
        if not block:
            continue
        if re.fullmatch(r"h[1-6]", element.name):
            heading = (block,)
        start = unique_start(normalized, block)
        if start is None:
            counters["web_blocks_not_uniquely_aligned"] += 1
        else:
            units.append(SourceUnit(start, start + len(block), element.name, heading))
    return units


def inventory(chunks, documents):
    html_pins, counters = {}, Counter()
    units = {key: units_for(doc, html_pins, counters) for key, doc in documents.items()}
    children, df, title_df = [], Counter(), Counter()
    parent_state = {}
    for parent, chunk in chunks.items():
        _, locator_hash = verify_parent(chunk, documents)
        keys = [m["document_id"] for m in chunk["member_locators"]]
        normalized_parts = [text_key(documents[key]["text"]) for key in keys]
        source_text = " ".join(normalized_parts)
        chunk_text = text_key(chunk["content"])
        origin = unique_start(source_text, chunk_text)
        count = 0
        if origin is not None:
            cursor = 0
            for key, source in zip(keys, normalized_parts, strict=True):
                for unit in units[key]:
                    left = max(origin, cursor + unit.start)
                    right = min(origin + len(chunk_text), cursor + unit.end)
                    if left >= right:
                        continue
                    passage = chunk_text[left-origin:right-origin]
                    if passage != source[left-cursor:right-cursor]:
                        raise ValueError(f"Child does not reconstruct from its source: {parent}")
                    terms = Counter(tokens(passage))
                    if not terms:
                        continue
                    doc = documents[key]
                    headings = set(tokens(" ".join((doc.get("title") or "", *unit.heading))))
                    children.append({
                        "parent": parent, "document_id": key, "kind": unit.kind,
                        "source_start": unit.start, "source_end": unit.end, "heading": unit.heading,
                        "overlap_start": left-origin, "overlap_end": right-origin,
                        "clipped": left != cursor + unit.start or right != cursor + unit.end,
                        "passage_sha256": sha(passage.encode()), "member_locators_sha256": locator_hash,
                        "terms": terms, "title": headings})
                    count += 1
                    df.update(terms.keys())
                    title_df.update(headings)
                cursor += len(source) + 1
        parent_state[parent] = {"unique_parent_alignment": origin is not None, "children": count}
        if origin is None:
            counters[f'parent_alignment_excluded_{chunk["source_type"]}'] += 1
        elif not count:
            counters[f'no_verified_child_{chunk["source_type"]}'] += 1
    child_keys = {(c["parent"], c["document_id"], c["overlap_start"], c["overlap_end"]) for c in children}
    if len(child_keys) != len(children):
        raise ValueError("Ambiguous projected child identity")
    avg = statistics.mean(sum(child["terms"].values()) for child in children)
    return children, df, title_df, avg, parent_state, units, html_pins, counters


def rank(question, corpus):
    children, df, title_df, avg, *_ = corpus
    n = len(children)
    query = set(tokens(question))
    if not query:
        return []
    passage_idf = {k: math.log1p((n - df[k] + .5) / (df[k] + .5)) for k in query}
    title_idf = {k: math.log1p((n - title_df[k] + .5) / (title_df[k] + .5)) for k in query}
    best = {}
    for child in children:
        tf = child["terms"]
        shared = sorted(query & tf.keys())
        if len(shared) < min(len(query), RULE["min_passage_terms"]):
            continue
        norm = RULE["k1"] * (1 - RULE["b"] + RULE["b"] * sum(tf.values()) / avg)
        body = math.fsum(passage_idf[k] * tf[k] * (1 + RULE["k1"]) / (tf[k] + norm) for k in shared)
        heading = math.fsum(title_idf[k] for k in sorted(query & child["title"]))
        value = body + RULE["title_weight"] * heading
        key = (-value, child["overlap_start"], child["document_id"], child["source_start"])
        parent = child["parent"]
        if parent not in best or key < best[parent][0]:
            best[parent] = (key, child, body, heading)
    ordered = sorted(best.items(), key=lambda item: (item[1][0][0], item[0]))
    return [{**{k: v for k, v in child.items() if k not in ("terms", "title")},
             "score": -key[0], "passage_score": body, "title_score_unweighted": heading}
            for _, (key, child, body, heading) in ordered]


# Editorial observations, kept separate from rank() and the frozen qrels.
NOTES = {
    "f81cad25b067bff1b60791c7": ("PARTIAL", "مثال ارزش‌آفرینی واسطه را دارد. تعریف صریح دلالی و عبارت نقل‌شده در این Chunk نیست."),
    "dc8bd18acfdd3b63e19ef327": ("LIKELY_SUFFICIENT", "تعریف ائتلاف در Chunk آمده است. جامپ‌استارت در متن با جیم‌پاستارت در سؤال تفاوت دارد."),
    "167b5a16149e4fb8139a3b91": ("PARTIAL_BOUNDARY", "Chunk از نیمهٔ جملهٔ عقل کامل شروع می‌شود و نام بازنشستگی از ابتدای شاهد افتاده است."),
    "c6ed80fdc852073be070eb3b": ("CONTEXT_ONLY", "داستان کوجو مصداق تلاش و خلاقیت است. فهرست صریح مهارت‌ها در این Chunk پیدا نشد و سؤال عام است."),
    "c50288e49258f93ccd210a02": ("NO_DIRECT_SUPPORT", "خلاصهٔ موضوع مطالعه‌ها آمده، ولی سازوکار اپلیکیشن و مقایسهٔ افراد مشابه نیامده است."),
    "0189058e439087656caa220a": ("TEXT_PRESENT_QUERY_AMBIGUOUS", "هر سه رخداد در Chunk صریح‌اند، ولی سؤال بدون زمینه مرجع رخداد را تعیین نمی‌کند."),
    "1f69050cb2b375fd594f2d1d": ("PARTIAL_BOUNDARY", "آغاز Chunk نام صندوق را می‌بُرد. جلوگیری از بدهکاری و اصطلاح امنیت مالی باقی‌اند."),
    "cf5a2bfa2b38888772b507bb": ("CONTEXT_ONLY", "تلخی قرض و استقلال مالی مطرح شده، ولی کارکرد صندوق اضطراری صریح نیست."),
    "51ec9976a0d033e337c348b4": ("CONTEXT_ONLY", "توضیح ناتوانی مالی در Chunk است. تعریف مثبت امنیت و تاب‌آوری مستقیم نیست."),
    "6a079bee030c2f820d3c6725": ("POSSIBLE_BOUNDARY_NO_DIRECT_SUPPORT", "ابتدای Chunk بریده و موضوع فعلی تقلای مالی و بدهکاری است. از بریدگی به‌تنهایی نمی‌توان حذف تعریف امنیت را نتیجه گرفت."),
    "ac176ae03ccd50389d48b3e7": ("CONTEXT_ONLY", "قاعدهٔ قرض‌نگرفتن برای مصرف و ریسک فین‌تک آمده، ولی تعریف اعتیاد به وام صریح نیست."),
    "2d5edd029d5b31a64ea1167f": ("NO_DIRECT_SUPPORT", "هشدارهای خرید اینترنتی آمده‌اند. دستور فعال‌کردن رمز یک‌بارمصرف در این Chunk پیدا نشد."),
    "477649e16eafd214a62e1faf": ("NO_DIRECT_SUPPORT", "تفکیک پول خانه و کسب‌وکار مطرح است و تعریف هزینهٔ ثابت در Chunk پیدا نشد."),
}


def review_row(query, pair, old_pair, chunks, documents, units, state):
    parent = pair["parent"]
    chunk = chunks[parent]
    quotes = query["evidence_quotes"]
    locator_keys = {canonical(e["source_locator"]) for e in query["evidence_locators"]}
    snippets = []
    for doc in (documents[m["document_id"]] for m in chunk["member_locators"]
                if canonical(m["locator"]) in locator_keys):
        for unit in units[doc["document_id"]]:
            passage = text_key(doc["text"])[unit.start:unit.end]
            for quote in quotes:
                pos = passage.find(text_key(quote))
                if pos >= 0:
                    excerpt = passage[max(0, pos-100):pos+len(text_key(quote))+100]
                    evidence_kind = "EXACT_QUOTE_IN_NORMALIZED_SOURCE_UNIT"
                else:
                    excerpt = passage[:320]
                    evidence_kind = "UNIT_PREFIX_FOR_HUMAN_REVIEW"
                common = len(set(tokens(quote)) & set(tokens(passage)))
                snippets.append((pos >= 0, common, doc["document_id"], unit.start, {
                    "document_id": doc["document_id"], "title": doc.get("title"),
                    "heading": unit.heading, "unit_kind": unit.kind,
                    "normalized_unit_start": unit.start, "normalized_unit_end": unit.end,
                    "locator": doc["locator"], "evidence_kind": evidence_kind,
                    "excerpt_from_nb07": excerpt}))
    snippets.sort(key=lambda x: (-x[0], -x[1], x[2], x[3]))
    unique = {}
    for _, _, doc_id, start, data in snippets:
        unique.setdefault((doc_id, start), data)
    note = NOTES.get(parent.rsplit(":", 1)[-1]) if old_pair["structural_rank"] is None else None
    return {
        "candidate_id": query["candidate_id"], "chunk_id": parent,
        "question": query["evaluation_content"]["question"],
        "expected_answer_from_golden": query["evaluation_content"]["expected_answer"],
        "golden_quotes": quotes, "golden_locators": query["evidence_locators"],
        "golden_quote_in_chunk": [text_key(q) in text_key(chunk["content"]) for q in quotes],
        "chunk_text": chunk["content"], "chunk_sha256": sha(chunk["content"].encode()),
        "chunk_source_type": chunk["source_type"], "chunk_boundary": chunk["boundary_metadata"],
        "chunk_members": [{**m, "title": documents[m["document_id"]].get("title")}
                          for m in chunk["member_locators"]],
        "source_unit_excerpts": list(unique.values())[:3], "projection": state[parent],
        "trace_ranks": pair, "previous_fixed_window_rank": old_pair["structural_rank"],
        "nb24_c017_exact_pair_vote": "NO_OVERLAP_N100",
        "preliminary_reading": {"label": note[0], "reason_fa": note[1]} if note else None,
        "human_review": {"standalone_support": None, "scope_ambiguity": None,
                         "boundary_or_lexical_issue": None, "reviewer": None},
    }


def compute():
    manifest = load(BASE / "baseline_manifest.json")
    audit = load(AUDIT)
    old = load(OLD)
    trace = read_rows(checked(TRACE, audit["trace_sha256"]))
    lock_path = BASE / "locked_gate_100_ids.json"
    ids = json.loads(checked(lock_path, manifest["frozen_sha256"][lock_path.name]))["candidate_ids"]
    if len(ids) != 100 or len(set(ids)) != 100 or [r["candidate_id"] for r in trace] != ids:
        raise ValueError("Locked N=100 cohort mismatch")
    chunks = {x["chunk_id"]: x for x in read_rows(checked(CHUNKS, CHUNKS_SHA))}
    needed = {key for chunk in chunks.values() for key in chunk["member_document_ids"]}
    documents = {}
    for line in checked(DOCUMENTS, DOCUMENTS_SHA).splitlines():
        doc = json.loads(line)
        key = doc["document_id"]
        if key in needed:
            if key in documents:
                raise ValueError("Ambiguous NB07 document")
            documents[key] = doc
    if len(chunks) != 3488 or documents.keys() != needed:
        raise ValueError("Pinned parent inventory is incomplete")
    corpus = inventory(chunks, documents)
    ids_set = set(ids)
    golden = {x["candidate_id"]: x for x in read_rows(checked(
        ROOT / GOLD, manifest["dataset"]["golden"]["file_bytes_sha256"])) if x["candidate_id"] in ids_set}
    selected = []
    for row in trace:
        question = golden[row["candidate_id"]]["evaluation_content"]["question"]
        if sha(question.encode()) != row["question_sha256"]:
            raise ValueError("Question identity differs")
        ranking = rank(question, corpus)
        old_pool = set(row["hybrid100"])
        added = [item for item in ranking if item["parent"] not in old_pool][:RULE["max_new"]]
        for item in added:
            item["source_type"] = chunks[item["parent"]]["source_type"]
        stop = 100 - len(added)
        merged = row["hybrid100"][:stop] + [item["parent"] for item in added]
        if len(merged) != 100 or len(set(merged)) != 100:
            raise ValueError("Structural merge violates the 100-parent budget")
        selected.append({"independent_rank": [item["parent"] for item in ranking],
                         "inserted": added, "displaced": row["hybrid100"][stop:],
                         "proposed_hybrid100": merged})
    selection_sha = sha(canonical(selected))
    locators = defaultdict(set)
    for parent, chunk in chunks.items():
        for member in chunk["member_locators"]:
            locators[canonical(member["locator"])].add(parent)
    old_pairs = {(r["candidate_id"], p["parent"]): p for r in old["rows"] for p in r["target_pairs"]}
    labels = {(p["candidate_id"], p["chunk_id"]): p["category"] for p in audit["outside_pairs"]}
    rows, review = [], []
    for row, selection in zip(trace, selected, strict=True):
        q = golden[row["candidate_id"]]
        gold = set().union(*(locators[canonical(e["source_locator"])] for e in q["evidence_locators"]))
        score_row = evaluate(row, selection, gold, labels)
        rows.append(score_row)
        for pair in score_row["target_pairs"]:
            key = row["candidate_id"], pair["parent"]
            review.append(review_row(q, pair, old_pairs[key], chunks, documents, corpus[5], corpus[4]))
    if len(review) != 35 or sum(r["preliminary_reading"] is not None for r in review) != 13:
        raise ValueError("Human review coverage differs from the frozen cohorts")
    summary = summarize(rows, chunks)
    summary.update(children=len(corpus[0]), aligned_parents=sum(
        info["unique_parent_alignment"] for info in corpus[4].values()),
        parents_with_children=sum(bool(info["children"]) for info in corpus[4].values()),
        projection_exclusions=dict(corpus[7]), accepted_mapping_conflicts=0,
        review_pairs=len(review), preliminary_readings=13)
    review_bytes = b"".join(canonical(r) + b"\n" for r in review)
    return ({
        "decision": "HOLD_BASELINE", "scope": "N100_POOL_FEASIBILITY_AND_REVIEW_ONLY",
        "rule": RULE, "selection_sha256_before_label_scoring": selection_sha,
        "input_sha256": {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in
                         (TRACE, AUDIT, OLD, lock_path, CHUNKS, DOCUMENTS, ROOT / GOLD,
                          BASE / "baseline_manifest.json", Path(__file__),
                          HERE / "run_title_passage_diagnostic.py")},
        "website_html_sha256": corpus[6], "human_review_sha256": sha(review_bytes),
        "summary": summary, "rows": rows,
    }, review_bytes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT, text=True).strip()
    if branch != "feat/track5-structural-recall-85":
        raise SystemExit("Incorrect branch")
    result, review = compute()
    rows = result.pop("rows")
    header = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False).removesuffix("\n}")
    payload = (header + ',\n  "rows": [\n' +
               ",\n".join("    " + canonical(row).decode() for row in rows) + "\n  ]\n}\n").encode()
    for path, data in ((RESULT, payload), (REVIEW, review)):
        if args.check:
            if path.read_bytes() != data:
                raise SystemExit(f"Saved artifact differs: {path.name}")
        else:
            with path.open("xb") as stream:
                stream.write(data)
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
