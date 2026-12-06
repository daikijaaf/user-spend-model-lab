"""Command line entry point for user-spend-model-lab.

Usage:
    python -m spend_lab generate   regenerate the synthetic dataset + gold
    python -m spend_lab evaluate   classify the gold set and report accuracy
    python -m spend_lab model      classify all records and build the model
                                   tables (CSV, Markdown, xlsx)
    python -m spend_lab docs       regenerate docs/generated/
    python -m spend_lab all        generate + evaluate + model + docs

Standard library only for generate/evaluate/model data paths; the xlsx
workbook uses openpyxl and is passed through LibreOffice headless
conversion (when available) so the file carries cached values and
shared strings.
"""

import json
import subprocess
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from spend_lab import aggregate, classify, evaluate, generate_data  # noqa: E402

DATA = PROJECT_ROOT / "data"
OUTPUT = PROJECT_ROOT / "output"


def _taxonomy():
    return classify.load_taxonomy(DATA / "taxonomy.json")


def cmd_generate(_args):
    n, g = generate_data.main(DATA)
    print(f"records={n} gold={g}")
    return {"records": n, "gold": g}


def cmd_evaluate(_args):
    taxonomy = _taxonomy()
    results = evaluate.run(DATA / "purchases.json", DATA / "gold.json", taxonomy,
                           lambda r: classify.classify_record(r, taxonomy), OUTPUT / "evaluation.json")
    print(f"gold={results['gold_size']} axis_a={results['axis_a_accuracy']} axis_b={results['axis_b_accuracy']} both={results['both_accuracy']}")
    return results


def cmd_model(_args):
    taxonomy = _taxonomy()
    started = time.perf_counter()
    records = aggregate.load_records(DATA / "purchases.json")
    classified = classify.classify_all(records, taxonomy)
    elapsed = time.perf_counter() - started
    OUTPUT.mkdir(exist_ok=True)
    with open(OUTPUT / "records_classified.json", "w", encoding="utf-8") as fh:
        json.dump({"synthetic": True, "records": classified}, fh, ensure_ascii=False, indent=1, sort_keys=True)
    aggregate.write_csv(classified, OUTPUT / "model_by_persona_month.csv")
    summary = aggregate.write_markdown(classified, taxonomy, OUTPUT / "model_summary.md")
    evaluation_results = evaluate.run(DATA / "purchases.json", DATA / "gold.json", taxonomy,
                                      lambda r: classify.classify_record(r, taxonomy))
    with open(DATA / "public_reference.json", encoding="utf-8") as fh:
        public_reference = json.load(fh)
    from spend_lab import workbook
    xlsx_path = OUTPUT / "spend_model.xlsx"
    workbook.build(classified, summary, evaluation_results, taxonomy, public_reference, xlsx_path)
    _libreoffice_roundtrip(xlsx_path)
    per_record_ms = (elapsed / len(classified) * 1000) if classified else 0.0
    stats = {"records": len(classified), "classify_seconds": round(elapsed, 4), "ms_per_record": round(per_record_ms, 3)}
    with open(OUTPUT / "run_stats.json", "w", encoding="utf-8") as fh:
        json.dump(stats, fh, indent=1, sort_keys=True)
    print(f"classified={len(classified)} ms_per_record={per_record_ms:.3f}")
    return stats


def _libreoffice_roundtrip(xlsx_path):
    """Re-save the workbook through LibreOffice so it opens cleanly in
    Excel for the web (shared strings + cached values). Best effort."""
    try:
        subprocess.run(
            ["soffice", "--headless", "--calc", "--convert-to", "xlsx", "--outdir", str(OUTPUT), str(xlsx_path)],
            check=True, capture_output=True, timeout=120,
        )
    except Exception as exc:  # noqa: BLE001 - conversion is best effort
        print(f"libreoffice roundtrip skipped: {exc}", file=sys.stderr)


def cmd_docs(_args):
    import generate_docs
    written = generate_docs.generate()
    print("docs=" + ",".join(written))
    return {"docs": written}


COMMANDS = {"generate": cmd_generate, "evaluate": cmd_evaluate, "model": cmd_model, "docs": cmd_docs}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] == "all":
        cmd_generate([])
        cmd_evaluate([])
        cmd_model([])
        cmd_docs([])
        return 0
    command = argv[0]
    if command not in COMMANDS:
        print(__doc__)
        return 2
    COMMANDS[command](argv[1:])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
