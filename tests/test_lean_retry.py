import subprocess
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from lean_claims import theorem
from lean_setup import audit_axioms, math_check, retry_source
from step_checks import check_all


class RetryTests(TestCase):
    def test_audit(self):
        for text in ("solverClaim", "'solverClaim' depends on axioms: [bad]",
                     "'solverClaim' depends on axioms: [sorryAx]"):
            with self.assertRaises(RuntimeError):
                audit_axioms(text)
        self.assertTrue(audit_axioms("'solverClaim' does not depend on any axioms"))

    @patch("lean_setup.run")
    def test_same_type(self,run):
        run.side_effect = [RuntimeError("linarith failed"),
                           SimpleNamespace(stdout="'solverClaim' depends on axioms: [propext, Quot.sound]")]
        report = math_check("x > 0 => x^4 >= 0")
        a,b = [call.kwargs["source"] for call in run.call_args_list]
        self.assertEqual(a.partition(" := by ")[0],b.partition(" := by ")[0])
        self.assertIn("(hx : x > 0)", b)
        self.assertIn("Attempt 1 failed",report)
        self.assertIn("sq_nonneg",report)
        self.assertTrue(b.endswith("#print axioms solverClaim\n"))
        self.assertIsNone(retry_source(theorem("x > 0 => 1/x > 0")))

    @patch("lean_setup.ready",return_value=True)
    @patch("lean_setup.run")
    def test_failed_retry(self,run,ready):
        for second in (RuntimeError("linarith failed"),subprocess.TimeoutExpired("lean",1)):
            run.side_effect = [RuntimeError("linarith failed"),second]
            claim="x > 0"
            result = check_all([claim])[claim]
            self.assertNotIn("Verified",result.status)
            self.assertIn("Attempt 2",result.detail)

    @patch("langlands_solver.simpledialog.askstring",return_value="x > 0")
    @patch("lean_setup.ready",return_value=True)
    @patch("lean_setup.math_check", side_effect=RuntimeError("Attempt 1 failed. Attempt 2 failed."))
    def test_desktop_failure(self,checker,ready,prompt):
        from langlands_solver import LanglandsModelGUI
        app = LanglandsModelGUI.__new__(LanglandsModelGUI)
        app.lean_claim = ""
        app.language = "en"
        app.background = lambda work,done:done(work())
        app.set_text = lambda s:None
        app.check_nat()
        self.assertIn("Both attempts failed",app.lean_result)
