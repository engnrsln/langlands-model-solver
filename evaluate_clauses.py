"""Compare Results lookup with externally generated, source-level labels only."""
import csv
import hashlib
import io
import json
from pathlib import Path

from clause_index import lookup

CSV_DIGEST = "1c66b7d87ae466b8d5802296242de64495afa1c42d43129cc0328582d527794a"


def score(rows, source_only=False):
    total = returned = top_correct = exact = 0
    missed = []
    for row in rows:
        query = row["clause"]
        expected = set(row["used_by_Results_theorems"].split(";"))
        names = [r["name"] for r in lookup(query, source_only=source_only)]
        total += 1
        returned += bool(names)
        top_correct += bool(names and names[0] in expected)
        exact += set(names) == expected
        if not names or names[0] not in expected:
            missed.append(query)
    return dict(queries=total, returned=returned, correct_first=top_correct,
                top_precision=top_correct / returned if returned else None,
                exact_sets=exact, missed=missed)


def evaluate(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CSV_DIGEST:
        raise ValueError("Expected the pinned external CSV with original line endings")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf8"))))
    return {"source_only": score(rows, True), "with_export": score(rows)}


if __name__ == "__main__":
    import sys
    print(json.dumps(evaluate(Path(sys.argv[1])), indent=2))
