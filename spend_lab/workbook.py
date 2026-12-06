"""Build the xlsx workbook for the monthly spend model.

Uses openpyxl. Per the workspace rule for xlsx deliverables, the CLI
passes the produced file through LibreOffice headless conversion before
it is treated as final, so Excel for the web can open and save it.

Sheets (also listed in the README):
  Summary            per-persona monthly totals (money and time)
  Money_By_Category  monthly-average money allocation by axis A
  Time_By_Category   monthly-average purchase/use minutes by axis A
  Channel_Share      monthly-average money allocation by axis B
  Records_Classified every classified record
  Evaluation         gold evaluation results and disagreements
  Public_Reference   the published statistics skeleton (with sources)
"""

import json
from pathlib import Path

from openpyxl import Workbook

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def build(records, summary, evaluation, taxonomy, public_reference, out_path):
    names_a = {c["id"]: c["name"] for c in taxonomy["axis_a_categories"]}
    names_b = {c["id"]: c["name"] for c in taxonomy["axis_b_categories"]}
    labels = {r["persona"]: r["persona_label"] for r in records}
    wb = Workbook()

    ws = wb.active
    ws.title = "Summary"
    ws.append(["persona", "persona_label", "months", "records_per_month", "amount_yen_per_month", "purchase_minutes_per_month", "use_minutes_per_month"])
    for persona in sorted(summary):
        cell = summary[persona]
        ws.append([persona, labels.get(persona, ""), ",".join(cell["months"]), cell["total"]["count_per_month"], cell["total"]["amount_yen_per_month"], cell["total"]["purchase_minutes_per_month"], cell["total"]["use_minutes_per_month"]])

    ws = wb.create_sheet("Money_By_Category")
    ws.append(["persona", "axis_a", "category_name", "records_per_month", "amount_yen_per_month", "amount_share_pct"])
    for persona in sorted(summary):
        for category, bucket in sorted(summary[persona]["by_axis_a"].items(), key=lambda kv: -kv[1]["amount_yen_per_month"]):
            ws.append([persona, category, names_a.get(category, ""), bucket["count_per_month"], bucket["amount_yen_per_month"], round(bucket["amount_share"] * 100, 1)])

    ws = wb.create_sheet("Time_By_Category")
    ws.append(["persona", "axis_a", "category_name", "purchase_minutes_per_month", "use_minutes_per_month"])
    for persona in sorted(summary):
        for category, bucket in sorted(summary[persona]["by_axis_a"].items()):
            ws.append([persona, category, names_a.get(category, ""), bucket["purchase_minutes_per_month"], bucket["use_minutes_per_month"]])

    ws = wb.create_sheet("Channel_Share")
    ws.append(["persona", "axis_b", "channel_name", "records_per_month", "amount_yen_per_month", "amount_share_pct"])
    for persona in sorted(summary):
        for category, bucket in sorted(summary[persona]["by_axis_b"].items(), key=lambda kv: -kv[1]["amount_yen_per_month"]):
            ws.append([persona, category, names_b.get(category, ""), bucket["count_per_month"], bucket["amount_yen_per_month"], round(bucket["amount_share"] * 100, 1)])

    ws = wb.create_sheet("Records_Classified")
    ws.append(["id", "date", "persona", "item", "store", "amount_yen", "purchase_minutes", "use_minutes", "axis_a", "axis_b"])
    for record in records:
        ws.append([record["id"], record["date"], record["persona"], record["item"], record["store"], record["amount_yen"], record["purchase_minutes"], record["use_minutes"], record.get("axis_a", ""), record.get("axis_b", "")])

    ws = wb.create_sheet("Evaluation")
    ws.append(["metric", "value"])
    for key in ("gold_size", "axis_a_correct", "axis_b_correct", "both_correct", "axis_a_accuracy", "axis_b_accuracy", "both_accuracy", "label_caveat"):
        ws.append([key, evaluation.get(key, "")])
    ws.append([])
    ws.append(["disagreements", "record_id", "item", "gold_a", "gold_b", "predicted_a", "predicted_b"])
    for d in evaluation.get("disagreements", []):
        ws.append(["", d["record_id"], d["item"], d["gold"]["axis_a"], d["gold"]["axis_b"], d["predicted"]["axis_a"], d["predicted"]["axis_b"]])

    ws = wb.create_sheet("Public_Reference")
    ws.append(["household", "status", "period", "total_yen", "category", "amount_yen", "source"])
    for ref in public_reference["references"]:
        ws.append([ref["household"], ref["status"], ref["period"], ref.get("total_yen", ""), "(total)", ref.get("total_yen", ""), ref["source"]])
        for category, amount in sorted(ref.get("values_yen", {}).items()):
            ws.append([ref["household"], ref["status"], ref["period"], "", category, amount, ref["source"]])

    wb.save(out_path)
    return out_path
