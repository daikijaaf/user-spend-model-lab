import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from spend_lab import classify  # noqa: E402

TAXONOMY = classify.load_taxonomy()


def _record(item, store):
    return {"item": item, "store": store}


class TestTaxonomy(unittest.TestCase):
    def test_taxonomy_shape(self):
        self.assertEqual(len(TAXONOMY["axis_a_categories"]), 9)
        self.assertEqual(len(TAXONOMY["axis_b_categories"]), 6)
        ids_a = {c["id"] for c in TAXONOMY["axis_a_categories"]}
        self.assertEqual(ids_a, {"A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"})
        priorities = [c["priority"] for c in TAXONOMY["axis_a_categories"]]
        self.assertEqual(len(priorities), len(set(priorities)))

    def test_recurring_contract_wins_priority(self):
        # A video subscription is also digital content (A4); A8 must win.
        result = classify.classify_record(_record("動画配信サブスクリプション", "アプリストア自動更新"), TAXONOMY)
        self.assertEqual(result["axis_a"], "A8")
        # A monthly phone bill is also a service (A6); A8 must win.
        result = classify.classify_record(_record("スマートフォン月額料金", "携帯キャリア(自動引落)"), TAXONOMY)
        self.assertEqual(result["axis_a"], "A8")
        # A utility bill without a recurring marker stays a service.
        result = classify.classify_record(_record("電気料金", "電力会社(口座振替)"), TAXONOMY)
        self.assertEqual(result["axis_a"], "A6")

    def test_keyword_group_requires_all(self):
        # "音楽" alone must not classify as digital content; the group
        # needs both "音楽" and "ダウンロード".
        result = classify.classify_record(_record("音楽教室の発表会チケット", "チケット予約サイト"), TAXONOMY)
        self.assertEqual(result["axis_a"], "A7")  # via チケット, not A4
        result = classify.classify_record(_record("音楽ダウンロード購入", "音楽ストア(ブラウザ)"), TAXONOMY)
        self.assertEqual(result["axis_a"], "A4")

    def test_unclassified_fallback(self):
        result = classify.classify_record(_record("ギフトカード購入", "コンビニ"), TAXONOMY)
        self.assertEqual(result["axis_a"], "A0")  # no rule covers gift cards; never guess
        self.assertEqual(result["axis_b"], "B1")

    def test_classifier_sees_only_item_and_store(self):
        record = {"item": "ゲームアプリ課金(ガチャ)", "store": "ゲームアプリ内", "axis_a": "A1", "gold_axis_a": "A1"}
        result = classify.classify_record(record, TAXONOMY)
        self.assertEqual(result, {"axis_a": "A5", "axis_b": "B3"})


if __name__ == "__main__":
    unittest.main()
