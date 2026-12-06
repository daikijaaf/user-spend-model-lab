"""Rule-based classification of purchase records against the taxonomy.

The method follows the same discipline as the autonomous-baseline-agent
classifier: rules from data/taxonomy.json are evaluated in ascending
priority order and the first match wins. A rule matches on any single
keyword, or on a keyword group (every keyword in the group must appear,
which keeps generic words from classifying a record on their own).
Japanese keywords match as substrings; ASCII-only keywords match on word
boundaries. A record that matches no rule is returned as the axis
fallback (A0 / B0, unclassified). The classifier never guesses.

The classifier's only inputs are the record's item name and store name.
It never sees the generator's ground-truth labels.
"""

import json
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TAXONOMY_PATH = PROJECT_ROOT / "data" / "taxonomy.json"


def load_taxonomy(path=TAXONOMY_PATH):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _matches(keyword, haystack):
    if keyword.isascii():
        return re.search(r"\b" + re.escape(keyword.lower()) + r"\b", haystack) is not None
    return keyword in haystack


def _classify_axis(record, categories, fallback):
    haystack = (record.get("item", "") + " " + record.get("store", "")).lower()
    for category in sorted(categories, key=lambda c: c["priority"]):
        if category["id"] == fallback:
            continue
        for keyword in category.get("keywords", []):
            if _matches(keyword.lower(), haystack):
                return category["id"]
        for group in category.get("keyword_groups", []):
            if all(_matches(keyword.lower(), haystack) for keyword in group):
                return category["id"]
    return fallback


def classify_record(record, taxonomy):
    """Return {'axis_a': ..., 'axis_b': ...} for one purchase record."""
    return {
        "axis_a": _classify_axis(record, taxonomy["axis_a_categories"], taxonomy["axes"]["axis_a"]["fallback"]),
        "axis_b": _classify_axis(record, taxonomy["axis_b_categories"], taxonomy["axes"]["axis_b"]["fallback"]),
    }


def classify_all(records, taxonomy):
    """Classify every record; returns new dicts with axis_a / axis_b added."""
    out = []
    for record in records:
        merged = dict(record)
        merged.update(classify_record(record, taxonomy))
        out.append(merged)
    return out
