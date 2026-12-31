import json
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

import lean_setup
import step_checks
from langlands_solver import LanglandsModelGUI
from solver_core import parse_report

STEP = dict(title="Identity", content="Expand", formula="", status="unverified")


class StepTests(unittest.TestCase):
    def test_compatibility(self):
        self.assertEqual(step_checks.extract(STEP), "")
        self.assertEqual(step_checks.extract(dict(STEP, formula="n+1=1+n")), "n+1=1+n")
        self.assertEqual(step_checks.extract(dict(STEP, formula="n^2")), "")
        with self.assertRaises(ValueError):
            parse_report(json.dumps(dict(steps=[dict(STEP, claim=True)], conclusion="")))

    @patch("lean_setup.ready", return_value=True)
    @patch("lean_setup.math_check")
    def test_batch(self, check, ready):
        check.side_effect = [subprocess.TimeoutExpired("lean", 30), "proof"]
        result = step_checks.check_all(["1=1", "n/n=1", "n=n", "n=n", "2=2\n#eval 1"])
        self.assertEqual(check.call_count, 2)
        self.assertEqual(result["1=1"].status, "Timeout")
        self.assertEqual(result["n=n"].status, "Verified")
        self.assertEqual(result["n/n=1"].status, "Unsupported")
        self.assertEqual(result["2=2\n#eval 1"].status, "Unsupported")

    @patch("lean_setup.ready", return_value=False)
    def test_unavailable(self, ready):
        self.assertEqual(step_checks.check_all(["n=n"])["n=n"].status, "Unavailable")
        self.assertEqual(step_checks.check_all(["n=n"], budget=0)["n=n"].status, "Skipped")

    @patch("langlands_solver.messagebox")
    @patch("langlands_solver.filedialog")
    @patch("lean_setup.ready", return_value=True)
    @patch("lean_setup.math_check", return_value="Local evidence")
    def test_analysis_and_reload(self, check, ready, files, messages):
        g = LanglandsModelGUI.__new__(LanglandsModelGUI)
        g.clear_report()
        g.problem_text, g.history, g.params = "test", [], (100, 2, 0.01)
        g.settings = lambda: ("Ollama", "", "test", "")
        g.core_logic = {}
        g.background = lambda work, done, **kwargs: done(work())
        g.set_text = g.set_status = Mock()
        steps = [dict(STEP, claim="x+x=2*x"), dict(STEP, claim="1/0=0", evidence="Verified")]
        g.call_model = Mock(return_value=json.dumps(dict(steps=steps, conclusion="example")))
        g.analyze_with_model()
        self.assertIn("Local Lean: Unsupported", g.report())
        self.assertEqual(g.report().count("Local Lean: Verified"), 1)
        self.assertEqual(g.steps[0]["status"], "unverified")
        with tempfile.TemporaryDirectory() as folder:
            files.asksaveasfilename.return_value = files.askopenfilename.return_value = folder + "/session.json"
            g.save_session()
            g.load_session()
            self.assertNotIn("Local evidence", g.report())
            self.assertEqual(g.report().count("Local Lean: Unchecked"), 2)
            check.assert_called_once()
            g.verify_steps()
            self.assertIn("Local evidence", g.report())

    @unittest.skipUnless(lean_setup.ready(), "Managed Lean required")
    def test_live_mixed_batch(self):
        results = step_checks.check_all(["n+n=2*n", "(x+y)^2=x^2+y^2", "n/n=1"])
        self.assertEqual([r.status for r in results.values()], ["Verified", "Proof failed", "Unsupported"])
