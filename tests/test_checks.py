import tempfile
import unittest
from unittest.mock import Mock, patch

from counterexamples import search
from langlands_solver import LanglandsModelGUI


class CheckTests(unittest.TestCase):
    def test_exact_witness(self):
        self.assertIn("n=3, left=9, right=6", search("n^2 <= 2*n", 1, 10))
        self.assertIn("n=5, left=5/3, right=1", search("n/3 <= 1", 3, 8, True))
        self.assertIn("No counterexample", search("1/10 + 2/10 = 3/10", 1, 2))

    def test_domain(self):
        self.assertIn("Inconclusive", search("n>0", 14, 16, True))
        self.assertIn("Inconclusive", search("1/(n-n) = 0", 1, 3))
        self.assertIn("skipped: 1", search("1/(n-2) != 0", 1, 3))
        self.assertIn("n=1, left=-1", search("-n^2 >= 0", 1, 1))

    def test_limits(self):
        for claim in ("f(n) = 0", "(n^2)^3 = 1", "n^n=1", "n==1==2", "n=1.5", "n^13=1", "n[1]=1"):
            with self.subTest(claim=claim), self.assertRaises(ValueError):
                search(claim, 1, 10)
        with self.assertRaises(ValueError):
            search("n=n", 1, 5001)

    def setUp(self):
        g = self.gui = LanglandsModelGUI.__new__(LanglandsModelGUI)
        g.clear_report()
        g.problem_text, g.steps, g.history, g.params = "Example", [], [], (100, 2, 0.01)
        g.set_status = g.set_text = Mock()
        g.background = lambda work, done: done(work())

    @patch("langlands_solver.messagebox")
    @patch("langlands_solver.filedialog")
    @patch("langlands_solver.simpledialog")
    def test_standalone_session(self, dialogs, files, messages):
        g = self.gui
        dialogs.askstring.return_value = "n < 3"
        dialogs.askinteger.side_effect = [1, 5]
        messages.askyesnocancel.return_value = False
        g.find_counterexample()
        with tempfile.TemporaryDirectory() as folder:
            files.asksaveasfilename.return_value = files.askopenfilename.return_value = folder + "/check.json"
            g.save_session()
            g.clear_report()
            g.load_session()
            self.assertIn("Counterexample: n=3", g.report())
            files.asksaveasfilename.return_value = folder + "/check.md"
            g.export_markdown()
            with open(folder + "/check.md") as f:
                self.assertEqual(f.read(), g.report())

    @patch("langlands_solver.messagebox.askyesno", return_value=True)
    def test_critique(self, confirm):
        g = self.gui
        g.origin = "Ollama / first"
        g.steps = [dict(title="T", content="claim", status="conditional", formula="")]
        g.call_model = Mock(return_value="Missing hypothesis")
        g.settings = Mock(side_effect=[("Ollama", "", name, "") for name in ("first", "second")])
        g.critique_report()
        g.call_model.assert_not_called()
        g.critique_report()
        self.assertIn("Missing hypothesis", g.report())
        self.assertNotIn("Missing hypothesis", g.report(include_review=False))
        g.clear_report()
        self.assertFalse(g.critique)
