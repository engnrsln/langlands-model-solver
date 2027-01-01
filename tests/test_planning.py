import csv
import json
from pathlib import Path
import unittest

from planning import parse, compare, balance

EXAMPLE = (Path(__file__).resolve().parents[1]/"examples/regions.csv").read_bytes()


class Planning(unittest.TestCase):
    def test_scenarios(self):
        data = parse(EXAMPLE)
        run = compare(data, 20, "M")
        self.assertEqual(run["frontier"], ["A", "B"])
        self.assertEqual(run["plans"]["D"]["dominated_by"], ["B"])
        self.assertFalse(run["plans"]["C"]["feasible"])
        self.assertEqual(run["plans"]["B"]["peak_cost"], 15)
        self.assertEqual(run["plans"]["B"]["worst_gap_share"], {"Power":0, "Water":15/105})
        self.assertEqual(run["details"][0]["regional_gaps"], {"R1":0,"R2":15})
        self.assertEqual(compare(data, 25, "M")["frontier"], ["A","B","C"])

    def test_import(self):
        rows = list(csv.DictReader(EXAMPLE.decode().splitlines()))
        self.assertEqual(parse(json.dumps(rows).encode())["rows"], parse(EXAMPLE)["rows"])
        for invalid in (rows[1:], rows + rows[:1], *([dict(rows[0], **change)] + rows[1:]
                for change in (dict(links="R3=5"), dict(unit="kWh"), dict(year="0"),
                               dict(source=""), dict(cost="-1"), dict(supply="NaN")))):
            with self.assertRaises(ValueError):
                parse(json.dumps(invalid).encode())

    def test_transit(self):
        rows = [dict(region="X", supply=10, demand=0, links={"Y":8}),
                dict(region="Y", supply=4, demand=4, links={"X":7,"Z":6}),
                dict(region="Z", supply=0, demand=10, links={})]
        self.assertEqual(balance(rows)["gap"], 4)
        rows[0]["links"] = {}
        self.assertEqual(balance(rows)["gap"], 10)

    def test_ties_and_budget(self):
        rows = list(csv.DictReader(EXAMPLE.decode().splitlines()))
        for r in rows:
            if r["plan"] in ("A","B"):
                r.update(cost="1", links="")
        data = parse(json.dumps(rows).encode())
        self.assertEqual(compare(data, 7, "M")["frontier"], [])
        self.assertEqual(compare(data, 8, "M")["frontier"], ["A", "B"])

    def test_independent_min_cut(self):
        import itertools
        import random
        rng = random.Random(9)
        for _ in range(500):
            n = rng.randint(2, 7)
            regions = [str(i) for i in range(n)]
            rows = [dict(region=k, supply=rng.randrange(20), demand=rng.randrange(20),
                         links={j: rng.randrange(10) for j in regions if k != j and rng.random() < .5})
                    for k in regions]

            def cut(side):
                total = 0
                for r in rows:
                    if r["region"] in side:
                        total += max(0, r["demand"] - r["supply"])
                        total += sum(v for j, v in r["links"].items() if j not in side)
                    else:
                        total += max(0, r["supply"] - r["demand"])
                return total

            capacity = min(cut(set(s)) for k in range(n+1)
                           for s in itertools.combinations(regions, k))
            deficit = sum(max(0, r["demand"] - r["supply"]) for r in rows)
            self.assertEqual(balance(rows)["gap"], deficit - capacity)

    def test_synthetic_81_regions(self):
        import itertools
        from io import StringIO
        from planning import FIELDS
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(FIELDS)
        axes = range(3), range(3), range(2030, 2050), range(81), ("A", "B")
        for p, s, y, i, r in itertools.product(*axes):
            writer.writerow([p, s, y, i, r, "u", 100+s+(15 if i%2 else -15), 100,
                             1+p, f"{(i+1)%81}={6*p}", "synthetic"])
        data = parse(output.getvalue().encode())
        self.assertEqual(len(data["rows"]), 29160)
        report = compare(data, 20000, "M")
        self.assertEqual(len(report["details"]), 360)
        self.assertEqual(report["frontier"], ["0", "1", "2"])
