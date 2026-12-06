import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from spend_lab import classify  # noqa: E402

TAXONOMY = classify.load_taxonomy()

CASES = [
    # (item, store, expected A, expected B)
    ("スーパーで食材購入", "スーパー", "A1", "B1"),
    ("洗剤とティッシュをまとめ買い", "Amazon", "A2", "B2"),
    ("紙の書籍購入", "書店", "A3", "B1"),
    ("電子書籍購入", "電子書籍ストア(ブラウザ)", "A4", "B2"),
    ("ゲームアプリ課金(ガチャ)", "ゲームアプリ内", "A5", "B3"),
    ("レストランで夕食", "レストラン", "A6", "B5"),
    ("電車定期券(1か月)", "駅窓口", "A6", "B1"),
    ("電気料金", "電力会社(口座振替)", "A6", "B4"),
    ("日帰り温泉入浴", "温泉施設", "A7", "B5"),
    ("家族旅行の宿泊予約", "旅行予約サイト", "A7", "B2"),
    ("子ども英会話月謝", "英会話教室(口座振替)", "A8", "B4"),
    ("家賃", "賃貸契約(自動引落)", "A8", "B4"),
    ("ガソリンスタンドで給油", "ガソリンスタンド", "A2", "B1"),
    ("子ども歯科で診察", "歯科医院", "A6", "B5"),
]


class TestClassify(unittest.TestCase):
    def test_classification_cases(self):
        for item, store, expected_a, expected_b in CASES:
            result = classify.classify_record({"item": item, "store": store}, TAXONOMY)
            self.assertEqual(result["axis_a"], expected_a, item)
            self.assertEqual(result["axis_b"], expected_b, item)

    def test_classify_all_adds_axes(self):
        records = [{"item": "コンビニで弁当と飲料", "store": "コンビニ"}]
        out = classify.classify_all(records, TAXONOMY)
        self.assertEqual(out[0]["axis_a"], "A1")
        self.assertEqual(out[0]["axis_b"], "B1")
        self.assertNotIn("axis_a", records[0])  # inputs are not mutated


if __name__ == "__main__":
    unittest.main()
