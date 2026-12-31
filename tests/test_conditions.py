import unittest
from unittest.mock import patch

import lean_setup
from lean_claims import theorem
from step_checks import check_all


class Conditions(unittest.TestCase):
    def test_binders(self):
        source = theorem("y ≠ 0, x != 0 ⇒ x/y*y/x = 1")
        self.assertIn("(x y : Rat) (hx : x ≠ 0) (hy : y ≠ 0)", source)
        self.assertIn("field_simp", source)
        self.assertEqual(theorem("n != 0 => n/n=1"), theorem("n ≠ 0 → n/n=1"))

    @patch("lean_setup.math_check")
    def test_never_infer_assumptions(self, check):
        claims = ["n/n=1", "x != 0 => n/n=1", "x != 0 => x/y*y/x=1",
                  "x != 0 => x=x", "x != 0, x != 0 => x/x=1",
                  "x = 0 => x/x=1", "x != 0 => x/(x-x)=1",
                  "n != 0 => n/n=1\n#eval 1", "x != 0 => x/x=1 => 0=0",
                  "x != 0, y != 0 => x/y=2", "x != 0 => x/0=0"]
        results = check_all(claims)
        self.assertTrue(all(e.status == "Unsupported" for e in results.values()))
        check.assert_not_called()

    @unittest.skipUnless(lean_setup.ready(), "Managed Lean required")
    def test_live(self):
        claims = ["n != 0 => n/n=1", "n/n=1", "n != 0 => n/n=2",
                  "x != 0, y != 0 => 1/x + 1/y = (x+y)/x/y"]
        results = check_all(claims)
        self.assertEqual([r.status for r in results.values()],
                         ["Verified under assumptions", "Unsupported", "Proof failed",
                          "Verified under assumptions"])
        self.assertIn("Assumptions: n ≠ 0", results[claims[0]].detail)
        self.assertIn("Assumptions: x ≠ 0, y ≠ 0", results[claims[-1]].detail)
