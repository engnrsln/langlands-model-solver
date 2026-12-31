import unittest
from experiments.local import points, factor_pattern, bound
from experiments.templates import compare


class LocalTests(unittest.TestCase):
    def test_count(self):
        for model in ([-1, 0], [0, -1, 1, -10, -20]):
            a, b, c, d, e = [0, 0, 0]+model if len(model) == 2 else model
            for p in (2, 3, 5, 7, 11, 13):
                brute = sum((y*y+a*x*y+c*y-x**3-b*x*x-d*x-e) % p == 0
                            for x in range(p) for y in range(p))
                self.assertEqual(points(model, p)["points"], brute+1)
        self.assertTrue(points([-1, 0], 2)["singular"])
        self.assertEqual(points([-1, 0], 5)["points"], 8)

    def test_bsd(self):
        data = dict(curve=[-1, 0], primes=[5, 7], analytic_rank=1)
        obs = dict(coefficients={"5": -2, "7": 0}, independent_points=0)
        self.assertEqual(compare("A", data, obs).outcome, "inconclusive")
        obs["independent_points"] = 2
        r = compare("A", data, obs)
        self.assertEqual(r.difference["rank_lower_bound"]["gap"], 1)
        self.assertEqual(r.outcome, "mismatched")
        r = compare("A", {"label":"11.a1", "primes":[5]},
                    dict(counts={"5": 5}, coefficients={"5": 1}))
        self.assertEqual(r.outcome, "matched")
        self.assertEqual(r.observation["a_p[5]"]["method"], "manual")

    def test_factorization_and_trace(self):
        poly = [1, 0, -2]
        self.assertEqual(factor_pattern(poly, 7)["degrees"], [1, 1])
        self.assertEqual(factor_pattern(poly, 5)["degrees"], [2])
        self.assertTrue(factor_pattern(poly, 2)["repeated"])
        data = dict(polynomial=poly, primes=[2,5,7], representation="standard")
        r = compare("B", data, dict(coefficients={"5": -1, "7": 2}))
        self.assertEqual(r.prediction["a_p[7]"], 1)
        self.assertEqual(r.missing, ["a_p[2]"])
        self.assertIn("a_p[7]", r.difference)
        self.assertNotIn("a_p[5]", r.difference)

    def test_bounds_and_zeros(self):
        data = dict(coefficients={"5": 4, "7": 6}, bound="2*n^((k-1)/2)", weight=2, line="1/2")
        obs = dict(real_parts=["0.5", "0.51"], tolerance="0.001")
        r = compare("C", data, obs)
        self.assertEqual(set(r.difference), {"abs[7]", "zero[1]"})
        self.assertEqual(r.observation["nearest"]["n"], 5)
        for source in ("__import__('os')", "2^(2^20)", "1/0", "k+n"):
            with self.assertRaises(ValueError):
                bound(source, 5, None)

    def test_variety(self):
        data = dict(curve=[-1,0], dimension=1, q=[5,7,169],
                    numerators={"5":[1,2,5], "7":[1,1,8]}, expected={"169":160})
        r = compare("D", data, dict(counts={"169":160}))
        self.assertEqual(set(r.difference), {"N[7]", "reciprocity[7,0]"})
        self.assertEqual(r.observation["N[169]"]["method"], "manual")

    def test_weight(self):
        r = compare("E", dict(weight=1, coefficients={"2":1, "3":"3/2", "5":3}, allowed=[1,2]), {})
        self.assertEqual(set(r.difference), {"integral[3]", "trace[3]", "trace[5]"})

    def test_limits(self):
        for p in (4, True, 10007, -1):
            with self.assertRaises(ValueError):
                points([0,1], p)
        with self.assertRaises(ValueError):
            compare("B", dict(primes=[3], polynomial=[1,0,-1]), {})

    def test_template_inputs(self):
        from experiments.specs import SPECS, parse_fields, field_text, evaluate, conditions_for
        for kind, (_, _, _, data, obs) in SPECS.items():
            def parse(values):
                return parse_fields({k: field_text(v) for k, v in values.items()})
            with self.subTest(kind=kind):
                report = evaluate(kind, parse(data), parse(obs))
                self.assertEqual(report.outcome, "mismatched" if kind == "E" else "matched")
        self.assertIn("ramified@7", conditions_for("B", {"primes": [7]}))
        self.assertEqual(parse_fields({"coefficients": "5:-2,7:0"}), {"coefficients":{"5":-2,"7":0}})
        with self.assertRaises(ValueError):
            parse_fields({"coefficients": "5:-2,5:0"})
        with self.assertRaises(ValueError):
            evaluate("A", SPECS["A"][3], {"outcome":"matched"})

    def test_missing_observation_is_not_mismatch(self):
        result = compare("A", dict(label="11.a1", primes=[5]), {})
        self.assertEqual(result.outcome, "inconclusive")
        self.assertIsNone(result.prediction["a_p[5]"])
        result = compare("A", dict(curve=[-1,0], primes=[5,7]), {"coefficients":{"5": 0}})
        self.assertEqual(result.outcome, "mismatched")
        self.assertEqual(result.missing, ["a_p[7]"])

    def test_manual_review_and_questions(self):
        from experiments.session import prepare
        preview = prepare("A", "custom", {"label":"11.a1","primes":"5,7","expected_text":"2"},
                          {"observed_text":"3"}, "manual", manual=True, extra="Same sample?")
        self.assertIn("divides_level@5", preview.questions)
        self.assertIn("Same sample?", preview.questions)
        with self.assertRaises(ValueError):
            preview.record({})
        record = preview.record(dict.fromkeys(preview.questions), "measurement_error")
        self.assertEqual(record["outcome"], "mismatched")
        self.assertIsNone(record["conditions"]["divides_level@7"])

    def test_extension_counts(self):
        from experiments.local import extension_points
        # For a smooth elliptic curve, N(p²) = (p+1)² − a_p².
        for p, curve in [(2,[0,-1,1,-10,-20]), (3,[-1,0]), (5,[-1,0]), (7,[1,1])]:
            ap = p+1-points(curve, p)["points"]
            self.assertEqual(extension_points(curve, p*p)["points"], (p+1)**2-ap**2)
        r = compare("D", dict(curve=[-1,0], q=[9], expected={"9":16}), {})
        self.assertEqual(r.outcome, "matched")
        self.assertEqual(r.observation["N[9]"]["degree"], 2)
