"""Inspect local tables without sharing data with a provider."""
import csv
import json
from pathlib import Path
from fractions import Fraction
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
from .scope import selection, parse_request, describe
from .quality import warnings
from .redaction import summary as redacted_summary
from . import protocol_ui
from .protocol import describe as protocol_summary
from .methods import CATALOG, labels, suggest, reason, rationale, catalog_text
from . import LIMIT, read, review, calculate, replay, suggest_method

EXAMPLE = Path(__file__).resolve().parents[1]/"examples/measurement-reference.csv"


class Inspector:
    def __init__(self, root, language, question=""):
        self.language = language
        self.data = self.report = self.plan = self.path = None
        t = self.t
        w = self.win = tk.Toplevel(root)
        w.geometry("960x690")
        w.title(t("Verimi açıkla", "Explain my data"))
        w.minsize(810, 550)

        def row():
            frame = ttk.Frame(w)
            frame.pack(fill="x", padx=15, pady=5)
            return frame

        def button(parent, label, action):
            b = ttk.Button(parent, text=label, command=action)
            b.pack(side="left", padx=3)
            return b

        head = row()
        button(head, t("CSV / JSON aç", "Open CSV / JSON"), self.open)
        button(head, t("Tablo yapıştır", "Paste table"), self.paste)
        button(head, t("Örneği aç", "Open example"), lambda: self.load(EXAMPLE))
        button(head, t("Ölçüm gir", "Enter readings"), lambda: protocol_ui.enter(self))
        self.protocol = None
        self.protocol_label = t("Ölçüm protokolü", "Measurement protocol")
        self.protocol_button = button(head, self.protocol_label, lambda: protocol_ui.configure(self))
        self.source = ttk.Label(head, text=t("Veri cihazında kalır.", "Data stays on this device."))
        self.source.pack(side="left", padx=8)
        self.summary = ttk.Label(row(), wraplength=770, justify="left", foreground="#006c63")
        self.summary.pack(anchor="w")
        self.summary.config(text=t("Soru yazmadan başlayabilirsin. İlk satırda sütun adları olmalı.",
                                   "Start without a question. Use column names in the first row."))
        meta = row()
        self.origin = {}
        for key, label in [("source", t("Kaynak", "Source")), ("acquired", t("Edinme tarihi", "Acquired")),
                           ("permission", t("Kullanım izni", "Usage rights")), ("identifier", t("Kimlik", "ID"))]:
            var = self.origin[key] = tk.StringVar(w)
            ttk.Label(meta, text=label).pack(side="left")
            if key == "identifier":
                self.id_box = ttk.Combobox(meta, textvariable=var, state="readonly", width=10)
                self.id_box.pack(side="left", padx=4)
            else:
                ttk.Entry(meta, textvariable=var, width=14).pack(side="left", padx=4)
            var.trace_add("write", self.reset)
        self.question = tk.StringVar(w, question)
        prompt = row()
        ttk.Label(prompt, text=t("Sorun (isteğe bağlı)", "Question (optional)")).pack(side="left")
        button(prompt, t("Hesap öner", "Suggest calculation"), self.suggest)
        self.follow = button(prompt, t("Yeni veride sına", "Check on new data"), self.follow_up)
        self.redact = button(prompt, t("Ayıklanmış özet", "Redacted summary"), self.export_summary)
        ttk.Entry(prompt, textvariable=self.question).pack(fill="x", expand=True, padx=5)
        limits = row()
        self.scope = {}
        self.scope_boxes = {}
        for key, title, width in [("column", t("Koşul", "Filter"), 10), ("operator","",3),
                                  ("match","",10), ("calendar",t("Tarih", "Date"),10),
                                  ("start",t("İlk", "From"),11), ("end",t("Son", "To"),11)]:
            if title:
                ttk.Label(limits, text=title).pack(side="left")
            var = self.scope[key] = tk.StringVar(w)
            if key in ("column", "calendar", "operator"):
                entry = ttk.Combobox(limits, textvariable=var, width=width, state="readonly")
                self.scope_boxes[key] = entry
            else:
                entry = ttk.Entry(limits, textvariable=var, width=width)
            entry.pack(side="left", padx=3)
            var.trace_add("write", self.reset)
        self.scope_boxes["operator"].config(values=["", "=", "!="])
        self.question.trace_add("write", self.clear_scope)
        self.method_keys = tuple(CATALOG)
        self.methods = labels(self.language)
        self.controls = []
        for options in [[(t("Ölçüm", "Measurement"), 16), (t("Birim sütunu", "Unit column"), 14),
                         (t("Hedef birim", "Target unit"), 12)],
                        [(t("Ne öğrenmek istiyorsun?", "What do you want to know?"), 32),
                         (t("Grup sütunu", "Group column"), 16)]]:
            line = row()
            for label, width in options:
                ttk.Label(line, text=label).pack(side="left")
                var = tk.StringVar(w)
                box = ttk.Combobox(line, textvariable=var, width=width, state="readonly")
                box.pack(side="left", padx=5)
                self.controls.append((box, var))
        self.method = self.controls[3][0]
        button(line, t("Yöntemler", "Methods"), self.show_methods)
        self.method.config(values=self.methods)
        self.method.current(0)
        self.axis_row = row()
        self.axis_label = ttk.Label(self.axis_row)
        self.axis_label.pack(side="left")
        self.axis = tk.StringVar(w)
        self.axis_box = ttk.Combobox(self.axis_row, textvariable=self.axis, width=16, state="readonly")
        self.axis_box.pack(side="left", padx=5)
        self.daily_frame = ttk.Frame(self.axis_row)
        self.daily_limits = [tk.StringVar(w), tk.StringVar(w)]
        ttk.Label(self.daily_frame, text=t("Günlük sınırlar (isteğe bağlı)", "Daily limits (optional)")).pack(side="left")
        for var, label in zip(self.daily_limits, [t("Alt", "Lower"), t("Üst", "Upper")]):
            ttk.Label(self.daily_frame, text=label).pack(side="left", padx=4)
            ttk.Entry(self.daily_frame, textvariable=var, width=8).pack(side="left")
            var.trace_add("write", self.reset)
        self.average_days = tk.BooleanVar(w, False)
        self.average_days.trace_add("write", self.reset)
        ttk.Checkbutton(self.daily_frame, variable=self.average_days,
                        text=t("Günlük ortalama", "Daily means")).pack(side="left", padx=4)
        self.compare_trends = tk.BooleanVar(w, False)
        self.compare_trends.trace_add("write", self.reset)
        self.compare_box = ttk.Checkbutton(w, variable=self.compare_trends,
                                          text=t("Eğilimi ikinci bir yöntemle karşılaştır", "Compare with a second trend method"))
        self.axis_row.pack_forget()
        self.axis.trace_add("write", self.reset)
        self.controls[3][1].trace_add("write", self.axis_changed)
        self.controls[2][0].config(state="normal")
        line = row()
        button(line, t("Seçimi incele", "Review selection"), self.preview)
        self.run = button(line, t("Onayla ve hesapla", "Approve and calculate"), self.compute)
        self.save = button(line, t("Raporu kaydet", "Save report"), self.export)
        button(line, t("Raporu yeniden sına", "Recheck report"), self.check)
        self.details = button(line, t("Neye dayanıyor?", "Show evidence"), self.evidence)
        self.actions = line
        self.plot_button = button(line, t("Grafik", "Plot"), self.plot)
        self.chart = None
        self.out = ScrolledText(w, wrap="word", font=("Arial", 12), padx=10, pady=8)
        self.out.pack(fill="both", expand=True, padx=15, pady=8)
        for var in [self.question, *(v for _, v in self.controls)]:
            var.trace_add("write", self.reset)
        for _,var in self.controls[:3]:
            var.trace_add("write", self.clear_protocol)
        self.reset()
        self.show(t("Dosyanı aç veya örnekle başla. Notun hesap seçimini değiştirmez. Hesabı menüden seç.",
                    "Open a file or try the example. Choose the calculation in the menu. The note is for context only."))

    def t(self, tr, en):
        return en if self.language == "en" else tr

    def show(self, text):
        self.out.config(state="normal")
        self.out.delete("1.0", "end")
        self.out.insert("1.0", text)
        self.out.config(state="disabled")

    def axis_changed(self, *_):
        self.axis.set("")
        self.daily_frame.pack_forget()
        self.average_days.set(False)
        self.compare_box.pack_forget()
        self.compare_trends.set(False)
        for var in self.daily_limits:
            var.set("")
        self.axis_row.pack_forget()
        self.plot_button.pack_forget()
        index = self.method.current()
        if index < 0:
            return
        kind = CATALOG[self.method_keys[index]].axis
        if kind == "date":
            self.daily_frame.pack(side="left", padx=5)
        if kind:
            self.axis_label.config(text=self.t("Tarih sütunu (YYYY-AA-GG)", "Date column (YYYY-MM-DD)")
                                   if kind == "date" else self.t("İkinci sayısal sütun", "Second numeric column"))
            self.axis_row.pack(before=self.actions, fill="x", padx=15, pady=4)
            if kind == "date":
                self.compare_box.pack(before=self.actions, anchor="w", padx=15)

    def plot(self):
        if self.report and "axis_values" in self.report:
            from .chart import Chart
            if self.chart and self.chart.win.winfo_exists():
                self.chart.win.destroy()
            self.chart = Chart(self.win, self.report, self.language)

    def follow_up(self):
        from .followup_ui import Followup
        self.follow_dialog = Followup(self)

    def enable_followup(self):
        from .followup import METRICS
        s = self.report["settings"]
        if s["method"] in METRICS and "protocol" not in s and "origin" in s:
            self.follow.config(state="normal")

    def clear_protocol(self, *_):
        if self.protocol:
            self.protocol = None
            self.protocol_button.config(text=self.protocol_label)
            self.reset()
            self.show(self.t("Ölçüm veya birim değişti. Gerekirse protokolü yeniden gir.",
                             "Measurement or unit changed. Re-enter the protocol if needed."))

    def clear_scope(self, *_):
        for var in self.scope.values():
            var.set("")

    def reset(self, *_):
        if self.report or self.plan:
            self.show(self.profile)
        self.report = self.plan = None
        self.plot_button.pack_forget()
        if self.chart and self.chart.win.winfo_exists():
            self.chart.win.destroy()
        self.follow.config(state="disabled")
        self.run.config(state="disabled")
        self.save.config(state="disabled")
        self.redact.config(state="disabled")
        self.details.config(state="disabled")

    def error(self, exc):
        t = self.t
        messages = {
            "comparison_days": t("Karşılaştırma için en fazla 120 farklı gün seç veya ikinci yöntemi kapat.",
                                 "Select at most 120 distinct days or turn off the second method."),
            "daily_bounds": t("Alt ve üst sınırları sırayla gir veya ikisini de boş bırak.",
                              "Enter both limits in increasing order or leave both blank."),
            "daily_support": t("Sınırlar kullanılan tüm ölçümleri kapsamalı.",
                               "The limits must cover every included reading."),
            "axis": t("Seçtiğin hesap için ölçümden farklı bir tarih veya ikinci sayı sütunu seç.",
                      "Choose a different date or second numeric column for the selected method."),
            "protocol": t("Alan başına en fazla 300 yazdırılabilir karakter kullan.", "Use up to 300 printable characters per field."),
            "measure_unit": t("Ölçüm birimini gir. Dönüşüm varsa hedef birimle aynı olmalı.", "Enter the measurement unit. It must match the conversion target if set."),
            "denominator": t("Ayrı bir payda sütunu ve birim seç.", "Choose a separate denominator column and unit."),
            "drift": t("İki referans ölçümünü ve sıfır veya pozitif değişim sınırını birlikte yaz.", "Enter both reference readings and a nonnegative change limit."),
            "rate_limit": t("Oran hesabı sınırı aşıldı. Daha az kayıt seç.", "Rate calculation limit reached. Select fewer rows."),
            "condition": t("Koşul için sütun, = veya != ve değer seç.", "Choose a column, = or != and a value."),
            "window": t("Tarih sütununu ve iki sınırı YYYY-AA-GG biçiminde gir. İlk tarih son tarihi aşamaz.",
                        "Choose a date column and two ordered dates in YYYY-MM-DD format."),
            "scope": t("Sütunu belirleyemedim. Kapsamı elle seç.", "Column unclear. Select the scope manually."),
            "metadata": t("Kaynak bilgisi alanı en fazla 300 karakter olabilir.", "Use up to 300 printable characters per source field."),
            "question": t("Soru en fazla 4000 karakter olabilir.", "Use at most 4000 characters for the question."),
            "date": t("Edinme tarihini YYYY-AA-GG biçiminde yaz veya boş bırak.", "Use YYYY-MM-DD for the acquisition date or leave it blank."),
            "pair": t("Tam iki grup gerekli.", "Exactly two groups are required."),
            "mapping": t("Ölçüm ve gerekiyorsa farklı bir grup sütunu seç.", "Choose a measurement and a separate group column if needed."),
            "unit": t("Birim sütununu ve hedef birimi birlikte belirt.", "Specify both a unit column and target unit."),
            "header": t("Benzersiz, boş olmayan sütun adları kullan.", "Use unique, nonempty column names."),
            "exists": t("Yeni bir dosya adı seç. Var olan dosya korunuyor.",
                        "Choose a new filename. The existing file is unchanged."),
            "changed": t("Kaynak veya rapor eşleşmiyor.", "Source or report mismatch."),
            "size": t("Boş tablo veya boyut sınırı aşıldı.", "Empty table or size limit exceeded."),
        }
        messagebox.showerror(self.win.title(), messages.get(str(exc), t("Dosyayı ve biçimi kontrol et.", "Check the file and format.")), parent=self.win)

    def open(self):
        name = filedialog.askopenfilename(parent=self.win)
        if name:
            self.load(Path(name))

    def paste(self):
        try:
            self.load(None, self.win.clipboard_get().encode("utf8"))
        except tk.TclError as exc:
            self.error(exc)

    def load(self, path, raw=None, manual=False):
        t = self.t
        try:
            if path:
                with path.open("rb") as stream:
                    raw = stream.read(LIMIT + 1)
            table = read(raw)
        except (ValueError, OSError, csv.Error, RecursionError) as exc:
            return self.error(exc)
        self.reset()
        self.data, self.path = table, path
        self.axis_box.config(values=["", *table.names])
        self.axis.set("")
        self.protocol = None
        self.protocol_button.config(text=self.protocol_label)
        source = path.name if path else (t("Elle giriş","Manual entry") if manual else t("Pano", "Clipboard"))
        self.source.config(text=source[:22])
        self.clear_scope()
        for key in ("column","calendar"):
            self.scope_boxes[key].config(values=["", *table.names])
        self.id_box.config(values=["", *table.names])
        for var in self.origin.values():
            var.set("")
        self.origin["source"].set(source)
        self.origin["identifier"].set(next((k for k in table.names if k.lower() in ("kimlik", "id")), ""))
        stats = table.profile()
        n = len(table.rows)
        missing = sum(v["missing"] for v in stats.values())
        numeric = [k for k,v in stats.items() if v["numeric"] and k.lower() not in ("id","kimlik")]
        repeated_ids = [k for k,v in stats.items() if k.lower() in ("id","kimlik") and v["repeats"]]
        self.summary.config(text=t(
            f"{n} kayıt ve {len(stats)} sütun var. {missing} hücre boş. Sayı içeren ölçüm adayları · ",
            f"Records · {n}    Columns · {len(stats)}    Empty cells · {missing}    Possible numeric measures · ")
            + (", ".join(numeric)[:120] or t("yok", "none")) +
            (t(" · Tekrarlanan kimlikleri incele.", " · Check repeated IDs.") if repeated_ids else ""))
        lines = [t("Tarih (YYYY-AA-GG) ve izin alanları boşsa bilinmiyor kabul edilir. Kimlik sütununu kontrol et.",
                   "Blank date (YYYY-MM-DD) and rights fields mean unknown. Review the ID column."),
                 t("Sütun · sayısal / boş / farklı dolu değer / tekrar",
                   "Column · numeric / empty / distinct nonempty / repeats")]
        for k,v in stats.items():
            lines.append(f"{k} · {v['numeric']} / {v['missing']} / {v['distinct']} / {v['repeats']}")
            if v["offsets"]:
                for offset, indices in v["offsets"].items():
                    name = {"unknown": t("Saat farkı belirtilmedi", "No offset supplied"),
                            "invalid": t("Geçersiz tarih", "Invalid timestamp")}.get(offset, "UTC" + offset)
                    lines.append(f"  {name} · {len(indices)} · " + ", ".join(f"#{j}" for j in indices[:5]))
                if len(v["offsets"]) > 1:
                    lines.append(t("Zamanları karşılaştırmadan önce saat farklarını kontrol et.",
                                   "Check time offsets before comparing timestamps."))
        lines.append(t("İlk 20 kayıt · tekrarlar otomatik silinmez.", "First 20 records · repeated values are retained."))
        lines.append("  |  ".join(table.names))
        lines.extend(f"#{i}   " + "  |  ".join(x[:60] for x in r) for i,r in enumerate(table.rows[:20],1))
        self.profile = "\n".join(lines)
        self.show(self.profile)
        for i, (box, var) in enumerate(self.controls):
            if i == 3:
                box.current(0)
            else:
                box.config(values=["", *table.names] if i != 2 else [])
                var.set("")
        for i, labels in [(0,("value","değer")), (1,("unit","birim")), (4,("group","grup"))]:
            self.controls[i][1].set(next((k for k in table.names if k.lower() in labels), ""))
        if path == EXAMPLE:
            self.controls[2][1].set("ms")
        return True

    def show_methods(self):
        self.reset()
        self.show(catalog_text(self.language))

    def prepare(self, key, scope):
        value, unit, target, _, group = [v.get() for _,v in self.controls]
        limits = [var.get().strip() for var in self.daily_limits]
        return review(self.data, value, unit, target.strip(), group, key, self.question.get(),
                      origin={k:v.get().strip() for k,v in self.origin.items()},
                      scope=scope, protocol=self.protocol, axis=self.axis.get(),
                      compare_trends=key == "trend" and self.compare_trends.get(),
                      average_days=key == "trend" and self.average_days.get(),
                      daily_bounds=limits if key == "trend" and any(limits) else None)

    def suggest(self):
        self.reset()
        t = self.t
        if not self.data:
            return self.open()
        text = self.question.get()
        if not text.strip():
            try:
                scope = selection(self.data, **{k:v.get().strip() for k,v in self.scope.items()})
                plan = self.prepare("median", scope)
            except ValueError as exc:
                return self.error(exc)
            key = suggest(plan)
            if not key:
                issue = ("empty" if not plan["accepted"] else
                         "ambiguous" if plan["quality"]["ambiguous"] else "drift")
                return self.show(reason(issue,self.language) + "\n" + "\n".join(warnings(plan,self.language)))
            self.method.current(self.method_keys.index(key))
            return self.show(t("Öneri · ", "Suggestion · ") + rationale(key,self.language,plan)
                             + "\n" + describe(scope,self.language) + "\n" + "\n".join(warnings(plan,self.language)))
        self.clear_scope()
        try:
            proposal = parse_request(self.data, text)
        except ValueError as exc:
            return self.error(exc)
        if not proposal:
            hint = suggest_method(text)
            if hint:
                self.method.current(self.method_keys.index(hint))
            return self.show(t("Sorunun tamamını eşleştiremedim. Hesabı ve kapsamı elle kontrol et. Örnek",
                               "I could not match the whole question. Check both scope and calculation manually. Example")
                             + "\n" + t("ortalama için grup = A ve tarih 2025-01-01 ile 2025-01-31 arasında",
                                         "mean where group = A and date from 2025-01-01 to 2025-01-31"))
        key, proposed = proposal
        if self.method.current() != self.method_keys.index(key):
            self.method.current(self.method_keys.index(key))
        for field, value in proposed.items():
            self.scope[field].set(value)
        if CATALOG[key].axis and not self.axis.get():
            return self.show(self.axis_label.cget("text") + t(" seç.", " required.") + "\n"
                             + rationale(key,self.language) + "\n" + describe(proposed,self.language))
        try:
            plan = self.prepare(key, proposed)
        except ValueError as exc:
            return self.error(exc)
        self.show(t("İstenen hesap · ", "Requested calculation · ") + rationale(key,self.language,plan)
                  + "\n" + describe(proposed, self.language) + "\n" + "\n".join(warnings(plan,self.language)))

    def preview(self):
        self.reset()
        if not self.data:
            return self.open()
        t = self.t
        value, unit, target, method, group = [v.get() for _,v in self.controls]
        try:
            scope = selection(self.data, **{k:v.get().strip() for k,v in self.scope.items()})
            try:
                proposal = parse_request(self.data, self.question.get())
            except ValueError:
                proposal = None
            if self.question.get().strip() and (self.method_keys[self.methods.index(method)], scope) != proposal:
                notice = t("Sorunun tamamı eşleşmedi veya kapsam değişti. Yalnızca ekrandaki seçimler uygulansın mı?",
                           "The question was not fully matched or the scope changed. Use only the displayed selections?")
                if not messagebox.askyesno(self.win.title(), notice + "\n" + method + " · " + value + "\n" + describe(scope,self.language), parent=self.win):
                    return
            key = self.method_keys[self.methods.index(method)]
            plan = self.prepare(key, scope)
        except ValueError as exc:
            return self.error(exc)
        self.plan = plan
        reasons = {"axis_date":t("geçersiz veya eksik tarih","invalid or missing date"),
                   "axis_number":t("ikinci değer geçersiz veya eksik","missing or invalid second reading"),
                   "nonpositive_base":t("sıfır veya negatif payda","zero or negative denominator"),
                   "missing_base":t("eksik payda","missing denominator"),
                   "invalid_base":t("geçersiz payda","invalid denominator"),
                   "unknown_label":t("koşul değeri yok", "missing label"),
                   "outside_label":t("koşul dışında", "outside filter"),
                   "unknown_date":t("tarih eksik veya geçersiz", "missing or invalid date"),
                   "outside_date":t("tarih aralığı dışında", "outside dates"),
                   "missing":t("boş","missing"), "invalid":t("sayı değil","not numeric"),
                   "unit":t("birim uyuşmuyor","incompatible unit"), "group":t("grup eksik","missing group")}
        issue = CATALOG[key].issue(plan)
        count = len(plan["accepted"])
        lines = [describe(scope, self.language),
                 self.method.get() + " · " + value, CATALOG[key].guide(self.language),
                 t(f"{plan['total']} kaydın {count} tanesi kullanılacak.", f"Using {count} of {plan['total']} records."),
                 t("Nokta ve virgül ondalık işaretidir. Binlik ayırıcı kullanma.",
                   "Dots and commas are decimal marks. Do not use thousands separators.")]
        if unit:
            lines.extend(f"1 {k} = {v} {target}" for k,v in plan["factors"].items())
        else:
            lines.append(t("Birim sütunu seçilmedi. Tüm değerlerin aynı ölçekte olduğunu kontrol et.",
                           "No unit column selected. Check that all values share one scale."))
        if not count:
            lines.append(t("Uygun kayıt yok. Birimi ve koşulları kontrol et, eksik ölçümleri tamamla.", "No eligible rows. Check units and scope and collect the missing readings."))
        if "axis_values" in plan:
            lines.append(t("Eşleştirilen sütun · ", "Paired column · ") + plan["settings"]["axis"])
        if plan["settings"].get("compare_trends"):
            lines.insert(0, t("Aynı günlerdeki eğilimi tüm tarih çiftlerinin ortanca değişimiyle karşılaştıracağım. En az beş gün varsa her günü sırayla dışarıda bırakarak etkisini de ölçeceğim.",
                              "I will compare the fit with the median rate across all date pairs. With at least five days, I will also measure the effect of leaving out each day in turn."))
        if plan["settings"].get("average_days"):
            n_days = len(set(plan["axis_values"].values()))
            lines.insert(0, t(f"{count} ölçüm, {n_days} gün. Aynı seriye ait olduklarını ve günleri eşit ağırlıkla karşılaştırmayı onaylıyor musun?",
                              f"{count} readings over {n_days} days. Confirm one comparable series and equal weight per day?"))
        if "daily_bounds" in plan["settings"]:
            low, high = plan["settings"]["daily_bounds"]
            lines.insert(0, t(f"Senaryo · İlk ve son geçerli tarih arasında her gün bir değer, hesap biriminde {low} ile {high} arasında. Bu koşulları onaylıyor musun?",
                              f"Scenario · One value per day from the first to last usable date, between {low} and {high} in the calculation unit. Confirm these assumptions?"))
        if any(scope.values()):
            lines.append(t("Kullanılacak satırlar · ", "Included rows · ") +
                         ", ".join(f"#{i}" for i,_,_ in plan["accepted"]))
        lines.extend(protocol_summary(plan, self.language, True))
        lines.extend(warnings(plan, self.language))
        lines.append(t("Dışarıda kalacak kayıtlar", "Excluded records"))
        lines.extend(f"#{i} · {reasons[reason]} · " + " | ".join(self.data.rows[int(i)-1])[:180]
                     for i,reason in plan["excluded"].items())
        self.show("\n".join(lines)+"\n\n"+self.profile)
        if issue:
            self.show(reason(issue,self.language) + "\n\n" + self.out.get("1.0","end-1c"))
        else:
            self.run.config(state="normal")

    def compute(self):
        if not self.plan:
            return
        try:
            report = calculate(self.plan, approved=True)
        except ValueError as exc:
            return self.error(exc)
        self.report = report
        self.enable_followup()
        self.save.config(state="normal")
        self.redact.config(state="normal")
        self.details.config(state="normal")
        if "axis_values" in report:
            self.plot_button.pack(side="left", padx=3)
        self.show(explain(report, self.language))

    def evidence(self):
        if self.report:
            self.show(explain(self.report, self.language, True))

    def export_summary(self):
        report = self.report
        if not report:
            return
        t = self.t
        try:
            text = redacted_summary(self.data, report, self.language)
            if not messagebox.askyesno(t("Ayıklanmış özet", "Redacted summary"),
                                       text + t("\nBu metni yeni dosyaya kaydet?",
                                                "\nSave this text to a new file?"),
                                       parent=self.win):
                return
            name = filedialog.asksaveasfilename(parent=self.win, defaultextension=".txt",
                                                filetypes=[(t("Metin", "Text"), "*.txt")])
            if name and report is self.report:
                with open(name, "x", encoding="utf8") as stream:
                    stream.write(text)
        except FileExistsError:
            self.error(ValueError("exists"))
        except (ValueError, OSError) as exc:
            self.error(exc)

    def export(self):
        if not self.report:
            return
        t = self.t
        if not messagebox.askyesno(self.win.title(), t("Protokol, kaynak bilgileri, kimlikler, not, gruplar ve ölçümler kaydedilsin mi?",
                                                      "Save protocol, source details, IDs, note, groups and measurements?"), parent=self.win):
            return
        name = filedialog.asksaveasfilename(parent=self.win, defaultextension=".json")
        if name:
            try:
                if self.path and Path(name).resolve() == self.path.resolve():
                    raise ValueError("source")
                Path(name).write_text(json.dumps(self.report, ensure_ascii=False, indent=2), encoding="utf8")
            except (ValueError, OSError) as exc:
                self.error(exc)

    def check(self):
        if not self.data:
            return self.open()
        name = filedialog.askopenfilename(parent=self.win)
        if name:
            self.reset()
            try:
                with open(name, "rb") as stream:
                    raw = stream.read(16_000_001)
                if len(raw) > 16_000_000:
                    raise ValueError("size")
                report = json.loads(raw)
                replay(self.data, report)
                self.reset()
                self.report = report
                self.redact.config(state="normal")
                self.enable_followup()
                self.details.config(state="normal")
                if "axis_values" in report:
                    self.plot_button.pack(side="left", padx=3)
                self.show(self.t("Kayıtlı hesap tekrarlandı.\n", "Reproduced saved calculation.\n") +
                          explain(report, self.language))
            except (ValueError, OSError, RecursionError, KeyError, TypeError, AttributeError) as exc:
                self.error(exc)


def explain(report, language, details=False):
    def t(tr, en):
        return en if language == "en" else tr
    def display(value):
        if "/" not in value:
            return value
        x = Fraction(value)
        decimal = format(float(x), ".7g")
        prefix = "" if Fraction(decimal) == x else "≈ "
        return prefix + (decimal if language == "en" else decimal.replace(".", ","))

    r, s = report["result"].copy(), report["settings"]
    for key in ("median", "mean", "low", "high"):
        r[key] = display(r[key])
    if r["low"] == r["high"] and report["result"]["low"] != report["result"]["high"]:
        for key in ("low", "high"):
            r[key] = report["result"][key]
    name, u, n, total = s["value"], s["target"], r["count"], report["total"]
    if "protocol" in s:
        fields = s["protocol"]
        u = fields["measure_unit"]
        if fields["denominator"]:
            name += " / " + fields["denominator"]
            u = f"({u})/({fields['denominator_unit']})"
    lines = [t(f"{name} için {total} kaydın {n} tanesini kullandım.",
               f"I used {n} of {total} records for {name}.")]
    suffix = f" {u}" if u else ""
    if "scope" in s:
        lines.insert(0, describe(s["scope"], language))
    capability = CATALOG[s["method"]]
    if capability.axis:
        from .relationships import narrative
        lines.extend(narrative(report, language, display, suffix, details))
    elif capability.outputs:
        if "q1" in r and not details:
            lower, upper = display(r["q1"]), display(r["q3"])
            lines.append(t(f"Sıralı ölçümlerin orta yarısı için hesaplanan sınırlar {lower} ve {upper}{suffix}. Ortadaki değer {r['median']}{suffix}. Bu sınırlar yeni ölçümlerin nereye düşeceğini göstermez.",
                           f"The estimated edges of the middle half of the ordered readings are {lower} and {upper}{suffix}. The middle value is {r['median']}{suffix}. These limits do not predict future readings."))
        for tr, en, field in (capability.outputs if details or "q1" not in r else ()):
            shown = display(report["result"][field])
            lines.append(t(tr,en) + " · " + shown + ("" if field=="count" else suffix))
        if "omit_low" in r:
            low, high = display(r["omit_low"]), display(r["omit_high"])
            if low == high and r["omit_low"] != r["omit_high"]:
                low, high = r["omit_low"], r["omit_high"]
            lines.append(t(f"Her defasında bir satırı dışarıda bırakırsak ortalama {low} ile {high}{suffix} arasında değişir. Bu bir güven aralığı değildir.",
                           f"Leaving out one row at a time gives means from {low} to {high}{suffix}. This is not a confidence interval."))
            if details:
                for key, label in (("omit_low_rows", t("En düşük ortalama", "Lowest mean")),
                                   ("omit_high_rows", t("En yüksek ortalama", "Highest mean"))):
                    lines.append(label + t(" · tek tek çıkarılan satırlar ", " · rows omitted individually ") +
                                 ", ".join(f"#{i}" for i in r[key]))
        if "mode_count" in r:
            lines.append(t("Farklı değer sayısı · ", "Distinct values · ") + str(r["distinct"]))
            if r["mode_count"]:
                shown = ", ".join(r["modes"]) + (" …" if r["mode_count"]>5 else "")
                lines.append(t("En sık değerler · ", "Most frequent values · ") + shown + suffix +
                             t(f" (her biri {r['frequency']} kez)", f" ({r['frequency']} occurrences each)"))
            else:
                lines.append(t("Hiçbir ölçüm tekrarlanmadı.", "No reading occurred twice."))
        if "pooled" in r:
            lines.append(f"{r['numerator']} ÷ {r['denominator']} = {r['pooled']}{suffix}")
        if details or "q1" not in r:
            lines.append(capability.guide(language))
    elif s["method"] == "compare":
        (a, na, ma), (b, nb, mb) = r["groups"]
        ma, mb = display(ma), display(mb)
        lines.append(t(f"{a} grubunda {na} ölçümün ortalaması {ma}{suffix}. {b} grubunda {nb} ölçümün ortalaması {mb}{suffix}.",
                       f"The mean was {ma}{suffix} for {a} ({na} records) and {mb}{suffix} for {b} ({nb} records)."))
        if r["difference"] == "0":
            lines.append(t("İki grubun ortalaması aynı.", "The group means are equal."))
        else:
            high, low = (a,b) if r["difference"].startswith("-") else (b,a)
            amount = display(r["difference"].lstrip("-"))
            lines.append(t(f"{high} grubunun ortalaması {low} grubundan {amount}{suffix} daha yüksek.",
                           f"The mean for {high} exceeds that for {low} by {amount}{suffix}."))
        lines.append(f"{b} − {a} = {r['difference']}{suffix}")
    elif s["method"] == "range":
        lines.append(t(f"En küçük değer {r['low']}{suffix}, en büyük değer {r['high']}{suffix}.",
                       f"Values run from {r['low']}{suffix} to {r['high']}{suffix}."))
    elif s["method"] == "mean":
        lines.append(t("Ölçümlerin ortalaması ", "The arithmetic mean is ") + r["mean"] + suffix)
    else:
        lines.append(t("Değerleri sıraladığında ortadaki değer (çift sayıda ise ortadaki ikisinin ortalaması) ",
                       "The middle value after sorting (or the mean of the two middle values) is ") + r["median"] + suffix)
    if report["result"]["low"] == report["result"]["high"]:
        lines.append(t("Seçilen değerlerin hepsi aynı." if n > 1 else "Yalnızca tek ölçüm var.",
                       "All selected values are equal." if n > 1 else "There is only one measurement."))
    lines.extend(protocol_summary(report, language, details))
    lines.append(t("Bu hesap yalnızca seçilen kayıtları anlatır. Nedeni ve başka verilerde tekrarlanacağı bilinmiyor.",
                   "This describes the selected records only. Causes and repeatability are unknown."))
    lines.append(t("Önce dışlanan kayıtları incele." if report["excluded"] else "Aynı koşullarda yeni ölçümlerle karşılaştır.",
                   "Review excluded records first." if report["excluded"] else "Compare new measurements under the same conditions."))
    if report["excluded"]:
        for key,tr,en in [("axis_number","Geçersiz veya eksik ikinci değer","Invalid or missing second reading"),
                          ("axis_date","Geçersiz veya eksik tarih","Invalid or missing date"),
                          ("nonpositive_base","Sıfır veya negatif payda","Zero or negative denominator"),
                          ("missing_base","Eksik payda","Missing denominator"),
                          ("invalid_base","Geçersiz payda","Invalid denominator"),
                          ("outside_date","Tarih aralığı dışında","Outside dates"),
                          ("unknown_date","Eksik veya geçersiz tarih","Missing or invalid date"),
                          ("outside_label","Koşul dışında","Outside filter"),
                          ("unknown_label","Koşul değeri yok","Missing label"),
                          ("missing","Boş ölçüm","Missing measurements"),("invalid","Sayısal olmayan","Non-numeric"),
                          ("unit","Uyumsuz veya eksik birim","Incompatible or absent unit"),("group","Eksik grup","Missing group")]:
            count = list(report["excluded"].values()).count(key)
            if count:
                lines.append(t(tr,en) + f" · {count}")
    lines.extend(warnings(report, language, details))
    if not details:
        return "\n\n".join(lines)
    lines.extend(["", t("Neye dayanıyor?", "What supports this?"),
                  describe(s.get("scope"),language),
                  s["question"], "SHA-256 · " + report["digest"]])
    lines.extend(f"1 {k} = {v} {s['target']}" for k,v in report["factors"].items() if k and k != s["target"])
    if report["excluded"]:
        lines.append(t("Dışlanan kayıtlar · ", "Excluded records · ") + ", ".join(report["excluded"]))
    ids = report.get("quality", {}).get("row_ids", [])
    if "origin" in s:
        origin = s["origin"]
        for label, key in [(t("Kaynak", "Source"), "source"), (t("Edinme tarihi", "Acquired"), "acquired"),
                           (t("Kullanım izni", "Usage rights"), "permission"), (t("Kimlik", "ID"), "identifier")]:
            lines.append(label + " · " + (origin[key] or t("bilinmiyor", "unknown")))
    components = {i:f"{a} / {b} = " for i,a,b in report.get("components", [])}
    for i,g,x in report["accepted"]:
        label = ids[i-1] if ids else ""
        if "axis_values" in report:
            label += f"  {s['axis']}={report['axis_values'][str(i)]}"
        lines.append(f"#{i}   {label}   {g}   {components.get(i, '')}{x} {u}")
    return "\n".join(lines)
