import unittest
from unittest.mock import patch

from lean_claims import theorem
import lean_setup
import step_checks


class RationalTests(unittest.TestCase):
    def test_exact_domain(self):
        self.assertIn("(x : Int)", theorem("x+1=1+x"))
        self.assertIn("(x : Rat)", theorem("x/2+x/2=x"))
        self.assertIn("(x : Rat)", theorem("x=1.0*x"))
        self.assertIn("(9999999999999999999999 : Rat)", theorem("9999999999.999999999999 < 10000000000"))
        self.assertIn("(-", theorem("1/(-2)=-0.5"))

    @patch("lean_setup.math_check")
    def test_reject_before_lean(self, check):
        bad = ["n/n=1", "1/(2-2)=0", "1/0=0", "1/-0.0=0", "x/(n+1)=1",
               "1/0.0000000000001=1", "1//2=0", "n/0>0", "1.0/0.0=0",
               "1/2=0.5\n#eval 1", "0.1.2=1", "1/2^2=1/4"]
        results = step_checks.check_all(bad)
        self.assertEqual([item.status for item in results.values()], ["Unsupported"] * len(bad))
        check.assert_not_called()

    @unittest.skipUnless(lean_setup.ready(), "Managed Mathlib required")
    def test_real_rationals(self):
        claims = ["0.1+0.2=0.3", "x/3+x/6=0.5*x", "1/(-2)<0", "1/2=0"]
        results = step_checks.check_all(claims)
        for claim in claims[:-1]:
            with self.subTest(claim=claim):
                self.assertEqual(results[claim].status, "Verified")
                self.assertIn("Domain: Rat", results[claim].detail)
        self.assertEqual(results[claims[-1]].status, "Proof failed")
