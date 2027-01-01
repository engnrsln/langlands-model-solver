"""The training data and proposed predictions are frozen before observations are entered."""
import tkinter as tk
from tkinter import ttk, messagebox
from .patterns import propose


def open_search(book, training="", horizon=1, extra=()):
    book.clear()
    t = book.t
    body = book.body
    ttk.Label(body, text=t("Örüntü ara", "Find a pattern"), font=("Arial",15,"bold")).pack(anchor="w")
    question = book.field(body,"",book.question,t("Soru ve birim","Question and unit"))
    source = book.field(body,"",training,t("İlk 4–100 ölçümü boşlukla ayır. Sınama verilerini buraya ekleme.",
                                          "Separate the first 4–100 measurements by spaces. Keep test data out."))
    size = book.field(body,"",str(horizon),t("Kaç yeni ölçümle sınayacaksın? (1–10)",
                                            "How many new observations will you test? (1–10)"))
    controls = ttk.Frame(body)
    controls.pack(fill="x", pady=6)
    area = ttk.Frame(body)
    area.pack(fill="both",expand=True)

    def error():
        messagebox.showerror(book.win.title(),t("Soru, yöntem, sayı biçimi ve ölçüm sayısını kontrol et.",
                                                "Check question, method, number format and observation count."),
                             parent=book.win)

    def search():
        for widget in area.winfo_children():
            widget.destroy()
        try:
            if not question.get().strip():
                raise ValueError
            plans = propose(source.get(), int(size.get()))
        except (ArithmeticError,ValueError):
            return error()
        if not plans:
            ttk.Label(area,text=t("Desteklenen kurallardan hiçbiri tüm ölçümlere uymadı.",
                                  "No supported rule fits every training observation.")).pack(anchor="w")
            return
        for entry in (source,size,question):
            entry.configure(state="readonly")
        button.configure(state="disabled")
        ttk.Label(area, text=t("Yeni ölçümler öngörülen değerlerle tam eşit mi? Bir eşleşme kanıt değildir.",
                               "Do new measurements equal the predictions exactly? A match is not a proof.")).pack(anchor="w")
        for plan in plans:
            text = book.label(plan.rule)+" · "+plan.parameter+"   →   "+", ".join(map(str,plan.predictions))
            ttk.Button(area,text=text,command=lambda p=plan: choose(p)).pack(anchor="w",pady=5)

    def choose(plan):
        for widget in area.winfo_children():
            widget.destroy()
        ttk.Label(area,wraplength=905,text=book.label(plan.rule)+" · "+plan.parameter+"  →  "+
                  ", ".join(map(str,plan.predictions))).pack(anchor="w")
        observations = book.field(area,"","",t("Yeni gözlemler, aynı sırada","New observations in order"))
        method = book.field(area,"","",t("Bağımsız ölçüm yöntemi ve kaynak","Independent method and source"))
        checks = book.field(area,"","",t("Ek koşul (isteğe bağlı)","Additional condition (optional)"))
        independent = tk.BooleanVar()
        ttk.Checkbutton(area,variable=independent,text=t("Bu gözlemler kural seçilirken kullanılmadı.",
                         "These observations were not used to select the rule.")).pack(anchor="w",pady=8)

        def compare():
            try:
                condition = checks.get().strip()
                result = plan.test(question.get(),observations.get(),method.get(),independent=independent.get(),
                                   conditions=list(extra) + ([condition] if condition else []))
            except (ValueError, ArithmeticError):
                return error()
            book.question = question.get()
            book.review(result, None, back=lambda: open_search(book,source_text,len(plan.predictions),result.questions[2:]))

        source_text = source.get()
        ttk.Button(area,text=t("Tahmini ve gözlemi karşılaştır","Compare prediction and observation"),
                   command=compare).pack(anchor="w")

    button = ttk.Button(controls,text=t("Önerileri üret","Generate proposals"),command=search)
    button.pack(side="left")
    ttk.Button(controls,text=t("Yeniden başla","Restart"),command=lambda: open_search(book)).pack(side="right")
