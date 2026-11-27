"""Render and verify the official report's measurement tables from benchmark artifacts."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from run_baseline import canonical, summarize

HERE = Path(__file__).resolve().parent
REPORT = HERE.parents[1] / "docs/benchmarks/BASELINE_RAG_PHASE2.md"
START = "<!-- BEGIN MEASUREMENTS -->\n"
END = "<!-- END MEASUREMENTS -->"
SUBTOTALS = {"t_retrieval_ms", "t_total_ms", "t_unaccounted_ms"}


def render(summary, manifest, digest, title):
    status = summary["status"]
    environment = manifest["environment"]
    lines = [
        f"## {title}", "",
        f"هویت خلاصهٔ بارگذاری‌شده (SHA-256) برابر `{digest}`.",
        f"**وضعیت `{status}`**. {summary['steady_query_count']} از "
        f"{summary['development_count']} پرسش Development در Steady-state ثبت شد.",
        f"محیط `{environment['os']}` با {environment['cpu_count']} CPU منطقی، "
        f"Python `{environment['python'].split()[0]}` و prefix `{environment['venv']}`. "
        f"ONNX `{environment['packages']['onnxruntime']}` و "
        f"Qdrant Client `{environment['packages']['qdrant-client']}`.",
        f"مدل CPU و RAM طبق manifest به‌ترتیب `{environment['cpu_model']}` و "
        f"`{environment['ram_bytes']}` بایت هستند. مقدار None یعنی در sandbox قابل خواندن نبود.",
        "", "### Latency تفکیک‌شده", "",
        "| مرحله | میانگین ms | p50 ms | p90 ms | p95 ms | min ms | max ms | سهم ٪ |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, values in summary["latency"].items():
        data = " | ".join(f"{values[key]:.3f}" for key in (
            "mean", "p50", "p90", "p95", "min", "max", "share_pct"
        )) if values else "— | — | — | — | — | — | —"
        lines.append(f"| `{name}` | {data} |")
    startup = summary["startup_ms"]
    warmup = ", ".join(f"{ms:.3f}" for ms in summary["warmup_ms"]) or "—"
    startup_text = f"{startup:.3f}" if startup is not None else "—"
    lines.extend([
        "", f"زمان شروع Worker در خروجی خام ثبت نشده است ({startup_text}). Warmup جدا برابر {warmup} ms.",
        "Retrieval زیرجمع Dense، Sparse، char و دو Fusion است. Dense شامل کپی و کنترل "
        "منطقی Qdrant است. باقیمانده شامل اعتبارسنجی ورودی‌های ابتدای درخواست، ساخت رسید و سربار است. "
        "تولید و TTFT در اجرای آفلاین غایب‌اند.",
        "", "### کیفیت پیش و پس از Rerank", "",
        "| رتبه‌بندی | K | Recall | Precision | MRR@K | HitRate |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for stage, values in summary["quality"].items():
        for k in summary["gate"]["cuts"]:
            data = " | ".join(f"{values[f'{metric}@{k}']:.6f}" for metric in (
                "Recall", "Precision", "MRR", "HitRate"
            )) if values else "— | — | — | —"
            lines.append(f"| {stage} | {k} | {data} |")
    lines.extend([
        "", "Pre = Hybrid100. Post = ترتیب خام امتیاز ONNX روی ۱۰۰ نامزد. "
        "Final = Top10 پس از سهمیه و char_rrf. مخرج Recall تعداد چانک‌های مرتبط و "
        "مخرج Precision برابر K است. تجمیع به‌صورت macro روی نمونه‌ها انجام می‌شود. "
        "ارزیابی پاسخ و استناد در حالت retrieval-only اجرا نمی‌شود.",
        "", "### گلوگاه‌ها و پرسش‌های کند", "",
    ])
    timings = [(name, latency) for name, latency in summary["latency"].items()
               if latency and name not in SUBTOTALS]
    for name, values in sorted(timings, key=lambda x: -x[1]["share_pct"])[:3]:
        lines.append(f"- `{name}` با سهم {values['share_pct']:.3f}٪.")
    for label, row in summary["slowest"].items():
        lines.append(f"- {label} با `{row['candidate_id']}` و {row['t_total_ms']:.3f} ms.")
    return "\n".join(lines) + "\n"


def render_gate(manifest):
    lines = [
        "", "## ۵. گیت عدم افت Recall و بازتولید", "",
        "| قلمرو | شرط | وضعیت |", "|---|---|---|",
        "| همان split، qrels و نقاط برش هر سه رتبه‌بندی | "
        "`Recall_new >= Recall_baseline` در هر برش | "
        + "قفل‌شده روی ۱۰۰ پرسش"
        + " |",
        "", "گیت Track 2 روی همان ۱۰۰ شناسه، ترتیب و qrels و همهٔ برش‌های ۱، ۳، ۵ و ۱۰ اعمال می‌شود. "
        "Snapshot بزرگ‌تر برای تحلیل مکمل است. P95 جدول درون‌یابی خطی و شناسهٔ P95 با nearest-rank محاسبه شده است.",
        "", "دستور بازتولید گیت", "", "```sh", manifest["reproduction"], "```", "",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    manifest = json.loads((HERE / "baseline_manifest.json").read_bytes())
    names = {"locked_gate_100_ids.json", "results_per_query.jsonl",
             "results_per_query_completed.jsonl", "baseline_summary.json",
             "baseline_summary_completed.json"}
    if (manifest["status"] != "LOCKED_GATE_100_AND_COMPLETED_SNAPSHOT"
            or names != manifest["frozen_sha256"].keys()):
        raise SystemExit("Invalid frozen manifest")
    files = {name: (HERE / name).read_bytes() for name in names}
    for name, raw in files.items():
        if sha256(raw).hexdigest() != manifest["frozen_sha256"][name]:
            raise SystemExit(f"Frozen artifact hash differs: {name}")
    lock = json.loads(files["locked_gate_100_ids.json"])
    ids = lock["candidate_ids"]
    gate = [json.loads(line) for line in files["results_per_query.jsonl"].splitlines()]
    completed = [json.loads(line) for line in files["results_per_query_completed.jsonl"].splitlines()]
    if (len(ids) != manifest["n_gate"] or len(set(ids)) != 100
            or sha256(canonical(ids)).hexdigest() != lock["candidate_ids_sha256"]
            or ids != [row["candidate_id"] for row in gate] or gate != completed[:100]
            or len(completed) != manifest["n_completed"]
            or len({row["candidate_id"] for row in completed}) != len(completed)
            or any(row["phase"] != "steady" for row in completed)):
        raise SystemExit("Frozen query populations differ")
    measurements = []
    for suffix, rows, status, title in (
        ("", gate, "LOCKED_GATE_100", "۳. گیت قفل‌شدهٔ N=100"),
        ("_completed", completed, "COMPLETED_SNAPSHOT", "۴. Snapshot اجرای متوقف‌شده"),
    ):
        raw = files[f"baseline_summary{suffix}.json"]
        summary = json.loads(raw)
        warm = {"phase": "warmup", "t_total_ms": manifest["capture"]["warmup_ms"]}
        count = manifest["dataset"]["split_counts"]["development"]
        if canonical(summary) != canonical(summarize([warm, *rows], count, status, None, None)):
            raise SystemExit(f"Frozen summary differs from its rows: {suffix}")
        measurements.append(render(summary, manifest, sha256(raw).hexdigest(), title))
    original = REPORT.read_text(encoding="utf-8")
    head, rest = original.split(START)
    _, tail = rest.split(END)
    report = head + START + "\n".join(measurements) + render_gate(manifest) + END + tail
    if not args.check:
        REPORT.write_text(report, encoding="utf-8")
    if REPORT.read_text(encoding="utf-8") != report:
        raise SystemExit("Report differs from reloaded measurements")
    print("Manifest, summary and report measurement tables reloaded and validated")


if __name__ == "__main__":
    main()
