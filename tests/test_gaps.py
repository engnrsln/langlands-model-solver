from datetime import date, timedelta
from fractions import Fraction
from itertools import product
import json
import unittest

from tabular import calculate, read, replay, review


def series(values):
    rows = [f"{date(2024,2,27)+timedelta(days=i)},{v}"
            for i,v in enumerate(values) if v is not None]
    return read(("day,value\n"+"\n".join(reversed(rows))).encode())


def report(data, bounds=None):
    plan = review(data,"value",method="trend",axis="day",daily_bounds=bounds)
    return calculate(plan, True)


class GapTests(unittest.TestCase):
    def test_extremes_and_replay(self):
        data = series([4,5,None,None,None,5,6])
        original = report(data)
        checked = report(data, ["0","12"])
        self.assertEqual(original["version"], "table-v6")
        self.assertTrue(replay(data,original))
        self.assertEqual(checked["accepted"], original["accepted"])
        self.assertEqual(checked["result"]["slope"], "3/13")
        scenario = checked["result"]["daily"]
        self.assertEqual((scenario["lower"],scenario["upper"]), ("-3/14","9/14"))
        self.assertEqual(scenario["priority"],"2024-02-29")
        self.assertEqual(scenario["reduction"],"3/7")
        self.assertTrue(replay(data,json.loads(json.dumps(checked))))
        checked["settings"]["daily_bounds"][1] = "11"
        with self.assertRaises(ValueError):
            replay(data,checked)

    def test_against_all_endpoint_completions(self):
        for values in ([0,None,1,2,None,3], [0,1,None,2,3], [0,1,2,3],
                       [0,None,None,None,1,2,3,None,0]):
            scenario = report(series(values),["-1,5","4"])["result"]["daily"]
            slopes = []
            for ends in product(("-1.5","4"),repeat=values.count(None)):
                fill = iter(ends)
                full = series([v if v is not None else next(fill) for v in values])
                slopes.append(Fraction(report(full)["result"]["slope"]))
            self.assertEqual([scenario["lower"],scenario["upper"]],list(map(str,[min(slopes),max(slopes)])))
            self.assertEqual("priority" in scenario,min(slopes)!=max(slopes))

    def test_support(self):
        data = series([0,1,2,3])
        for bounds in (["1","4"],["0","2"],["3","0"],["0",""],"04",["1"],[0,4]):
            with self.assertRaises(ValueError):
                report(data,bounds)
        with self.assertRaises(ValueError):
            review(data,"value",daily_bounds=["0","3"])
        huge = read(b"day,value\n0001-01-01,1\n0001-01-02,1\n9999-12-30,1\n9999-12-31,1")
        scenario = report(huge,["1","1"])["result"]["daily"]
        self.assertEqual(scenario["lower"],"0")
        self.assertGreater(scenario["missing"],3_000_000)
