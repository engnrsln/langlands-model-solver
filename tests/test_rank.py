import unittest

from experiments.local import rank_witness
from experiments.session import prepare


class RankTests(unittest.TestCase):
    def test_witness(self):
        result = rank_witness([0,-2], 3)
        self.assertEqual(result["point"], [3,5])
        self.assertEqual(result["double_x"], "129/100")
        self.assertIsNone(rank_witness([-1,0], 20)["lower_bound"])
        for model, radius in (([0,0],3), ([0,1],10001), ([1]*5,1)):
            with self.assertRaises(ValueError):
                rank_witness(model, radius)

    def test_comparison(self):
        data = dict(curve="0,-2", primes="5", analytic_rank="0", search_radius="3")
        result = prepare("A", "BSD", data, {}, "local").comparison
        self.assertEqual(result.difference["rank_lower_bound"]["gap"], 1)
        data["search_radius"] = "2"
        self.assertEqual(prepare("A", "BSD", data, {}, "local").comparison.outcome, "inconclusive")
