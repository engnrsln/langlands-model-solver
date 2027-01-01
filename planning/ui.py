"""Bilingual desktop review of a local, user-supplied scenario table."""
import csv
import json
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from . import LIMIT, parse, compare

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/regions.csv"


class Planner:
    def __init__(self, root, language, question):
        self.language, self.question = language, question
        self.data = self.report = None
        self.example = False
        t = self.t
        w = self.win = tk.Toplevel(root)
        w.title(t("Bölgesel planları karşılaştır", "Compare regional plans"))
        w.geometry("990x700")
        w.minsize(760, 540)
        body = ttk.Frame(w, padding=14)
        body.pack(fill="both", expand=True)

        def label(text):
            ttk.Label(body, text=text, wraplength=720, justify="left").pack(anchor="w", pady=3)

        label(t("1   Bölge, yıl ve kaynak verilerini incele", "1   Review regions, years and resources"))
        row = ttk.Frame(body)
        row.pack(fill="x")
        ttk.Button(row, text=t("CSV / JSON aç", "Open CSV / JSON"), command=self.open).pack(side="left")
        ttk.Button(row, text=t("Örneği incele", "Inspect example"),
                   command=lambda: self.load(EXAMPLE)).pack(side="left", padx=6)
        self.status = ttk.Label(row, text=t("Dosya cihazında kalır.", "The file stays on this device."))
        self.status.pack(side="left")
        label(t("2   Tüm dönem için bütçeyi ve ortak maliyet birimini gir",
                "2   Enter a budget for the whole period and a common cost unit"))
        row = ttk.Frame(body)
        row.pack(fill="x")
        self.budget, self.unit = tk.StringVar(w), tk.StringVar(w)
        for name, var in [(t("Bütçe", "Budget"), self.budget), (t("Birim", "Unit"), self.unit)]:
            ttk.Label(row, text=name).pack(side="left")
            ttk.Entry(row, textvariable=var, width=18).pack(side="left", padx=6)
        self.rules = t(
            "Her yıl ayrı hesaplanır. Depolama ve iletim kaybı yok. Yalnızca belirtilen yönlerde aktarım var. "
            "Yerel talep önce karşılanır. Her maliyet bir kez yazılır. Her senaryo bütçeye uymalı.",
            "Years are independent. No storage or transmission losses. Only listed directions allow transfers. "
            "Local demand comes first. Count each cost once. Every scenario must fit the budget.")
        label(self.rules)
        row = ttk.Frame(body)
        row.pack(fill="x", pady=5)
        self.approved = tk.BooleanVar(w)
        ttk.Checkbutton(row, text=t("Verileri ve varsayımları inceledim", "I reviewed the data and assumptions"),
                        variable=self.approved).pack(side="left")
        self.run = ttk.Button(row, text=t("3   Karşılaştır", "3   Compare"), command=self.calculate, state="disabled")
        self.run.pack(side="left", padx=8)
        self.save = ttk.Button(row, text=t("Raporu kaydet", "Save report"), command=self.export, state="disabled")
        self.save.pack(side="left")
        self.warning = t("Kapsam yalnızca girilen senaryolar. Olasılıklar bilinmiyor. Sonuçlar kanıt veya yatırım onayı değildir.",
                         "Scope is limited to supplied scenarios. Probabilities are unknown. Results are neither proof nor investment approval.")
        label(self.warning)
        self.output = ScrolledText(body, wrap="word", font=("TkFixedFont", 11))
        self.output.pack(fill="both", expand=True)
        self.show(t("Kendi dosyanı hazırlamak için örneği incele. Her plan için aynı yılları, bölgeleri, kaynakları ve senaryoları kullan.",
                    "Inspect the example to prepare a file. Use the same years, regions, resources and scenarios across plans."))
        for var in (self.budget, self.unit):
            var.trace_add("write", self.changed)
        self.approved.trace_add("write", self.invalidate)

    def t(self, tr, en):
        return en if self.language == "en" else tr

    def show(self, text):
        self.output.config(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", self.question + "\n\n" + text)
        self.output.config(state="disabled")

    def changed(self, *_):
        self.approved.set(False)

    def invalidate(self, *_):
        self.save.config(state="disabled")
        self.run.config(state="normal" if self.data and self.approved.get() else "disabled")
        if self.report:
            self.report = None
            self.show(self.preview)

    def open(self):
        path = filedialog.askopenfilename(parent=self.win, filetypes=[("CSV / JSON", "*.csv *.json")])
        if path:
            self.load(Path(path))

    def error(self, exc):
        messagebox.showerror(self.win.title(), self.t("Dosyayı ve alanları kontrol et · ",
                                                     "Check the file and fields · ") + str(exc)[:180], parent=self.win)

    def load(self, path):
        self.data = self.report = None
        self.changed()
        self.show("")
        self.status.config(text="")
        try:
            with path.open("rb") as stream:
                raw = stream.read(LIMIT + 1)
            data = parse(raw)
        except (OSError, ValueError, RecursionError, csv.Error) as exc:
            return self.error(exc)
        self.data = data
        self.path = path
        self.example = path == EXAMPLE or any(r["source"] == "synthetic" for r in data["rows"])
        self.budget.set("20" if path == EXAMPLE else "")
        self.unit.set("M" if path == EXAMPLE else "")
        self.status.config(text=(self.t("ÖRNEK · ", "EXAMPLE · ") if self.example else "") + path.name[:34])
        a = data["axes"]
        head = self.t("plan / senaryo / yıl / bölge / kaynak", "plan / scenario / year / region / resource")
        self.preview = (head + "\n" + " × ".join(str(len(axis)) for axis in a.values()) +
                        f" = {len(data['rows'])}\n" + str(data["units"]) + "\nSHA256 " + data["sha256"] +
                        "\n\n" + raw.decode("utf-8-sig"))
        self.show(self.preview)

    def calculate(self):
        if not self.approved.get() or not self.data:
            return
        try:
            result = compare(self.data, self.budget.get(), self.unit.get())
        except ValueError as exc:
            return self.error(exc)
        t = self.t
        lines = [t("Bütçeye uyan ve başka bir planın gerisinde kalmayan seçenekler",
                   "Budget-feasible plans with no dominating alternative"),
                 ", ".join(result["frontier"]) or t("Yok", "None"),
                 t("Düşük maliyet ve her kaynakta düşük açık tercih edilir. Yüzdeler yıllık toplam talebin en kötü karşılanmayan payıdır.",
                   "Lower cost and lower gaps are preferred. Percentages show the worst unmet share of total annual demand for each resource.")]
        for p, plan in result["plans"].items():
            status = t("Bütçeyi aşıyor", "Over budget") if not plan["feasible"] else ""
            if plan.get("dominated_by"):
                status = t("Daha iyi seçenek · ", "Dominated by · ") + ", ".join(plan["dominated_by"])
            gaps = "  ".join(f"{k} {v:.3%}" for k, v in plan["worst_gap_share"].items())
            lines.append(f"{p}   {plan['peak_cost']} {result['cost_unit']}   {gaps}   {status}")
        lines.extend(["", t("Bölgesel açıklar olası bir dağılımı gösterir. Başka dağılımlar aynı toplamı verebilir.",
                            "Regional gaps show one allocation. Other allocations may yield the same total."),
                      t("Plan · Senaryo · Yıl · Kaynak · Arz / Talep · Açık · Bölge",
                        "Plan · Scenario · Year · Resource · Supply / Demand · Gap · Region")])
        for d in result["details"]:
            short = "  ".join(f"{k}={v}" for k,v in d["regional_gaps"].items() if v)
            lines.append(f"{d['plan']} · {d['scenario']} · {d['year']} · {d['resource']} ({self.data['units'][d['resource']]})"
                         f" · {d['supply']} / {d['demand']} · {d['gap']} · {short}")
        self.report = dict(question=self.question, is_example=self.example, assumptions=self.rules,
                           limitation=self.warning, input=self.data, result=result)
        self.show("\n".join(lines) + "\n\n" + self.preview)
        self.save.config(state="normal")

    def export(self):
        if not self.report:
            return
        path = filedialog.asksaveasfilename(parent=self.win, defaultextension=".json")
        if path:
            try:
                if Path(path).resolve() == self.path.resolve():
                    return self.error(self.t("Farklı bir dosya seç.", "Choose a different file."))
                Path(path).write_text(json.dumps(self.report, ensure_ascii=False, indent=2), encoding="utf-8")
            except OSError as exc:
                self.error(exc)
