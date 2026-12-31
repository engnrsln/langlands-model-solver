import json
from pathlib import Path
from tempfile import TemporaryDirectory
import tkinter as tk
import unittest
from unittest.mock import patch

from langlands_solver import LanglandsModelGUI
from guided_flow import GOALS, GuidedFlow


class IntegrationTests(unittest.TestCase):
    def test_context(self):
        flow = GuidedFlow(goal=GOALS[0])
        flow.submit("3 5", "Bütün meyveler görünür mü?")
        self.assertIn("Bütün meyveler görünür mü? — Bilmiyorum", flow.problem)
        self.assertNotIn("Bilmiyorum", flow.evidence)
        self.assertEqual(flow.next_action, "assumptions")

    @patch("langlands_solver.messagebox.askyesno", return_value=False)
    def test_no_silent_request(self, confirm):
        from unittest.mock import Mock
        app = Mock(busy=False)
        app.settings.return_value = ("OpenAI", "secret", "model", "")
        LanglandsModelGUI.guided_action(app, "analyze_with_model")
        confirm.assert_called_once()
        app.analyze_with_model.assert_not_called()
        self.assertNotIn("secret", str(confirm.call_args))


class DesktopTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(str(error))
        self.addCleanup(self.root.destroy)
        self.app = LanglandsModelGUI(self.root)
        self.addCleanup(self.app.pool.shutdown)
        self.root.geometry("1100x720")
        self.root.update()
        self.guide = self.app.guide

    def widgets(self, parent, kind):
        for child in parent.winfo_children():
            if isinstance(child, kind) and child.winfo_ismapped():
                yield child
            yield from self.widgets(child, kind)

    def click(self, text):
        options = {w.cget("text"): w for w in self.widgets(self.root, (tk.Button, tk.Radiobutton))}
        self.assertIn(text, options)
        options[text].invoke()
        self.root.update()

    def test_start_and_feedback(self):
        self.assertFalse(self.app.expert.winfo_ismapped())
        self.click("Uzman modu")
        self.assertTrue(self.app.expert.winfo_ismapped())
        self.click("←  Basit moda dön")
        self.click(GOALS[0])
        self.click("Hiçbir şeyim yok, bana yol göster")
        self.click("Devam et")
        self.click("Bilmiyorum")
        self.click("Sonucu göster")
        self.assertIn(self.guide.flow.unknown, self.guide.flow.suggestion())
        self.click("Güveni nasıl artırırım?")
        self.click("Evet")
        self.click("Sonucu göster")
        self.click("Neden bu sonuç?")
        self.click("Kanıtları göster")
        self.click("Teknik ayrıntı")
        self.click("Kapat")
        self.click("Gerçek sonucu gir")
        with TemporaryDirectory() as folder:
            self.guide.path = Path(folder) / "feedback.jsonl"
            next(self.widgets(self.root, tk.Entry)).insert(0, "18")
            self.click("Kaydet ve karşılaştır")
            saved = json.loads(self.guide.path.read_text(encoding="utf-8"))
            self.assertEqual(saved["difference"], "Gerçek − tahmin = 3")
            self.assertTrue(any("yeniden incelenecek" in w.cget("text")
                                for w in self.widgets(self.root, tk.Label)))

    def test_expert_transfer(self):
        self.click(GOALS[2])
        self.click("Hiçbir şeyim yok, bana yol göster")
        self.click("Devam et")
        self.click("Evet")
        self.click("Sonucu göster")
        self.click("Neden bu sonuç?")
        self.click("Teknik ayrıntı")
        with patch.object(self.app, "find_counterexample") as check:
            self.click("İddiayı çürütmeye çalış")
            check.assert_called_once_with("n^2 > n")
        self.assertIn("Evet", self.app.problem_text)
        self.click("←  Basit moda dön")
        self.assertEqual(self.guide.flow.stage, "result")

    def test_study_menu_and_calibration(self):
        with TemporaryDirectory() as folder:
            self.guide.path = Path(folder) / "study.jsonl"
            self.click(GOALS[0])
            selector = next(self.widgets(self.root, tk.OptionMenu))
            selector["menu"].invoke("Görünmeyenleri hesaba kat")
            self.root.update()
            self.click("Hiçbir şeyim yok, bana yol göster")
            for e, value in zip(self.widgets(self.root, tk.Entry), ("A", "kuru")):
                e.insert(0, value)
            for expected in (400, 500):
                self.click("Devam et")
                for w in list(self.widgets(self.root, tk.Radiobutton)):
                    if w.cget("text") == "Evet":
                        w.invoke()
                self.click("Sonucu göster")
                self.assertEqual(float(self.guide.flow.estimate), expected)
                if expected == 400:
                    self.click("Gerçek sonucu gir")
                    next(self.widgets(self.root, tk.Entry)).insert(0, "500")
                    next(w for w in self.widgets(self.root, tk.Checkbutton)
                         if w.cget("text").startswith("Bağımsız")).invoke()
                    self.click("Kaydet ve karşılaştır")
                    self.click("Aynı seride yeni ölçüm")

    def test_shared_english_interface(self):
        from estimation.study import FORMS
        self.click("English")
        self.click("Expert mode")
        self.assertIn("Model replies", self.app.text.get("1.0", "end"))
        self.click("←  Guided mode")
        self.click("Estimate a quantity")
        for kind, (title, _) in FORMS.items():
            with self.subTest(kind=kind):
                selector = next(self.widgets(self.root, tk.OptionMenu))
                selector["menu"].invoke(self.guide.t(title))
                self.root.update()
                self.click("I have nothing yet, guide me")
                self.click("Continue")
                self.assertEqual(self.guide.flow.study["kind"], kind)
                for w in list(self.widgets(self.root, tk.Radiobutton)):
                    if w.cget("text") == "Yes":
                        w.invoke()
                self.click("Show result")
                self.assertTrue(self.guide.flow.next_step)
                self.assertTrue(all(self.guide.flow.assumptions.values()))
                self.assertIn("Range / scope", self.guide.flow.markdown())
                self.click("←  Back")
                self.click("←  Back")
        self.click("Skip step")
        self.click("Skip step")
        self.click("Enter actual outcome")
        self.click("Skip step")
        self.click("New study")
        self.click("Türkçe")
        self.click("Uzman modu")
        self.click("←  Basit moda dön")
        self.click(GOALS[0])
