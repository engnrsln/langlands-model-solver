from unittest import TestCase
from unittest.mock import patch
from tabular import read, review, calculate, replay
from tabular.methods import CATALOG, Method, labels, suggest
from tabular.scope import parse_request


class MethodTests(TestCase):
    def test_distribution_and_ties(self):
        data = read(b"value\n1\n1\n3\n3\n5")
        plan = review(data,"value",method="distribution")
        self.assertEqual(suggest(plan), "distribution")
        report = calculate(plan, True)
        self.assertTrue(replay(data, report))
        r = report["result"]
        self.assertEqual([r["q1"],r["median"],r["q3"]], ["1","3","3"])
        self.assertEqual(r["modes"], ["1","3"])
        small = read(b"x\n1\n2\n3")
        with self.assertRaisesRegex(ValueError,"sample"):
            calculate(review(small,"x",method="distribution"), True)
        self.assertEqual(suggest(review(small,"x")), "summary")

    def test_pooling(self):
        data = read(b"km,h\n1,1\n6,3\n40,0")
        p = dict(measure_unit="km",denominator="h",denominator_unit="h")
        plan = review(data,"km",method="pooled",protocol=p)
        report = calculate(plan, True)
        self.assertEqual(report["result"]["mean"],"3/2")
        self.assertEqual(report["result"]["pooled"],"7/4")
        self.assertTrue(replay(data, report))
        with self.assertRaisesRegex(ValueError,"base"):
            calculate(review(data,"km",method="pooled"), True)
        for text in ["toplamların oranı","ratio of totals"]:
            self.assertEqual(parse_request(data,text)[0],"pooled")

    def test_abstain(self):
        for raw in [b"x\na", b"x\n1.234"]:
            self.assertIsNone(suggest(review(read(raw),"x")))
        self.assertEqual(suggest(review(read(b"x\n1"),"x")), "count")
        self.assertEqual(suggest(review(read(b"x\n"+b"1\n"*8+b"20"),"x")), "median")

    def test_local_extension(self):
        # An explicitly registered Python function, never text supplied in a file.
        item = Method(("İlk","First"),("ilk","first"),("bak","check"),
                      extra=lambda plan: dict(first=str(plan["accepted"][0][2])),
                      outputs=(("İlk","First","first"),))
        with patch.dict(CATALOG,first=item):
            self.assertIn("First",labels("en"))
            result = calculate(review(read(b"x\n4"),"x",method="first"), True)
            self.assertEqual(result["result"]["first"],"4")
        self.assertEqual(len(labels("en")),len(CATALOG))
        with self.assertRaises(ValueError):
            review(read(b"x\n4"),"x",method="first")

    def test_report_explanations(self):
        from tabular.ui import explain
        data = read(b"distance,hours\n1,1\n6,3")
        fields = dict(measure_unit="km",denominator="hours",denominator_unit="h")
        r = calculate(review(data,"distance",method="pooled",protocol=fields), True)
        self.assertIn("1,75",explain(r,"tr"))
        self.assertIn("1.5",explain(r,"en"))
        data = read(b"x\n0\n1\n2\n3")
        r = calculate(review(data,"x",method="distribution"),True)
        self.assertEqual(r["result"]["q1"],"3/4")
        self.assertEqual(r["result"]["q3"],"9/4")
        self.assertIn("No reading occurred twice",explain(r,"en"))

    def test_leave_one_out_and_tied_endpoints(self):
        from fractions import Fraction
        from statistics import mean
        for values in [[1,1,5,5,30],[3,3],[9,-3,0]]:
            table = read(("x\n"+"\n".join(map(str,values))).encode())
            report = calculate(review(table,"x",method="summary"), True)
            result = report["result"]
            brute = [mean(map(Fraction, values[:i]+values[i+1:])) for i in range(len(values))]
            for label, boundary in (("omit_low", min(brute)), ("omit_high", max(brute))):
                self.assertEqual(Fraction(result[label]),boundary)
                self.assertEqual(result[label+"_rows"],[i+1 for i,x in enumerate(brute) if x==boundary])
            self.assertTrue(replay(table,report))
