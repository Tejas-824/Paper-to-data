"""Runs the pipeline on a labelled dataset and saves the scores.

Run from backend/:
    python ../evals/run_evals.py --type invoice
    python ../evals/run_evals.py --type resume --providers gemini --limit 10
"""
import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "backend"))  # so "import app" works

from app.config import settings  # noqa: E402
from app.db.models import EvalRun, EvalSummary  # noqa: E402
from app.db.session import SessionLocal  # noqa: E402
from app.pipeline.doc_types import DOC_TYPES  # noqa: E402
from app.pipeline.extractor import extract_document, read_text  # noqa: E402
from app.pipeline.router import detect_kind  # noqa: E402
from metrics import compare_fields  # noqa: E402


def pct(part, whole) -> float:
    return round(part / whole * 100, 1) if whole else 0.0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--type", default="invoice", choices=list(DOC_TYPES))
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--version", default=None)
    parser.add_argument("--providers", nargs="+", default=["ollama", "gemini"])
    parser.add_argument("--min-accuracy", type=float, default=0, help="fail if accuracy is lower (0 to 1)")
    parser.add_argument("--sleep", type=float, default=0, help="seconds to wait between files")
    args = parser.parse_args()

    dt = DOC_TYPES[args.type]
    fields = list(dt.schema.model_fields)
    folder = ROOT / "datasets" / f"{args.type}s"
    files = sorted((folder / "pdfs").glob("*.*"))[: args.limit]
    if not files:
        sys.exit("No files found. Run the generator first.")

    version = args.version or f"{dt.prompt_version}|{'+'.join(args.providers)}"
    run_id = time.strftime("%Y%m%d-%H%M%S")

    correct = defaultdict(lambda: defaultdict(int))  # correct[kind][field]
    seen = defaultdict(int)  # documents per kind
    stats = {"auto": 0, "silent": 0, "fallback": 0, "cost": 0.0, "seconds": 0.0}
    right_fields = total_fields = 0
    skipped = 0  # files where the model was unavailable

    for path in files:
        truth = json.loads((folder / "ground_truth" / f"{path.stem}.json").read_text())
        kind = detect_kind(path)

        started = time.time()
        try:
            text = read_text(path, kind)
            result = extract_document(text, args.type, providers=args.providers)
        except Exception as error:
            # a model outage is not a wrong answer, so we skip it instead of scoring it
            print(f"  {path.name}: skipped, model error ({str(error)[:80]})")
            skipped += 1
            time.sleep(args.sleep)
            continue
        stats["seconds"] += time.time() - started
        seen[kind] += 1

        marks = compare_fields(truth, result["fields"], fields)
        for field, ok in marks.items():
            correct[kind][field] += ok
            right_fields += ok
            total_fields += 1

        stats["cost"] += result["cost"]
        stats["fallback"] += result["model"] != args.providers[0]
        automated = result["overall"] >= settings.confidence_threshold and not result["force_review"]
        if automated:
            stats["auto"] += 1
            stats["silent"] += not all(marks.values())  # auto-approved but wrong

        wrong = [f for f, ok in marks.items() if not ok]
        print(f"{path.name:28} {kind:8} {'ok' if not wrong else 'wrong: ' + ', '.join(wrong)}")
        time.sleep(args.sleep)

    n = len(files) - skipped
    if skipped:
        print(f"\n{skipped} file(s) skipped because the model was unavailable")
    if n == 0:
        sys.exit("Every file failed because of model errors. Try again in a few minutes.")

    summary = EvalSummary(
        run_id=run_id, version=version, doc_type=args.type, n_docs=n,
        field_accuracy=pct(right_fields, total_fields),
        automation_rate=pct(stats["auto"], n),
        silent_error_rate=pct(stats["silent"], stats["auto"]),
        avg_cost=round(stats["cost"] / n, 4),
        fallback_rate=pct(stats["fallback"], n),
        avg_seconds=round(stats["seconds"] / n, 1),
    )

    with SessionLocal(expire_on_commit=False) as db:
        db.add(summary)
        for kind, count in seen.items():
            for field in fields:
                db.add(EvalRun(
                    run_id=run_id, version=version, doc_type=args.type, pdf_kind=kind,
                    field=field, accuracy=pct(correct[kind][field], count), n_docs=count,
                ))
        db.commit()

    # also keep a copy as a file, handy for the README and failure analysis
    report = ROOT / "reports"
    report.mkdir(exist_ok=True)
    (report / f"{run_id}.json").write_text(json.dumps({
        "version": version, "doc_type": args.type, "documents": n, "skipped": skipped,
        "field_accuracy": summary.field_accuracy, "automation_rate": summary.automation_rate,
        "silent_error_rate": summary.silent_error_rate, "avg_cost": summary.avg_cost,
        "fallback_rate": summary.fallback_rate, "avg_seconds": summary.avg_seconds,
        "accuracy_by_kind": {k: {f: pct(correct[k][f], c) for f in fields} for k, c in seen.items()},
    }, indent=2))

    print(f"\nRun {run_id} | {version}")
    print(f"Field accuracy:   {summary.field_accuracy}%")
    print(f"Fully automated:  {summary.automation_rate}%")
    print(f"Silent errors:    {summary.silent_error_rate}% of auto-approved")
    print(f"Fallback used:    {summary.fallback_rate}%")
    print(f"Avg time:         {summary.avg_seconds}s per document")

    if args.min_accuracy and summary.field_accuracy < args.min_accuracy * 100:
        sys.exit(f"Accuracy is below {args.min_accuracy * 100}%")


if __name__ == "__main__":
    main()