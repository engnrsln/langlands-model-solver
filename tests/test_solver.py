import io
import json
import tempfile
import unittest
from unittest.mock import Mock, patch

from solver_core import calculate, curves, lean_check, parse_report
from langlands_solver import LanglandsModelGUI

STEP = dict(title="Bound", content="one\ntwo", formula="n^{k/2+ε}", status="conditional")
RAW = json.dumps(dict(steps=[STEP], conclusion="conditional result"))


class Tests(unittest.TestCase):
    def setUp(self):
        gui = self.gui = LanglandsModelGUI.__new__(LanglandsModelGUI)
        gui.clear_report()
        gui.problem_text = "example"
        gui.history = []
        gui.params = (100, 2, 0.01)
        gui.settings = lambda: ("Ollama", "secret", "model", "")
        gui.background = lambda work, done: done(work())
        gui.set_text = gui.set_status = Mock()
        gui.core_logic = {}
        gui.call_model = Mock(side_effect=[RAW, "interpretation"])

    def test_math(self):
        self.assertIn("104.71285", calculate(STEP["formula"]))
        self.assertIn("12.000", calculate("n*k", 3, 4))

    def test_rejected(self):
        for s in ["x.y", "f(3)", "n[0]", "2^2^2", "2^99999", "True", "1/0"]:
            with self.subTest(s=s), self.assertRaises(ValueError):
                calculate(s)

    def test_report(self):
        self.assertEqual(parse_report("```json\n"+RAW+"\n```"), ([STEP], "conditional result"))
        with self.assertRaises(ValueError):
            parse_report(RAW.replace("conditional", "proven"))

    def test_pipeline(self):
        g = self.gui
        g.analyze_with_model()
        g.formula_calculation_loop()
        self.assertIn("104.71285", g.call_model.call_args.args[0])
        for item in ("one\ntwo", "conditional result", "interpretation", "104.71285"):
            self.assertIn(item, g.report())
        with patch("langlands_solver.simpledialog.askstring", return_value="new"):
            g.edit_problem()
        self.assertFalse(g.steps or g.loop or g.conclusion)

    def test_session(self):
        g = self.gui
        g.analyze_with_model()
        original = g.report()
        with tempfile.TemporaryDirectory() as directory, patch("langlands_solver.filedialog") as dialog, patch("langlands_solver.messagebox"):
            path = directory + "/session.json"
            dialog.asksaveasfilename.return_value = dialog.askopenfilename.return_value = path
            g.save_session()
            with open(path) as file:
                self.assertNotIn("secret", file.read())
            g.clear_report()
            g.load_session()
            self.assertEqual(g.report(), original)

    @patch("urllib.request.urlopen")
    def test_lmfdb(self, request):
        request.return_value = io.BytesIO(b'{"data":[{"lmfdb_label":"11.a1"}]}')
        self.assertIn("11.a1", curves(conductor="i11")[0])

    @patch("solver_core.subprocess.run")
    def test_lean(self, run):
        with self.assertRaises(ValueError):
            lean_check("2 * 3 = 6\nextra")
        run.assert_not_called()
        lean_check("2 * 3 = 6")
        self.assertEqual(run.call_args.kwargs["input"], "example : 2 * 3 = 6 := by decide\n")

    def test_gui_setup(self):
        with patch("guided_ui.tk"), patch("langlands_solver.tk"), patch("langlands_solver.ttk"), patch("langlands_solver.scrolledtext"):
            gui = LanglandsModelGUI(Mock())
            gui.pool.shutdown()
            self.assertIn("GRH", gui.core_logic)

    def test_local_lean_if_installed(self):
        import shutil
        import subprocess
        if not shutil.which("lean"):
            self.skipTest("Lean 4 is optional")
        self.assertIn("Lean checked", lean_check("2 * 3 = 6"))
        with self.assertRaises(subprocess.CalledProcessError):
            lean_check("2 * 3 = 7")

    def test_source_lookup(self):
        from references import related
        cases = {
            "Selberg conjecture": [4270],
            "Maass cusp form": [4274],
            "Laplace özdeğeri": [4274],
            "Frobenius and Hecke": [4373, 4316],
            "LANGlands karşılıklılığı": [4400],
            "Uniqueness of local Langlands": [7982],
            "Rankin-Selberg integral": [],
            "Galoisian": [],
            "Integrate x squared": [],
        }
        for question, expected in cases.items():
            with self.subTest(question=question):
                self.assertEqual([r[1] for r in related(question)], expected)

    def test_reading_in_prompt_and_report(self):
        g = self.gui
        g.problem_text = "Explain Hecke data"
        g.analyze_with_model()
        g.formula_calculation_loop()
        for call in g.call_model.call_args_list:
            self.assertIn("Challenge.lean#L4373", call.args[0])
        self.assertIn("Challenge.lean#L4373", g.report())
        g.problem_text = "unrelated"
        self.assertNotIn("Challenge.lean", g.report())
