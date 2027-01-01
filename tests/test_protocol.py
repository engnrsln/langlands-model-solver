import json
import unittest
from tabular import calculate, read, review, replay
from tabular.protocol import describe, protocol

TABLE = read(b"distance,unit,hours\n1000,m,1\n6,km,3\n0,km,0\n2,km,\n2,km,-1\n2,km,bad")
RATE = dict(measure_unit="km",denominator="hours",denominator_unit="h")


class ProtocolTests(unittest.TestCase):
    def test_rates_and_replay(self):
        plan = review(TABLE,"distance","unit","km",method="mean",protocol=RATE)
        self.assertEqual(plan["components"],[[1,"1","1"],[2,"6","3"]])
        self.assertEqual(plan["excluded"],{"3":"nonpositive_base","4":"missing_base",
                                           "5":"nonpositive_base","6":"invalid_base"})
        report = calculate(plan,True)
        self.assertEqual(report["result"]["mean"],"3/2")
        self.assertTrue(replay(TABLE,json.loads(json.dumps(report))))
        report["components"][0][1] = "2"
        with self.assertRaises(ValueError):
            replay(TABLE,report)

    def test_require_units_and_check(self):
        for change in [dict(measure_unit="m"),dict(denominator="distance"),dict(denominator_unit=""),
                       dict(before="0"),dict(before="2",after="1",tolerance="-1")]:
            with self.assertRaises(ValueError):
                review(TABLE,"distance","unit","km",protocol=dict(RATE,**change))
        with self.assertRaises(ValueError):
            protocol()

    def test_reference_drift_no_automatic_correction(self):
        data = read(b"temperature\n20.15\n20.25")
        for tol, outside in [("0.10",False),("0.09",True)]:
            fields = protocol(measure_unit="C", before="2,05", after="1.95", tolerance=tol,
                              precision="0.01", repeats="2", calibration="unknown")
            report = calculate(review(data,"temperature",protocol=fields),True)
            self.assertEqual(report["drift"],dict(change="-1/10",exceeds=outside))
            self.assertEqual(report["result"]["mean"],"101/5")
            if outside:
                self.assertIn("Sınır aşıldı", " ".join(describe(report,"tr")))
                self.assertIn("Limit exceeded", " ".join(describe(report,"en")))

    def test_rate_limit(self):
        data = read(b"x,y\n" + b"1,2\n"*2001)
        with self.assertRaisesRegex(ValueError,"rate_limit"):
            review(data,"x",protocol=dict(RATE,denominator="y"))
