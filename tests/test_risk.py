import unittest
from estimation.risk import risk, simulate, damage
from estimation.classes import classify, richness


class RiskTests(unittest.TestCase):
    def test_scenarios(self):
        result = risk([(.5, 10), (.3, 35), (.15, 90), (.05, 220)], 100)
        self.assertEqual(result, dict(expected=40, modes=[10], worst=220, best=10, exceed=.05))
        self.assertEqual(risk([(.3, 1), (.3, 1), (.4, 2)], 2)["modes"], [1])
        with self.assertRaises(ValueError):
            risk([(.7, 2)], 1)

    def test_common_shock(self):
        params = ([(.5, 0, 1), (.5, 1, .4)], [([1]*20, [1, 1])], 15)
        result = simulate(*params)
        self.assertEqual(result, simulate(*params))
        self.assertAlmostEqual(result["exceed"], .5, delta=.02)
        self.assertAlmostEqual(result["visible"], 4, delta=.2)
        self.assertEqual(result["interval"], [0, 20])
        with self.assertRaises(ValueError):
            simulate([(1, 2, .8)], [([.9], [1, 1])], 0)

    def test_classification(self):
        p = classify({"a": .75, "b": .25}, {"a": .2, "b": .6})
        self.assertAlmostEqual(p["a"], .5)
        self.assertEqual(richness([1,1,2])["observed"], 3)
        self.assertGreater(richness([1,1,2])["estimate"], 3)
        with self.assertRaises(ValueError):
            classify(p, {"a": 0, "b": 0})

    def test_damage(self):
        self.assertEqual(damage({"depth_hours": 240, "flow": 2},
                                {"depth_hours": .5, "flow": 3}), 126)
