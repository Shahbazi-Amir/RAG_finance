"""Render and verify the official report's measurement tables from benchmark artifacts."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE.parents[1] / "docs/benchmarks/BASELINE_RAG_PHASE2.md"
START = "<!-- BEGIN MEASUREMENTS -->\n"
END = "<!-- END MEASUREMENTS -->"
SUBTOTALS = {"t_retrieval_ms", "t_total_ms", "t_unaccounted_ms"}


def render(summary, manifest, digest):
    status = summary["status"]
    environment = manifest["environment"]
    lines = [
        f"هویت خلاصهٔ بارگذاری‌شده (SHA-256) برابر `{digest}`.",
        f"**وضعیت `{status}`**. {summary['steady_query_count']} از "
        f"{summary['development_count']} پرسش Development در Steady-state ثبت شد.",
        f"محیط `{environment['os']}` با {environment['cpu_count']} CPU منطقی، "
        f"Python `{environment['python'].split()[0]}` و prefix `{environment['venv']}`. "
        f"ONNX `{environment['packages']['onnxruntime']}` و "
        f"Qdrant Client `{environment['packages']['qdrant-client']}`.",
        f"مدل CPU و RAM طبق manifest به‌ترتیب `{environment['cpu_model']}` و "
        f"`{environment['ram_bytes']}` بایت هستند. مقدار None یعنی در sandbox قابل خواندن نبود.",
        "", "## ۳. Latency تفکیک‌شده", "",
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
        "", f"راه‌اندازی Worker برابر {startup_text} ms. Warmup جدا به ms برابر {warmup}.",
        "Retrieval زیرجمع Dense، Sparse، char و دو Fusion است. Dense شامل کپی و کنترل "
        "منطقی Qdrant است. باقیمانده شامل اعتبارسنجی ورودی‌های ابتدای درخواست، ساخت رسید و سربار است. "
        "تولید و TTFT در اجرای آفلاین غایب‌اند.",
        "", "## ۴. کیفیت پیش و پس از Rerank", "",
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
        "", "## ۵. گلوگاه‌ها و پرسش‌های کند", "",
    ])
    timings = [(name, latency) for name, latency in summary["latency"].items()
               if latency and name not in SUBTOTALS]
    for name, values in sorted(timings, key=lambda x: -x[1]["share_pct"])[:3]:
        lines.append(f"- `{name}` با سهم {values['share_pct']:.3f}٪.")
    for label, row in summary["slowest"].items():
        lines.append(f"- {label} با `{row['candidate_id']}` و {row['t_total_ms']:.3f} ms.")
    lines.extend([
        "", "## ۶. گیت عدم افت Recall و بازتولید", "",
        "| قلمرو | شرط | وضعیت |", "|---|---|---|",
        "| همان split، qrels و نقاط برش هر سه رتبه‌بندی | "
        "`Recall_new >= Recall_baseline` در هر برش | "
        + ("آمادهٔ مقایسه" if summary["gate"]["baseline_available"] else "در انتظار اجرای کامل")
        + " |",
        "", "آستانهٔ عددی سرعت و دانش‌بنیان از آزمون محدود تعیین نمی‌شود.",
        "", "دستور بازتولید اجرای ثبت‌شده", "", "```sh", manifest["reproduction"], "```",
        "", "دستور اجرای همهٔ پرسش‌های Development", "", "```sh",
        "python3 -B benchmarks/baseline_v1/run_baseline.py --mode retrieval-only "
        "--warmup 1 --repeats 1 --out-dir /tmp/rag-baseline-full",
        "```", "",
    ])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raw = (HERE / "baseline_summary.json").read_bytes()
    summary = json.loads(raw)
    manifest = json.loads((HERE / "baseline_manifest.json").read_bytes())
    original = REPORT.read_text(encoding="utf-8")
    head, rest = original.split(START)
    _, tail = rest.split(END)
    report = head + START + render(summary, manifest, sha256(raw).hexdigest()) + END + tail
    if not args.check:
        REPORT.write_text(report, encoding="utf-8")
    if REPORT.read_text(encoding="utf-8") != report:
        raise SystemExit("Report differs from reloaded measurements")
    print("Manifest, summary and report measurement tables reloaded and validated")


if __name__ == "__main__":
    main()
