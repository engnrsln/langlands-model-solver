import unittest

from tabular import calculate, read, replay, review
from tabular.quality import warnings


class QualityTests(unittest.TestCase):
    def test_conflicting_repeated_measurements(self):
        table = read(b"id,value,unit\n01,1,s\n01,1000,ms\n02,2,s\n02,5,s\n,3,kg")
        plan = review(table,"value","unit","ms",origin={"identifier":"id","acquired":"2026-01-01"})
        q = plan["quality"]
        self.assertEqual(q["repeated"], [[1,2],[3,4]])
        self.assertEqual(q["differing"], [[3,4]])
        self.assertEqual(q["missing_id"], [5])
        self.assertEqual(q["row_ids"][0], "01")
        self.assertIn("Aynı kimlik", warnings(plan,"tr")[0])
        self.assertIn("different readings", warnings(plan,"en")[0])
        self.assertEqual(calculate(plan,True)["result"]["count"],4)
        with self.assertRaises(ValueError):
            review(table,"value",origin={"acquired":"2026-02-30"})

    def test_ambiguity_and_offsets(self):
        data = read(b"x;t\n1,234;2025-03-01T12:00Z\n0,001;2025-03-01T12:00\n3;2025-03-01T12:00+03:00")
        self.assertEqual(data.profile()["t"]["offsets"],{"+0000":[1],"unknown":[2],"+0300":[3]})
        self.assertEqual(review(data,"x")["quality"]["ambiguous"],[1])

    def test_outlier_retained_and_replay(self):
        data = read(b"x\n"+b"1\n"*8+b"100")
        report = calculate(review(data,"x"),True)
        self.assertEqual(report["quality"]["unusual"],[9])
        self.assertEqual(report["result"]["high"],"100")
        self.assertTrue(replay(data, report))
        report["quality"]["unusual"] = []
        with self.assertRaises(ValueError):
            replay(data,report)
        del report["quality"], report["settings"]["origin"]
        report["version"] = "table-v1"
        self.assertTrue(replay(data, report))
