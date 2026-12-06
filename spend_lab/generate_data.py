"""Synthetic monthly purchase records for three personas.

The records are SYNTHETIC. They are generated from the persona templates
below by a script with a fixed random seed, so re-running the generator
reproduces byte-identical data. They are not anyone's real purchases.

Each template carries the generator's ground-truth classification
(axis A and axis B). The ground truth is written only to the gold file
(data/gold.json, a sampled subset) and is never an input to the
classifier, which sees only the item name and store name.

One record = one purchase: date, persona, item name, store, amount in
yen, minutes spent on the purchase itself (searching, comparing,
travelling, procedures) and minutes spent using what was bought
(consumption time). Infrastructure bills (telecom, utilities) carry
zero consumption minutes by the taxonomy's axis C rule.
"""

import json
import random
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SEED = 20261206
MONTHS = ["2026-09", "2026-10", "2026-11"]

# Template fields:
#   item, store : the only fields the classifier may see
#   a, b        : generator ground truth (axis A / axis B ids)
#   amount      : (min, max) yen, inclusive
#   pmin, umin  : (min, max) minutes for purchase time / use time
#   count       : purchases per month, int or (min, max)
#   months      : optional subset of MONTHS (default: all)
T = lambda **kw: kw  # noqa: E731 - terse template literal helper

PERSONAS = {
    "P1": {
        "label": "20代単身",
        "templates": [
            T(item="家賃", store="賃貸契約(自動引落)", a="A8", b="B4", amount=(75000, 75000), pmin=(0, 0), umin=(0, 0), count=1),
            T(item="スマートフォン月額料金", store="携帯キャリア(自動引落)", a="A8", b="B4", amount=(4200, 4800), pmin=(0, 0), umin=(0, 0), count=1),
            T(item="光回線月額料金", store="プロバイダ(口座振替)", a="A8", b="B4", amount=(5200, 5200), pmin=(0, 0), umin=(0, 0), count=1),
            T(item="動画配信サブスクリプション", store="アプリストア自動更新", a="A8", b="B4", amount=(1190, 1190), pmin=(0, 0), umin=(600, 1200), count=1),
            T(item="音楽配信サブスクリプション", store="アプリストア自動更新", a="A8", b="B4", amount=(1080, 1080), pmin=(0, 0), umin=(900, 1500), count=1),
            T(item="スポーツジム月会費", store="スポーツジム(口座振替)", a="A8", b="B4", amount=(8800, 8800), pmin=(0, 0), umin=(480, 720), count=1),
            T(item="スーパーで食材購入", store="スーパー", a="A1", b="B1", amount=(2500, 5200), pmin=(30, 50), umin=(60, 120), count=4),
            T(item="コンビニで弁当と飲料", store="コンビニ", a="A1", b="B1", amount=(600, 1200), pmin=(5, 10), umin=(15, 30), count=4),
            T(item="パン屋で朝食パン", store="パン屋", a="A1", b="B1", amount=(400, 900), pmin=(5, 10), umin=(10, 20), count=2),
            T(item="レストランで夕食", store="レストラン", a="A6", b="B5", amount=(2500, 4500), pmin=(5, 15), umin=(60, 90), count=2),
            T(item="カフェでコーヒーとケーキ", store="カフェ", a="A6", b="B5", amount=(600, 950), pmin=(5, 10), umin=(30, 50), count=3),
            T(item="居酒屋で同僚と飲食", store="居酒屋", a="A6", b="B5", amount=(4000, 6000), pmin=(5, 10), umin=(90, 150), count=2),
            T(item="ドラッグストアで日用品", store="ドラッグストア", a="A2", b="B1", amount=(800, 2500), pmin=(10, 20), umin=(0, 0), count=2),
            T(item="洗剤とティッシュをまとめ買い", store="Amazon", a="A2", b="B2", amount=(1800, 3200), pmin=(5, 15), umin=(0, 0), count=1),
            T(item="ゲームアプリ課金(ガチャ)", store="ゲームアプリ内", a="A5", b="B3", amount=(1000, 5000), pmin=(1, 3), umin=(120, 300), count=2),
            T(item="電子書籍購入", store="電子書籍ストア(ブラウザ)", a="A4", b="B2", amount=(800, 1600), pmin=(5, 10), umin=(90, 180), count=1),
            T(item="映画チケット", store="映画予約サイト", a="A7", b="B2", amount=(1900, 1900), pmin=(5, 10), umin=(120, 140), count=1),
            T(item="ライブチケット", store="チケット予約サイト", a="A7", b="B2", amount=(8000, 9500), pmin=(10, 20), umin=(150, 180), count=1, months=["2026-10"]),
            T(item="美容室でカット", store="美容室", a="A6", b="B5", amount=(5500, 6500), pmin=(5, 10), umin=(50, 70), count=1),
            T(item="電車定期券(1か月)", store="駅窓口", a="A6", b="B1", amount=(11800, 11800), pmin=(5, 15), umin=(0, 0), count=1),
            T(item="クリーニング(スーツ)", store="クリーニング店", a="A6", b="B5", amount=(1200, 1800), pmin=(5, 10), umin=(0, 0), count=1),
            T(item="電気料金", store="電力会社(口座振替)", a="A6", b="B4", amount=(4800, 6200), pmin=(0, 0), umin=(0, 0), count=1),
            T(item="ガス料金", store="ガス会社(口座振替)", a="A6", b="B4", amount=(2600, 3400), pmin=(0, 0), umin=(0, 0), count=1),
            T(item="衣類(シャツとパンツ)", store="衣料品ECサイト", a="A3", b="B2", amount=(4000, 9000), pmin=(10, 25), umin=(0, 0), count=1),
            T(item="ギフトカード購入", store="コンビニ", a="A4", b="B1", amount=(3000, 5000), pmin=(5, 5), umin=(0, 0), count=1, months=["2026-11"]),
        ],
    },
    "P2": {
        "label": "30代から40代の子育て世帯",
        "templates": [
            T(item="家賃", store="賃貸契約(自動引落)", a="A8", b="B4", amount=(98000, 98000), pmin=(0, 0), umin=(0, 0), count=1),
            T(item="スマートフォン月額料金", store="携帯キャリア(自動引落)", a="A8", b="B4", amount=(4200, 4800), pmin=(0, 0), umin=(0, 0), count=2),
            T(item="光回線月額料金", store="プロバイダ(口座振替)", a="A8", b="B4", amount=(5200, 5200), pmin=(0, 0), umin=(0, 0), count=1),
            T(item="動画配信サブスクリプション", store="アプリストア自動更新", a="A8", b="B4", amount=(1190, 1190), pmin=(0, 0), umin=(600, 900), count=1),
            T(item="子ども英会話月謝", store="英会話教室(口座振替)", a="A8", b="B4", amount=(11000, 13000), pmin=(0, 0), umin=(240, 360), count=1),
            T(item="スーパーで食材購入", store="スーパー", a="A1", b="B1", amount=(6000, 12000), pmin=(40, 60), umin=(90, 150), count=5),
            T(item="ネットスーパーで食材購入", store="ネットスーパー", a="A1", b="B2", amount=(5000, 9000), pmin=(10, 20), umin=(90, 150), count=1),
            T(item="コンビニで弁当と飲料", store="コンビニ", a="A1", b="B1", amount=(700, 1300), pmin=(5, 10), umin=(15, 30), count=3),
            T(item="パン屋で朝食パン", store="パン屋", a="A1", b="B1", amount=(500, 1100), pmin=(5, 10), umin=(10, 20), count=2),
            T(item="惣菜と野菜の購入", store="スーパー", a="A1", b="B1", amount=(1500, 3000), pmin=(15, 25), umin=(30, 60), count=2),
            T(item="ファミリーレストランで夕食", store="ファミリーレストラン", a="A6", b="B5", amount=(3800, 6000), pmin=(5, 10), umin=(60, 90), count=2),
            T(item="カフェでコーヒー", store="カフェ", a="A6", b="B5", amount=(500, 800), pmin=(5, 10), umin=(20, 40), count=1),
            T(item="ドラッグストアで日用品とおむつ", store="ドラッグストア", a="A2", b="B1", amount=(2000, 4500), pmin=(10, 20), umin=(0, 0), count=2),
            T(item="洗剤とティッシュをまとめ買い", store="Amazon", a="A2", b="B2", amount=(2000, 3800), pmin=(5, 15), umin=(0, 0), count=1),
            T(item="教育アプリ内コンテンツ購入", store="学習アプリ内", a="A5", b="B3", amount=(980, 1980), pmin=(3, 8), umin=(120, 240), count=1),
            T(item="電子書籍購入", store="電子書籍ストア(ブラウザ)", a="A4", b="B2", amount=(900, 1500), pmin=(5, 10), umin=(60, 120), count=1),
            T(item="テーマパーク入場券", store="チケット予約サイト", a="A7", b="B2", amount=(21000, 26000), pmin=(15, 30), umin=(420, 540), count=1, months=["2026-10"]),
            T(item="映画チケット", store="映画予約サイト", a="A7", b="B2", amount=(3800, 3800), pmin=(5, 10), umin=(120, 140), count=1),
            T(item="家族旅行の宿泊予約", store="旅行予約サイト", a="A7", b="B2", amount=(52000, 68000), pmin=(30, 60), umin=(2400, 2880), count=1, months=["2026-11"]),
            T(item="美容室でカット", store="美容室", a="A6", b="B5", amount=(5500, 7000), pmin=(5, 10), umin=(50, 70), count=1),
            T(item="子ども歯科で診察", store="歯科医院", a="A6", b="B5", amount=(800, 2000), pmin=(10, 20), umin=(30, 45), count=1),
            T(item="クリーニング(制服とスーツ)", store="クリーニング店", a="A6", b="B5", amount=(1500, 2500), pmin=(5, 10), umin=(0, 0), count=1),
            T(item="ガソリンスタンドで給油", store="ガソリンスタンド", a="A2", b="B1", amount=(5500, 8000), pmin=(5, 10), umin=(0, 0), count=2),
            T(item="駐車場料金", store="コインパーキング", a="A6", b="B1", amount=(600, 1500), pmin=(2, 5), umin=(0, 0), count=2),
            T(item="電気料金", store="電力会社(口座振替)", a="A6", b="B4", amount=(8200, 10200), pmin=(0, 0), umin=(0, 0), count=1),
            T(item="ガス料金", store="ガス会社(口座振替)", a="A6", b="B4", amount=(5200, 6800), pmin=(0, 0), umin=(0, 0), count=1),
            T(item="子ども服購入", store="衣料品店", a="A3", b="B1", amount=(3000, 6500), pmin=(15, 30), umin=(0, 0), count=2),
        ],
    },
    "P3": {
        "label": "60代夫婦",
        "templates": [
            T(item="新聞定期購読", store="新聞販売店(口座振替)", a="A8", b="B4", amount=(4400, 4400), pmin=(0, 0), umin=(900, 1500), count=1),
            T(item="スマートフォン月額料金", store="携帯キャリア(自動引落)", a="A8", b="B4", amount=(2800, 3200), pmin=(0, 0), umin=(0, 0), count=2),
            T(item="光回線月額料金", store="プロバイダ(口座振替)", a="A8", b="B4", amount=(5200, 5200), pmin=(0, 0), umin=(0, 0), count=1),
            T(item="動画配信サブスクリプション", store="アプリストア自動更新", a="A8", b="B4", amount=(990, 990), pmin=(0, 0), umin=(900, 1500), count=1),
            T(item="スーパーで食材購入", store="スーパー", a="A1", b="B1", amount=(3000, 6200), pmin=(35, 55), umin=(90, 150), count=5),
            T(item="惣菜と野菜の購入", store="スーパー", a="A1", b="B1", amount=(1200, 2600), pmin=(15, 25), umin=(30, 60), count=3),
            T(item="パン屋で朝食パン", store="パン屋", a="A1", b="B1", amount=(400, 900), pmin=(5, 10), umin=(10, 20), count=2),
            T(item="ネットスーパーで食材購入", store="ネットスーパー", a="A1", b="B2", amount=(3500, 6000), pmin=(10, 20), umin=(90, 150), count=1),
            T(item="レストランで昼食", store="レストラン", a="A6", b="B5", amount=(2400, 4200), pmin=(5, 10), umin=(60, 90), count=2),
            T(item="カフェでお茶", store="カフェ", a="A6", b="B5", amount=(800, 1400), pmin=(5, 10), umin=(40, 60), count=1),
            T(item="ドラッグストアで日用品", store="ドラッグストア", a="A2", b="B1", amount=(900, 2600), pmin=(10, 20), umin=(0, 0), count=2),
            T(item="洗剤とティッシュをまとめ買い", store="楽天市場", a="A2", b="B2", amount=(1800, 3000), pmin=(5, 15), umin=(0, 0), count=1),
            T(item="病院で診察と薬", store="病院と薬局", a="A6", b="B5", amount=(1500, 3200), pmin=(30, 60), umin=(30, 60), count=2),
            T(item="歯科で診察", store="歯科医院", a="A6", b="B5", amount=(1200, 2800), pmin=(10, 20), umin=(30, 45), count=1),
            T(item="理容室で散髪", store="理容室", a="A6", b="B5", amount=(2200, 2600), pmin=(5, 10), umin=(30, 45), count=1),
            T(item="日帰り温泉入浴", store="温泉施設", a="A7", b="B5", amount=(2400, 3600), pmin=(10, 20), umin=(150, 210), count=1),
            T(item="国内旅行の宿泊予約", store="旅行予約サイト", a="A7", b="B2", amount=(68000, 88000), pmin=(40, 80), umin=(2400, 2880), count=1, months=["2026-10"]),
            T(item="映画チケット(シニア割引)", store="映画予約サイト", a="A7", b="B2", amount=(2200, 2200), pmin=(5, 10), umin=(120, 140), count=1),
            T(item="電子書籍購入", store="電子書籍ストア(ブラウザ)", a="A4", b="B2", amount=(700, 1300), pmin=(5, 10), umin=(90, 180), count=1),
            T(item="紙の書籍購入", store="書店", a="A3", b="B1", amount=(1200, 2200), pmin=(10, 20), umin=(120, 240), count=1),
            T(item="ガソリンスタンドで給油", store="ガソリンスタンド", a="A2", b="B1", amount=(4500, 7000), pmin=(5, 10), umin=(0, 0), count=2),
            T(item="クリーニング(礼服)", store="クリーニング店", a="A6", b="B5", amount=(1500, 2400), pmin=(5, 10), umin=(0, 0), count=1),
            T(item="電気料金", store="電力会社(口座振替)", a="A6", b="B4", amount=(7200, 9200), pmin=(0, 0), umin=(0, 0), count=1),
            T(item="ガス料金", store="ガス会社(口座振替)", a="A6", b="B4", amount=(4200, 5800), pmin=(0, 0), umin=(0, 0), count=1),
            T(item="衣類(セーター)", store="百貨店", a="A3", b="B1", amount=(6000, 12000), pmin=(20, 40), umin=(0, 0), count=1),
        ],
    },
}


def _draw(rng, span):
    lo, hi = span
    if lo == hi:
        return lo
    return rng.randint(lo, hi)


def generate_records(seed=SEED):
    """Generate the full synthetic dataset deterministically.

    Returns (records, truth) where records carry only the fields a real
    purchase log would carry, and truth maps record id -> (axis_a, axis_b)
    as assigned by the templates. The classifier never receives truth.
    """
    rng = random.Random(seed)
    records = []
    truth = {}
    for persona_id in sorted(PERSONAS):
        persona = PERSONAS[persona_id]
        counters = {}
        for month in MONTHS:
            for template in persona["templates"]:
                if month not in template.get("months", MONTHS):
                    continue
                count = template["count"]
                n = count if isinstance(count, int) else _draw(rng, count)
                for _ in range(n):
                    counters[month] = counters.get(month, 0) + 1
                    record_id = f"{persona_id}-{month.replace('-', '')}-{counters[month]:03d}"
                    day = rng.randint(1, 28)
                    record = {
                        "id": record_id,
                        "date": f"{month}-{day:02d}",
                        "persona": persona_id,
                        "persona_label": persona["label"],
                        "item": template["item"],
                        "store": template["store"],
                        "amount_yen": _draw(rng, template["amount"]),
                        "purchase_minutes": _draw(rng, template["pmin"]),
                        "use_minutes": _draw(rng, template["umin"]),
                        "synthetic": True,
                    }
                    records.append(record)
                    truth[record_id] = (template["a"], template["b"])
    records.sort(key=lambda r: r["id"])
    return records, truth


def select_gold(records, truth, size=60):
    """Deterministic gold sample: every k-th record of the sorted set.

    The gold labels are the generator's template labels (the pre-labels);
    they are not human-confirmed. See data/LABELING.md.
    """
    step = max(1, len(records) // size)
    picked = records[2::step][:size]
    gold = []
    for record in picked:
        axis_a, axis_b = truth[record["id"]]
        gold.append({
            "record_id": record["id"],
            "item": record["item"],
            "store": record["store"],
            "gold_axis_a": axis_a,
            "gold_axis_b": axis_b,
            "label_source": "generator template (pre-label, not human-confirmed)",
        })
    return gold


def main(out_dir=None):
    out_dir = Path(out_dir) if out_dir else PROJECT_ROOT / "data"
    records, truth = generate_records()
    gold = select_gold(records, truth)
    with open(out_dir / "purchases.json", "w", encoding="utf-8") as fh:
        json.dump({"synthetic": True, "seed": SEED, "records": records}, fh, ensure_ascii=False, indent=1, sort_keys=True)
    with open(out_dir / "gold.json", "w", encoding="utf-8") as fh:
        json.dump({"synthetic": True, "note": "Gold labels are generator template labels used as pre-labels; they are not human-confirmed. See LABELING.md.", "gold": gold}, fh, ensure_ascii=False, indent=1, sort_keys=True)
    return len(records), len(gold)


if __name__ == "__main__":
    n, g = main()
    print(f"generated {n} records, {g} gold")
