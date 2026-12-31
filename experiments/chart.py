"""Monthly stacked bars with raw counts for all three outcomes."""
import tkinter as tk
from tkinter import ttk

from .ledger import OUTCOMES
from .statistics import monthly


def render(book, tab, records, pending):
    names = sorted({r["theorem"] for r in records if not r["is_example"] and r["id"] not in pending})
    selector = ttk.Combobox(tab, state="readonly", values=[book.t("Tüm teoremler", "All theorems"), *names])
    selector.current(0)
    selector.pack(fill="x", pady=6)
    colors = ("#007565", "#af431a", "#606d86")
    legend = ttk.Frame(tab)
    legend.pack(fill="x")
    ttk.Label(legend, text="UTC").pack(side="left", padx=10)
    for name, color in zip(OUTCOMES, colors):
        ttk.Label(legend, text="■ "+book.label(name), foreground=color).pack(side="left", padx=10)
    canvas = tk.Canvas(tab, background="white", highlightthickness=0)
    scroll = ttk.Scrollbar(tab, command=canvas.yview)
    scroll.pack(side="right", fill="y")
    canvas.configure(yscrollcommand=scroll.set)
    canvas.pack(fill="both", expand=True)

    def draw(event=None):
        canvas.delete("all")
        index = selector.current()
        rows = monthly(records, pending, names[index-1] if index else None)
        if not rows:
            canvas.create_text(12, 24, anchor="w", text=book.t("Uygun kayıt yok.", "No eligible trials."))
        width = max(50, canvas.winfo_width()-400)
        for i, (month, values) in enumerate(rows):
            y = 24+42*i
            canvas.create_text(12, y, anchor="w", text=month)
            x = 100
            for key, color in zip(OUTCOMES, colors):
                end = x+width*values[key]/values["total"]
                if end > x:
                    canvas.create_rectangle(x, y-9, end, y+9, fill=color, outline="")
                x = end
            counts = " / ".join(str(values[k]) for k in OUTCOMES)
            canvas.create_text(x+10, y, anchor="w",
                               text=f"{counts}    n={values['total']}    {values['rate']:.1%}")
        canvas.configure(scrollregion=canvas.bbox("all"))

    selector.bind("<<ComboboxSelected>>", draw)
    canvas.bind("<Configure>", draw)
