from pathlib import Path
from tempfile import TemporaryDirectory
import tkinter as tk
from tkinter import ttk
from unittest import TestCase
from unittest.mock import patch

from experiments import ledger
from experiments.session import prepare
from experiments.specs import SPECS
from experiments.statistics import summarize
from langlands_solver import LanglandsModelGUI


class StatisticsTests(TestCase):
    def test_months(self):
        from experiments.statistics import monthly
        row = dict(created_at="2025-02-01T00:10:00+02:00", theorem="T", is_example=False,
                   id="1", outcome="matched")
        rows = [row, dict(row, id="2", outcome="inconclusive"), dict(row,id="3",is_example=True),
                dict(row,id="4"), dict(row,id="5",theorem="U")]
        self.assertEqual(monthly(rows, {"4"}, "T"), [("2025-01", dict(total=2, matched=1,
                         mismatched=0, inconclusive=1, rate=.5))])

    def test_denominators(self):
        def row(answer, value, example=False, name="T"):
            preview = prepare("free", name, {"description":"x", "expected_text":"1"},
                              {"observed_text":value}, "manual", example, "good")
            return preview.record({"good":answer}, "missing_condition" if value == "0" else None)
        results = summarize([row(True, "1"), row(False, "0"), row(None, ""),
                             row(None, "1"), row(False, "1", True), row(True, "1", name="U")])
        self.assertEqual(results["theorems"]["T"], dict(total=4, matched=2, mismatched=1,
                                                       inconclusive=1, rate=.5))
        for answer, rate in ((True, 1), (False, 0), (None, .5)):
            self.assertEqual(results["conditions"]["T", "good", answer]["rate"], rate)
        self.assertEqual(results["classes"]["missing_condition"], 1)
        self.assertEqual(len(results["differences"]), 1)
        self.assertEqual(results["excluded"], 1)
        self.assertEqual(results["theorems"]["U"]["total"], 1)


class DesktopExperiments(TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(str(exc))
        self.addCleanup(self.root.destroy)
        self.app = LanglandsModelGUI(self.root)
        self.addCleanup(self.app.pool.shutdown)
        self.errors = []
        self.root.report_callback_exception = lambda *args: self.errors.append(args)
        self.root.update()

    def click(self, parent, label):
        def walk(widget):
            for child in widget.winfo_children():
                if isinstance(child, (tk.Button, ttk.Button)) and child.winfo_ismapped():
                    yield child
                yield from walk(child)
        options = {w.cget("text"): w for w in walk(parent)}
        self.assertIn(label, options)
        options[label].invoke()
        self.root.update()
        self.assertEqual(self.errors, [])

    @patch("urllib.request.urlopen", side_effect=AssertionError("offline"))
    @patch("experiments.ui.messagebox.showerror")
    def test_templates(self, errors, request):
        with TemporaryDirectory() as folder:
            for en in (False, True):
                if en:
                    self.click(self.root, "English")
                self.click(self.root, "Experiment notebook" if en else "Deney defteri")
                book = self.app.guide.experiments
                book.path = Path(folder) / "ledger.db"
                for i, kind in enumerate(SPECS):
                    book.menu.current(i)
                    book.menu.event_generate("<<ComboboxSelected>>")
                    self.root.update()
                    self.click(book.win, "Load example" if en else "Örnek yükle")
                    self.click(book.win, "Compare prediction and observation" if en else "Tahmini ve gözlemi karşılaştır")
                    self.assertFalse(errors.called, errors.call_args)
                    if i == 0:
                        self.click(book.win, "Save experiment" if en else "Deneyi kaydet")
                        errors.assert_called_once()
                        errors.reset_mock()
                    if kind == "E":
                        book.classification.current(3)
                    book.approve.set(True)
                    self.click(book.win, "Save experiment" if en else "Deneyi kaydet")
                    self.assertFalse(errors.called, errors.call_args)
                    records, damaged = ledger.read(book.path)
                    self.assertEqual(records[-1]["template"], kind)
                    self.assertEqual(damaged, 0)
                    if kind == "E":
                        self.assertEqual(records[-1]["discrepancy_class"], "counterexample_candidate")
                self.assertFalse(summarize(records)["theorems"])
                book.win.destroy()
                self.root.update()
            request.assert_not_called()

    def test_transfer(self):
        from tests.test_ledger import sample
        with TemporaryDirectory() as folder:
            self.click(self.root, "Deney defteri")
            book = self.app.guide.experiments
            book.path = Path(folder)/"db"
            ledger.save(sample(), confirmed=True, path=book.path)
            self.click(book.win, "İstatistikler")
            name = str(Path(folder)/"copy.csv")
            with patch("experiments.ui.filedialog.asksaveasfilename", return_value=name):
                book.exchange(False)
            book.path = Path(folder)/"new"
            with patch("experiments.ui.filedialog.askopenfilename", return_value=name), \
                    patch("experiments.ui.messagebox.askyesno", side_effect=[False,True]), \
                    patch("experiments.ui.messagebox.showinfo"):
                book.exchange(True)
                self.assertFalse(book.path.exists())
                book.exchange(True)
            self.assertEqual(len(ledger.read(book.path)[0]),1)

    def test_real_record_and_statistics(self):
        with TemporaryDirectory() as folder:
            self.click(self.root, "Deney defteri")
            book = self.app.guide.experiments
            book.path = Path(folder) / "real.db"
            book.theorem.insert(0, "E")
            book.fields["curve"].insert(0, "-1,0")
            book.fields["primes"].insert(0, "5,7")
            book.observed["coefficients"].insert(0, "5:-2,7:1")
            book.method.insert(0, "independent table")
            self.click(book.win, "Tahmini ve gözlemi karşılaştır")
            book.answers["divides_level@5"].set("n")
            book.answers["divides_level@7"].set("y")
            book.classification.current(2)
            book.approve.set(True)
            self.click(book.win, "Deneyi kaydet")
            rows, bad = ledger.read(book.path)
            self.assertEqual(bad, 0)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["discrepancy_class"], "missing_condition")
            self.assertIn("a_p[7]", rows[0]["difference"])
            self.assertFalse(rows[0]["is_example"])
            stats = summarize(rows)
            self.assertEqual(stats["conditions"]["E", "divides_level@5", False]["rate"], 0)
            self.assertEqual(stats["conditions"]["E", "divides_level@7", True]["mismatched"], 1)
            self.assertEqual(stats["conditions"]["E", "modular", None]["total"], 1)
            tabs = next(w for w in book.body.winfo_children() if isinstance(w, ttk.Notebook))
            self.assertEqual(len(tabs.tabs()), 6)
            for tab in tabs.tabs():
                tabs.select(tab)
                self.root.update()
            self.assertFalse(self.errors)

    @patch("experiments.ui.messagebox.askyesno", side_effect=[False, True])
    @patch("experiments.ui.simpledialog.askstring", return_value="Kritik çizgi")
    def test_routing_requires_confirmation(self, prompt, confirm):
        self.click(self.root, "Deney defteri")
        book = self.app.guide.experiments
        book.theorem.insert(0, "retain")
        self.click(book.win, "Şablon öner")
        self.assertEqual(book.theorem.get(), "retain")
        self.click(book.win, "Şablon öner")
        self.assertEqual(book.kind, "C")
        self.assertFalse(any(w.get() for w in book.fields.values()))

    @patch("experiments.ui.messagebox.askyesno", return_value=True)
    @patch("experiments.ui.simpledialog.askstring", return_value="11.2.a.a")
    @patch("experiments.lmfdb.urlopen")
    def test_lmfdb_review(self, get, prompt, confirm):
        from tests.test_lmfdb import CURVE, FORM, response
        from desktop_check import wait
        get.side_effect = [response(**CURVE), response(**FORM)]
        self.click(self.root, "Deney defteri")
        book = self.app.guide.experiments
        book.fields["label"].insert(0, "11.a1")
        book.fields["primes"].insert(0, "2,3")
        book.theorem.insert(0, "T")
        self.click(book.win, "LMFDB")
        wait(self.root, lambda: book.source is not None)
        self.assertEqual(confirm.call_count, 2)
        self.assertFalse(book.observed["independent_points"].get())
        with TemporaryDirectory() as folder:
            book.path = Path(folder) / "trial.db"
            self.click(book.win, "Tahmini ve gözlemi karşılaştır")
            book.approve.set(True)
            self.click(book.win, "Deneyi kaydet")
            record = ledger.read(book.path)[0][0]
            self.assertEqual(record["observation"]["lmfdb"]["sources"][1]["label"], "11.2.a.a")
            self.assertEqual(record["outcome"], "inconclusive")

    @patch("experiments.review_ui.messagebox.askyesno", return_value=True)
    def test_history_actions(self, confirm):
        from experiments.history import review
        from tests.test_ledger import sample
        with TemporaryDirectory() as folder:
            self.click(self.root, "English")
            self.click(self.root, "Experiment notebook")
            book = self.app.guide.experiments
            book.path = Path(folder)/"trials.db"
            for good in (True,False):
                ledger.save(sample(conditions={"P":good},inputs={"description":"trial"}), confirmed=True,path=book.path)
            self.click(book.win, "Statistics")
            def select(index):
                tabs = next(w for w in book.body.winfo_children() if isinstance(w,ttk.Notebook))
                tabs.select(4)
                fields = [w for w in tabs.nametowidget(tabs.select()).winfo_children() if isinstance(w,ttk.Combobox)]
                fields[index].current(0)
                fields[index].event_generate("<<ComboboxSelected>>")
                self.root.update()
            select(2)
            self.click(book.win, "Depend on this earlier trial")
            select(0)
            select(1)
            self.click(book.win, "Mark answer as refuted")
            self.assertEqual(len(review(book.path,ledger.read(book.path)[0])[2]),2)
            self.click(book.win,"Dependency graph")
            window = self.root.grab_current()
            self.assertIsInstance(window,tk.Toplevel)
            canvas = next(w for w in window.winfo_children() if isinstance(w,tk.Canvas))
            self.assertEqual(len(canvas.find_withtag("edge")),1)
            self.assertEqual(sum(canvas.itemcget(i,"text").endswith("Needs review")
                                 for i in canvas.find_all() if canvas.type(i)=="text"),2)
            window.destroy()
            book.win.grab_set()
            book.source = {"sources": ["previous"]}
            self.click(book.win, "Start follow-up")
            self.assertIsNone(book.source)
            self.assertEqual(book.extra.get("1.0", "end-1c"), "P")
            self.assertEqual(book.fields["description"].get(),"trial")
            self.assertFalse(book.observed["observed_text"].get())

    def test_sequence_holdout(self):
        with TemporaryDirectory() as folder:
            self.click(self.root,"English")
            self.click(self.root,"Experiment notebook")
            book = self.app.guide.experiments
            book.path = Path(folder)/"records.db"
            book.menu.current(book.names.index("free"))
            book.form()
            self.root.update()
            self.click(book.win,"Find a pattern")
            entries = [w for w in book.body.winfo_children() if isinstance(w,ttk.Entry)]
            entries[0].insert(0,"units")
            entries[1].insert(0,"1 4 9 16 25")
            self.click(book.win,"Generate proposals")
            self.assertEqual(str(entries[1]["state"]),"readonly")
            self.click(book.win,"Constant second difference · 2   →   36")
            area = book.body.winfo_children()[-1]
            values = [w for w in area.winfo_children() if isinstance(w,ttk.Entry)]
            values[0].insert(0,"37")
            values[1].insert(0,"manual")
            next(w for w in area.winfo_children() if isinstance(w,ttk.Checkbutton)).invoke()
            self.click(book.win,"Compare prediction and observation")
            book.approve.set(True)
            self.click(book.win,"Save experiment")
            record, = ledger.read(book.path)[0]
            self.assertEqual(record["difference"]["y[6]"]["gap"],"1")
            self.assertIsNone(record["discrepancy_class"])

    def test_comparison_panel(self):
        with TemporaryDirectory() as folder:
            self.click(self.root,"English")
            self.click(self.root,"Experiment notebook")
            book = self.app.guide.experiments
            book.path = Path(folder)/"records.db"
            for name, bound in (("First","2"),("Second","4")):
                preview = prepare("C",name,{"form":"F","bound":bound},{"coefficients":"2:3"},"manual")
                ledger.save(preview.record(dict.fromkeys(preview.questions, name=="First")),
                            confirmed=True,path=book.path)
            self.click(book.win,"Statistics")
            tabs = next(w for w in book.body.winfo_children() if isinstance(w,ttk.Notebook))
            tabs.select(3)
            self.root.update()
            self.click(book.win,"Compare rules")
            box = next(w for w in book.body.winfo_children() if isinstance(w,ttk.Combobox))
            self.assertIn("First · Second",box.get())
            self.click(book.win,"Return to statistics")

    def test_replay_screen(self):
        with TemporaryDirectory() as folder:
            self.click(self.root,"English")
            self.click(self.root,"Experiment notebook")
            book = self.app.guide.experiments
            book.path = Path(folder)/"records.db"
            item = prepare("free","Test",{"description":"x","expected_text":"3"},
                           {"observed_text":"4"},"manual")
            record = item.record({})
            ledger.save(record,confirmed=True,path=book.path)
            self.click(book.win,"Statistics")
            tabs = next(w for w in book.body.winfo_children() if isinstance(w,ttk.Notebook))
            tabs.select(3)
            self.root.update()
            self.click(book.win,"Replay calculation")
            self.assertTrue(any(str(w.cget("text")).startswith("Same output") for w in
                                book.body.winfo_children() if isinstance(w,ttk.Label)))
            self.assertEqual(ledger.read(book.path)[0],[record])
