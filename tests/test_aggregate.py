import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from spend_lab import aggregate, classify, generate_data  # noqa: E402

TAXONOMY = classify.load_taxonomy()


def _classified():
    records, _ = generate_data.generate_records()
    return classify.classify_all(records, TAXONOMY)


class TestAggregate(unittest.TestCase):
    def test_money_shares_sum_to_one(self):
        summary = aggregate.monthly_average(_classified())
        for persona, cell in summary.items():
            share_a = sum(b["amount_share"] for b in cell["by_axis_a"].values())
            share_b = sum(b["amount_share"] for b in cell["by_axis_b"].values())
            self.assertAlmostEqual(share_a, 1.0, places=6, msg=persona)
            self.assertAlmostEqual(share_b, 1.0, places=6, msg=persona)

    def test_time_kinds_kept_separate(self):
        records = _classified()
        summary = aggregate.monthly_average(records)
        for persona, cell in summary.items():
            self.assertEqual(len(cell["months"]), 3)
            got_purchase = sum(b["purchase_minutes_per_month"] for b in cell["by_axis_a"].values()) * 3
            got_use = sum(b["use_minutes_per_month"] for b in cell["by_axis_a"].values()) * 3
            persona_purchase = sum(r["purchase_minutes"] for r in records if r["persona"] == persona)
            persona_use = sum(r["use_minutes"] for r in records if r["persona"] == persona)
            self.assertAlmostEqual(got_purchase, persona_purchase, delta=1.0)
            self.assertAlmostEqual(got_use, persona_use, delta=1.0)

    def test_model_outputs_exist(self):
        records = _classified()
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "model.csv"
            rows = aggregate.write_csv(records, csv_path)
            self.assertTrue(csv_path.exists())
            self.assertGreater(len(rows), 0)
            md_path = Path(tmp) / "model.md"
            aggregate.write_markdown(records, TAXONOMY, md_path)
            text = md_path.read_text(encoding="utf-8")
            for persona in ("P1", "P2", "P3"):
                self.assertIn(persona, text)


if __name__ == "__main__":
    unittest.main()
