import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from spend_lab import classify, evaluate, generate_data  # noqa: E402

TAXONOMY = classify.load_taxonomy()


class TestEvaluate(unittest.TestCase):
    def test_generation_is_deterministic(self):
        records1, truth1 = generate_data.generate_records()
        records2, truth2 = generate_data.generate_records()
        self.assertEqual(records1, records2)
        self.assertEqual(truth1, truth2)

    def test_dataset_shape(self):
        records, _ = generate_data.generate_records()
        self.assertTrue(290 <= len(records) <= 360, len(records))
        self.assertEqual({r["persona"] for r in records}, {"P1", "P2", "P3"})
        self.assertEqual({r["date"][:7] for r in records}, {"2026-09", "2026-10", "2026-11"})
        for record in records:
            self.assertIs(record["synthetic"], True)
            self.assertGreater(record["amount_yen"], 0)
            self.assertGreaterEqual(record["purchase_minutes"], 0)
            self.assertGreaterEqual(record["use_minutes"], 0)

    def test_gold_size_and_determinism(self):
        records, truth = generate_data.generate_records()
        gold1 = generate_data.select_gold(records, truth)
        gold2 = generate_data.select_gold(records, truth)
        self.assertEqual(len(gold1), 60)
        self.assertEqual(gold1, gold2)

    def test_evaluation_reports_disagreements(self):
        records, truth = generate_data.generate_records()
        gold = generate_data.select_gold(records, truth)
        results = evaluate.evaluate(
            {r["id"]: r for r in records}, gold,
            lambda r: classify.classify_record(r, TAXONOMY),
        )
        self.assertEqual(results["gold_size"], 60)
        self.assertEqual(results["both_correct"] + len(results["disagreements"]), 60)
        self.assertTrue(0.0 <= results["both_accuracy"] <= 1.0)
        self.assertIn("not human-confirmed", results["label_caveat"])


if __name__ == "__main__":
    unittest.main()
