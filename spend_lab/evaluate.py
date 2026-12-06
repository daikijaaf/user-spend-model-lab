"""Gold evaluation of the classifier (the C11 loop's measurement step).

The gold set (data/gold.json) holds 60 sampled records whose labels come
from the generator's templates. Those labels are pre-labels: they were
assigned when the synthetic data was generated and have NOT been
confirmed by a human. The evaluation therefore measures how well the
rule-based classifier reproduces the taxonomy's own template labels,
which is a consistency measure, not a human-judged accuracy. This
limitation is stated wherever the numbers are published.

Metrics: accuracy for axis A, for axis B, and for both axes together,
plus the list of disagreements (the failure cases the loop works on).
"""

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def evaluate(records_by_id, gold, classify_fn):
    results = {"gold_size": len(gold), "axis_a_correct": 0, "axis_b_correct": 0, "both_correct": 0, "disagreements": []}
    for entry in gold:
        record = records_by_id[entry["record_id"]]
        predicted = classify_fn(record)
        ok_a = predicted["axis_a"] == entry["gold_axis_a"]
        ok_b = predicted["axis_b"] == entry["gold_axis_b"]
        results["axis_a_correct"] += int(ok_a)
        results["axis_b_correct"] += int(ok_b)
        results["both_correct"] += int(ok_a and ok_b)
        if not (ok_a and ok_b):
            results["disagreements"].append({
                "record_id": entry["record_id"],
                "item": record["item"],
                "store": record["store"],
                "gold": {"axis_a": entry["gold_axis_a"], "axis_b": entry["gold_axis_b"]},
                "predicted": predicted,
            })
    n = len(gold) or 1
    results["axis_a_accuracy"] = round(results["axis_a_correct"] / n, 4)
    results["axis_b_accuracy"] = round(results["axis_b_correct"] / n, 4)
    results["both_accuracy"] = round(results["both_correct"] / n, 4)
    results["label_caveat"] = "Gold labels are generator template labels (pre-labels), not human-confirmed. Accuracy is classifier/template consistency."
    return results


def run(records_path, gold_path, taxonomy, classify_fn, out_path=None):
    with open(records_path, encoding="utf-8") as fh:
        records = json.load(fh)["records"]
    with open(gold_path, encoding="utf-8") as fh:
        gold = json.load(fh)["gold"]
    results = evaluate({r["id"]: r for r in records}, gold, classify_fn)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(results, fh, ensure_ascii=False, indent=1, sort_keys=True)
    return results
