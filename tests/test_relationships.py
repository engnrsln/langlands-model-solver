from fractions import Fraction
import json
import unittest
from tabular import calculate, read, replay, review
from tabular.scope import parse_request


class RelationshipTests(unittest.TestCase):
    def test_association_with_ties(self):
        data = read(b"x,y\n1,10\n2,20\n2,30\n4,40\n,9\n9,bad")
        plan = review(data,"y",method="association",axis="x")
        self.assertEqual(plan["excluded"], {"5":"axis_number","6":"invalid"})
        report = calculate(plan, True)
        # Ranks [1,2.5,2.5,4] and [1,2,3,4].
        self.assertAlmostEqual(float(report["result"]["rho"]), (4.5/5)**.5)
        self.assertTrue(replay(data,json.loads(json.dumps(report))))
        report["axis_values"]["1"] = "5"
        with self.assertRaises(ValueError):
            replay(data,report)

    def test_trend_irregular_dates(self):
        data = read(b"day,y\n2024-03-05,16\n2024-02-28,4\n2024-02-29,6\n2024-03-02,10\n2024-02-30,999")
        report = calculate(review(data,"y",method="trend",axis="day"),True)
        self.assertEqual(report["result"]["slope"], "2")
        self.assertEqual(report["result"]["span_days"],6)
        self.assertFalse(report["result"]["changes_screened"])
        self.assertEqual(report["excluded"],{"5":"axis_date"})
        self.assertTrue(replay(data,report))
        self.assertEqual(parse_request(data,"eğilim")[0],"trend")

    def test_abstain(self):
        for method,axis,values,error in [
            ("trend","day",["2025-01-01"]*4,"duplicate_day"),
            ("association","day",["1"]*4,"constant"),
            ("association","day",["1","2","3"],"sample")]:
            data = read(("day,y\n"+"\n".join(f"{x},{i}" for i,x in enumerate(values))).encode())
            with self.assertRaisesRegex(ValueError,error):
                calculate(review(data,"y",method=method,axis=axis),True)
        with self.assertRaises(ValueError):
            review(data,"y",method="trend",axis="y")

    def test_change_trace(self):
        rows = [f"2025-01-{d:02},{d+(50 if d>=6 else 0)}" for d in range(1,11)]
        data = read(("day,y\n"+"\n".join(reversed(rows))).encode())
        report = calculate(review(data,"y",method="trend",axis="day"),True)
        self.assertEqual(report["result"]["change_flags"],[[6,5,"51"]])
        self.assertEqual(report["result"]["count"],10)
        self.assertEqual(Fraction(report["result"]["slope"]),1+Fraction(625,1)/Fraction(165,2))

    def test_nonmonotone_and_reversed_ranks(self):
        for values, expected in [([4,1,1,4],"0"), ([4,3,2,1],"-1")]:
            data = read(("x,y\n"+"\n".join(f"{i},{v}" for i,v in enumerate(values))).encode())
            report = calculate(review(data,"y",method="association",axis="x"),True)
            self.assertEqual(report["result"]["rho"],expected)
