"""Descriptive frequencies of confirmed experiments, never proof statuses."""
from collections import Counter, defaultdict

from .ledger import OUTCOMES, CLASSES


def counts(counter):
    total = sum(counter.values())
    return {"total": total, **{key: counter[key] for key in OUTCOMES},
            "rate": counter["matched"] / total if total else None}


def summarize(records):
    theorems = defaultdict(Counter)
    conditions = defaultdict(Counter)
    discrepancies = []
    classes = Counter()
    excluded = 0
    for row in records:
        if row["is_example"]:
            excluded += 1
            continue
        theorem, outcome = row["theorem"], row["outcome"]
        theorems[theorem][outcome] += 1
        for key, answer in row["conditions"].items():
            conditions[theorem, key, answer][outcome] += 1
        if outcome == "mismatched":
            classes[row["discrepancy_class"]] += 1
        if outcome == "mismatched" or row["difference"]:
            discrepancies.append(row)
    return {
        "theorems": {key: counts(c) for key, c in theorems.items()},
        "conditions": {key: counts(c) for key, c in conditions.items()},
        "classes": {key: classes[key] for key in (*CLASSES, None)},
        "differences": discrepancies,
        "excluded": excluded,
    }
