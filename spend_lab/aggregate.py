"""Monthly spend model: where does the money and the time go?

Aggregates classified purchase records per persona and month into the
monthly model tables that answer the project's question:

- money allocation: amount and share by axis A category and by axis B
  channel, per persona per month and per persona over the whole period
  (monthly averages);
- time allocation: purchase minutes (searching, comparing, travelling)
  and use minutes (consuming what was bought), total and by axis A
  category.

Outputs CSV (long format), a Markdown summary, and (via workbook.py) an
xlsx workbook. All outputs are deterministic for a given input file.
"""

import csv
import json
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _new_bucket():
    return {"count": 0, "amount_yen": 0, "purchase_minutes": 0, "use_minutes": 0}


def aggregate(records):
    """Aggregate classified records into nested buckets.

    Returns a dict keyed by (persona, month) plus ('ALL' months handled
    by the caller through monthly averages). Buckets: total, by_axis_a,
    by_axis_b.
    """
    result = {}
    for record in records:
        key = (record["persona"], record["date"][:7])
        if key not in result:
            result[key] = {"total": _new_bucket(), "by_axis_a": defaultdict(_new_bucket), "by_axis_b": defaultdict(_new_bucket)}
        cell = result[key]
        for bucket in (cell["total"], cell["by_axis_a"][record["axis_a"]], cell["by_axis_b"][record["axis_b"]]):
            bucket["count"] += 1
            bucket["amount_yen"] += record["amount_yen"]
            bucket["purchase_minutes"] += record["purchase_minutes"]
            bucket["use_minutes"] += record["use_minutes"]
    return result


def monthly_average(records):
    """Per-persona monthly averages across the months present."""
    per_month = aggregate(records)
    personas = {}
    for (persona, month), cell in sorted(per_month.items()):
        entry = personas.setdefault(persona, {"months": set(), "total": _new_bucket(), "by_axis_a": defaultdict(_new_bucket), "by_axis_b": defaultdict(_new_bucket)})
        entry["months"].add(month)
        for source, target in ((cell["total"], entry["total"]),):
            for field in target:
                target[field] += source[field]
        for axis in ("by_axis_a", "by_axis_b"):
            for category, bucket in cell[axis].items():
                for field in bucket:
                    entry[axis][category][field] += bucket[field]
    summary = {}
    for persona, entry in personas.items():
        n_months = len(entry["months"])
        def avg(bucket):
            return {
                "count_per_month": round(bucket["count"] / n_months, 2),
                "amount_yen_per_month": round(bucket["amount_yen"] / n_months, 1),
                "purchase_minutes_per_month": round(bucket["purchase_minutes"] / n_months, 1),
                "use_minutes_per_month": round(bucket["use_minutes"] / n_months, 1),
                "amount_share": (bucket["amount_yen"] / entry["total"]["amount_yen"]) if entry["total"]["amount_yen"] else 0.0,
            }
        summary[persona] = {
            "months": sorted(entry["months"]),
            "total": avg(entry["total"]),
            "by_axis_a": {k: avg(v) for k, v in sorted(entry["by_axis_a"].items())},
            "by_axis_b": {k: avg(v) for k, v in sorted(entry["by_axis_b"].items())},
        }
    return summary


def write_csv(records, path):
    per_month = aggregate(records)
    rows = []
    for (persona, month), cell in sorted(per_month.items()):
        total_amount = cell["total"]["amount_yen"] or 1
        for axis, key in (("A", "by_axis_a"), ("B", "by_axis_b")):
            for category, bucket in sorted(cell[key].items()):
                rows.append({
                    "persona": persona, "month": month, "axis": axis, "category": category,
                    "count": bucket["count"], "amount_yen": bucket["amount_yen"],
                    "amount_share": round(bucket["amount_yen"] / total_amount, 4),
                    "purchase_minutes": bucket["purchase_minutes"], "use_minutes": bucket["use_minutes"],
                })
        rows.append({
            "persona": persona, "month": month, "axis": "ALL", "category": "TOTAL",
            "count": cell["total"]["count"], "amount_yen": cell["total"]["amount_yen"],
            "amount_share": 1.0, "purchase_minutes": cell["total"]["purchase_minutes"],
            "use_minutes": cell["total"]["use_minutes"],
        })
    with open(path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return rows


def _yen(value):
    return f"{value:,.0f}"


def write_markdown(records, taxonomy, path):
    summary = monthly_average(records)
    names_a = {c["id"]: c["name"] for c in taxonomy["axis_a_categories"]}
    names_b = {c["id"]: c["name"] for c in taxonomy["axis_b_categories"]}
    labels = {}
    for record in records:
        labels[record["persona"]] = record["persona_label"]
    lines = [
        "# 月次モデル表: 人物像ごとのお金と時間の配分",
        "",
        "合成サンプルデータ(実在の購買記録ではない)に対する分類と集計の結果。",
        "金額と時間は、対象期間(3か月)の月平均。割合は金額ベース。",
        "",
    ]
    for persona in sorted(summary):
        cell = summary[persona]
        lines += [
            f"## {persona}: {labels.get(persona, '')}",
            "",
            f"- 月平均の購買: {cell['total']['count_per_month']:.1f} 件 / {_yen(cell['total']['amount_yen_per_month'])} 円",
            f"- 月平均の時間: 購買時間 {cell['total']['purchase_minutes_per_month']:.0f} 分 / 消費時間 {cell['total']['use_minutes_per_month']:.0f} 分",
            "",
            "### お金の配分(軸A: 買うもの)",
            "",
            "| 分類 | 名称 | 件数/月 | 金額/月(円) | 割合 |",
            "|---|---|---:|---:|---:|",
        ]
        for category, bucket in sorted(cell["by_axis_a"].items(), key=lambda kv: -kv[1]["amount_yen_per_month"]):
            lines.append(f"| {category} | {names_a.get(category, '')} | {bucket['count_per_month']:.1f} | {_yen(bucket['amount_yen_per_month'])} | {bucket['amount_share'] * 100:.1f}% |")
        lines += ["", "### お金の行き先(軸B: 場所と経路)", "", "| 分類 | 名称 | 件数/月 | 金額/月(円) | 割合 |", "|---|---|---:|---:|---:|"]
        for category, bucket in sorted(cell["by_axis_b"].items(), key=lambda kv: -kv[1]["amount_yen_per_month"]):
            lines.append(f"| {category} | {names_b.get(category, '')} | {bucket['count_per_month']:.1f} | {_yen(bucket['amount_yen_per_month'])} | {bucket['amount_share'] * 100:.1f}% |")
        lines += ["", "### 時間の配分(軸C: 分類別の購買時間と消費時間)", "", "| 分類 | 名称 | 購買時間/月(分) | 消費時間/月(分) |", "|---|---|---:|---:|"]
        for category, bucket in sorted(cell["by_axis_a"].items(), key=lambda kv: -kv[1]["use_minutes_per_month"]):
            lines.append(f"| {category} | {names_a.get(category, '')} | {bucket['purchase_minutes_per_month']:.0f} | {bucket['use_minutes_per_month']:.0f} |")
        lines.append("")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return summary


def load_records(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)["records"]
