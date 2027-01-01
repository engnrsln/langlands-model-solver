"""Shared guided view. Expert actions remain owned by the desktop app."""
import platform
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

from estimation.study import FORMS, LEARN
from experiments.ui import Notebook
from experiments.messages import LABELS
from research import propose, hypothesis, interpretation_prompt, parse_interpretation, answer_prompt
from guided_flow import GuidedFlow, GOALS, ANSWERS

INK, TEAL, PAPER, MUTED = "#17304a", "#006c63", "#f4f8fa", "#435a70"
PAGES = {
    "goal": ("Problemin nedir?", "Sorunu kendi sözlerinle veya bir formülle yaz. “Yol öner” cihazında çalışır."),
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
        self.draft = None
        self.flow = GuidedFlow()
        self.path = Path.home() / ".langlands-solver" / "feedback.jsonl"
        self.frame = tk.Frame(app.root, bg=PAPER)
        self.frame.pack(fill="both", expand=True)
        self.render()

    def t(self, message):
        return self.flow.t(message)

    def switch_language(self):
        self.draft = self.question_input.get("1.0", "end-1c")
        self.flow.language = "en" if self.flow.language == "tr" else "tr"
        self.app.localize_expert(self.flow.language)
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
        tk.Label(top, text=self.t('   Araştırma   /   {0} / 6').format(f.position), bg=PAPER, fg=TEAL,
                 font=("Arial", 12, "bold")).pack(side="left")
        self.button(top, self.t("Uzman modu"), self.app.show_expert, side="right")
        if f.stage == "goal":
            self.button(top, self.t("Deney defteri"), self.open_experiments, side="right")
        if f.stage == "goal" and not f.evidence:
            self.button(top, "English" if f.language == "tr" else "Türkçe",
                        self.switch_language, side="right")
        self.navigation = nav = self.row(self.frame)
        nav.pack_configure(side="bottom", padx=20)
        back = self.button(nav, self.t("←  Geri"), lambda: self.move(f.back))
        if f.position == 1:
            back.config(state="disabled")
        self.button(nav, self.t("Adımı atla"), self.restart if f.stage == "done" else self.skip)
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
            self.label(self.t(f.goal), 11, TEAL, True)
        self.label(self.t(title), 22, INK, True)
        self.label(self.t(hint), 12, MUTED)
        if f.position < 4:
            self.label(self.t("Güven · Henüz sonuç yok"), 11, MUTED)
        if f.question and f.stage != "goal":
            self.label(self.t("Sorun · ") + f.question[:220] + ("…" if len(f.question)>220 else ""), 11, MUTED)
        getattr(self, f.stage)()
        if f.stage == "goal":
            return
        self.label(self.t("Önerilen adım"), 11, TEAL, True)
        self.label(f.suggestion())

    def skip(self):
        if self.flow.stage == "goal":
            text = self.question_input.get("1.0", "end-1c").strip()
            if len(text) > 4000:
                return messagebox.showerror(self.t("Girdi"), self.t("Sorunu en fazla 4000 karakterle yaz."))
            self.kind = self.flow.begin(text, GOALS[5])
            return self.render()
        self.move(self.flow.skip)

    def open_experiments(self):
        self.experiments = Notebook(self.app.root, self.flow.language)

    def move(self, transition):
        transition()
        self.render()

    def restart(self):
        self.flow = GuidedFlow(language=self.flow.language)
        self.render()

    def goal(self):
        f = self.flow
        box = self.question_input = ScrolledText(self.body, height=3, wrap="word",
                                                 font=("Arial", 14), relief="solid", bd=1, padx=10, pady=8)
        box.pack(fill="x", pady=6)
        box.insert("1.0", self.draft if self.draft is not None else f.question)
        self.draft = None
        box.focus_set()
        actions = self.row()
        panel = self.row()

        def current():
            return box.get("1.0", "end-1c").strip()

        def select(goal=None):
            try:
                self.kind = f.begin(current(), goal)
            except ValueError:
                return messagebox.showerror(self.t("Girdi"), self.t("Sorunu en fazla 4000 karakterle yaz."))
            self.render()

        def note(text, color=MUTED):
            tk.Label(panel, text=text, fg=color, bg=PAPER, font=("Arial", 12), anchor="w",
                     justify="left", wraplength=770).pack(fill="x", pady=2)

        def clear():
            for w in panel.winfo_children():
                w.destroy()

        def preview():
            clear()
            question = current()
            if not question:
                return note(self.t("Önce bir soru yaz veya aşağıdan bir amaç seç."))
            try:
                plan = propose(question)
            except ValueError:
                return note(self.t("Sorunu en fazla 4000 karakterle yaz."))
            if plan.goal == 5 and not plan.regional:
                note(self.t("Tek bir amaç belirleyemedim."), TEAL)
                return note(self.t(hypothesis(5)))
            show_plan(question, plan)

        def regional():
            from planning.ui import Planner
            self.planner = Planner(self.app.root, f.language, current())

        def show_plan(question, plan, review=None):
            if plan.regional:
                note(self.t("Bölgesel planları karşılaştır"), TEAL)
                note(self.t("Arz, talep ve aktarım sınırlarını bütçeyle birlikte incele."))
                return self.button(panel, self.t("Öneriyi kullan"),
                                   lambda: regional() if current() == question else preview(), True, side="top")
            title = self.t(GOALS[plan.goal])
            if plan.kind:
                title += "  /  " + self.t(FORMS[plan.kind][0])
            if plan.template:
                title += "  /  " + LABELS[plan.template][int(f.language == "en")]
            note(self.t("Öneri · ") + title, TEAL)
            note(self.t(hypothesis(plan.goal, plan.kind, plan.template)))
            if plan.cue:
                note(self.t("İpucu · ") + plan.cue)

            def accept():
                if current() != question:
                    return preview()
                if plan.template:
                    self.experiments = Notebook(self.app.root, f.language, template=plan.template, question=question)
                    if plan.template == "free":
                        from experiments.pattern_ui import open_search
                        open_search(self.experiments)
                elif review:
                    self.kind = f.begin(question, review=review)
                    self.render()
                else:
                    select()
            self.button(panel, self.t("Öneriyi kullan"), accept, True, side="top")

        def consult(review=None):
            if self.app.busy:
                return messagebox.showinfo(self.t("İşlem sürüyor"), self.t("Mevcut işlem bitince tekrar dene."))
            question = current()
            if review and question != review.question:
                clear()
                return note(self.t("Soru değişti. Yeniden yorumlat."))
            if not question or len(question) > 4000:
                clear()
                return note(self.t("1 ile 4000 karakter arasında bir soru yaz."))
            settings = self.app.settings()
            provider, key, model, endpoint = settings
            if not model or (provider in ("OpenAI", "Anthropic") and not key):
                clear()
                return note(self.t("Uzman modunda sağlayıcıyı, modeli ve gerekiyorsa anahtarı ayarla."))
            target = provider + " / " + model
            if provider in ("Ollama", "Custom API"):
                target += " · " + endpoint
            prompt = answer_prompt(review, f.language) if review else interpretation_prompt(question, f.language)
            notice = ("Sorun ve onayladığın yorum {0} ile paylaşılsın mı? Ücret oluşabilir." if review else
                      "Sorunun tamamı {0} ile paylaşılsın mı? Ücret oluşabilir.")
            if not messagebox.askyesno(self.t("Model kullanımı"), self.t(notice).format(target)):
                return
            clear()
            note(self.t("İşlem sürüyor…"))
            cancel = self.button(panel, self.t("İptal"), lambda: (self.app.cancel_job(), clear()))

            def work():
                try:
                    reply = self.app.call_model(prompt, settings, tokens=1200)
                    if review:
                        if isinstance(reply, str) and reply.strip() and len(reply) <= 20000:
                            return reply.strip()
                        return None
                    return parse_interpretation(question, reply)
                except Exception:
                    # Provider errors may contain credentials or user data.
                    return None

            def finish(result):
                if not cancel.winfo_exists():
                    return
                clear()
                if current() != question:
                    return note(self.t("Soru değişti. Yeniden yorumlat."))
                if result is None:
                    return note(self.t("Geçerli yanıt alınamadı. Ayarları kontrol et veya yerel öneriyi kullan."))
                note(self.t("Model önerisi · doğrulanmadı") + " · " + provider + " / " + model, TEAL)
                if review:
                    answer = ScrolledText(panel, height=9, wrap="word", font=("Arial", 12))
                    answer.pack(fill="x")
                    answer.insert("1.0", result)
                    answer.configure(state="disabled")
                    return show_plan(question, review.proposal, review)
                note(self.t("Amaç · ") + result.intent)
                if result.claim:
                    note(self.t("İddia · ") + result.claim)
                if result.facts:
                    note(self.t("Sorudan alıntılar · ") + " / ".join(result.facts))
                if result.clarify:
                    note(result.clarify, TEAL)
                    box.focus_set()
                    return note(self.t("Yanıtını yukarıdaki soruya ekle ve yeniden yorumlat."))
                self.button(panel, self.t("Doğru anladın, yanıt öner"), lambda: consult(result), side="top")
                show_plan(question, result.proposal, result)

            self.app.background(work, finish)

        def inspect():
            from tabular.ui import Inspector
            self.inspector = Inspector(self.app.root, f.language, current())

        self.button(actions, self.t("Verimi açıkla"), inspect, True)
        self.button(actions, self.t("Yol öner"), preview, True)
        self.button(actions, self.t("Sorumu modele yorumlat"), consult)
        self.button(actions, self.t("Bölgesel planları karşılaştır"), regional)
        self.label(self.t("Amacı kendin seç"), 11, MUTED, True)
        for i in range(0, len(GOALS), 2):
            row = self.row()
            for goal in GOALS[i:i+2]:
                button = self.button(row, self.t(goal), lambda g=goal: select(g))
                button.pack_configure(fill="x", expand=True)
                button.configure(anchor="w", width=24)

    def study_fields(self, kind):
        f = self.flow
        _, fields = FORMS[kind]
        current = f.study if f.study.get("kind") == kind else {}
        self.label(self.t("Ondalıklar için nokta kullan. Örnekleri kendi ölçümlerinle değiştirebilirsin."), 11, MUTED)
        if kind == "forecast":
            self.label(self.t("Önce kayıpları aynı birimde yaz. Her satırda olasılık ve kaybı boşlukla ayır. Olasılıklar toplamı 1 olmalı."), 11, MUTED)
        entries = []
        self.measurements = entries
        example_values = [self.t(value) for _, value in fields]
        practice = f.practice and bool(current)
        for i, (name, example) in enumerate(fields):
            self.label(self.t(name), 11)
            height = max(1, example.count("\n")+1)
            entry = tk.Text(self.body, height=height, wrap="none", font=("Arial", 12), width=30)
            entry.pack(fill="x")
            if current:
                entry.insert("1.0", current["values"][i])
            entries.append(entry)
        self.label(self.t("Aynı seriyi tanımak için ad ve koşulları yaz. İkisi de isteğe bağlı."), 11)
        series, conditions = tk.Entry(self.body), tk.Entry(self.body)
        for entry, key, label in ((series, "series", self.t("Seri adı")), (conditions, "conditions", self.t("Koşullar"))):
            self.label(label, 10, MUTED)
            entry.pack(fill="x", ipady=3)
            entry.insert(0, current.get(key, ""))
        if kind in LEARN:
            self.label(self.t("Ad ve koşullar eşleşirse onaylı eski gözlemler hesapta kullanılır."), 10, MUTED)

        def example():
            nonlocal practice
            practice = True
            for entry, (_, value) in zip(entries, fields):
                entry.delete("1.0", "end")
                entry.insert("1.0", self.t(value))
            for entry in (series, conditions):
                entry.delete(0, "end")

        def submit():
            values = [e.get("1.0", "end").strip() for e in entries]
            try:
                f.start_study(kind, values, series.get(), conditions.get(),
                              practice=bool(f.question and practice and values == example_values))
            except (ValueError, OverflowError):
                return messagebox.showerror(self.t("Girdi"), self.t("Alanları örnekteki sırayla ve biçimde doldur."))
            self.render()
        if kind in ("forecast", "class"):
            self.label(self.t("İlk tahminin ağırlığı, kaç bağımsız gözleme eşdeğer sayılacağını belirtir."), 11, MUTED)
        self.button(self.navigation, self.t("Devam et"), submit, True, side="right")
        self.button(self.navigation, self.t("Hiçbir şeyim yok, bana yol göster"), example, side="right")

    def evidence(self):
        f = self.flow
        if f.goal == GOALS[0]:
            options = {self.t("Ölçümlerin ortalaması"): ""}
            options.update({self.t(title): key for key, (title, _) in FORMS.items()})
            selected = getattr(self, "kind", f.study.get("kind", ""))

            def switch(label):
                self.kind = options[label]
                self.render()

            self.label(self.t("Hangi soruya yanıt arıyorsun?"), 12, TEAL, True)
            self.choice = tk.StringVar(value=next(k for k, v in options.items() if v == selected))
            menu = tk.OptionMenu(self.body, self.choice, *options, command=switch)
            menu.configure(bg="white", fg=INK, anchor="w", font=("Arial", 12), relief="flat")
            menu.pack(fill="x")
            if selected:
                if f.question:
                    self.label(self.t(hypothesis(0, selected)), 11, TEAL)
                return self.study_fields(selected)
        if f.question:
            self.label(self.t(hypothesis(GOALS.index(f.goal))), 11, TEAL)

        if f.goal == GOALS[0]:
            self.label(self.t("Aynı birimdeki ölçümleri boşlukla ayır. Ortalamayı tahmin olarak kullanacağız."))
        elif f.goal == GOALS[4]:
            self.label(self.t("Her açıklamayı ayrı satıra yaz."))
            self.label(self.t("Sayısal karşılaştırma için her satıra ad ve öngörü yaz. Örneğin A | 12 ve B | 18."), 11, MUTED)
        elif f.goal in GOALS[1:4]:
            self.label(self.t("Örneğin n^2 >= n yazarsan 1 ile 100 arasındaki tam sayıları sınarız."))
        self.input = ScrolledText(self.body, height=4, wrap="word", font=("Arial", 13))
        self.input.pack(fill="x", pady=6)
        self.input.insert("1.0", "" if f.study else f.evidence)
        practice = f.practice
        self.label(self.t("Varsa ayrıca kontrol edilecek bir koşulu soru olarak yaz."), 11, MUTED)
        question = tk.Entry(self.body, font=("Arial", 12))
        question.pack(fill="x", ipady=5)
        if not f.study and len(f.assumptions) > 1:
            question.insert(0, list(f.assumptions)[1])

        def example():
            nonlocal practice
            practice = True
            self.input.delete("1.0", "end")
            self.input.insert("1.0", f.example)
            question.delete(0, "end")

        def submit():
            value = self.input.get("1.0", "end").strip()
            if not value:
                return example()
            f.submit(value, question.get(), practice=bool(f.question and practice and value == f.example))
            self.move(f.advance)

        actions = self.row()
        self.button(actions, self.t("Devam et"), submit, True)
        self.button(actions, self.t("Hiçbir şeyim yok, bana yol göster"), example)

    def assumptions(self):
        f = self.flow
        if f.plan:
            self.label(f.plan, 11, TEAL)
        if f.practice:
            self.label(self.t("Bu bir alıştırma. Sonuç kendi sorun için bir tahmin değildir."), 11, TEAL, True)
        self.label(f.evidence[:200] or self.t("Bilgi adımı atlandı."), 11, MUTED)
        choices = {}
        for question, answer in f.assumptions.items():
            self.label(question, 13, INK, True)
            row = self.row()
            choices[question] = var = tk.StringVar(value=ANSWERS[answer])
            for label in ANSWERS.values():
                tk.Radiobutton(row, text=self.t(label), variable=var, value=label, bg=PAPER, fg=INK,
                               font=("Arial", 12)).pack(side="left", padx=10)

        def submit():
            for q, var in choices.items():
                f.answer(q, next(a for a, label in ANSWERS.items() if label == var.get()))
            self.move(lambda: f.advance(self.path))
        self.button(self.row(), self.t("Sonucu göster"), submit, True)

    def outcome(self):
        f = self.flow
        self.label(f.result, 15, TEAL, True)
        self.label(f.outcome_text())
        if f.study.get("kind") in LEARN and f.next_step:
            self.label(self.t('Kullanılan bağımsız kayıt sayısı · {0}').format(f.study.get('records', 0)), 11, MUTED)
        if f.actual:
            self.label(self.t('Gerçek sonuç · {0}\n{1}').format(f.actual, f.difference), 13, TEAL, True)

    def result(self):
        self.outcome()
        actions = self.row()
        feedback_first = self.flow.next_action == "feedback"
        self.button(actions, self.t("Gerçek sonucu gir"), lambda: self.move(self.flow.advance), feedback_first)
        self.button(actions, self.t("Neden bu sonuç?"), self.why)
        self.button(actions, self.t("Güveni nasıl artırırım?"), self.improve, not feedback_first)
        more = self.row()
        if self.flow.next_action not in ("feedback", "assumptions", "evidence"):
            label = dict((key, name) for name, key in TOOLS)[self.flow.next_action]
            self.button(more, self.t(label), self.improve)
        self.button(more, self.t("Araştırma kaydını dışa aktar"), self.export)
        if self.app.problem_text == self.flow.problem and self.flow.evidence:
            self.label(self.t("Uzman çıktısını gerekçenin teknik ayrıntılarında inceleyebilirsin."), 11, MUTED)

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
        tk.Checkbutton(self.body, text=self.t("Girdi veya dayandığı koşul çürütüldü"), bg=PAPER,
                       variable=refuted, font=("Arial", 11)).pack(anchor="w", pady=6)

        study = self.flow.study
        independent = tk.BooleanVar(value=study.get("independent", False))
        if study.get("kind") in LEARN:
            if study["kind"] == "class":
                self.label(self.t("Gözlem alanına doğru sınıfın adını yaz."), 11)
            if not self.flow.practice and study["series"] and study["conditions"] and all(self.flow.assumptions.values()) and self.flow.next_step:
                tk.Checkbutton(self.body, text=self.t("Bağımsız gözlem · aynı koşullardaki yeni tahminlerde kullan"),
                               variable=independent, bg=PAPER, font=("Arial", 11)).pack(anchor="w")
            else:
                self.label(self.t("Öğrenme için seri adı, koşullar ve onaylı varsayımlar gerekli."), 11, MUTED)

        def save():
            try:
                self.flow.record(actual.get(), self.path, refuted.get(), independent.get())
            except (ValueError, OSError) as error:
                return messagebox.showerror(self.t("Kayıt yapılamadı"), self.t(str(error)))
            self.render()
        self.button(self.row(), self.t("Kaydet ve karşılaştır"), save, True)

    def done(self):
        self.outcome()
        self.label(self.t('Cihazına kaydedildi · {0}').format(self.path) if self.flow.actual else self.t("Gözlem kaydedilmedi."))
        row = self.row()
        self.button(row, self.t("Araştırma kaydını dışa aktar"), self.export, True)
        self.button(row, self.t("Neden böyle düşündük?"), self.why)
        self.button(row, self.t("Yeni araştırma"), self.restart)
        if self.flow.question and not self.flow.study:
            self.button(self.row(), self.t("Bu verilerle yeniden sına"), self.new_measurement)
        if self.flow.study:
            if self.flow.study.get("independent"):
                self.label(self.t("Gözlem eşleşen yeni tahminlerde kullanılacak."), 11, TEAL)
            self.button(self.row(), self.t("Aynı seride yeni ölçüm"), self.new_measurement)

    def new_measurement(self):
        self.move(self.flow.repeat)

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension=".md")
        if path:
            try:
                Path(path).write_text(self.flow.markdown(), encoding="utf-8")
            except OSError as error:
                messagebox.showerror(self.t("Dışa aktarılamadı"), self.t(str(error)))

    def why(self):
        f = self.flow
        popup = tk.Toplevel(self.frame, bg=PAPER)
        popup.title(self.t("Neden böyle düşündük?"))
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
                self.button(row, self.t(label), lambda key=name: run(key))

        def evidence():
            show(f.evidence_text() + self.t("\n\nKaynak eşleşmesi iddiayı desteklediğini göstermez."),
                 [(self.t("Kaynakları bul"), "find_sources")])

        def technical():
            app = self.app
            output = [f"Python {platform.python_version()} · Tk {tk.TkVersion}",
                      self.t("Yerel işlem · model kullanılmadı"), f.evidence, f.raw or self.t("Yerel hesap yok"),
                      self.t("Lean yalnızca gösterilen ifadeyi kendi varsayımları altında denetler."),
                      self.t("Modelin açıklaması ve alternatifleri kanıt değildir.")]
            if app.problem_text == f.problem and f.evidence:
                output.extend([self.t('Uzman raporu · {0} · n, k, ε = {1}').format(app.origin, app.params),
                               app.report(), app.text.get("1.0", "end")])
                original = next((h["reply"] for h in reversed(app.history)
                                 if h["problem"] == f.problem), None)
                if original:
                    output.extend([self.t("Son model yanıtı · doğrulanmadı"), original])
            show("\n\n".join(output), TOOLS)

        def short():
            show("\n".join(([f.plan] if f.plan else []) + f.reasons))
        self.button(controls, self.t("Kısa gerekçe"), short)
        self.button(controls, self.t("Kanıtları göster"), evidence)
        self.button(controls, self.t("Teknik ayrıntı"), technical)
        self.button(controls, self.t("Kapat"), popup.destroy, side="right")
        short()
