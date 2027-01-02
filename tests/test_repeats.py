from fractions import Fraction
from itertools import product
import json
import unittest

from tabular import calculate, read, replay, review


def series(rows):
    return read(("date,value,unit\n"+"\n".join(
        f"2025-01-{d:02d},{x},{unit}" for d,x,unit in rows)).encode())


def check(table, **options):
    plan = review(table, "value", "unit", "ms", method="trend", axis="date",
                  average_days=True, **options)
    return calculate(plan, True)


class RepeatedDays(unittest.TestCase):
    def test_reversal(self):
        data = series([(1,2,"ms"),(2,"0.007","s"),(2,10,"ms"),(2,13,"ms"),
                       (3,0,"ms"),(3,1,"ms"),(3,2,"ms"),(4,6,"ms"),(5,4,"kg")])
        report = check(data)
        r = report["result"]
        self.assertEqual(report["version"],"table-v8")
        self.assertEqual(r["count"],8)
        self.assertEqual(r["slope"],"3/10")
        repeated = r["repeated"]
        self.assertEqual(repeated["row_slope"],"-5/4")
        self.assertEqual(repeated["offset"],"43/10")
        self.assertEqual([repeated[k] for k in ("lower","upper")],["-1/10","7/10"])
        self.assertEqual(repeated["days"][1]["lower_row"],4)
        self.assertTrue(replay(data,json.loads(json.dumps(report))))
        repeated["days"][1]["rows"].pop()
        with self.assertRaises(ValueError):
            replay(data,report)
        with self.assertRaisesRegex(ValueError,"duplicate_day"):
            calculate(review(data,"value",method="trend",axis="date"),True)

    def test_exact_enumeration_and_gaps(self):
        groups = {1:[0,1],2:[7],5:[1,9,2],9:[4,5],11:[1,2]}
        rows = [(d,x,"ms") for d,xs in groups.items() for x in xs]
        result = check(series(reversed(rows)),daily_bounds=["0","10"])["result"]
        slopes = []
        for choice in product(*groups.values()):
            data = series((d,x,"ms") for d,x in zip(groups,choice))
            slopes.append(Fraction(calculate(review(data,"value",method="trend",axis="date"),True)["result"]["slope"]))
        r = result["repeated"]
        self.assertEqual((Fraction(r["lower"]),Fraction(r["upper"])),(min(slopes),max(slopes)))
        self.assertEqual(result["daily"]["missing"],6)
        self.assertEqual(result["slope"],check(series(rows+rows[:2]))["result"]["slope"])
        averages = series((d,sum(xs)/len(xs),"ms") for d,xs in groups.items())
        single = check(averages,daily_bounds=["0","10"])["result"]
        self.assertEqual(result["daily"], single["daily"])

    def test_guardrails(self):
        data = series([(1,1,"ms"), (1,1,"ms"), (2,4,"ms"), (3,6,"ms")])
        with self.assertRaisesRegex(ValueError,"few_days"):
            check(data)
        for flag in (True,1,"yes"):
            with self.assertRaisesRegex(ValueError,"mapping"):
                review(data,"value",average_days=flag)
