import json
import unittest
from tabular import read, review, calculate, replay
from tabular.scope import propose_scope, selection, describe

DATA = read(b"team,day,x\nA,2024-02-28,9\nB,2024-02-29,3\nB,2024-03-01,5\nB,2024-03-02,90\nB,,12\n,2024-03-01,44")


class ScopeTests(unittest.TestCase):
    def test_boundaries_and_unknown(self):
        for question in ("mean where team is not A and day from 2024-02-29 to 2024-03-01",
                         "ortalama için team != A ve day 2024-02-29 ile 2024-03-01 arasında"):
            scope = propose_scope(DATA, question)
            plan = review(DATA, "x", method="mean", scope=scope, question=question)
            self.assertEqual(plan["excluded"], {"1":"outside_date","4":"outside_date",
                                               "5":"unknown_date","6":"unknown_label"})
            report = calculate(plan, True)
            self.assertEqual(report["result"]["mean"], "4")
            self.assertEqual([r[0] for r in report["accepted"]], [2,3])
            self.assertIn("≤",describe(scope,"en"))
            self.assertTrue(replay(DATA,json.loads(json.dumps(report))))
            report["settings"]["scope"]["start"] = "2024-03-01"
            with self.assertRaises(ValueError):
                replay(DATA,report)

    def test_no_partial_interpretation(self):
        for invalid in ("mean where team = A or team = B", "mean where team = A except Mondays",
                        "mean where team is not", "ortalama için team = A hariç", "mean last week"):
            self.assertIsNone(propose_scope(DATA,invalid))
        for invalid in ("mean where day from 2024-02-30 to 2024-03-01",
                        "median where other = A", "mean where day from 2024-05-01 to 2024-03-01"):
            with self.assertRaises(ValueError):
                propose_scope(DATA,invalid)
        with self.assertRaises(ValueError):
            selection(DATA,column="x",operator=">",match="2")

    def test_quoted_and_no_matches(self):
        table = read(b"home city,value\nNew York,1\nYork,9")
        scope = propose_scope(table,'median where "home city" is "New York"')
        self.assertEqual(calculate(review(table,"value",scope=scope), True)["result"]["median"],"1")
        scope["match"] = "other"
        with self.assertRaises(ValueError):
            calculate(review(table,"value",scope=scope),True)

    def test_trailing_question(self):
        from tabular.scope import parse_request
        key, scope = parse_request(DATA,"team = B ve day 2024-02-29 ile 2024-03-01 arasında ortalama?")
        self.assertEqual(key,"mean")
        self.assertEqual(scope["match"], "B")
        self.assertEqual(scope["start"],"2024-02-29")

    def test_quality_applies_to_selected_rows(self):
        table = read(b"id,city,x\n01,X,2\n01,Y,1.500")
        plan = review(table,"x",origin={"identifier":"id"},scope=selection(table,"city","=","X"))
        self.assertEqual(plan["quality"]["repeated"],[])
        self.assertEqual(plan["quality"]["ambiguous"],[])
