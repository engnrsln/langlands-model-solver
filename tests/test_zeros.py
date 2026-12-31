import unittest
from unittest.mock import patch
from experiments.zeros import investigate
from experiments.session import prepare


class ZeroTests(unittest.TestCase):
    def test_probe(self):
        result = prepare("C", "RH", {"form":"Riemann zeta", "zeta_seed":"0.6,14"}, {}, "Newton")
        probe = result.comparison.observation["numerical_probe"]
        self.assertEqual(probe["status"], "near_line")
        self.assertAlmostEqual(float(probe["imaginary"]), 14.134725, places=6)
        self.assertEqual(result.comparison.outcome, "inconclusive")
        self.assertEqual(investigate([0.5, 1])["status"], "unresolved")
        with self.assertRaises(ValueError):
            investigate([1,0])

    def test_disagreement(self):
        with patch("experiments.zeros._probe", side_effect=[(.5+14j,0),(.6+14j,0)]):
            self.assertEqual(investigate([.6,14])["status"], "unresolved")
