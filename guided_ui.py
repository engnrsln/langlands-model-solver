"""Turkish guided view. Expert actions remain owned by the desktop app."""
import platform
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

from estimation.study import FORMS, LEARN
from guided_flow import GuidedFlow, GOALS, ANSWERS

INK, TEAL, PAPER, MUTED = "#17304a", "#006c63", "#f4f8fa", "#435a70"
PAGES = {
    "goal": ("Ne yapmak istiyorsun?", "Bir amaç seç. Sonraki soruyu buna göre hazırlayacağız."),
    "evidence": ("Elinde ne var?", "İddianı, formülünü veya verini yaz. Böylece neyi sınayacağımız belli olur."),
    "assumptions": ("Hangi koşullar geçerli?", "Bildiklerini işaretle. Emin değilsen devam edebilirsin."),
    "result": ("Ne öğrendik?", "Sonucun sınırlarına bak. Kendi gözleminle karşılaştırabilirsin."),
    "feedback": ("Gerçekte ne oldu?", "Bağımsız gözlemini yaz. Farkı hesaplayıp bu çalışmayla birlikte cihazına kaydedeceğiz."),
    "done": ("Araştırma özeti", "Açık kalan noktaları incele. Yeni bir araştırmaya da başlayabilirsin."),
}
TOOLS = (
    ("İddiayı parçala", "analyze_with_model"),
    ("İddiayı çürütmeye çalış", "find_counterexample"),
    ("Kesin doğrulama", "check_nat"),
    ("Bağımsız gözle incele", "critique_report"),
    ("Açıklamaları karşılaştır", "compare_models"),
    ("Model + hesabı birlikte yorumla", "formula_calculation_loop"),
    ("Gerçek veriyle karşılaştır", "query_lmfdb"),
)


class Guide:
    def __init__(self, app):
        self.app = app
        self.flow = GuidedFlow()
        self.path = Path.home() / ".langlands-solver" / "feedback.jsonl"
        self.frame = tk.Frame(app.root, bg=PAPER)
        self.frame.pack(fill="both", expand=True)
        self.render()

    def row(self, parent=None):
        row = tk.Frame(parent or self.body, bg=PAPER)
        row.pack(fill="x", pady=4)
        return row

    def label(self, text, size=12, color=INK, bold=False):
        widget = tk.Label(self.body, text=text, bg=PAPER, fg=color, justify="left",
                          anchor="w", font=("Arial", size, "bold" if bold else "normal"))
        widget.pack(fill="x", pady=4)
        widget.bind("<Configure>", lambda event: widget.config(wraplength=max(240, event.width-12)))
        return widget

    def button(self, parent, text, action, primary=False, side="left"):
        button = tk.Button(parent, text=text, command=action, cursor="hand2",
                           font=("Arial", 11, "bold" if primary else "normal"),
                           bg=TEAL if primary else "white", fg="white" if primary else INK,
                           relief="flat", padx=14, pady=8, highlightthickness=1,
                           highlightbackground="#d6e0e6")
        button.pack(side=side, padx=3, pady=2)
        return button

    def render(self):
        f = self.flow
        for widget in self.frame.winfo_children():
            widget.destroy()
        top = self.row(self.frame)
        tk.Label(top, text=f"   Araştırma   /   {f.position} / 6", bg=PAPER, fg=TEAL,
                 font=("Arial", 12, "bold")).pack(side="left")
        self.button(top, "Uzman modu", self.app.show_expert, side="right")
        self.navigation = nav = self.row(self.frame)
        nav.pack_configure(side="bottom", padx=20)
        back = self.button(nav, "←  Geri", lambda: self.move(f.back))
        if f.position == 1:
            back.config(state="disabled")
        self.button(nav, "Adımı atla", self.restart if f.stage == "done" else lambda: self.move(f.skip))
        canvas = tk.Canvas(self.frame, bg=PAPER, highlightthickness=0)
        bar = tk.Scrollbar(self.frame, command=canvas.yview)
        bar.pack(side="right", fill="y")
        canvas.config(yscrollcommand=bar.set)
        canvas.pack(fill="both", expand=True)
        self.body = tk.Frame(canvas, bg=PAPER, padx=18, pady=10)
        window = canvas.create_window(0, 0, window=self.body, anchor="n")
        canvas.bind("<Configure>", lambda e: (canvas.coords(window, e.width//2, 0),
                                             canvas.itemconfigure(window, width=min(e.width, 890))))
        self.body.bind("<Configure>", lambda _: canvas.configure(scrollregion=(0, 0, canvas.winfo_width(), self.body.winfo_height())))
        title, hint = PAGES[f.stage]
        if f.stage != "goal":
            self.label(f.goal, 11, TEAL, True)
        self.label(title, 22, INK, True)
        self.label(hint, 12, MUTED)
        if f.position < 4:
            self.label("Güven · Henüz sonuç yok", 11, MUTED)
        getattr(self, f.stage)()
        self.label("Önerilen adım", 11, TEAL, True)
        self.label(f.suggestion())

    def move(self, transition):
        transition()
        self.render()

    def restart(self):
        self.flow = GuidedFlow()
        self.render()

    def goal(self):
        def select(goal):
            self.kind = self.flow.study.get("kind", "") if goal == self.flow.goal else ""
            self.flow.choose(goal)
            self.move(self.flow.advance)
        for goal in GOALS:
            b = self.button(self.body, goal, lambda g=goal: select(g), side="top")
            b.pack_configure(fill="x")
            b.configure(anchor="w")

    def study_fields(self, kind):
        f = self.flow
        _, fields = FORMS[kind]
        current = f.study if f.study.get("kind") == kind else {}
        self.label("Ondalıklar için nokta kullan. Örnekleri kendi ölçümlerinle değiştirebilirsin.", 11, MUTED)
        entries = []
        for i, (name, example) in enumerate(fields):
            self.label(name, 11)
            height = max(1, example.count("\n")+1)
            entry = tk.Text(self.body, height=height, wrap="none", font=("Arial", 12), width=30)
            entry.pack(fill="x")
            if current:
                entry.insert("1.0", current["values"][i])
            entries.append(entry)
        self.label("Aynı seriyi tanımak için ad ve koşulları yaz. İkisi de isteğe bağlı.", 11)
        series, conditions = tk.Entry(self.body), tk.Entry(self.body)
        for entry, key, label in ((series, "series", "Seri adı"), (conditions, "conditions", "Koşullar")):
            self.label(label, 10, MUTED)
            entry.pack(fill="x", ipady=3)
            entry.insert(0, current.get(key, ""))
        if kind in LEARN:
            self.label("Ad ve koşullar eşleşirse onaylı eski gözlemler hesapta kullanılır.", 10, MUTED)

        def example():
            for entry, (_, value) in zip(entries, fields):
                entry.delete("1.0", "end")
                entry.insert("1.0", value)
            for entry in (series, conditions):
                entry.delete(0, "end")

        def submit():
            values = [e.get("1.0", "end").strip() for e in entries]
            try:
                f.start_study(kind, values, series.get(), conditions.get())
            except (ValueError, OverflowError):
                return messagebox.showerror("Girdi", "Alanları örnekteki sırayla ve biçimde doldur.")
            self.render()
        self.button(self.navigation, "Devam et", submit, True, side="right")
        self.button(self.navigation, "Hiçbir şeyim yok, bana yol göster", example, side="right")

    def evidence(self):
        f = self.flow
        if f.goal == GOALS[0]:
            options = {"Ölçümlerin ortalaması": ""}
            options.update({title: key for key, (title, _) in FORMS.items()})
            selected = getattr(self, "kind", f.study.get("kind", ""))

            def switch(label):
                self.kind = options[label]
                self.render()

            self.label("Hangi soruya yanıt arıyorsun?", 12, TEAL, True)
            self.choice = tk.StringVar(value=next(k for k, v in options.items() if v == selected))
            menu = tk.OptionMenu(self.body, self.choice, *options, command=switch)
            menu.configure(bg="white", fg=INK, anchor="w", font=("Arial", 12), relief="flat")
            menu.pack(fill="x")
            if selected:
                return self.study_fields(selected)

        if f.goal == GOALS[0]:
            self.label("Aynı birimdeki ölçümleri boşlukla ayır. Ortalamayı tahmin olarak kullanacağız.")
        elif f.goal == GOALS[4]:
            self.label("Her açıklamayı ayrı satıra yaz.")
        elif f.goal in GOALS[1:4]:
            self.label("Örneğin n^2 >= n yazarsan 1 ile 100 arasındaki tam sayıları sınarız.")
        self.input = ScrolledText(self.body, height=4, wrap="word", font=("Arial", 13))
        self.input.pack(fill="x", pady=6)
        self.input.insert("1.0", "" if f.study else f.evidence)
        self.label("Varsa ayrıca kontrol edilecek bir koşulu soru olarak yaz.", 11, MUTED)
        question = tk.Entry(self.body, font=("Arial", 12))
        question.pack(fill="x", ipady=5)
        if not f.study and len(f.assumptions) > 1:
            question.insert(0, list(f.assumptions)[1])

        def example():
            self.input.delete("1.0", "end")
            self.input.insert("1.0", f.example)
            question.delete(0, "end")

        def submit():
            value = self.input.get("1.0", "end").strip()
            if not value:
                return example()
            f.submit(value, question.get())
            self.move(f.advance)

        actions = self.row()
        self.button(actions, "Devam et", submit, True)
        self.button(actions, "Hiçbir şeyim yok, bana yol göster", example)

    def assumptions(self):
        f = self.flow
        self.label(f.evidence[:200] or "Bilgi adımı atlandı.", 11, MUTED)
        choices = {}
        for question, answer in f.assumptions.items():
            self.label(question, 13, INK, True)
            row = self.row()
            choices[question] = var = tk.StringVar(value=ANSWERS[answer])
            for label in ANSWERS.values():
                tk.Radiobutton(row, text=label, variable=var, value=label, bg=PAPER, fg=INK,
                               font=("Arial", 12)).pack(side="left", padx=10)

        def submit():
            for q, var in choices.items():
                f.answer(q, next(a for a, label in ANSWERS.items() if label == var.get()))
            self.move(lambda: f.advance(self.path))
        self.button(self.row(), "Sonucu göster", submit, True)

    def outcome(self):
        f = self.flow
        self.label(f.result, 15, TEAL, True)
        self.label(f.outcome_text())
        if f.study.get("kind") in LEARN and f.next_step:
            self.label(f"Kullanılan bağımsız kayıt sayısı · {f.study.get('records', 0)}", 11, MUTED)
        if f.actual:
            self.label(f"Gerçek sonuç · {f.actual}\n{f.difference}", 13, TEAL, True)

    def result(self):
        self.outcome()
        actions = self.row()
        feedback_first = self.flow.next_action == "feedback"
        self.button(actions, "Gerçek sonucu gir", lambda: self.move(self.flow.advance), feedback_first)
        self.button(actions, "Neden bu sonuç?", self.why)
        self.button(actions, "Güveni nasıl artırırım?", self.improve, not feedback_first)
        more = self.row()
        if self.flow.next_action not in ("feedback", "assumptions", "evidence"):
            label = dict((key, name) for name, key in TOOLS)[self.flow.next_action]
            self.button(more, label, self.improve)
        self.button(more, "Araştırma kaydını dışa aktar", self.export)
        if self.app.problem_text == self.flow.problem and self.flow.evidence:
            self.label("Uzman çıktısını gerekçenin teknik ayrıntılarında inceleyebilirsin.", 11, MUTED)

    def improve(self):
        f = self.flow
        action = f.follow_suggestion()
        if action:
            self.app.guided_action(action)
        else:
            self.render()

    def feedback(self):
        self.outcome()
        actual = tk.Entry(self.body, font=("Arial", 14))
        actual.pack(fill="x", ipady=6)
        actual.insert(0, self.flow.actual)
        refuted = tk.BooleanVar(value="Girdi" in self.flow.review)
        tk.Checkbutton(self.body, text="Girdi veya dayandığı koşul çürütüldü", bg=PAPER,
                       variable=refuted, font=("Arial", 11)).pack(anchor="w", pady=6)

        study = self.flow.study
        independent = tk.BooleanVar(value=study.get("independent", False))
        if study.get("kind") in LEARN:
            if study["kind"] == "class":
                self.label("Gözlem alanına doğru sınıfın adını yaz.", 11)
            if study["series"] and study["conditions"] and all(self.flow.assumptions.values()) and self.flow.next_step:
                tk.Checkbutton(self.body, text="Bağımsız gözlem · aynı koşullardaki yeni tahminlerde kullan",
                               variable=independent, bg=PAPER, font=("Arial", 11)).pack(anchor="w")
            else:
                self.label("Öğrenme için seri adı, koşullar ve onaylı varsayımlar gerekli.", 11, MUTED)

        def save():
            try:
                self.flow.record(actual.get(), self.path, refuted.get(), independent.get())
            except (ValueError, OSError) as error:
                return messagebox.showerror("Kayıt yapılamadı", str(error))
            self.render()
        self.button(self.row(), "Kaydet ve karşılaştır", save, True)

    def done(self):
        self.outcome()
        self.label(f"Cihazına kaydedildi · {self.path}" if self.flow.actual else "Gözlem kaydedilmedi.")
        row = self.row()
        self.button(row, "Araştırma kaydını dışa aktar", self.export, True)
        self.button(row, "Neden böyle düşündük?", self.why)
        self.button(row, "Yeni araştırma", self.restart)
        if self.flow.study:
            if self.flow.study.get("independent"):
                self.label("Gözlem eşleşen yeni tahminlerde kullanılacak.", 11, TEAL)
            self.button(self.row(), "Aynı seride yeni ölçüm", self.new_measurement)

    def new_measurement(self):
        self.flow.stage = "evidence"
        self.render()

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension=".md")
        if path:
            try:
                Path(path).write_text(self.flow.markdown(), encoding="utf-8")
            except OSError as error:
                messagebox.showerror("Dışa aktarılamadı", str(error))

    def why(self):
        f = self.flow
        popup = tk.Toplevel(self.frame, bg=PAPER)
        popup.title("Neden böyle düşündük?")
        popup.geometry("860x600")
        popup.transient(self.app.root)
        popup.grab_set()
        controls = self.row(popup)
        details = self.row(popup)
        text = ScrolledText(popup, wrap="word", font=("Arial", 12))
        text.pack(fill="both", expand=True, padx=12, pady=12)

        def run(name):
            popup.destroy()
            self.app.guided_action(name)

        def show(content, actions=()):
            text.config(state="normal")
            text.delete("1.0", "end")
            text.insert("1.0", content)
            text.config(state="disabled")
            for child in details.winfo_children():
                child.destroy()
            for i, (label, name) in enumerate(actions):
                if i % 3 == 0:
                    row = self.row(details)
                self.button(row, label, lambda key=name: run(key))

        def evidence():
            show(f.evidence_text() + "\n\nKaynak eşleşmesi iddiayı desteklediğini göstermez.",
                 [("Kaynakları bul", "find_sources")])

        def technical():
            app = self.app
            output = [f"Python {platform.python_version()} · Tk {tk.TkVersion}",
                      "Yerel işlem · model kullanılmadı", f.evidence, f.raw or "Yerel hesap yok",
                      "Lean yalnızca gösterilen ifadeyi kendi varsayımları altında denetler.",
                      "Modelin açıklaması ve alternatifleri kanıt değildir."]
            if app.problem_text == f.problem and f.evidence:
                output.extend([f"Uzman raporu · {app.origin} · n, k, ε = {app.params}",
                               app.report(), app.text.get("1.0", "end")])
                original = next((h["reply"] for h in reversed(app.history)
                                 if h["problem"] == f.problem), None)
                if original:
                    output.extend(["Son model yanıtı · doğrulanmadı", original])
            show("\n\n".join(output), TOOLS)

        short = lambda: show("\n".join(f.reasons))
        self.button(controls, "Kısa gerekçe", short)
        self.button(controls, "Kanıtları göster", evidence)
        self.button(controls, "Teknik ayrıntı", technical)
        self.button(controls, "Kapat", popup.destroy, side="right")
        short()
