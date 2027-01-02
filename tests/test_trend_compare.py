from datetime import date, timedelta
from fractions import Fraction
import json
from statistics import median
import unittest

from tabular import calculate, read, replay, review
from tabular.trend_compare import MAX_DAYS


def data(rows):
    return read(("date,value\n"+"\n".join(
        f"{date(2024,2,27)+timedelta(days=i)},{v}" for i,v in rows)).encode())


def run(table, **kwargs):
    plan = review(table,"value",method="trend",axis="date",compare_trends=True,**kwargs)
    return calculate(plan,True)


class TrendComparison(unittest.TestCase):
    def test_reversal(self):
        table = data(enumerate([10,9,8,7,6,30]))
        report = run(table)
        result = report["result"]
        self.assertEqual(report["version"],"table-v9")
        self.assertEqual(result["slope"],"18/7")
        c = result["comparison"]
        self.assertEqual((c["slope"], c["offset"], c["pairs"]), ("-1","10",15))
        self.assertEqual(c["inspect"],[["2024-03-03","-1","-1"]])
        self.assertTrue(replay(table,json.loads(json.dumps(report))))
        c["middle"][0][2] = "9"
        with self.assertRaises(ValueError):
            replay(table,report)

    def test_four_irregular_and_daily_means(self):
        rows = [(9,13),(3,8),(0,0),(1,5),(3,4)]
        r = run(data(rows),average_days=True,daily_bounds=["0","20"])["result"]
        self.assertEqual(r["daily"]["missing"],6)
        c = r["comparison"]
        self.assertEqual(len(c["middle"]),2)
        self.assertNotIn("inspect",c)
        self.assertEqual(Fraction(c["slope"]),median([5,2,Fraction(13,9),Fraction(1,2),1,Fraction(7,6)]))
        self.assertEqual(c,run(data([(0,0),(1,5),(3,6),(9,13)]))["result"]["comparison"])

    def test_omission_against_refits(self):
        rows = [(0,7),(2,5),(4,2),(7,12),(11,6),(15,0),(16,9)]
        r = run(data(rows))["result"]
        shifts = {}
        for j,(day,_) in enumerate(rows):
            refit = run(data(rows[:j]+rows[j+1:]))["result"]
            key = str(date(2024,2,27)+timedelta(days=day))
            shifts[key] = [refit["slope"], refit["comparison"]["slope"]]
        expected = max(shifts,key=lambda k:abs(Fraction(shifts[k][0])-Fraction(r["slope"])))
        self.assertEqual(r["comparison"]["inspect"],[[expected,*shifts[expected]]])

    def test_limits(self):
        table = data(enumerate(range(MAX_DAYS)))
        c = run(table)["result"]["comparison"]
        self.assertNotIn("inspect",c)
        self.assertEqual(c["slope"],"1")
        with self.assertRaisesRegex(ValueError,"comparison_days"):
            run(data(enumerate(range(MAX_DAYS+1))))
        with self.assertRaises(ValueError):
            review(table,"value",compare_trends=True)
        with self.assertRaises(ValueError):
            review(table,"value",method="trend",axis="date",compare_trends=1)
