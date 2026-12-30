import io
import json
import tempfile
import threading
import unittest
from unittest.mock import patch, Mock

from langlands_solver import LanglandsModelGUI
from solver_core import formula_tex
from step_checks import check_all
from exploration import sample


class ReleaseTests(unittest.TestCase):
    def test_graphs(self):
        for name, expected in [("Riemann zeta", 1.4603545088095868),
                               ("Dirichlet beta", 0.6676914571896092)]:
            low = sample(name, 0, 1, digits=20, count=3)
            high = sample(name, 0, 1, digits=40, count=3)
            self.assertAlmostEqual(low[0][1], expected, places=13)
            self.assertAlmostEqual(low[-1][1], high[-1][1], places=13)
        with self.assertRaises(ValueError):
            sample("Riemann zeta", 10, 1)

    def test_mathtext(self):
        self.assertIn("epsilon", formula_tex("n^(k/2+ε)"))
        with self.assertRaises(ValueError):
            formula_tex("f(3)")

    def test_cancel(self):
        event = threading.Event()
        event.set()
        self.assertEqual(check_all(["n=n"], cancelled=event), {})

    @patch("langlands_solver.messagebox")
    @patch("langlands_solver.filedialog")
    def test_malformed_sessions(self, files, alerts):
        g = LanglandsModelGUI.__new__(LanglandsModelGUI)
        g.problem_text = "unchanged"
        with tempfile.TemporaryDirectory() as d:
            path = files.askopenfilename.return_value = d + "/invalid.json"
            for invalid in (dict(params=[True, 2, .1]), dict(steps=[None]),
                            dict(lean_claim="unsafe"), dict(check_request=[1])):
                with open(path, "w") as f:
                    json.dump(dict(problem="new", **invalid), f)
                g.load_session()
                self.assertEqual(g.problem_text, "unchanged")
            self.assertEqual(alerts.showerror.call_count, 4)

    @patch("urllib.request.urlopen")
    def test_providers(self, request):
        cases = {"OpenAI": {"choices":[{"message":{"content":"ok"}}]},
                 "Anthropic": {"content":[{"text":"ok"}]},
                 "Ollama": {"response":"ok"}, "Custom API": {"text":"ok"}}
        for provider, data in cases.items():
            cfg = (provider, "test", "example", "https://example.invalid")
            request.return_value = io.BytesIO(json.dumps(data).encode())
            self.assertEqual(LanglandsModelGUI.call_model("Hello", cfg), "ok")
            request.side_effect = TimeoutError()
            with self.assertRaises(TimeoutError):
                LanglandsModelGUI.call_model("Hello", cfg)
            request.side_effect = None

    def test_output_cap(self):
        import os
        import sys
        import subprocess
        from process_limits import run_sage
        real = subprocess.Popen
        def fake_sage(args, **kwargs):
            return real([sys.executable, "-c", args[2]], **kwargs)
        with patch("process_limits.subprocess.Popen", side_effect=fake_sage):
            self.assertIn("hello", run_sage("print('hello')"))
            with self.assertRaisesRegex(RuntimeError, "output bytes"):
                run_sage("print('x'*1024)", limit=80)
            with self.assertRaises(subprocess.TimeoutExpired):
                run_sage("import time; time.sleep(10)", timeout=.1)

    @patch("urllib.request.urlopen")
    def test_ollama_schema(self, request):
        settings = ("Ollama", "unused", "small", "http://localhost:11434/api/generate")
        for structured, maximum in ((True, 1), (True, 20), (False, 20)):
            request.return_value = io.BytesIO(b'{"response":"ok"}')
            LanglandsModelGUI.call_model("test", settings, structured=structured, max_steps=maximum)
            body = json.loads(request.call_args.args[0].data)
            self.assertEqual("format" in body, structured)
            if structured:
                schema = body["format"]
                self.assertIn("conclusion", schema["required"])
                self.assertEqual(schema["properties"]["steps"]["maxItems"], maximum)
            self.assertFalse(body["stream"])
