import json
from pathlib import Path
import unittest
from tabular import read, review, calculate, replay

SAMPLE = (Path(__file__).resolve().parents[1]/"examples/measurement-reference.csv").read_bytes()


class Tables(unittest.TestCase):
    def test_questions(self):
        data = read(SAMPLE)
        self.assertEqual(data.profile()["value"]["missing"], 1)
        self.assertEqual(data.rows[0][0], "01")
        plan = review(data, "value", "unit", "ms")
        self.assertEqual(plan["excluded"], {"3":"missing", "6":"unit"})
        with self.assertRaises(ValueError):
            calculate(plan)
        result = calculate(plan, True)["result"]
        self.assertEqual((result["count"], result["mean"], result["median"]), (4, "275", "250"))
        comparison = calculate(review(data,"value","unit","ms","group","compare"), True)
        self.assertEqual(comparison["result"]["difference"], "250")
        self.assertTrue(replay(data, json.loads(json.dumps(comparison))))
        with self.assertRaises(ValueError):
            replay(read(SAMPLE.replace(b"500", b"300")), comparison)
        comparison["result"]["difference"] = "1"
        with self.assertRaises(ValueError):
            replay(data, comparison)
        self.assertEqual(review(data,"value","unit","kg")["accepted"], [(6, "", 2)])

    def test_arbitrary_inputs(self):
        for raw in [b"sensor;delay\nX;1,5\nX;0\n", b'[{"sensor":"X","delay":1.5},{"delay":0,"sensor":"X"}]']:
            data = read(raw)
            self.assertEqual(data.profile()["sensor"]["repeats"], 1)
            self.assertEqual(calculate(review(data, "delay"), True)["result"]["mean"], "3/4")
        for raw in [b"v,v\n1,2", b"v,\n1,2", b'[{"x":0,"x":1}]', b'[{"x":1},{"z":1}]',
                    b'v,u\n1', b'[{"v":[]}]']:
            with self.assertRaises(ValueError):
                read(raw)

    def test_bounds(self):
        data = read(b"item,x\nA,1\nA,1")
        self.assertEqual(calculate(review(data, "x"), True)["result"]["low"], "1")
        with self.assertRaises(ValueError):
            calculate(review(data, "x", group="item", method="compare"), True)
        with self.assertRaises(ValueError):
            calculate(review(data, "item"), True)

    def test_hints(self):
        from tabular import suggest_method
        for text, method in [("Ortanca süre?", "median"), ("Compare group means", "compare"),
                             ("Grupları karşılaştır", "compare"), ("mean and median", None),
                             ("compare prices", None), ("ortalama değil", None)]:
            self.assertEqual(suggest_method(text), method)
