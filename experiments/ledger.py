"""One JSON document per SQLite row. A transaction commits one confirmed trial."""
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
from uuid import UUID, uuid4

DEFAULT = Path.home() / ".langlands-solver" / "experiments.sqlite3"
OUTCOMES = ("matched", "mismatched", "inconclusive")
CLASSES = ("measurement_error", "missing_condition", "counterexample_candidate")
NOTE = "Bu istatistik teoremi kanıtlamaz; hangi senaryoda güvenilir olduğunu ölçer."
NOTICE = NOTE + " Tuttu ≠ kanıtlandı. A match is not a proof."
FIELDS = set("id created_at theorem template input conditions prediction observation outcome "
             "difference discrepancy_class method is_example notice".split())


def validate(row):
    if not isinstance(row, dict) or row.keys() != FIELDS or row["notice"] != NOTICE:
        raise ValueError("schema")
    for key in ("theorem", "method", "id", "created_at"):
        if not isinstance(row[key], str) or not row[key].strip():
            raise ValueError(key)
    UUID(row["id"])
    if datetime.fromisoformat(row["created_at"]).tzinfo is None:
        raise ValueError("created_at")
    if row["template"] not in ("A", "B", "C", "D", "E", "free"):
        raise ValueError("template")
    for key in ("input", "conditions", "prediction", "observation", "difference"):
        if not isinstance(row[key], dict):
            raise ValueError(key)
    if not row["prediction"] or not row["input"]:
        raise ValueError("input")
    for name, answer in row["conditions"].items():
        if not isinstance(name, str) or not name.strip() or (answer is not None and type(answer) is not bool):
            raise ValueError("conditions")
    if type(row["is_example"]) is not bool or row["outcome"] not in OUTCOMES:
        raise ValueError("outcome")
    if row["outcome"] != "inconclusive" and not row["observation"]:
        raise ValueError("observation")
    if row["discrepancy_class"] is not None and (
            row["outcome"] != "mismatched" or row["discrepancy_class"] not in CLASSES):
        raise ValueError("discrepancy_class")
    json.dumps(row, allow_nan=False)
    return row


def trial(*, theorem, template, inputs, conditions, prediction, observation,
          outcome, difference, method, is_example=False, discrepancy_class=None):
    return validate(dict(id=str(uuid4()), created_at=datetime.now(timezone.utc).isoformat(),
                         theorem=theorem.strip(), template=template, input=inputs,
                         conditions=conditions, prediction=prediction, observation=observation,
                         outcome=outcome, difference=difference, method=method.strip(),
                         is_example=is_example, discrepancy_class=discrepancy_class, notice=NOTICE))


def save(row, *, confirmed, path=DEFAULT):
    if confirmed is not True:
        raise ValueError("confirmation")
    payload = json.dumps(validate(row), ensure_ascii=False, allow_nan=False)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS trials (id TEXT PRIMARY KEY, payload TEXT NOT NULL)")
        db.execute("INSERT INTO trials VALUES (?,?)", (row["id"], payload))


def read(path=DEFAULT):
    """Return valid records and a count of damaged rows. Surface database errors."""
    if not Path(path).exists():
        return [], 0
    records, damaged = [], 0
    with closing(sqlite3.connect(path)) as db:
        for uid, raw in db.execute("SELECT id, CAST(payload AS BLOB) FROM trials ORDER BY rowid"):
            try:
                row = validate(json.loads(raw))
                if row["id"] != uid:
                    raise ValueError("id")
            except (ValueError, TypeError, RecursionError, OverflowError):
                damaged += 1
            else:
                records.append(row)
    return records, damaged
