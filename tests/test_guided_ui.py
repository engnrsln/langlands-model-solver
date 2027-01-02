from tkinter import ttk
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

    def test_redacted_summary(self):
        for lang, title, warning in [("tr","Verimi açıkla","Bulgu gizlendi"),
                                     ("en","Explain my data","Finding withheld")]:
            if lang == "en":
                self.click("English")
            self.click(title)
            panel = self.guide.inspector
            self.assertTrue(panel.redact.instate(["disabled"]))
            panel.load(Path("examples/measurement-reference.csv"))
            panel.origin["source"].set("private text")
            panel.controls[2][1].set("ms")
            panel.preview()
            panel.run.invoke()
            with TemporaryDirectory() as folder:
                target = Path(folder)/"summary.txt"
                with patch("tabular.ui.messagebox.askyesno",return_value=False) as preview, \
                     patch("tabular.ui.filedialog.asksaveasfilename",return_value=str(target)) as save:
                    panel.redact.invoke()
                    save.assert_not_called()
                    preview.return_value = True
                    panel.redact.invoke()
                    text = target.read_text(encoding="utf8")
                    self.assertTrue(preview.call_args.args[1].startswith(text))
                    self.assertNotIn("private",text)
                    self.assertIn(warning,text)
                    target.write_text("original")
                    with patch("tabular.ui.messagebox.showerror") as error:
                        panel.redact.invoke()
                        error.assert_called_once()
                    self.assertEqual(target.read_text(),"original")
            panel.question.set("new")
            self.assertTrue(panel.redact.instate(["disabled"]))
            panel.win.destroy()

    def widgets(self, parent, kind):
        for child in parent.winfo_children():
            if isinstance(child, kind) and child.winfo_ismapped():
                yield child
            yield from self.widgets(child, kind)

    def click(self, text):
        options = {w.cget("text"): w for w in self.widgets(self.root, (tk.Button, tk.Radiobutton, ttk.Button, ttk.Checkbutton))}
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

    @patch("urllib.request.urlopen", side_effect=AssertionError("offline"))
    def test_question_to_feedback(self, request):
        from tests.test_research import GARDEN
        g = self.guide
        with TemporaryDirectory() as folder:
            g.path = Path(folder)/"actual.jsonl"
            g.question_input.insert("1.0", GARDEN)
            self.click("Yol öner")
            self.assertEqual(g.flow.stage,"goal")
            self.click("Öneriyi kullan")
            self.assertEqual(g.kind,"forecast")
            for w, v in zip(g.measurements, ("0.8 10\n0.2 60", "40", "4")):
                self.assertEqual(w.get("1.0","end-1c"), "")
                w.insert("1.0", v)
            for e, v in zip(self.widgets(self.root, tk.Entry), ("A", "rain")):
                e.insert(0, v)
            self.click("Devam et")
            self.click("Evet")
            self.click("Sonucu göster")
            self.assertEqual(float(g.flow.estimate),20)
            self.click("Gerçek sonucu gir")
            next(self.widgets(self.root,tk.Entry)).insert(0,"60")
            next(w for w in self.widgets(self.root,tk.Checkbutton)
                 if w.cget("text").startswith("Bağımsız")).invoke()
            self.click("Kaydet ve karşılaştır")
            self.assertEqual(json.loads(g.path.read_text())["question"],GARDEN)
            self.click("Aynı seride yeni ölçüm")
            self.click("Devam et")
            self.click("Evet")
            self.click("Sonucu göster")
            self.assertEqual(float(g.flow.estimate),28)
            self.assertIn(GARDEN,g.flow.markdown())
        request.assert_not_called()

    def test_language_and_revised_question(self):
        g = self.guide
        g.question_input.insert("1.0","What happens tomorrow?")
        self.click("English")
        self.click("Suggest a plan")
        g.question_input.delete("1.0","end")
        g.question_input.insert("1.0","n^2 > n")
        self.click("Use this plan")
        self.assertEqual(g.flow.stage,"goal")
        self.click("Use this plan")
        self.assertEqual(g.input.get("1.0","end-1c"),"n^2 > n")
        self.click("Continue")
        self.click("Yes")
        self.click("Show result")
        self.assertIn("n=1",g.flow.result)
        for _ in range(3):
            self.click("←  Back")
        self.assertEqual(g.question_input.get("1.0","end-1c"),"n^2 > n")

    def test_experiment_plan(self):
        g = self.guide
        for key, term in zip("ABCDE", ("BSD","Galois","kritik çizgi","varyete","ağırlık 1")):
            g.question_input.delete("1.0","end")
            g.question_input.insert("1.0",term)
            self.click("Yol öner")
            self.click("Öneriyi kullan")
            book = g.experiments
            self.assertEqual((book.kind,book.question),(key,term))
            self.assertTrue(all(not w.get() for w in book.observed.values()))
            book.new_trial()
            self.assertFalse(book.question)
            book.win.destroy()
            self.root.update()

    @patch("guided_ui.messagebox.askyesno", return_value=True)
    def test_model_interpretation(self, confirm):
        g = self.guide
        self.app.api_key.set("secret")
        question = "Yarın 4 türbin ne kadar enerji üretir?"
        g.question_input.insert("1.0", question)
        data = dict(intent="Üretimi tahmin et", claim="", facts=["4 türbin"], route="explore")
        with patch.object(self.app, "background", lambda work, done: done(work())), \
             patch.object(self.app, "call_model", side_effect=[
                 json.dumps(dict(data, clarify="Hangi birim?")),
                 json.dumps(dict(data, clarify="")), "Rüzgâr verisi gerekiyor."]) as call:
            self.click("Sorumu modele yorumlat")
            self.assertFalse(any(w.cget("text") == "Öneriyi kullan" for w in self.widgets(self.root, tk.Button)))
            g.question_input.insert("end", " kWh")
            self.click("Sorumu modele yorumlat")
            self.assertEqual(call.call_count, 2)
            self.click("Doğru anladın, yanıt öner")
            self.assertIn(question + " kWh", call.call_args.args[0])
            self.assertNotIn("secret", str(confirm.call_args_list))
            self.assertEqual(confirm.call_count, 3)
            self.assertFalse(g.flow.result or g.flow.evidence)
            self.click("Öneriyi kullan")
            self.assertEqual(g.flow.evidence, question + " kWh")

    @patch("guided_ui.messagebox.askyesno", return_value=False)
    def test_model_route_and_consent(self, confirm):
        self.click("English")
        self.app.api_key.set("secret")
        g = self.guide
        g.question_input.insert("1.0", "Estimate defective units across 6 warehouses")
        reply = json.dumps(dict(intent="Estimate total", claim="", facts=["6 warehouses"],
                                route="sample", clarify=""))
        with patch.object(self.app, "background", lambda work, done: done(work())), \
             patch.object(self.app, "call_model", return_value=reply) as call:
            self.click("Ask the model to interpret")
            call.assert_not_called()
            confirm.return_value = True
            self.click("Ask the model to interpret")
            g.question_input.insert("end", " today")
            self.click("Correct, suggest an answer")
            self.assertEqual(call.call_count, 1)
            self.click("Ask the model to interpret")
            self.click("Use this plan")
            self.assertEqual(g.kind, "sample")
            self.assertTrue(all(not w.get("1.0", "end-1c") for w in g.measurements))

    def test_regional_review(self):
        self.guide.question_input.insert("1.0", "Bölgesel planları karşılaştır")
        self.click("Yol öner")
        self.click("Öneriyi kullan")
        self.click("Örneği incele")
        planner = self.guide.planner
        planner.calculate()
        self.assertIsNone(planner.report)
        planner.approved.set(True)
        planner.run.invoke()
        self.assertEqual(planner.report["result"]["frontier"], ["A", "B"])
        self.assertIn("Bölgesel", planner.report["question"])
        with TemporaryDirectory() as folder:
            path = Path(folder)/"report.json"
            with patch("planning.ui.filedialog.asksaveasfilename", return_value=str(path)):
                planner.save.invoke()
            self.assertTrue(json.loads(path.read_text(encoding="utf8"))["is_example"])
        planner.budget.set("25")
        self.assertIsNone(planner.report)
        self.assertFalse(planner.approved.get())
        planner.win.destroy()
        self.click("English")
        self.click("Compare regional plans")
        self.click("Inspect example")
        self.assertIn("region", self.guide.planner.preview)

    def test_data_first(self):
        self.click("Verimi açıkla")
        self.click("Örneği aç")
        panel = self.guide.inspector
        self.assertIn("1 hücre boş", panel.summary.cget("text"))
        self.click("Seçimi incele")
        self.assertIn("06 | B", panel.out.get("1.0","end"))
        panel.controls[2][1].set("kg")
        panel.run.invoke()
        self.assertIsNone(panel.report)
        panel.controls[2][1].set("ms")
        self.click("Seçimi incele")
        self.click("Onayla ve hesapla")
        self.assertIn("250 ms", panel.out.get("1.0","end"))
        self.assertNotIn("SHA-256", panel.out.get("1.0","end"))
        panel.details.invoke()
        self.assertIn("SHA-256", panel.out.get("1.0","end"))
        panel.question.set("Grupları karşılaştır")
        self.assertIsNone(panel.report)
        self.click("Hesap öner")
        self.assertEqual(panel.method.current(), 2)
        panel.preview()
        panel.run.invoke()
        self.assertIn("B − A = 250 ms", panel.out.get("1.0","end"))
        with TemporaryDirectory() as folder:
            file = str(Path(folder)/"report.json")
            with patch("tabular.ui.messagebox.askyesno", return_value=True), \
                 patch("tabular.ui.filedialog.asksaveasfilename", return_value=file):
                panel.export()
            with patch("tabular.ui.filedialog.askopenfilename", return_value=file):
                panel.check()
            self.assertIn("tekrarlandı", panel.out.get("1.0","end"))
        panel.win.destroy()
        self.click("English")
        self.click("Explain my data")
        self.root.clipboard_clear()
        self.root.clipboard_append("code;latency\na;5\nb;5")
        self.click("Paste table")
        panel = self.guide.inspector
        panel.controls[0][1].set("latency")
        self.click("Review selection")
        self.click("Approve and calculate")
        self.assertIn("All selected values are equal", panel.out.get("1.0","end"))

    def test_source_review(self):
        self.click("Verimi açıkla")
        panel = self.guide.inspector
        panel.load(None, b"id,value,when\n01,1,2026-01-01T00:00Z\n01,2,2026-01-02T00:00")
        self.assertIn("saat farklarını", panel.profile)
        panel.origin["acquired"].set("2026-01-03")
        panel.preview()
        self.assertIn("Aynı kimlik", panel.out.get("1.0","end"))
        panel.run.invoke()
        panel.evidence()
        self.assertIn("2026-01-03", panel.out.get("1.0","end"))
        self.assertIn("Kullanım izni · bilinmiyor", panel.out.get("1.0","end"))
        panel.origin["permission"].set("internal")
        self.assertIsNone(panel.report)
        panel.load(None, b"reading\n0")
        self.assertFalse(panel.origin["permission"].get())

    def test_reviewed_scope(self):
        self.click("Verimi açıkla")
        panel = self.guide.inspector
        panel.load(None, b"day,team,value\n2025-01-01,A,1\n2025-01-02,B,2\n2025-01-03,A,3")
        panel.question.set("ortalama için team = A ve day 2025-01-01 ile 2025-01-02 arasında")
        panel.suggest()
        self.assertEqual(panel.scope["match"].get(),"A")
        panel.preview()
        panel.run.invoke()
        self.assertEqual(panel.report["result"]["mean"], "1")
        panel.scope["end"].set("2025-01-03")
        self.assertIsNone(panel.report)
        with patch("tabular.ui.messagebox.askyesno",return_value=False) as confirm:
            panel.preview()
            confirm.assert_called_once()
            self.assertIsNone(panel.plan)
        panel.question.set("ortalama için team = A veya B")
        self.assertFalse(panel.scope["match"].get())
        panel.suggest()
        self.assertIn("eşleştiremedim",panel.out.get("1.0","end"))

    def test_protocol_entry(self):
        self.click("Verimi açıkla")
        panel = self.guide.inspector
        self.click("Ölçüm gir")
        panel.manual.insert("1.0","yol;süre\n1;1\n6;3\n2;0")
        with TemporaryDirectory() as folder:
            path = Path(folder)/"input.csv"
            with patch("tabular.protocol_ui.filedialog.asksaveasfilename",return_value=str(path)):
                self.click("Girdiyi kaydet")
            self.click("Tabloyu incele")
            from tabular import read
            self.assertEqual(panel.data.digest,read(path.read_bytes()).digest)
        panel.controls[0][1].set("yol")
        panel.method.current(1)
        self.click("Ölçüm protokolü")
        for key,value in {"measure_unit":"km","denominator":"süre","denominator_unit":"h",
                          "before":"1","after":"1,2","tolerance":"0.1"}.items():
            panel.protocol_fields[key].set(value)
        self.click("Uygula")
        self.click("Seçimi incele")
        self.assertIn("Sınır aşıldı",panel.out.get("1.0","end"))
        self.click("Onayla ve hesapla")
        self.assertEqual(panel.report["result"]["mean"],"3/2")
        self.click("Neye dayanıyor?")
        self.assertIn("6 / 3 = 2",panel.out.get("1.0","end"))
        panel.controls[0][1].set("süre")
        self.assertIsNone(panel.protocol)
        self.assertIsNone(panel.report)
        panel.win.destroy()
        self.click("English")
        self.click("Explain my data")
        self.click("Open example")
        self.click("Measurement protocol")
        self.click("Apply")
        self.click("Review selection")
        self.click("Approve and calculate")
        self.assertIn("uncertainty was not supplied",self.guide.inspector.out.get("1.0","end"))

    def test_method_recommendations(self):
        self.click("Verimi açıkla")
        self.click("Örneği aç")
        p = self.guide.inspector
        self.click("Hesap öner")
        self.assertEqual(p.method.get(),"Dağılımı incele")
        self.assertIsNone(p.report)
        self.click("Seçimi incele")
        self.click("Onayla ve hesapla")
        self.assertIn("orta yarısı",p.out.get("1.0","end"))
        self.click("Neye dayanıyor?")
        self.assertIn("Alt çeyrek",p.out.get("1.0","end"))
        self.click("Yöntemler")
        self.assertIn("Toplamların oranı",p.out.get("1.0","end"))
        p.question.set("toplamların oranı")
        self.click("Hesap öner")
        self.click("Seçimi incele")
        self.assertIn("payda sütununu",p.out.get("1.0","end"))
        p.run.invoke()
        self.assertIsNone(p.report)
        p.win.destroy()
        self.click("English")
        self.click("Explain my data")
        p = self.guide.inspector
        p.load(None,b"value,group\n1,X\n3,X")
        self.click("Suggest calculation")
        self.assertEqual(p.method.get(),"Mean and median")
        p.question.set("compare group means")
        self.click("Suggest calculation")
        self.assertIn("two nonempty groups",p.out.get("1.0","end"))
        self.click("Review selection")
        self.assertTrue(p.run.instate(["disabled"]))

    def test_paired_review(self):
        self.click("Verimi açıkla")
        p = self.guide.inspector
        p.load(Path("examples/paired-first.csv"))
        p.controls[2][1].set("ms")
        p.controls[4][1].set("phase")
        p.method.current(p.method_keys.index("compare"))
        self.click("Seçimi incele")
        self.click("Onayla ve hesapla")
        self.click("Yeni veride sına")
        dialog = p.follow_dialog
        d = dialog.design
        self.assertFalse(dialog.phase.winfo_ismapped())
        dialog.fields["cluster"].set("device")
        self.root.update()
        self.assertTrue(dialog.phase.winfo_ismapped())
        d.toggle.invoke()
        d.confirmations["independent"].set(True)
        dialog.fields["baseline"].set("T1")
        self.root.update()
        self.assertIn("T0 − T1",dialog.out.get("1.0","end"))
        self.assertFalse(d.confirmations["independent"].get())
        self.assertFalse(d.entries[1].winfo_ismapped())
        self.assertTrue(dialog.strata_box.instate(["disabled"]))
        dialog.fields["threshold"].set("2")
        dialog.fields["direction"].set(">")
        dialog.fields["baseline"].set("T0")
        self.assertEqual(dialog.fields["threshold"].get(),"")
        self.assertEqual(dialog.fields["direction"].get(),"")
        for v in d.confirmations.values():
            v.set(True)
        d.sizes[0].set("4")
        d.population.set("Cihazlar")
        d.bounds["lower"].set("0")
        d.bounds["upper"].set("10")
        for key,value in dict(direction=">",threshold=2,minimum=2,tests=1,
                              bias="Eksik",alternative="Sıcaklık").items():
            dialog.fields[key].set(value)
        with patch.object(dialog,"save",return_value=True):
            self.click("Planı kaydet")
        with patch("tabular.followup_ui.filedialog.askopenfilename",return_value="examples/paired-gaps.csv"):
            self.click("Yeni dosyayı aç")
        self.assertIn("İncelenecek kaynak · 2",dialog.out.get("1.0","end"))
        self.click("Onayla ve sına")
        message = dialog.out.get("1.0","end")
        self.assertIn("Z · T0 #5 · T1 —",message)
        self.assertIn("güven aralığı değildir",message)
        self.assertIn("[-7/4 … 13/4]",message)
        self.assertIsNone(dialog.result["interval"])

    def test_assignment_review(self):
        self.click("Verimi açıkla")
        self.click("Örneği aç")
        p = self.guide.inspector
        p.method.current(p.method_keys.index("compare"))
        self.click("Seçimi incele")
        self.click("Onayla ve hesapla")
        self.click("Yeni veride sına")
        d = p.follow_dialog
        for key,value in dict(direction=">",threshold=200,minimum=4,tests=2,
                              bias="Kayıp",alternative="Sıcaklık").items():
            d.fields[key].set(value)
        self.click("Araştırma tasarımını incele")
        trial = d.study_dialog
        self.assertTrue(all(b.current()==0 for b in trial.answers.values()))
        trial.challenge.insert(0,"Benzer sonuç")
        with patch("tabular.assignment_ui.filedialog.askopenfilename",return_value="examples/assignments.csv"):
            self.click("Atama listesi aç")
        self.click("Plana ekle")
        self.assertIsNone(d.study["checks"]["prior"])
        self.click("Araştırma tasarımını incele")
        for b in d.study_dialog.answers.values():
            b.current(1)
        self.click("Plana ekle")
        with patch.object(d,"save",return_value=True):
            self.click("Planı kaydet")
        with patch("tabular.followup_ui.filedialog.askopenfilename",return_value="examples/assigned-readings.csv"):
            self.click("Yeni dosyayı aç")
        self.assertIsNone(d.result)
        self.click("Onayla ve sına")
        self.assertEqual(d.result["study"]["test"]["bonferroni"],"2/35")
        self.assertIn("70 eş olasılıklı",d.out.get("1.0","end"))
        self.assertFalse(d.result["causal"])

    def test_site_assignment_review(self):
        self.click("Verimi açıkla")
        p = self.guide.inspector
        p.load(Path("examples/sites-first.csv"))
        p.controls[2][1].set("ms")
        p.method.current(p.method_keys.index("compare"))
        self.click("Seçimi incele")
        self.click("Onayla ve hesapla")
        self.click("Yeni veride sına")
        d = p.follow_dialog
        for key,value in dict(cluster="site",direction=">",threshold=6,minimum=2,tests=1,
                              bias="Kayıp",alternative="Donanım").items():
            d.fields[key].set(value)
        self.click("Araştırma tasarımını incele")
        trial = d.study_dialog
        self.assertEqual(trial.answers["membership_fixed"].current(),0)
        for b in trial.answers.values():
            b.current(1)
        trial.challenge.insert(0,"Benzer değişim")
        with patch("tabular.assignment_ui.filedialog.askopenfilename",return_value="examples/sites-assigned.csv"):
            self.click("Atama listesi aç")
        self.click("Plana ekle")
        d.fields["cluster"].set("")
        with patch.object(d,"error") as error:
            self.click("Planı kaydet")
            self.assertEqual(str(error.call_args.args[0]),"study_column")
        self.click("Araştırma tasarımını incele")
        self.assertIsNone(d.study_dialog.entries)
        self.assertNotIn("membership_fixed",d.study_dialog.answers)
        self.click("Vazgeç")
        d.fields["cluster"].set("site")
        d.fields["minimum"].set("2")
        with patch.object(d,"save",return_value=True):
            self.click("Planı kaydet")
        with patch("tabular.followup_ui.filedialog.askopenfilename",return_value="examples/sites-next.csv"):
            self.click("Yeni dosyayı aç")
        self.click("Onayla ve sına")
        self.assertIn("7 kayıt 4 kaynağa ait",d.out.get("1.0","end"))
        self.assertIn("yaklaşık 7,33333 ms",d.out.get("1.0","end"))
        self.assertEqual(d.result["study"]["test"]["p"],"1/3")

    def test_blocked_review(self):
        self.click("Verimi açıkla")
        p = self.guide.inspector
        p.load(Path("examples/blocks-first.csv"))
        p.controls[2][1].set("ms")
        p.method.current(p.method_keys.index("compare"))
        self.click("Seçimi incele")
        self.click("Onayla ve hesapla")
        self.click("Yeni veride sına")
        d = p.follow_dialog
        for key,value in dict(stratum="region",direction=">",threshold=0,minimum=2,tests=1,
                              bias="Kayıp",alternative="Donanım").items():
            d.fields[key].set(value)
        self.click("Araştırma tasarımını incele")
        trial = d.study_dialog
        self.assertEqual(trial.answers["blocked"].current(),0)
        for b in trial.answers.values():
            b.current(1)
        trial.challenge.insert(0,"Yön değişimi")
        with patch("tabular.assignment_ui.filedialog.askopenfilename",return_value="examples/blocks-assigned.csv"):
            self.click("Atama listesi aç")
        self.click("Plana ekle")
        d.fields["stratum"].set("")
        with patch.object(d,"error") as error:
            self.click("Planı kaydet")
            self.assertEqual(str(error.call_args.args[0]),"study_column")
        d.fields["stratum"].set("region")
        with patch.object(d,"save",return_value=True):
            self.click("Planı kaydet")
        with patch("tabular.followup_ui.filedialog.askopenfilename",return_value="examples/blocks-next.csv"):
            self.click("Yeni dosyayı aç")
        self.click("Onayla ve sına")
        text = d.out.get("1.0","end")
        self.assertIn("10 × 15 = 150",text)
        self.assertIn("1/150",text)
        self.assertTrue(d.result["reversal"])
        self.assertEqual(d.result["status"],"missed")

    def test_coverage_review(self):
        self.click("Verimi açıkla")
        p = self.guide.inspector
        p.load(Path("examples/devices-first.csv"))
        p.controls[2][1].set("ms")
        p.method.current(p.method_keys.index("mean"))
        self.click("Seçimi incele")
        self.click("Onayla ve hesapla")
        self.click("Yeni veride sına")
        dialog = p.follow_dialog
        frame = dialog.frame
        self.assertIsNone(frame.values())
        dialog.design.toggle.invoke()
        self.assertTrue(frame.toggle.instate(["disabled"]))
        dialog.design.toggle.invoke()
        frame.toggle.invoke()
        self.assertTrue(dialog.design.toggle.instate(["disabled"]))
        frame.subset.set(True)
        frame.counts[0][1].insert(0,"100")
        dialog.fields["cluster"].set("device")
        self.assertFalse(frame.subset.get())
        self.assertEqual(frame.counts[0][1].get(),"")
        frame.subset.set(True)
        frame.population.set("Üç cihaz")
        frame.counts[0][1].insert(0,"3")
        frame.bounds["lower"].set("0")
        frame.bounds["upper"].set("10")
        for key,value in dict(direction=">",threshold=5,minimum=2,tests=1,
                              bias="Eksik",alternative="Sıcaklık").items():
            dialog.fields[key].set(value)
        with patch.object(dialog,"save",return_value=True):
            self.click("Planı kaydet")
        with patch("tabular.followup_ui.filedialog.askopenfilename",return_value="examples/devices-next.csv"):
            self.click("Yeni dosyayı aç")
        self.click("Onayla ve sına")
        text = dialog.out.get("1.0","end")
        self.assertIn("3 birimin 2 tanesi",text)
        self.assertIn("Eksik değerler eşik kararını değiştirebilir",text)
        self.assertIn("7,33333334",text)
        self.assertIn("ortalaması > 3 ms",text)
        self.assertIsNone(dialog.result["interval"])

    def test_cluster_review(self):
        self.click("Verimi açıkla")
        p = self.guide.inspector
        p.load(Path("examples/devices-first.csv"))
        p.controls[2][1].set("ms")
        p.method.current(p.method_keys.index("mean"))
        self.click("Seçimi incele")
        self.click("Onayla ve hesapla")
        self.click("Yeni veride sına")
        dialog = p.follow_dialog
        d = dialog.design
        d.toggle.invoke()
        d.confirmations["independent"].set(True)
        d.sizes[0].set("4")
        dialog.fields["minimum"].set("4")
        dialog.fields["cluster"].set("device")
        self.root.update()
        self.assertEqual(dialog.fields["minimum"].get(),"")
        self.assertFalse(d.confirmations["independent"].get())
        self.assertEqual(d.sizes[0].get(),"")
        self.assertIn("Kaynak",d.labels[0][0].cget("text"))
        for v in d.confirmations.values():
            v.set(True)
        d.sizes[0].set("2")
        d.population.set("Cihazlar")
        d.bounds["lower"].set("0")
        d.bounds["upper"].set("10")
        for k,v in dict(direction=">",threshold="5",minimum=2,tests=1,
                        bias="Çevrimdışı",alternative="Kalibrasyon").items():
            dialog.fields[k].set(v)
        with patch.object(dialog,"save",return_value=True):
            self.click("Planı kaydet")
        with patch("tabular.followup_ui.filedialog.askopenfilename",return_value="examples/devices-next.csv"):
            self.click("Yeni dosyayı aç")
        self.assertIn("Farklı kaynak sayısı · 2",dialog.out.get("1.0","end"))
        self.click("Onayla ve sına")
        message = dialog.out.get("1.0","end")
        self.assertIn("4 ölçüm, 2 kaynak",message)
        self.assertIn("Ortalama · 6 ms",message)
        self.assertIn("4 ms",message)
        self.assertEqual(dialog.result["interval"]["sampling_unit"],"device")

    def test_interval_design(self):
        self.click("Verimi açıkla")
        p = self.guide.inspector
        self.click("Örneği aç")
        p.method.current(p.method_keys.index("compare"))
        self.click("Seçimi incele")
        self.click("Onayla ve hesapla")
        self.click("Yeni veride sına")
        dialog = p.follow_dialog
        d = dialog.design
        self.assertIsNone(d.values())
        d.toggle.invoke()
        self.root.update()
        self.assertTrue(d.panel.winfo_ismapped())
        self.assertTrue(dialog.out.winfo_ismapped())
        with self.assertRaisesRegex(ValueError,"sampling"):
            d.values()
        for v in d.confirmations.values():
            v.set(True)
        for v in d.sizes:
            v.set("3")
        d.bounds["lower"].set("0")
        d.bounds["upper"].set("400")
        d.population.set("Test")
        for k,v in dict(direction=">",threshold=150,minimum=2,tests=3,
                        bias="Gündüz",alternative="Cihaz").items():
            dialog.fields[k].set(v)
        with patch.object(dialog,"save",return_value=True):
            self.click("Planı kaydet")
        with patch("tabular.followup_ui.filedialog.askopenfilename",
                   return_value=Path("examples/measurement-followup.csv")):
            self.click("Yeni dosyayı aç")
        self.click("Onayla ve sına")
        self.assertEqual(dialog.result["interval"]["alpha"],"1/60")
        self.assertIn("Eşik aralığın içinde",dialog.out.get("1.0","end"))

    def test_followup(self):
        self.click("Verimi açıkla")
        p = self.guide.inspector
        self.click("Örneği aç")
        self.click("Seçimi incele")
        self.click("Onayla ve hesapla")
        original = p.report
        self.click("Yeni veride sına")
        dialog = p.follow_dialog
        for key,value in dict(direction="<",threshold="250",minimum=2,tests=2,
                              bias="Katılmayanlar",alternative="Farklı cihaz").items():
            dialog.fields[key].set(value)
        with TemporaryDirectory() as folder:
            plan, data, result, overlap = [Path(folder)/n for n in ("plan","data","result","overlap")]
            data.write_bytes(b"id,value,unit\n09,100,ms\n10,0.2,s")
            overlap.write_bytes(b"id,value,unit\n01,100,ms\n10,0.2,s")
            with patch("tabular.followup_ui.filedialog.asksaveasfilename",side_effect=[plan,result]), \
                 patch("tabular.followup_ui.filedialog.askopenfilename",side_effect=[data,overlap,plan,data,result]), \
                 patch("tabular.followup_ui.messagebox.askyesno",return_value=True), \
                 patch("tabular.followup_ui.messagebox.showerror") as error:
                self.click("Planı kaydet")
                self.click("Yeni dosyayı aç")
                self.assertIsNone(dialog.result)
                self.click("Onayla ve sına")
                self.assertEqual(dialog.result["gap"],"-100")
                self.assertIn("tesadüfi",dialog.out.get("1.0","end"))
                self.click("Sonucu kaydet")
                self.click("Yeni dosyayı aç")
                error.assert_called_once()
                self.assertIsNone(dialog.result)
                self.assertTrue(dialog.run.instate(["disabled"]))
                dialog.win.destroy()
                self.click("Yeni veride sına")
                self.click("Kayıtlı planı aç")
                self.click("Yeni dosyayı aç")
                self.click("Kaydı yeniden sına")
                self.assertIn("yeniden hesaplandı",p.follow_dialog.out.get("1.0","end"))
                self.assertIs(original,p.report)

    def test_compare_trends(self):
        self.click("Verimi açıkla")
        p = self.guide.inspector
        p.load(Path("examples/trend-comparison.csv"))
        p.question.set("eğilim")
        self.click("Hesap öner")
        p.axis.set("date")
        self.click("Eğilimi ikinci bir yöntemle karşılaştır")
        self.click("Seçimi incele")
        self.assertIn("tüm tarih çiftlerinin",p.out.get("1.0","end"))
        self.click("Onayla ve hesapla")
        self.assertIn("ters yön",p.out.get("1.0","end"))
        self.assertIn("2024-03-03",p.out.get("1.0","end"))
        from tabular.ui import explain
        self.assertIn("opposite directions",explain(p.report,"en"))
        p.details.invoke()
        self.assertIn("Theil–Sen",p.out.get("1.0","end"))
        self.click("Grafik")
        canvas = p.chart.canvas
        descending, ascending = canvas.find_withtag("fit")
        self.assertEqual(canvas.coords(descending)[::2],canvas.coords(ascending)[::2])
        self.assertGreater(canvas.coords(descending)[3],canvas.coords(descending)[1])
        self.assertLess(canvas.coords(ascending)[3],canvas.coords(ascending)[1])
        self.assertEqual(len(p.chart.points),6)
        p.compare_box.invoke()
        self.assertIsNone(p.report)
        self.assertFalse(p.chart.win.winfo_exists())

    def test_repeated_days(self):
        self.click("Verimi açıkla")
        p = self.guide.inspector
        p.load(Path("examples/repeated-days.csv"))
        p.controls[2][1].set("ms")
        p.question.set("eğilim")
        self.click("Hesap öner")
        p.axis.set("date")
        p.preview()
        self.assertTrue(p.run.instate(["disabled"]))
        self.click("Günlük ortalama")
        p.preview()
        self.assertIn("8 ölçüm, 4 gün", p.out.get("1.0","end"))
        p.run.invoke()
        self.assertIn("Yön tersine", p.out.get("1.0","end"))
        from tabular.ui import explain
        self.assertIn("direction reverses",explain(p.report,"en"))
        p.details.invoke()
        self.assertIn("#2, #3, #4 → 10 ms · #4 / #2",p.out.get("1.0","end"))
        self.root.update()
        self.click("Grafik")
        self.assertEqual(len(p.chart.points),8)
        for (x,y), records in p.chart.points.items():
            p.chart.canvas.event_generate("<Button-1>",x=x,y=y)
            self.assertIn(f"#{records[0][0]} ",p.chart.note.get())
        p.average_days.set(False)
        self.assertIsNone(p.report)
        self.assertFalse(p.chart.win.winfo_exists())

    def test_daily_scenario(self):
        self.click("Verimi açıkla")
        p = self.guide.inspector
        p.load(Path("examples/daily-gaps.csv"))
        p.question.set("eğilim")
        self.click("Hesap öner")
        p.axis.set("date")
        p.preview()
        p.run.invoke()
        self.assertIn("3 gün", p.out.get("1.0","end"))
        self.assertNotIn("daily", p.report["result"])
        p.daily_limits[0].set("0")
        self.assertIsNone(p.report)
        with patch("tabular.ui.messagebox.showerror") as error:
            p.preview()
            error.assert_called_once()
        self.assertTrue(p.run.instate(["disabled"]))
        p.daily_limits[1].set("12")
        p.preview()
        self.assertIn("her gün bir değer",p.out.get("1.0","end"))
        p.run.invoke()
        self.assertIn("Hem düşüş",p.out.get("1.0","end"))
        p.details.invoke()
        self.assertIn("= -3/14",p.out.get("1.0","end"))
        from tabular.ui import explain
        self.assertIn("Both a decrease",explain(p.report,"en"))
        p.daily_limits[1].set("8")
        self.assertIsNone(p.report)
        p.method.current(0)
        self.assertEqual([v.get() for v in p.daily_limits],["",""])

    def test_relationship_plot(self):
        self.click("Verimi açıkla")
        p = self.guide.inspector
        p.load(None,b"value,day,other\n4,2024-03-01,1\n2,2024-02-29,2\n0,2024-02-28,3\n6,2024-03-02,0")
        p.question.set("eğilim")
        self.click("Hesap öner")
        self.assertTrue(p.axis_box.winfo_ismapped())
        p.axis.set("day")
        self.click("Seçimi incele")
        self.click("Onayla ve hesapla")
        self.assertEqual(p.report["result"]["slope"],"2")
        self.click("Grafik")
        x,y = next(iter(p.chart.points))
        p.chart.canvas.event_generate("<Button-1>",x=x,y=y)
        self.assertIn("#1",p.chart.note.get())
        p.question.set("ilişki")
        self.assertFalse(p.chart.win.winfo_exists())
        self.click("Hesap öner")
        p.axis.set("other")
        self.click("Seçimi incele")
        self.click("Onayla ve hesapla")
        self.assertEqual(p.report["result"]["rho"],"-1")
