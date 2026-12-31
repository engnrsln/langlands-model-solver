import unittest
from unittest.mock import patch

import lean_setup
import step_checks
from lean_claims import theorem


class NaturalTests(unittest.TestCase):
    def test_templates(self):
        self.assertIn("Nat.ModEq 5 17 2", theorem("congruent(17,2,5)"))
        self.assertIn("(n : Nat)", theorem("divides(3, 12*n)"))
        self.assertEqual(step_checks.extract({"formula":"prime(97)"}), "prime(97)")

    @patch("lean_setup.math_check")
    def test_malformed(self, check):
        invalid = ["prime(10000)", "prime(-1)", "prime(97)\n#eval 1", "divides(0,1)",
                   "remainder(10,0,1)", "congruent(8,3,0)", "n != 0 => prime(7)"]
        self.assertTrue(all(r.status == "Unsupported" for r in step_checks.check_all(invalid).values()))
        check.assert_not_called()

    @unittest.skipUnless(lean_setup.ready(), "Managed Lean required")
    def test_live(self):
        good = ["prime(97)", "divides(3,12)", "divides(3,12*n)", "congruent(17,2,5)", "remainder(17,5,2)"]
        bad = ["prime(91)", "divides(5,12*n)", "congruent(17,3,5)"]
        results = step_checks.check_all(good + bad, budget=200)
        for claim in good + bad:
            with self.subTest(claim=claim):
                self.assertEqual(results[claim].status, "Verified" if claim in good else "Proof failed")
