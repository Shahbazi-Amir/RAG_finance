"""Read notebook lineage and verify the frozen dataset/split from Git and receipts."""
import argparse
from collections import Counter, defaultdict
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPORT = ROOT / "docs/track4/NB22_V4_AND_NB12_GOLDEN_AUDIT.md"
OUT = HERE / "nb22_nb12_audit.json"
GOLD = "artifacts/phase2/golden_dataset_v2"
BASE = ROOT / "benchmarks/baseline_v1"
SERIES = re.compile(r"(?:^|/)(?:12[a-j]?_|22[a-f]?_)|nb(?:12|22)|series12|twelve_series|golden_dataset|golden_v2|author_review",re.I)
SAFE_DIRS = ("notebooks", "artifacts", "reports", "data", "src", "docs")
HEADINGS = re.compile(r"^\s*#{1,6}\s+(.+)$|<h[1-6][^>]*>(.*?)</h[1-6]>", re.M|re.I)
NB22_STAGES = {
    "22_release_and_reproducibility.ipynb": "C055/C056 pin evidence and independently recompute historical rank metrics. C057 analyses held-out failures.",
    "22b_quality_improvement_and_acceptance.ipynb": "Cached RRF k=10, w=0.75 selected on Development. Historical Test Recall@10 64.18% and nDCG@10 58.03% remained below 85% and 75%.",
    "22c_retrieval_diagnosis_and_improvement.ipynb": "Development diagnostic reranking and failure cohorts. Recorded Dev Recall@10 67.79%.",
    "22d_full_corpus_retrieval_expansion.ipynb": "Full-corpus lexical candidates and fusion. Recorded Full-Dev Recall@10 68.35% and nDCG@10 61.16%.",
    "22e_retrieval_experiment_lab_v1.ipynb": "Early cross-encoder and rank fusion experiments, including model400 controls.",
    "22e_retrieval_experiment_lab_v2.ipynb": "ONNX400 lowered Recall on the 60-query trial. BGE Top40 rose on one 60-query cohort and failed to repeat on the second. Kept the baseline.",
    "22e_retrieval_experiment_lab_v3.ipynb": "Post-C069 diagnostics, scoped product route, response and citation evidence. Historical C042–C044 gold diagnostics use a changed relevance definition.",
    "22e_retrieval_experiment_lab_v4.ipynb": "H17R canonical Locator join verified 1,884 Development rows. H21 lexical challenger reduced Hybrid100 ceiling from 0.808861987 to 0.807111576. H22F corrected test 09. H23/H24 inspect original regression provenance.",
    "22f_consolidated_retrieval_benchmark_v1.ipynb": "Fit 1,507 / Validation 533 / Check 624, all Development. Baseline won selection. Check Recall@10 0.695970696 and nDCG@10 0.603844099.",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def blob(path):
    return git("show",f"HEAD:{path}")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def records(raw):
    return [json.loads(line) for line in raw.splitlines()]


def notebook(raw):
    cells = json.loads(raw)["cells"]
    headings = []
    for index, cell in enumerate(cells):
        if cell["cell_type"] != "markdown":
            continue
        source = "".join(cell["source"])
        for entry in HEADINGS.finditer(source):
            title = html.unescape(re.sub(r"<[^>]+>","",entry.group(1) or entry.group(2))).strip()
            if title:
                headings.append({"cell":index,"heading":title})
    code = [c for c in cells if c["cell_type"]=="code"]
    return dict(cells=len(cells),code_cells=len(code),
                executed_code_cells=sum(c.get("execution_count") is not None for c in code),
                cells_with_saved_errors=[i for i,c in enumerate(cells)
                    if any(x["output_type"]=="error" for x in c.get("outputs",[]))],
                headings=headings)


def dataset(path):
    raw = blob(path)
    rows = records(raw)
    return rows, dict(path=path,bytes=len(raw),sha256=sha(raw),records=len(rows),
                      schema=sorted({k for r in rows for k in r}),
                      splits=sorted({r["split"] for r in rows if "split" in r}))


def collect():
    tracked = set(git("ls-files","-z","--",*SAFE_DIRS).decode().split("\0"))-{""}
    ignored = set(git("ls-files","--others","--ignored","--exclude-standard","-z","--",
                      *SAFE_DIRS).decode().split("\0"))-{""}
    metadata = []
    work = Counter()
    for name in sorted(tracked | ignored):
        if (not SERIES.search(name) or "codex_execution" in name.split("/")
                or any(x.startswith(".env") or "secret" in x.lower() for x in name.split("/"))):
            continue
        path = ROOT/name
        if not path.is_file():
            continue
        info = path.stat()
        if "/work/" in name and name not in tracked:
            work[name.split("/work/")[0]+"/work/"+name.split("/work/")[1].split("/")[0]] += 1
            continue
        metadata.append(dict(path=name,tracked=name in tracked,bytes=info.st_size,
                             protected_worktree_mode=info.st_mode&511==384))
    ignored_groups = defaultdict(list)
    for entry in metadata:
        if not entry["tracked"] and not entry["path"].endswith(".ipynb"):
            ignored_groups[str(Path(entry["path"]).parent)].append(entry)
    large_groups = {k:v for k,v in ignored_groups.items() if len(v)>20}
    metadata = [entry for entry in metadata if entry["tracked"] or entry["path"].endswith(".ipynb")
                or str(Path(entry["path"]).parent) not in large_groups]
    grouped = {name:dict(files=len(entries),bytes=sum(e["bytes"] for e in entries),
                         protected_entries=sum(e["protected_worktree_mode"] for e in entries),
                         ordered_paths_sha256=sha("\n".join(e["path"] for e in entries).encode()))
               for name,entries in large_groups.items()}
    manifest = json.loads(blob(f"{GOLD}/twelve_series_consolidated_manifest_v1.json"))
    history = manifest["family"]["historical_notebooks"]
    by_name = {Path(r["path"]).name:r for r in history}
    current = manifest["family"]["current_notebook"]
    notebooks = {}
    for item in metadata:
        name = item["path"]
        if not name.endswith(".ipynb") or not re.match(r"^(12|22)",Path(name).name):
            continue
        if not item["tracked"] and item["protected_worktree_mode"]:
            continue
        raw = blob(name) if item["tracked"] else (ROOT/name).read_bytes()
        row = by_name.get(Path(name).name)
        if row is None and Path(name).name == "12a_golden_dataset_initial.ipynb":
            row = by_name["12_golden_dataset.ipynb"]
        notebooks[name] = {**notebook(raw),"bytes":len(raw),"sha256":sha(raw)}
        if row:
            notebooks[name]["manifest_row"] = {k:row[k] for k in
                ("path","heading","role","consolidated_status","sha256")}
            notebooks[name]["manifest_hash_match"] = sha(raw)==row["sha256"]
        if Path(name).name==Path(current["path"]).name:
            notebooks[name]["manifest_row"] = current

    v1, v1_info = dataset("notebooks/phase2/golden_dataset/golden_dataset_v1.jsonl")
    v2, v2_info = dataset(f"{GOLD}/golden_dataset_v2.jsonl")
    final = json.loads(blob(f"{GOLD}/golden_dataset_v2_manifest.json"))
    assert v2_info["sha256"]==final["dataset_file_sha256"] and len(v2)==final["record_count"]
    assert len(v1)==manifest["golden_v1"]["records_observed"] and v1_info["sha256"]==manifest["golden_v1"]["dataset_sha256"]
    v1_info["nonempty_questions"] = sum(bool(r["question"]) for r in v1)
    v2_info.update(nonempty_nested_questions=sum(bool(r["evaluation_content"]["question"]) for r in v2),
                   nonempty_top_level_questions=sum(bool(r["question"]) for r in v2),
                   evaluation_fields=sorted({k for r in v2 for k in r["evaluation_content"]}),
                   locator_fields=sorted({k for r in v2 for loc in r["evidence_locators"] for k in loc}),
                   locator_count=sum(len(r["evidence_locators"]) for r in v2),
                   stage_distributions=final["generation_source_distribution"],
                   structural=final["structural_distribution"],semantic=final["semantic_distribution"])
    locked = json.loads((BASE/"baseline_manifest.json").read_bytes())
    roles = {
        "hybrid":"data/phase2/retrieval/hybrid_retrieval_v1/hybrid_candidates_v1.jsonl",
        "reranker":"data/phase2/retrieval/reranker_v1/reranked_candidates_v1.jsonl",
    }
    split_maps = {}
    for role,path in roles.items():
        raw = blob(path)
        split_maps[role] = {r["candidate_id"]:r["split"] for r in records(raw)}
        roles[role]={"path":path,"sha256":sha(raw),"bytes":len(raw)}
    split = split_maps["hybrid"]
    assert split==split_maps["reranker"] and split.keys()=={r["candidate_id"] for r in v2}
    assert dict(Counter(split.values()))==locked["dataset"]["split_counts"]
    populations = {}
    ids = []
    for suffix,n in (("",100),("_completed",399)):
        name=f"results_per_query{suffix}.jsonl"
        raw=(BASE/name).read_bytes()
        assert sha(raw)==locked["frozen_sha256"][name]
        items=[r["candidate_id"] for r in records(raw)]
        assert len(items)==len(set(items))==n and all(split[key]=="development" for key in items)
        populations[str(n)]={"records":n,"sha256":sha(raw),"path":str((BASE/name).relative_to(ROOT))}
        ids.append(items)
    assert ids[0]==ids[1][:100] and ids[0]==json.loads((BASE/"locked_gate_100_ids.json").read_bytes())["candidate_ids"]
    related = git("grep","-Il","-E","NB22E|NB22[B-F]|NB12[JjIiHh]|series12_notebooks|twelve_series_consolidated",
                  "HEAD","--","*.md","*.py","*.json").decode().splitlines()
    refs=[r.removeprefix("HEAD:") for r in related if not r.startswith(("HEAD:docs/track4/","HEAD:benchmarks/track4_recall/"))]
    seeds = {}
    for name in sorted(tracked):
        if name.startswith(GOLD+"/") and name.endswith(".jsonl") and name!=v2_info["path"]:
            _, seeds[name] = dataset(name)
    core = manifest["core46"]
    core_path = ROOT/core["path"]
    assert core_path.stat().st_mode&511 != 384
    core_raw = core_path.read_bytes()
    assert sha(core_raw)==core["sha256"] and len(records(core_raw))==core["records"]
    core_acceptance = json.loads(blob("reports/phase2/golden_dataset_final_adjudicated_acceptance_v1.json"))
    assert core_acceptance["accepted_experiment_sha256"]==core["sha256"]
    return dict(notebooks=notebooks,path_inventory=metadata,ignored_work_counts=dict(work),
                ignored_shard_directories=grouped,
                tracked_text_references=refs,nb22_stages=NB22_STAGES,family_manifest=manifest["family"],
                core46={**core,"bytes":len(core_raw),"acceptance_status":core_acceptance["status"],
                        "covered_seed_count":core_acceptance["covered_seed_count"]},author_review=manifest["author_review"],
                claim_registry_counts={k:v for k,v in manifest["claim_registry"].items() if isinstance(v,(int,str))},
                v1=v1_info,v2=v2_info,seed_artifacts=seeds,
                split={"counts":dict(Counter(split.values())),"recomputed_from":roles,
                       "c056_receipt":locked["dataset"]["split_receipt"],
                       "gold_mapping_sha256":locked["dataset"]["gold_mapping_sha256"],
                       "populations":populations,"locked_100_is_prefix_of_399":True})


def render(audit):
    v1,v2 = audit["v1"],audit["v2"]
    a = json.loads((HERE/"error_analysis_summary.json").read_bytes())
    b = json.loads((HERE/"spec03b_results.json").read_bytes())
    diag = json.loads((HERE/"spec03b_diagnostics.json").read_bytes())
    assert [f"{a['splits'][f'N={n}']['stage_stats']['final']['mean']:.6f}" for n in (100,399)] == ["0.729000","0.687916"]
    assert [a["varis_audit"][k] for k in ("total_hits","file_count")]==[126,115]
    assert [(sum(diag["typo"][word]["chunks"].values()), len(diag["typo"][word]["chunks"]),
             len(diag["typo"][word]["locked_queries"])) for word in ("واریس","واریز")] == [(1,1,0),(75,55,0)]
    assert b["root_causes"]["chunk_miss_counts"] == {
        "hybrid_rank_11_to_100":40,"fused_outside_hybrid100":5,"outside_both_channel_top100":30}
    assert b["accepted"]==[] and b["arms"]["orthography"]["live"]==0
    assert [f"{b['arms'][arm]['quality'][rank]['Recall@10']:.6f}"
            for arm in ("baseline","tuning") for rank in ("pre_rerank","post_rerank","final")] == [
            "0.660333","0.689000","0.729000","0.665333","0.694000","0.727333"]
    split = audit["split"]
    counts = split["counts"]
    lines = [
        "# Track 4 audit of NB22 V4 lineage and NB12 golden evidence", "",
        "This audit reads stored notebook cells and outputs without rerunning them. It uses "
        "committed Git blobs to verify release files and records local-only paths as inventory. "
        "The JSON includes full discovered paths, notebook headings with zero-based cell indices, "
        "recorded errors, release schemas, hashes, and split checks.", "",
        "## Track 4 reconciliation", "",
        "SPEC-03A is committed at `ace146f`. Frozen final Recall@10 is 0.729000 at N=100 and "
        "0.687916 at N=399. Its broad workspace scan counted 126 occurrences of «واریس» across "
        "115 files. SPEC-03B is committed at `773446b`. Its indexed-corpus scan found one «واریس» "
        "occurrence in one chunk and 75 «واریز» occurrences in 55 chunks. Neither token appeared "
        "in the locked questions. The typo-bearing gold chunk was retrieved at all three Top10 stages.", "",
        "SPEC-03B resolved 75 pre-rerank missing chunk–query pairs. Of these, 40 were in Hybrid100 at "
        "rank 11–100, five were in a channel Top100 but fell outside Hybrid100, and 30 were outside "
        "both channel Top100 lists. No candidate qualified. Depth 150 with Dense weight 0.35 improved "
        "pre/post Recall@10 from 0.660333/0.689000 to 0.665333/0.694000, while final Recall@10 "
        "fell from 0.729000 to 0.727333. The orthography arm had zero eligible queries.", "",
        "See [SPEC-03A](SPEC_03A_ERROR_ANALYSIS.md) and [SPEC-03B](SPEC_03B_RECALL_IMPROVEMENT.md).",
        "", "## NB22 experiment lineage", "",
        "| Path | Bytes | Stored cells | Role and evidence |", "|---|---:|---:|---|",
    ]
    for path, rec in audit["notebooks"].items():
        name = Path(path).name
        if name not in audit["nb22_stages"]:
            continue
        desc = ("Backup copy of NB22B. " if "backup_versions" in path else "") + audit["nb22_stages"][name]
        lines.append(f"| `{path}` | {rec['bytes']} | {rec['cells']} | {desc} |")
    lines.extend(["", "The NB22E v4 label identifies a retrieval notebook. The executable private V4 "
        "worker was assembled in NB23. In `notebooks/phase2/23_phase3_handoff.ipynb`, cells 40–41 "
        "record C018 bundle construction from C013 retrieval and C016 generation. Cells 169–174 "
        "record DEMO08 reuse of E5, tokenizer and ONNX session. Cells 189–198 record the private "
        "V4 contract, timed trial and readback. The saved receipt reports 14/14 parity flags, "
        "formal acceptance pending, and no independent native-close receipt.", "",
        "The frozen V4 route uses multilingual-e5-small on CPU, Dense100 in Qdrant, Persian BM25 "
        "Sparse100 and min-max fusion at Dense/Sparse weights 0.4/0.6. The local ONNX INT8 cross-encoder "
        "scores 100 pairs in consecutive batches of four at a 512-token cap with four intra-op threads. "
        "The internal rank fusion uses k=10 and 0.75/0.25, a Pool50 quota limits newcomers in Top10, "
        "and char-trigram BM25 plus final RRF produces the Context order. The private V4 addition "
        "caches document trigram counts. Track 2 separately validated worker-owned Qdrant reuse.", "",
        "NB22E-v4 H17R (cell 145) reports a 0.191138013 macro Recall ceiling gap at Hybrid100. "
        "H21 (cell 153) found that replacing half of Hybrid100 with lexical candidates slightly "
        "reduced the ceiling. H22 reports a scoped offline failure, H22F corrects test 09, "
        "and H23 reports zero saved original execution candidates in its inspected scope. "
        "No complete original R11.3 replay was proven by those cells.", "",
        "NB22 supporting paths include `notebooks/phase2/NB22_full_evidence_audit_fa_20261031.md`, "
        "`notebooks/phase2/NB22B_delivery_notes_fa.md`, the A/B/E checklists, "
        "`reports/phase2/quality_improvement/NB22E.lab.v2/`, "
        "`artifacts/phase2/quality_improvement/NB22F.v1/`, and "
        "`src/pipeline/nb22e_product_route_v1.py`. The JSON inventory identifies committed "
        "and ignored evidence separately. Large cache and work directories are summarized by file count rather than enumerated shard by shard. External bundle paths mentioned by cells are provenance "
        "references. The audit made no edits to them.", "",
        "## NB12 notebook rows and archive", "",
        "| Checkout path | Bytes | Cells | Manifest role or relationship | Manifest hash |",
        "|---|---:|---:|---|---|"])
    for path,rec in audit["notebooks"].items():
        if not Path(path).name.startswith("12"):
            continue
        row = rec.get("manifest_row",{})
        role = row.get("role","Additional archived initial-pilot snapshot")
        status = ("match" if rec["manifest_hash_match"] else "differs") if "manifest_hash_match" in rec else "unbound"
        lines.append(f"| `{path}` | {rec['bytes']} | {rec['cells']} | {role} | {status} |")
    lines.extend(["", "The manifest at `artifacts/phase2/golden_dataset_v2/twelve_series_consolidated_manifest_v1.json` "
                  "records ten historical rows and one current NB12j row at the time of consolidation. "
                  "The nine historical rows 12b–12i and the current 12j row use former notebook-directory "
                  "paths. Their corresponding files are found under the checked-out archive. "
                  "The archive also contains an initial 12a snapshot and two distinct 12g notebooks. "
                  "The nine archived historical rows match their recorded SHA-256 values. The archive’s 12a file matches the historical digest for the initial NB12 row, while the checkout’s 12_golden_dataset.ipynb entry differs. NB12j has no historical-row hash to compare.", "",
                  "12a/12b cover pilot generation and health, 12c/12d human-review preparation and second review, "
                  "12e v1 full generation, 12f the feedback integration checkpoint, "
                  "12g targeted and quote-grounded rebuilds, 12h pilot expansion and release rights, "
                  "12i claim registry and knowledge graph, and 12j registry-driven v2 creation. "
                  "The consolidation manifest treats Core46 as a regression anchor and records the "
                  "author-review completion gate as unproven at its checkpoint. NB12h’s internal "
                  "audit does not establish public distribution rights.", "",
                  "## Dataset and split verification", "",
                  "| Dataset | Bytes | Rows | Usable questions | Byte SHA-256 |",
                  "|---|---:|---:|---:|---|"])
    for v, count in ((v1,v1["nonempty_questions"]),(v2,v2["nonempty_nested_questions"])):
        lines.append(f"| `{v['path']}` | {v['bytes']} | {v['records']} | {count} | `{v['sha256']}` |")
    core = audit["core46"]
    gen = v2["stage_distributions"]
    lines.extend(["", f"Core46 was verified against its byte hash at `{core['path']}` "
                  f"({core['bytes']} bytes, {core['records']} records, {core['covered_seed_count']} seeds). "
                  f"The acceptance receipt labels it `{core['acceptance_status']}`.", "", f"V2 has {v2['nonempty_top_level_questions']} populated top-level questions. "
                  f"Evaluation uses nested `evaluation_content.question` with "
                  f"`{', '.join(v2['evaluation_fields'])}`. The file carries "
                  f"{v2['locator_count']} evidence locators with fields `{', '.join(v2['locator_fields'])}`. "
                  f"The release manifest reports {gen['FULL_GENERATION_V4']} original generations, "
                  f"{gen['TARGETED_SEMANTIC_REPAIR']} targeted repairs and "
                  f"{gen['FINAL_SINGLE_CANDIDATE_REPAIR']} final repairs. Its PASS counts are "
                  f"structural {v2['structural']['PASS']} and semantic {v2['semantic']['PASS']}. "
                  "These are producer checks and do not prove aggregate answer accuracy.", "",
                  "Neither released JSONL includes a split field. The committed Hybrid and Reranker "
                  f"rank exports independently gave identical candidate-to-split maps covering "
                  f"{counts['development']} Development and {counts['test']} Test IDs. "
                  "Those counts and Golden byte hash agree with the frozen C056 provenance. "
                  f"The frozen logical exact-Locator qrels digest is `{split['gold_mapping_sha256']}`. "
                  "The local C056 receipt is a protected working-tree file. This audit verified "
                  "split membership through Git release blobs and retained the frozen receipt reference.", "",
                  "Both locked benchmark result files passed their frozen byte hashes. All 100 "
                  "and 399 rows are unique Development IDs. The 100 locked IDs are exactly the "
                  "first 100 of the 399 snapshot. The remaining 299 are disjoint from parameter "
                  "selection on the 100, while still part of Development. C056’s historical Test "
                  "Recall@10 0.634318 and nDCG@10 0.573536 were below thresholds and are a separate experiment.", "",
                  "## Next action", "",
                  "Keep the frozen qrels and current configuration. The largest actionable N=100 "
                  "failure group has relevant chunks inside Hybrid100 and below Top10. Test final "
                  "fusion or rank promotion while preserving candidate count and compare the disjoint "
                  "N=299 remainder before broader validation. Preserve a separate accounting of answer "
                  "and citation quality for the Danesh-Bonyan dossier.", ""])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    if not args.check:
        OUT.write_text(json.dumps(collect(),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    audit = json.loads(OUT.read_bytes())
    expected = render(audit)
    if not args.check:
        REPORT.write_text(expected,encoding="utf-8")
    if REPORT.read_text(encoding="utf-8") != expected:
        raise ValueError("Reloaded audit report differs from supporting JSON")
    print("Reloaded audit JSON and verified report")


if __name__ == "__main__":
    main()
