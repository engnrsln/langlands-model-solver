from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from experiments.ledger import read, save, trial, validate


def sample(**changes):
    fields = dict(theorem="T", template="free", inputs={"n": 7}, conditions={"good": None},
                  prediction={"x": 2}, observation={"x": 3}, outcome="mismatched",
                  difference={"delta": 1}, method="manual")
    return trial(**dict(fields, **changes))


class LedgerTests(unittest.TestCase):
    def test_schema(self):
        for bad in (dict(outcome="proven"), dict(outcome="verified"), dict(conditions={"x": 1}),
                    dict(discrepancy_class="proven"), dict(is_example=1),
                    dict(outcome="matched", discrepancy_class="measurement_error"),
                    dict(inputs={"a": float("nan")})):
            with self.assertRaises(ValueError):
                sample(**bad)
        with self.assertRaises(ValueError):
            validate(dict(sample(), model_outcome="matched"))

    def test_commit_and_recovery(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "records.db"
            a = sample(discrepancy_class="missing_condition")
            with self.assertRaises(ValueError):
                save(a, confirmed=False, path=path)
            self.assertEqual(read(path), ([], 0))
            save(a, confirmed=True, path=path)
            with self.assertRaises(sqlite3.IntegrityError):
                save(a, confirmed=True, path=path)
            with sqlite3.connect(path) as db:
                db.execute("INSERT INTO trials VALUES ('broken', '{')")
                db.execute("INSERT INTO trials VALUES ('bad', '[]')")
            db.close()
            b = sample(is_example=True)
            save(b, confirmed=True, path=path)
            self.assertEqual(read(path), ([a, b], 2))
            self.assertIn("kanıtlamaz", a["notice"])
