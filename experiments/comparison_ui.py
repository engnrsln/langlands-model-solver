"""Read-only comparisons of hypotheses, preserving each trial's conditions."""
from tkinter import ttk
from .evaluation import comparable


def show(book, records, pending):
    groups = comparable(records,pending)
    book.clear()
    t = book.t
    ttk.Button(book.body,text=t("İstatistiklere dön","Return to statistics"),command=book.stats).pack(anchor="w")
    ttk.Label(book.body,wraplength=920,text=t(
        "Aynı girdiler ve gözlemler, farklı kurallar. Koşulları ayrı değerlendir. Eşleşme uygulanabilirliği göstermez.",
        "Same inputs and observations, different rules. Check each set of assumptions separately. A match cannot establish applicability."
    )).pack(anchor="w",pady=6)
    if not groups:
        ttk.Label(book.body,text=t("Aynı veriyle iki farklı ad altında deneyi kaydet.",
                                    "Save trials under two different names using the same data.")).pack()
        return
    options = ttk.Combobox(book.body,state="readonly",values=[
        f"{i+1}. "+ " · ".join(dict.fromkeys(r["theorem"] for r in group))
        for i,group in enumerate(groups)])
    options.current(0)
    options.pack(fill="x")
    output = book.show_text(book.body,"")

    def refresh(event=None):
        lines = []
        for r in groups[options.current()]:
            lines.append(f'{r["theorem"]} · {r["id"]} · {book.label(r["outcome"])}')
            for key,value in r["conditions"].items():
                answer = {True:t("Evet","Yes"),False:t("Hayır","No"),None:t("Bilmiyorum","Unknown")}[value]
                lines.append(f"{book.label(key)} · {answer}")
            lines.append(book.describe(r["input"],r["prediction"],r["observation"],r["difference"],r["method"]))
        output.configure(state="normal")
        output.delete("1.0","end")
        output.insert("1.0","\n\n".join(lines))
        output.configure(state="disabled")
    options.bind("<<ComboboxSelected>>",refresh)
    refresh()
