import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from spend_lab import aggregate, classify, evaluate, generate_data, workbook  # noqa: E402

TAXONOMY = classify.load_taxonomy()
PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXPECTED_SHEETS = {"Summary", "Money_By_Category", "Time_By_Category", "Channel_Share",
                   "Records_Classified", "Evaluation", "Public_Reference"}


def _run_pipeline(tmp):
    tmp = Path(tmp)
    generate_data.main(tmp)
    results = evaluate.run(tmp / "purchases.json", tmp / "gold.json", TAXONOMY,
                           lambda r: classify.classify_record(r, TAXONOMY), tmp / "evaluation.json")
    records = aggregate.load_records(tmp / "purchases.json")
    classified = classify.classify_all(records, TAXONOMY)
    aggregate.write_csv(classified, tmp / "model.csv")
    summary = aggregate.write_markdown(classified, TAXONOMY, tmp / "model.md")
    with open(PROJECT_ROOT / "data" / "public_reference.json", encoding="utf-8") as fh:
        public_reference = json.load(fh)
    workbook.build(classified, summary, results, TAXONOMY, public_reference, tmp / "spend_model.xlsx")
    return tmp


class TestReproducibility(unittest.TestCase):
    def test_pipeline_reproducible(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            _run_pipeline(a)
            _run_pipeline(b)
            for name in ("purchases.json", "gold.json", "evaluation.json", "model.csv", "model.md"):
                self.assertEqual((Path(a) / name).read_bytes(), (Path(b) / name).read_bytes(), name)

    def test_workbook_sheet_set(self):
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as tmp:
            _run_pipeline(tmp)
            wb = load_workbook(Path(tmp) / "spend_model.xlsx")
            self.assertEqual(set(wb.sheetnames), EXPECTED_SHEETS)


if __name__ == "__main__":
    unittest.main()
