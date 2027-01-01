"""Independent expected results for the planned general importer, not a product test."""
import csv
from fractions import Fraction
from pathlib import Path
from statistics import mean, median
import unittest


class ReferenceTable(unittest.TestCase):
    def test_reviewed_time_conversion(self):
        path = Path(__file__).resolve().parents[1] / "examples/measurement-reference.csv"
        with path.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual({r["source"] for r in rows}, {"synthetic"})
        self.assertEqual([r["id"] for r in rows if not r["value"]], ["03"])
        self.assertEqual([r["id"] for r in rows if r["unit"] not in ("s", "ms")], ["06"])
        # Only after approving exclusion of 03 and 06 and conversion to milliseconds.
        factors = {"s": 1000, "ms": 1}
        groups = {"A": [], "B": []}
        for r in rows:
            if r["id"] not in ("03", "06"):
                groups[r["group"]].append(Fraction(r["value"]) * factors[r["unit"]])
        values = groups["A"] + groups["B"]
        self.assertEqual((len(values), mean(values), median(values)), (4, 275, 250))
        self.assertEqual(mean(groups["B"]) - mean(groups["A"]), 250)
