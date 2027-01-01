"""Bilingual experiment editor and statistics. LMFDB requests require explicit approval."""
import csv
import json
import sqlite3
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
from tkinter.scrolledtext import ScrolledText

from . import replay, comparison_ui, pattern_ui, chart, transfer, ledger, lmfdb, review_ui
from .history import review as review_links
from .messages import LABELS, HINTS
from .session import prepare
from .specs import SPECS, field_text, parse_field, parse_fields
from .statistics import summarize
from .routing import suggest


def dump(value):
    return json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)


class Notebook:
    def __init__(self, parent, language, path=ledger.DEFAULT, *, template="A", question=""):
        self.question = question
        self.en = language == "en"
        self.path = path
        self.win = tk.Toplevel(parent)
        self.win.title(self.t("Deney defteri", "Experiment notebook"))
        self.win.geometry("1030x750")
        self.win.transient(parent)
        self.win.grab_set()
        header = ttk.Frame(self.win, padding=10)
        header.pack(fill="x")
        self.names = list(SPECS)
        self.menu = ttk.Combobox(header, state="readonly", width=39,
                                 values=[self.label(k) for k in self.names])
        self.menu.pack(side="left")
        self.menu.bind("<<ComboboxSelected>>", lambda _: self.form())
        self.menu.current(self.names.index(template))
        ttk.Button(header, text=self.t("Şablon öner", "Suggest template"),
                   command=self.route).pack(side="left", padx=6)
        ttk.Button(header, text=self.t("İstatistikler", "Statistics"),
                   command=self.stats).pack(side="right")
        ttk.Button(header, text=self.t("Yeni deney", "New experiment"),
                   command=self.new_trial).pack(side="right", padx=5)
        note = self.t(ledger.NOTE + " Tuttu ≠ kanıtlandı.",
                      "These statistics measure reliability across scenarios. A match is not a proof.")
        tk.Label(self.win, text=note, anchor="w", bg="#fff1cc", fg="#553500",
                 padx=12, pady=9, wraplength=970).pack(fill="x")
        self.body = ttk.Frame(self.win, padding=12)
        self.body.pack(fill="both", expand=True)
        self.form()

    def t(self, tr, en):
        return en if self.en else tr

    def new_trial(self):
        self.question = ""
        self.form()

    def route(self):
        problem = simpledialog.askstring(self.win.title(), self.t(
            "Sorunu yaz. Yalnızca cihazında uygun bir şablon aranır.",
            "Describe your question. Matching runs locally."), parent=self.win)
        if not problem:
            return
        candidate = suggest(problem)
        if candidate is None:
            messagebox.showinfo(self.win.title(), self.t(
                "Tek bir şablon belirlenemedi. Listeden kendin seçebilirsin.",
                "No unique suggestion. Choose a template from the list."), parent=self.win)
            return
        kind, cue = candidate
        prompt = self.t("Eşleşme", "Match") + f" · {cue}\n{self.label(kind)}\n\n"
        prompt += self.t("Kaydedilmemiş formu kapatıp boş bir deney açmak ister misin?",
                         "Discard any unsaved form and start a blank experiment?")
        if messagebox.askyesno(self.win.title(), prompt, parent=self.win):
            self.question = problem.strip()
            self.menu.current(self.names.index(kind))
            self.form()

    def label(self, key):
        if key in LABELS:
            return self.t(*LABELS[key])
        prefix, _, p = key.partition("@")
        if prefix in ("ramified", "divides_level") and p.isdigit():
            return f"p={p} · {self.label(prefix)}"
        return key

    def clear(self):
        for child in self.body.winfo_children():
            child.destroy()

    def field(self, parent, key, value="", caption=None):
        ttk.Label(parent, text=caption or self.label(key)).pack(anchor="w", pady=(4, 1))
        if key == "representation":
            self.rules = {self.label(k): k for k in ("permutation", "standard", "manual")}
            widget = ttk.Combobox(parent, values=list(self.rules), state="readonly")
            if value:
                widget.set(self.label(value))
        else:
            widget = ttk.Entry(parent)
            widget.insert(0, field_text(value))
        widget.pack(fill="x")
        return widget

    def form(self, example=False, manual=False, restore=None):
        self.clear()
        self.kind = self.names[self.menu.current()]
        self.example, self.manual = example, manual
        if not restore or manual:
            self.source = None
        fields, observed, _, initial, actual = SPECS[self.kind]
        if manual:
            fields = (*fields, "expected_text")
            observed = ("observed_text",)
        previous, prior_obs, theorem, method, extra = restore or (
            initial if example else {}, actual if example else {}, "", "", "")
        if example and not restore:
            theorem = self.label(self.kind)
            method = self.t("Örnek veri ve yerel hesap", "Example data and local calculation")
        if self.question and not example:
            ttl = self.t("Sorun · ", "Question · ") + self.question
            ttk.Label(self.body, text=ttl[:200], wraplength=980, foreground="#006c63").pack(anchor="w")
        ttk.Label(self.body, text=self.t(*HINTS[self.kind]), wraplength=980).pack(anchor="w")
        bar = ttk.Frame(self.body)
        bar.pack(fill="x", pady=6)
        ttk.Button(bar, text=self.t("Örnek yükle", "Load example"),
                   command=lambda: self.form(True)).pack(side="left")
        if self.kind == "free" and not example:
            ttk.Button(bar, text=self.t("Örüntü ara", "Find a pattern"),
                       command=lambda: pattern_ui.open_search(self)).pack(side="left")
        if self.kind != "free" and not manual:
            ttk.Button(bar, text=self.t("Elle karşılaştır", "Compare manually"),
                       command=self.manual_form).pack(side="left", padx=8)
        if self.kind in "ABCE" and not manual and not example:
            self.source_button = ttk.Button(bar, text="LMFDB", command=self.import_lmfdb,
                                            state="disabled" if self.source else "normal")
            self.source_button.pack(side="left")
        if example:
            ttk.Label(bar, text=self.t("Örnek · istatistik dışı", "Example · excluded from statistics"),
                      foreground="#905000").pack(side="right")
        bottom = ttk.Frame(self.body)
        bottom.pack(side="bottom", fill="x", pady=5)
        ttk.Button(bottom, text=self.t("Tahmini ve gözlemi karşılaştır", "Compare prediction and observation"),
                   command=self.preview).pack(side="right")
        ttk.Label(bottom, text=self.t("Eksik ölçümü boş bırak. Kaynak eşleşmesi destek anlamına gelmez.",
                                      "Leave missing observations blank. Source matches do not establish support.")).pack(side="left")
        cols = ttk.Frame(self.body)
        cols.pack(fill="both", expand=True)
        cols.columnconfigure((0, 1), weight=1, uniform="columns")
        left = ttk.LabelFrame(cols, text=self.t("Girdi ve tahmin kuralı", "Input and prediction rule"), padding=8)
        right = ttk.LabelFrame(cols, text=self.t("Bağımsız gözlem", "Independent observation"), padding=8)
        left.grid(row=0, column=0, sticky="new", padx=4)
        right.grid(row=0, column=1, sticky="new", padx=4)
        self.theorem = self.field(left, "", theorem, self.t("Teorem veya formül adı", "Theorem or formula name"))
        self.fields = {k: self.field(left, k, previous.get(k, "")) for k in fields}
        self.method = self.field(right, "", method, self.t("Ölçüm yöntemi ve kaynak", "Measurement method and source"))
        self.observed = {k: self.field(right, k, prior_obs.get(k, "")) for k in observed}
        ttk.Label(right, text=self.t("Ek koşullar · her satıra bir soru",
                                     "Additional conditions · one question per line")).pack(anchor="w", pady=(9, 1))
        self.extra = tk.Text(right, height=3, width=30)
        self.extra.insert("1.0", extra)
        self.extra.pack(fill="x")
        hint = self.t("Listeler için 5,7 ve eşlemeler için 5:-2,7:0 yaz. Kesirleri listelerde çift tırnak içine al. "
                      "Elle girilen LMFDB değerlerinde etiketi ve kaynağı belirt. Koşulları sonraki adımda değerlendir.",
                      'Use 5,7 for lists and 5:-2,7:0 for maps. Quote fractions in lists. '
                      'Identify the label and source for manual LMFDB values. Review conditions on the next page.')
        if manual:
            hint = self.t("Yerel hesap yapılmayacak. Beklenen ve gözlenen metinler birebir karşılaştırılır.",
                          "Manual mode compares the expected and observed text literally. No local calculation.")
        ttk.Label(right, text=hint, wraplength=420, justify="left").pack(anchor="w", pady=8)

    def import_lmfdb(self):
        from concurrent.futures import ThreadPoolExecutor
        kind = self.kind
        fields, observed, *_ = snapshot = self.values()
        curve = fields.get("label", "").strip()
        if kind == "A" and not curve:
            messagebox.showinfo("LMFDB", self.t("Önce eğri etiketini gir (11.a1).",
                                               "Enter a curve label first (11.a1)."), parent=self.win)
            return
        prompt = self.t("Yeni form etiketi (11.2.a.a)", "Newform label (11.2.a.a)")
        if kind == "A":
            prompt += self.t(" · yalnız eğri için boş bırak", " · leave blank for curve only")
        form = simpledialog.askstring("LMFDB", prompt, parent=self.win)
        if form is None:
            return
        form = form.strip()
        request = fields.get("primes", "")
        if form and kind in ("C", "E"):
            request = simpledialog.askstring("LMFDB", self.t("Katsayı indisleri (2,3,5)",
                                             "Coefficient indices (2,3,5)"), parent=self.win)
            if request is None:
                return
        try:
            numbers = parse_field("primes", request) if form else []
        except ValueError:
            return self.source_error()
        labels = ", ".join(filter(None, (curve, form)))
        if not labels or not messagebox.askyesno("LMFDB", self.t(
                "Yalnızca şu etiketler LMFDB'ye gönderilsin mi?",
                "Send only these labels to LMFDB?") + "\n" + labels, parent=self.win):
            return
        button = self.source_button
        button.configure(state="disabled", text=self.t("Alınıyor…", "Loading…"))
        executor = ThreadPoolExecutor(max_workers=1)
        future = executor.submit(lmfdb.fetch, kind, curve, form, numbers)
        executor.shutdown(wait=False)

        def finish():
            if not button.winfo_exists():
                return
            if not future.done():
                self.win.after(75, finish)
                return
            button.configure(state="normal", text="LMFDB")
            if self.values() != snapshot:
                return self.source_error()
            try:
                info = future.result()
                lmfdb.merge(info, parse_fields(fields), parse_fields(observed))
            except (ValueError, KeyError, TypeError, OSError, RecursionError, OverflowError):
                return self.source_error()
            warning = self.t("Kaynak eşleşmesi iddiayı doğrulamaz. Bu veriler forma eklensin mi?",
                             "A source match does not verify the claim. Add these values to the form?")
            if not messagebox.askyesno("LMFDB", warning + "\n" + dump(info), parent=self.win):
                return
            self.source = info
            widgets = {**self.fields, **self.observed}
            for key, value in info["values"].items():
                if key == "coefficients":
                    value = {**parse_fields(observed).get(key, {}), **value}
                widgets[key].delete(0, "end")
                widgets[key].insert(0, field_text(value))
            if not self.method.get():
                self.method.insert(0, "LMFDB · " + labels)
            button.configure(state="disabled")
        self.win.after(75, finish)

    def source_error(self):
        messagebox.showerror("LMFDB", self.t(
            "Veri eklenmedi. Etiketi, indisleri, bağlantıyı ve çakışan girdileri kontrol et.",
            "No data added. Check labels, indices, connectivity and conflicting fields."), parent=self.win)

    def values(self):
        fields = {k: w.get() for k, w in self.fields.items()}
        if "representation" in fields:
            fields["representation"] = self.rules.get(fields["representation"], "")
        return (fields, {k: w.get() for k, w in self.observed.items()}, self.theorem.get(),
                self.method.get(), self.extra.get("1.0", "end").strip())

    def manual_form(self):
        self.form(self.example, True, self.values())

    def preview(self):
        data, obs, name, method, extra = self.values()
        try:
            preview = prepare(self.kind, name, data, obs, method, self.example, extra, self.manual)
            if self.source:
                current = parse_fields({**data, **obs})
                if lmfdb.merge(self.source, current, {}) != current:
                    return self.source_error()
                if "primes" in current and "coefficients" in self.source["values"]:
                    if set(current["primes"]) != set(self.source["sources"][-1]["indices"]):
                        return self.source_error()
                preview.comparison.observation["lmfdb"] = self.source
            if self.question and not self.example:
                preview.data["research_question"] = self.question
            dump(preview.comparison.observation)
        except (ValueError, TypeError, KeyError, IndexError, SyntaxError, ArithmeticError, RecursionError):
            return messagebox.showerror(self.win.title(), self.t(
                "Teorem adını, yöntemi ve girdi biçimini kontrol et. Desteklenmeyen hesaplarda elle karşılaştırmayı seç.",
                "Check the theorem name, method and field formats. Choose manual comparison for unsupported calculations."),
                parent=self.win)
        self.review(preview, (data, obs, name, method, extra))

    def review(self, preview, original, back=None):
        self.clear()
        c = preview.comparison
        title = preview.theorem + "  ·  " + self.label(c.outcome)
        if preview.example:
            title += self.t("  ·  Örnek", "  ·  Example")
        ttk.Label(self.body, text=title, font=("Arial", 14, "bold")).pack(anchor="w")
        controls = ttk.Frame(self.body)
        controls.pack(side="bottom", fill="x", pady=6)
        ttk.Button(controls, text=self.t("Geri", "Back"),
                   command=back or (lambda: self.form(self.example, self.manual, original))).pack(side="left")
        self.approve = tk.BooleanVar(value=False)
        ttk.Checkbutton(controls, text=self.t("Sonucu ve sınıflandırmayı onaylıyorum",
                                             "I confirm the outcome and classification"),
                        variable=self.approve).pack(side="left", padx=12)
        ttk.Button(controls, text=self.t("Deneyi kaydet", "Save experiment"),
                   command=lambda: self.commit(preview)).pack(side="right")
        box = ttk.Frame(self.body)
        box.pack(fill="both", expand=True, pady=8)
        right = ttk.Frame(box, width=410)
        right.pack(side="right", fill="y", padx=8)
        self.classification = ttk.Combobox(right, width=38, state="readonly",
            values=[self.label(key) for key in ("unclassified", *ledger.CLASSES)])
        self.classification.current(0)
        if c.outcome == "mismatched":
            ttk.Label(right, text=self.t("Farkın olası nedeni", "Possible cause")).pack(anchor="w")
            self.classification.pack(fill="x")
        ttk.Label(right, text=self.t("Koşullar · karşılaştırmanın kapsamını belirler",
                                     "Conditions · define the scope of comparison")).pack(anchor="w", pady=6)
        canvas = tk.Canvas(right, width=405, height=250, highlightthickness=0)
        scroll = ttk.Scrollbar(right, command=canvas.yview)
        scroll.pack(side="right", fill="y")
        canvas.config(yscrollcommand=scroll.set)
        canvas.pack(fill="both", expand=True)
        questions = ttk.Frame(canvas)
        canvas.create_window(0, 0, anchor="nw", window=questions, width=400)
        questions.bind("<Configure>", lambda _: canvas.configure(scrollregion=canvas.bbox("all")))
        self.answers = {}
        for key in preview.questions:
            ttk.Label(questions, text=self.label(key), wraplength=385).pack(anchor="w", pady=(7, 1))
            row = ttk.Frame(questions)
            row.pack(fill="x")
            self.answers[key] = var = tk.StringVar(value="?")
            for code, label in zip(("y", "n", "?"), self.t(("Evet", "Hayır", "Bilmiyorum"), ("Yes", "No", "I don't know"))):
                ttk.Radiobutton(row, variable=var, text=label, value=code).pack(side="left", padx=5)
        details = self.describe(preview.data, c.prediction, c.observation, c.difference, preview.method)
        self.show_text(box, self.comparison_text(c) + "\n\n" + details)

    def comparison_text(self, comparison):
        lines = [self.t("Yalnızca girilen örnekler karşılaştırıldı. Koşulları ayrıca denetle.",
                        "Only the supplied cases were compared. Check assumptions separately.")]
        for key, expected in comparison.prediction.items():
            observed = comparison.observation.get(key)
            if key.startswith("integral["):
                expected = self.t("cebirsel tam sayı", "algebraic integer")
            if isinstance(observed, dict):
                if key.startswith("a_p"):
                    observed = observed.get("coefficient")
                elif key.startswith("N["):
                    observed = observed.get("points")
            if key == "rank_lower_bound":
                expected = expected["at_most"]
            if key.startswith(("abs[", "zero[", "rank_lower_bound")):
                operator = "≤" if not key.startswith("zero[") else "≈"
            elif key.startswith("trace["):
                operator = "∈"
            else:
                operator = "="
            if key in comparison.missing:
                status = "inconclusive"
            elif key in comparison.difference:
                status = "mismatched"
            else:
                status = "matched"
            actual = "?" if observed is None else observed
            target = "?" if expected is None else expected
            lines.append(f"{key} · {actual} {operator} {target} ?   {self.label(status)}")
        nearest = comparison.observation.get("nearest")
        if nearest:
            lines.append(self.t("Sınıra en yakın indis", "Index nearest the bound") +
                         f" · n={nearest['n']} · Δ={nearest['margin']}")
        return "\n".join(lines)

    def describe(self, inputs, prediction, observation, difference, method):
        groups = [(self.t("Girdi", "Input"), inputs), (self.t("Tahmin", "Prediction"), prediction),
                  (self.t("Gözlem", "Observation"), observation), (self.t("Fark", "Difference"), difference)]
        return method + "\n\n" + "\n\n".join(title + "\n" + dump(data) for title, data in groups)

    def show_text(self, parent, value):
        text = ScrolledText(parent, width=45, height=12, wrap="word", font=("TkFixedFont", 10))
        text.insert("1.0", value)
        text.config(state="disabled")
        text.pack(fill="both", expand=True)
        return text

    def commit(self, preview):
        answers = {k: {"?": None, "y": True, "n": False}[v.get()] for k, v in self.answers.items()}
        category = (None, *ledger.CLASSES)[self.classification.current()]
        try:
            record = preview.record(answers, category)
            ledger.save(record, path=self.path, confirmed=self.approve.get())
        except (ValueError, OSError, sqlite3.Error) as error:
            messagebox.showerror(self.win.title(), self.t("Kaydedilmedi. Onayı ve dosyayı kontrol et.",
                "Not saved. Check confirmation and file access.") + "\n" + str(error), parent=self.win)
            return
        self.stats(record["id"])

    def exchange(self, importing):
        dialog = filedialog.askopenfilename if importing else filedialog.asksaveasfilename
        name = dialog(parent=self.win, defaultextension=".json",
                      filetypes=[("JSON", "*.json"), ("CSV", "*.csv")])
        if not name:
            return
        try:
            if not importing:
                transfer.export_file(self.path, name)
                return
            rows = transfer.read_file(name)
            prompt = self.t("Yalnızca güvendiğin kayıtları ekle. Sonuçlar yeniden hesaplanmaz. "
                            "Yanıtları ve çürütme işaretlerini kabul ediyor musun?",
                            "Import trusted records only. Results are not recomputed. "
                            "Accept answers and refutations?") + f" · {name} · {len(rows)}"
            if messagebox.askyesno(self.win.title(), prompt, parent=self.win):
                added = transfer.restore(self.path, rows, confirmed=True)
                self.stats()
                messagebox.showinfo(self.win.title(), self.t("Eklenen", "Added") +
                                    f" · {added} / {len(rows)}", parent=self.win)
        except (ValueError, TypeError, RecursionError, OverflowError, OSError, sqlite3.Error, csv.Error):
            messagebox.showerror(self.win.title(), self.t(
                "Aktarım başarısız. Dosya biçimini, boyutu, izinleri ve çakışan kimlikleri kontrol et.",
                "Transfer failed. Check format, size, permissions and conflicting IDs."), parent=self.win)

    def stats(self, saved="", review=False):
        try:
            records, damaged = ledger.read(self.path)
            links = review_links(self.path, records)
            reasons = links[2]
        except (sqlite3.Error, OSError) as error:
            messagebox.showerror(self.win.title(), str(error), parent=self.win)
            return
        self.clear()
        stats = summarize(r for r in records if r["id"] not in reasons)
        if saved:
            ttk.Label(self.body, text=self.t("Kaydedildi · ", "Saved · ") + saved).pack(anchor="w")
        summary = self.t("Oran = tutan / toplam (belirsizler dahil). Örnekler hariç",
                         "Rate = matched / total (including inconclusive). Examples excluded")
        ttk.Label(self.body, text=f"{summary} · {stats['excluded']}   |   " +
                  self.t("Bozuk kayıt", "Damaged records") + f" · {damaged}").pack(anchor="w", pady=6)
        if reasons:
            ttk.Label(self.body, text=self.t("Yeniden incelenecek · oranlardan çıkarıldı",
                                             "Needs review · excluded from rates") + f" · {len(reasons)}").pack(anchor="w")
        review_ui.suggestion(self, records, reasons)
        tabs = ttk.Notebook(self.body)
        tabs.pack(fill="both", expand=True)
        main, breakdown, gaps, history = [ttk.Frame(tabs) for _ in range(4)]
        for tab, title in zip((main, breakdown, gaps, history), self.t(
                ("Teoremler", "Koşullar", "Farklar", "Tüm kayıtlar"),
                ("Theorems", "Conditions", "Differences", "All records"))):
            tabs.add(tab, text=title)
        links_tab = ttk.Frame(tabs, padding=8)
        tabs.add(links_tab, text=self.t("Bağlantılar", "Dependencies"))
        review_ui.review_panel(self, links_tab, records, links)
        timeline = ttk.Frame(tabs, padding=8)
        tabs.add(timeline, text=self.t("Aylık geçmiş", "Monthly history"))
        chart.render(self, timeline, records, reasons)
        if review:
            tabs.select(links_tab)
        headers = [self.t("Toplam", "Total"), *map(self.label, ledger.OUTCOMES), self.t("Oran", "Rate")]

        def table(tab, first, rows):
            names = [*first, *headers]
            tree = ttk.Treeview(tab, columns=names, show="headings")
            for label in names:
                tree.heading(label, text=label)
                tree.column(label, width=170 if label in first else 93, minwidth=55, anchor="w")
            bar = ttk.Scrollbar(tab, command=tree.yview)
            tree.configure(yscrollcommand=bar.set)
            bar.pack(side="right", fill="y")
            tree.pack(fill="both", expand=True)
            for labels, values in rows:
                rate = "—" if values["rate"] is None else f'{values["rate"]:.1%}'
                tree.insert("", "end", values=[*labels, values["total"],
                            *(values[key] for key in ledger.OUTCOMES), rate])

        name = self.t("Teorem", "Theorem")
        table(main, [name], (([key], v) for key, v in stats["theorems"].items()))
        answers = dict(zip((True, False, None), self.t(("Evet", "Hayır", "Bilmiyorum"),
                                                       ("Yes", "No", "Unknown"))))
        table(breakdown, [name, self.t("Koşul", "Condition"), self.t("Yanıt", "Answer")],
              (([key, self.label(k), answers[a]], v) for (key, k, a), v in stats["conditions"].items()))
        totals = " · ".join(f"{self.label(k or 'unclassified')} {v}" for k, v in stats["classes"].items())
        ttk.Label(gaps, text=totals, wraplength=920).pack(anchor="w", pady=5)
        review_ui.investigate_panel(self, gaps, records, reasons)
        self.show_text(gaps, "\n\n".join(
            f"{r['theorem']} · {r['id']} · {self.label(r['outcome'])} · "
            f"{self.label(r['discrepancy_class'] or 'unclassified')}\n{dump(r['difference'])}"
            for r in reversed(stats["differences"])))
        bar = ttk.Frame(history)
        bar.pack(fill="x")
        for importing, label in enumerate((self.t("Dışa aktar", "Export"), self.t("İçe aktar", "Import"))):
            ttk.Button(bar, text=label+" · JSON / CSV", command=lambda flag=importing: self.exchange(flag)).pack(side="left")
        ttk.Button(bar,text=self.t("Kuralları karşılaştır","Compare rules"),
                   command=lambda: comparison_ui.show(self,records,reasons)).pack(side="right")
        replay.panel(self,history,records)
        self.show_text(history, "\n\n".join(map(dump, reversed(records))))
