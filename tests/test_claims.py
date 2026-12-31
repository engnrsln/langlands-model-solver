import tempfile
import unittest
from unittest.mock import Mock, patch

import lean_setup
from lean_claims import theorem
from langlands_solver import LanglandsModelGUI


class ClaimTests(unittest.TestCase):
    def test_binders_and_precedence(self):
        code = theorem("-n^2 = -(n*n)")
        self.assertIn("(n : Int)", code)
        self.assertIn("(-(n ^ 2))", code)
        self.assertIn("by ring1", code)
        self.assertIn("by norm_num", theorem("1-2 < 0"))

    def test_invalid(self):
        for value in ("x>0>1", "n(x)=1", "n^99=n", "(x^2)^2=1", "2=2\n#eval 1",
                      "n/n=1", "x=y=n", "n=1.0.0", "n^x=y", "x=1:=by sorry", []):
            with self.subTest(value=value), self.assertRaises(ValueError):
                theorem(value)

    @patch("lean_setup.run")
    def test_audit(self, run):
        for output in ("", "solverClaim depends on axioms: [sorryAx]"):
            run.return_value.stdout = output
            with self.assertRaises(RuntimeError):
                lean_setup.math_check("2=2")

    @patch("langlands_solver.messagebox")
    @patch("langlands_solver.filedialog")
    @patch("langlands_solver.simpledialog.askstring", return_value="n+n=2*n")
    @patch("lean_setup.ready", return_value=True)
    @patch("lean_setup.math_check", return_value="checked locally")
    def test_session(self, check, ready, ask, files, messages):
        g = LanglandsModelGUI.__new__(LanglandsModelGUI)
        g.clear_report()
        g.problem_text, g.steps, g.history, g.params = "", [], [], (100, 2, 0.01)
        g.set_status = g.set_text = Mock()
        g.background = lambda work, done: done(work())
        g.check_nat()
        self.assertEqual(g.report(), "checked locally")
        with tempfile.TemporaryDirectory() as folder:
            files.asksaveasfilename.return_value = files.askopenfilename.return_value = folder + "/report.json"
            g.save_session()
            g.load_session()
            self.assertIn("unverified after loading", g.report())
            check.assert_called_once()
            g.clear_report()
            self.assertFalse(g.lean_claim or g.lean_result)

    @unittest.skipUnless(lean_setup.ready(), "Managed Mathlib required")
    def test_real_proofs(self):
        for claim in ("(x+y)^2=x^2+2*x*y+y^2", "2-5 < -1", "3^2+1 >= 10"):
            with self.subTest(claim=claim):
                self.assertIn("#print axioms solverClaim", lean_setup.math_check(claim))
        for claim in ("(x+y)^2=x^2+y^2", "3*3 < 5"):
            with self.subTest(claim=claim), self.assertRaises(RuntimeError):
                lean_setup.math_check(claim)
