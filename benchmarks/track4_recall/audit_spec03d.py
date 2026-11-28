"""Audit full rank traces, exact oracle ceilings, and reviewed channel misses."""
import argparse
from collections import Counter, defaultdict
import re
import statistics
import subprocess
import unicodedata
from urllib.parse import unquote, urlsplit

from run_spec03c import GOLD, HERE, ROOT, canonical, dump, inputs, load, read_rows, reference100, sha, score
from run_spec03d import TRACE, validate_row

REPORT = ROOT/"docs/track4/SPEC_03D_COVERAGE_AND_RANK_AUDIT.md"
OUT = HERE/"spec03d_coverage_audit.json"
BANDS = ("1–5","6–20","21–50","51–100")
CATEGORIES = {
    "lexical_gap":"Terminology or paraphrase gap",
    "orthography":"Named entity spelling mismatch",
    "underspecified":"Underspecified or context-dependent question",
    "boundary":"Span boundary or neighboring context",
    "locator_scope":"Locator-mapped chunk with weak standalone answer support",
    "dilution":"Answer-bearing text diluted by surrounding material",
}

# Reviewed against the question, reference answer, and complete frozen chunk.
# Keys use suffixes only to keep the notes readable. The trace join checks uniqueness.
REVIEW = {
    ("39485135","b60791c7"):("lexical_gap","Question uses دلالی. The chunk explains واسطه‌گری via market examples."),
    ("b403b8e7","e19ef327"):("orthography","Question has جیم‌پاستارت. The transcript writes جامپ‌استارت."),
    ("10620317","139a3b91"):("boundary","The opening metaphor refers back to an antecedent. Most of the chunk discusses insurance."),
    ("5ff3a0bd","e070eb3b"):("underspecified","The broad life-skills question points to a particular Kojo story with no entity cue."),
    ("44891574","52194820"):("locator_scope","The chunk discusses buying and decision stress without naming either of the two philosophies."),
    ("65eb8022","cd210a02"):("locator_scope","The short research tail lists study topics and omits the named app and its behavior."),
    ("876b66ec","6caa220a"):("underspecified","The question omits the business-financing scenario required to identify the three events."),
    ("d2dd1f14","9a6daf39"):("locator_scope","The chunk reports anxiety by financial-literacy score. The question asks for a comparison by race."),
    ("a4d963f4","f748e53f"):("underspecified","A generic financial-literacy question points to estate planning and has no estate cue."),
    ("e131f687","594f2d1d"):("boundary","The relevant debt-prevention statement starts mid-word and the remainder discusses borrowing."),
    ("e131f687","72b507bb"):("locator_scope","This neighboring discussion concerns dependency and credit, with no standalone emergency-fund definition."),
    ("f9db853f","37c348b4"):("locator_scope","This chunk describes financial inability and repeated borrowing rather than stating the requested definition."),
    ("f9db853f","0d3c6725"):("boundary","The financial-stage discussion includes a truncated transition and surrounding anecdotes."),
    ("0c19dcdf","4d374c91"):("underspecified","The question does not specify buying behavior. The chunk addresses peer pressure and shopping lists."),
    ("0c19dcdf","a31a6740"):("underspecified","The intended subject is shopping to signal status, but the question only mentions financial literacy."),
    ("cab006b2","e5333fd2"):("boundary","The chunk begins with the tail of the investing recommendation, then discusses financial inclusion and loans."),
    ("cab006b2","5d3352cd"):("locator_scope","This part of the article describes debt and loan addiction, with little support for the fund/portfolio answer."),
    ("bacd95aa","e0d8512e"):("boundary","The childhood example starts at the end of the chunk after a long investing recap."),
    ("0bfbf4eb","e5333fd2"):("locator_scope","The neighboring passage explains loans and consumption without defining loan addiction."),
    ("0bfbf4eb","9d48b3e7"):("dilution","The actual definition is surrounded by credit context and an unrelated transition to investing."),
    ("3fa95d23","60fe176b"):("locator_scope","This same-article chunk focuses on prices, reviews and warranties. It omits the password recommendation."),
    ("3fa95d23","4ea1167f"):("locator_scope","This same-article chunk focuses on merchants and trust seals. It omits the password recommendation."),
    ("3fa95d23","b3e84bd6"):("locator_scope","This same-article tail concerns defective deliveries and consumer rights. It omits the password recommendation."),
    ("3fa95d23","ab6aba70"):("locator_scope","This same-article span concerns network safety, data entry and delivery. It omits the password recommendation."),
    ("61a21d27","64a06949"):("dilution","The month-to-month savings statement is embedded in the longer pay-yourself-first discussion."),
    ("68a81d75","5bb68c50"):("lexical_gap","The book illustrates transport cost as هزینه رفت و آمد, while the question asks about generic price comparison."),
    ("be1106aa","cf428801"):("dilution","The all-ages analogy is mixed with programme transitions and budgeting discussion."),
    ("be1106aa","0d3a18ee"):("dilution","The direct health analogy follows a long lead-in about investing and exercise."),
    ("c3a2cfee","a62e1faf"):("locator_scope","The chunk discusses business/personal accounts and time. It omits the fixed-cost definition."),
    ("ce5c5199","64a06949"):("underspecified","The question has no subject. The muscle metaphor and savings answer require the episode context."),
}


def token_set(text):
    text=unicodedata.normalize("NFKC",text).translate(str.maketrans("يىكة","ییکه"))
    return set(re.findall(r"\w+",text.replace("\u200c","")))


def title_hint(chunk):
    if chunk.get("title"):
        return chunk["title"],"chunk.title"
    for member in chunk["member_locators"]:
        locator=member["locator"]
        if locator.get("heading_path"):
            return " / ".join(locator["heading_path"]),"locator.heading_path"
        if locator.get("url"):
            slug=unquote(urlsplit(locator["url"]).path.rsplit("/",1)[-1])
            return slug,"locator.url_slug"
    return chunk["source_id"],"source_id_fallback"


def band(rank):
    return BANDS[0] if rank<=5 else BANDS[1] if rank<=20 else BANDS[2] if rank<=50 else BANDS[3]


def rrf(quota,char,weight):
    scores=defaultdict(float)
    for order,w in ((quota,weight),(char,1-weight)):
        for rank,cid in enumerate(order,1):
            scores[cid] += w/(10+rank)
    return sorted(scores,key=lambda c:(-scores[c],c))[:10]


def aggregate(metrics):
    return {k:statistics.mean(r[k] for r in metrics) for k in metrics[0]}


def audit():
    manifest,chunks,qrels=inputs()
    reference=reference100(manifest)
    raw=TRACE.read_bytes()
    trace=read_rows(raw)
    if len(trace)!=100:
        raise ValueError("Full trace must contain exactly N=100 observations")
    golden={r["candidate_id"]:r["evaluation_content"] for r in read_rows(
        subprocess.check_output(["git","show",f"HEAD:{GOLD}"],cwd=ROOT))}
    lengths={k:Counter() for k in ("sparse100","character800")}
    bands={k:Counter() for k in ("final_misses","pre_rerank_misses")}
    oracle_a=[]
    oracle_a_deep=[]
    oracle_b=[]
    recall_base=[]
    cases=[]
    used=set()
    grid=[(weight,depth) for weight in (.65,.70,.75,.80,.85) for depth in (0,10,20)]
    trials={key:[] for key in grid}
    changed=Counter()
    recovered=Counter()
    lost=Counter()
    missed_totals=Counter()
    for row,old in zip(trace,reference,strict=True):
        key=row["candidate_id"]
        gold,_=qrels[key]
        validate_row(row,old,gold)
        for k in lengths:
            lengths[k][len(row[k])]+=1
        hybrid=row["hybrid100"]
        dense,sparse=set(row["dense100"]),set(row["sparse100"])
        onnx={cid:i for i,cid in enumerate(row["onnx100"],1)}
        final=row["final"]["top10"]
        baseline_gold=gold.intersection(final)
        missing=gold-set(final)
        pre_missed=gold-set(hybrid[:10])
        for k,missed in (("final_misses",missing),("pre_rerank_misses",pre_missed)):
            bands[k].update(band(onnx[c]) for c in missed if c in onnx)
            missed_totals[k]+=len(missed)
        outside={cid for cid in pre_missed if cid not in dense|sparse}
        recall_base.append(score(final,gold))
        oracle_a.append(min(10,len(baseline_gold | gold.intersection(onnx)))/len(gold))
        oracle_a_deep.append(min(10,len(baseline_gold | {c for c in gold if onnx.get(c,0)>=6}))/len(gold))
        oracle_b.append(min(10,len(baseline_gold|outside))/len(gold))
        if rrf(row["quota100"],row["character800"],.75)!=final:
            raise ValueError("Frozen final RRF failed exact replay")
        for weight,depth in grid:
            top=rrf(row["quota100"],row["character800"],weight)
            if depth:
                # Insert at most one high ONNX omission, only if it beats the current
                # tail under both ONNX and the incumbent quota ordering.
                tail=top[-1]
                quota={c:i for i,c in enumerate(row["quota100"],1)}
                for cid in row["onnx100"][:depth]:
                    if cid not in top and tail in onnx and onnx[cid]<onnx[tail] and quota[cid]<quota[tail]:
                        top=top[:9]+[cid]
                        break
            changed[(weight,depth)]+=top!=final
            added=gold.intersection(top)-baseline_gold
            recovered[(weight,depth)]+=len(added)
            lost[(weight,depth)]+=len(baseline_gold-set(top))
            trials[(weight,depth)].append(score(top,gold))
        question=golden[key]["question"]
        for cid in sorted(outside):
            identifier=(key[-8:],cid[-8:])
            if identifier in used:
                raise ValueError("Ambiguous review key")
            used.add(identifier)
            category,note=REVIEW[identifier]
            chunk=chunks[cid]
            title,title_source=title_hint(chunk)
            question_terms=token_set(question)
            chunk_terms=token_set(chunk["content"])
            shared=sorted(question_terms&chunk_terms)
            cases.append(dict(candidate_id=key,chunk_id=cid,source_type=chunk["source_type"],
                source_id=chunk["source_id"],title_hint=title,title_source=title_source,
                question=question,chunk_sha256=sha(chunk["content"].encode()),
                chunk_characters=len(chunk["content"]),shared_terms=shared,
                query_term_count=len(question_terms),chunk_term_count=len(chunk_terms),
                shared_query_term_fraction=len(shared)/len(question_terms) if question_terms else 0.0,
                gold_chunk_count=len(gold),category=category,observation=note,
                inside_onnx100=cid in onnx,present_in_final=cid in final))
    assert used==REVIEW.keys() and len(cases)==30
    base=aggregate(recall_base)
    candidates=[]
    for (w,depth),metrics in trials.items():
        result=aggregate(metrics)
        candidates.append(dict(quota_weight=w,character_weight=1-w,promotion_depth=depth,
                              changed=changed[(w,depth)],recovered_gold_pairs=recovered[(w,depth)],
                              lost_gold_pairs=lost[(w,depth)],metrics=result))
    viable=[r for r in candidates if r["changed"] and r["metrics"]["Recall@10"]>=base["Recall@10"]]
    best=max(viable,key=lambda r:(r["metrics"]["Recall@10"],r["metrics"]["MRR@10"]),
             default=None)
    protected=[r for r in viable if r["metrics"]["Recall@10"]>base["Recall@10"]
               and all(r["metrics"][f"Recall@{k}"]>=base[f"Recall@{k}"] for k in (1,3,5))]
    guarded=max(protected,key=lambda r:(r["metrics"]["Recall@10"],r["metrics"]["MRR@10"],
                                      -r["promotion_depth"]),default=None)
    return dict(n=100,trace_sha256=sha(raw),parity_queries=100,baseline=base,
        lengths={k:dict(v) for k,v in lengths.items()}, missed_pair_totals=dict(missed_totals),
        rank_bands={k:{b:v[b] for b in BANDS} for k,v in bands.items()},
        oracle_a_full=statistics.mean(oracle_a),oracle_a_6_to_100=statistics.mean(oracle_a_deep),
        oracle_b=statistics.mean(oracle_b),outside_pairs=cases,
        taxonomy=dict(Counter(r["category"] for r in cases)),
        outside_source_types=dict(Counter(r["source_type"] for r in cases)),
        outside_distinct_queries=len({r["candidate_id"] for r in cases}),
        outside_final_recovered=sum(r["present_in_final"] for r in cases),
        candidates=candidates,best_nontrivial_no_recall_drop=best, best_early_cutoff_protected=guarded)


def render(value):
    baseline=value["baseline"]
    lines=[
        "# SPEC-03D — Full rank and candidate coverage audit", "",
        f"Live Qdrant-reuse capture preserved ordered Top-10s and Context hashes on "
        f"{value['parity_queries']}/100 locked Development queries. Final Recall@10 was "
        f"{baseline['Recall@10']:.6f} and MRR@10 was {baseline['MRR@10']:.6f}. "
        "The trace contains Dense100, positive Sparse up to 100, Hybrid100, ONNX100, "
        "quota100, up to 800 character-ranked candidates, and Final Top10. "
        "The wrapper left batch size four, ONNX scoring depth, candidate order and ranking code intact.",
        "", f"Trace SHA-256 is `{value['trace_sha256']}`.", "",
        "## A. ONNX recovery ceiling", "",
        "| ONNX rank | Gold missing from pre-rerank Top10 | Gold missing from Final Top10 |",
        "|---|---:|---:|",
    ]
    for key in BANDS:
        lines.append(f"| {key} | {value['rank_bands']['pre_rerank_misses'][key]} | "
                     f"{value['rank_bands']['final_misses'][key]} |")
    lines.extend(["", f"Keeping all existing final gold hits, and allowing an oracle to fill "
                  f"remaining slots with gold from ONNX ranks 6–100, gives "
                  f"**{value['oracle_a_6_to_100']:.6f}** macro Recall@10. "
                  f"Allowing all ONNX100 ranks gives **{value['oracle_a_full']:.6f}**. "
                  "Both ceilings cap each query at ten gold slots. They use gold labels, so they "
                  "measure headroom rather than achievable ranking performance.", "",
                  "The analysis exactly replayed incumbent final RRF (quota weight 0.75) "
                  "and screened five weights and three promotion depths. Promotion replaces only "
                  "rank 10 when the omitted ONNX candidate beats the current tail in both ONNX "
                  "and quota order. No ranker was rerun for these replay policies.", "",
                  "| Quota weight | Promotion depth | Changed lists | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 | HitRate@10 |",
                  "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for arm in value["candidates"]:
        metrics=[f"{arm['metrics'][k]:.6f}" for k in
                 ("Recall@1","Recall@3","Recall@5","Recall@10","MRR@10","HitRate@10")]
        lines.append("| " + " | ".join((f"{arm['quota_weight']:.2f}",str(arm["promotion_depth"]),
                                       str(arm["changed"]),*metrics)) + " |")
    best=value["best_nontrivial_no_recall_drop"]
    guarded=value["best_early_cutoff_protected"]
    lines.extend(["", (f"The best nontrivial rule with no N=100 Recall@10 drop "
        f"used quota weight {best['quota_weight']:.2f} and promotion depth {best['promotion_depth']}. "
        f"It reached {best['metrics']['Recall@10']:.6f} Recall@10 and changed {best['changed']} lists, "
        f"recovering {best['recovered_gold_pairs']} gold pairs and losing {best['lost_gold_pairs']}. "
        "Treat it as exploratory until frozen disjoint validation."
        if best else "No nontrivial screened rule maintained the incumbent Final Recall@10."),"",
        (f"The strongest rule protecting all four cutoffs used quota weight "
         f"{guarded['quota_weight']:.2f} and ONNX promotion depth {guarded['promotion_depth']}. "
         f"It reached {guarded['metrics']['Recall@10']:.6f} Final Recall@10 and "
         f"{guarded['metrics']['MRR@10']:.6f} MRR@10. Use this rule for disjoint validation."
         if guarded else "No rule improved Final Recall@10 while protecting all early cutoffs."), "",
        "## B. Gold outside both channel Top100s", "",
        f"The 30 of 75 pre-rerank missed chunk–query pairs span "
        f"{value['outside_distinct_queries']} questions. Character fusion already recovered "
        f"{value['outside_final_recovered']} in Final Top10. "
        f"An oracle that can additionally recover this exact outside-channel group gives "
        f"**{value['oracle_b']:.6f}** macro Recall@10 with the same ten-slot cap.", "",
        "| Primary observed mechanism | Pairs | Share |",
        "|---|---:|---:|"])
    for key,label in CATEGORIES.items():
        n=value["taxonomy"].get(key,0)
        lines.append(f"| {label} | {n} | {100*n/30:.1f}% |")
    lines.extend(["", "Labels are a review of the exact question, expected answer and indexed chunk. "
        "A primary label summarizes each pair. Weak standalone answer support identifies a qrels review "
        "case. It does not remove the frozen gold label or prove a retrieval algorithm's causal failure. "
        "Where title metadata was absent, the JSON identifies URL slugs, book heading paths or source IDs "
        "as fallbacks. Shared terms use NFKC, Arabic/Persian letter normalization and joined ZWNJ. "
        "This descriptive overlap includes function words and does not replace BM25 features.", "",
        "## SPEC-03E candidate-coverage experiment", "",
        "Test a separate title- and passage-aware coverage arm. Add a bounded quota of candidates "
        "from paragraph or utterance windows with adjacent context and source headings. Deduplicate "
        "by original chunk ID before ONNX and keep the 100-pair budget. Test an entity-alias arm "
        "independently, using reviewed pairs such as جیم‌پاستارت / جامپ‌استارت. "
        "Measure channel and Hybrid100 coverage, Final Recall@10, protected early cutoffs, and latency. "
        "Freeze parameters on N=100 before running disjoint N=299. Report weak-support qrels "
        "as a separate label-adjudication analysis for the dossier.", "",
        "Reproduce the capture with `python3 -B benchmarks/track4_recall/run_spec03d.py` "
        "in a checkout without the trace file. Verify the saved trace, metrics and report with "
        "`python3 -B benchmarks/track4_recall/audit_spec03d.py --check`.", ""])
    return "\n".join(lines)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    value=audit()
    if not args.check:
        dump(OUT,value)
        REPORT.write_text(render(value),encoding="utf-8")
    reloaded=load(OUT)
    if canonical(reloaded)!=canonical(value) or REPORT.read_text(encoding="utf-8")!=render(reloaded):
        raise ValueError("Audit summary or report failed reload")
    print("Verified trace, audit JSON and report")
