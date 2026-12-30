import unittest
from unittest.mock import patch

import lean_setup
from lean_claims import theorem
from step_checks import check_all


class InequalityTests(unittest.TestCase):
    def test_sign_binders(self):
        source = theorem("x ≥ 0, y < 0 ⇒ x-y > 0")
        self.assertIn("(hx : x ≥ 0) (hy : y < 0)", source)
        self.assertIn("first | linarith | nlinarith", source)
        self.assertIn("(x : Rat)", theorem("x > 0 => x/2 > 0"))
        self.assertIn("ne_of_lt hx", theorem("x < 0 => x/x=1"))

    @patch("lean_setup.math_check")
    def test_inconsistent_and_missing_conditions(self, check):
        claims = ["x > 0, x < 0 => x > 1", "y > 0 => x > 0",
                  "n >= 0 => 1/n > 0", "n != 0 => 1/n > 0",
                  "1/n > 0", "x >= 0 => x/x = 1", "x>0 => x>0\n#eval 1"]
        self.assertTrue(all(r.status == "Unsupported" for r in check_all(claims).values()))
        check.assert_not_called()

    @unittest.skipUnless(lean_setup.ready(), "Managed Lean required")
    def test_live(self):
        examples = [
            ("x >= 0, y > 0 => x+y > 0", "Verified under assumptions"),
            ("x > 0, y > 0 => x*y > 0", "Verified under assumptions"),
            ("x^2 >= 0", "Verified"),
            ("x^2 > 0", "Proof failed"),
            ("n > 0 => 1/n > 0", "Verified under assumptions"),
            ("x < 0 => x/x=1", "Verified under assumptions"),
        ]
        results = check_all([claim for claim, _ in examples], budget=180)
        for claim, status in examples:
            with self.subTest(claim=claim):
                self.assertEqual(results[claim].status, status)
        self.assertIn("Assumptions: x ≥ 0, y > 0", results[examples[0][0]].detail)
