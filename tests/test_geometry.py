import unittest

from experiments.session import prepare


class GeometryTests(unittest.TestCase):
    def run_count(self, text, q, expected, obs=None):
        return prepare("D", "count", dict(variety=text, q=str(q), expected=str(expected).replace("'", '"')),
                       obs or {}, "local").comparison

    def test_counts(self):
        primes = [2, 3, 5, 7]
        for spec, offset in (("FpAffine:[[1,1,1],[-1,0,0]]", -1),
                             ("FpProjective:[[1,1,0,1],[-1,0,2,0]]", 1)):
            result = self.run_count(spec, primes, {str(p):p+offset for p in primes})
            self.assertEqual(result.outcome, "matched")
            self.assertEqual(result.observation["N[5]"]["method"], "local")

    def test_limits(self):
        for spec in ("FpProjective:[[1,1,0],[1,0,2]]", "FpAffine:[[1,-1]]"):
            with self.assertRaises(ValueError):
                self.run_count(spec, [3], {"3": 0})
        spec = "FpAffine:[[1,1,1,1,1]]"
        self.assertEqual(self.run_count(spec, [4,101], {}).outcome, "inconclusive")
        self.assertEqual(self.run_count(spec, [4], {"4":1}, {"counts":"4:2"}).outcome, "mismatched")
