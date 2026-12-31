import unittest

from estimation.measurement import balance, census, sample, visibility


class MeasurementTests(unittest.TestCase):
    def test_count_requires_all_conditions(self):
        self.assertEqual(census(0, [True]*5)["estimate"], 0)
        for value in (False, None):
            self.assertIsNone(census(300, [True]*4+[value])["estimate"])
        with self.assertRaises(ValueError):
            census(True, [True]*5)

    def test_stock(self):
        self.assertEqual(balance(1000, 700, 100, 50, 80)["residual"], 70)
        self.assertEqual(balance(10, 9, 2, 1, 0)["residual"], -2)
        self.assertEqual(balance(10, 9, 2, 1, 0, 2)["residual"], 0)

    def test_visibility(self):
        self.assertEqual(visibility(300, .75, .6, 1)["interval"], [300, 500])
        for rate, expected in ((.8, 75), (.4, 150)):
            self.assertEqual(visibility(60, rate, .3, .9)["estimate"], expected)
        for x in (0, float("nan"), 2, True):
            with self.assertRaises(ValueError):
                visibility(10, x, .2, 1)

    def test_sampling(self):
        data = {"a": dict(size=20, values=[42, 51, 47, 39, 56])}
        self.assertEqual(sample(data)["estimate"], 940)
        data["b"] = dict(size=10, values=[1, 90])
        self.assertEqual(sample(data)["next_group"], "b")
        data["b"]["cost"] = 10000
        self.assertEqual(sample(data)["next_group"], "a")
        data["b"]["values"] = [1]
        self.assertIsNone(sample(data)["interval"])
        self.assertEqual(sample(data)["next_group"], "b")
        self.assertEqual(sample({"x": dict(size=1, values=[5])})["interval"], [5, 5])
