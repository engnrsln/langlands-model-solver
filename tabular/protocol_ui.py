"""Local entry and review dialogs. No external acquisition or device commands."""
import tkinter as tk
from tkinter import ttk, filedialog
from tkinter.scrolledtext import ScrolledText
from .protocol import labels, protocol


def dialog(view, title, hint):
    win = tk.Toplevel(view.win)
    win.title(title)
    win.transient(view.win)
    win.grab_set()
    win.bind("<Escape>", lambda _: win.destroy())
    ttk.Label(win, text=hint, wraplength=580, justify="left").pack(padx=16, pady=12)
    return win


def enter(view):
    t = view.t
    win = dialog(view, t("Ölçüm gir", "Enter readings"),
                 t("Önce neyi, nerede ve hangi birimde ölçeceğini belirle. Aynı koşullarda tekrarla. "
                   "Her ölçümü ayrı satıra yaz. İlk satır sütun adlarıdır. Ondalık virgül için sütunları noktalı virgülle ayır. "
                   "Örneğin ilk satıra yol;süre yaz. Gerçek ölçüm yoksa veri girme.",
                   "Decide what to measure, where and in which units. Repeat under the same conditions. "
                   "Enter one reading per row with column names first. Separate columns with semicolons, "
                   "for example distance;time. Wait for actual readings before entering data."))
    box = view.manual = ScrolledText(win, width=65, height=12)
    box.pack(fill="both", expand=True, padx=16, pady=6)
    box.focus_set()

    def load():
        if view.load(None, box.get("1.0","end-1c").encode("utf8"), manual=True):
            win.destroy()

    def save():
        path = filedialog.asksaveasfilename(parent=win, defaultextension=".csv")
        if path:
            try:
                with open(path,"wb") as stream:
                    stream.write(box.get("1.0","end-1c").encode("utf8"))
            except OSError as exc:
                view.error(exc)

    ttk.Button(win, text=t("Girdiyi kaydet", "Save input"), command=save).pack(pady=4)
    ttk.Button(win, text=t("Tabloyu incele", "Inspect table"), command=load).pack(pady=10)


def configure(view):
    t = view.t
    if view.data is None:
        return enter(view)
    win = dialog(view, t("Ölçüm protokolü", "Measurement protocol"),
                 t("Seçilen ölçümün birimini yaz. Dönüşüm varsa hedef birimi kullan. "
                   "Oran için aynı satırdaki pozitif payda sütununu ve sabit birimini belirt. "
                   "Diğer alanlar isteğe bağlı. Değişimi sınamak için aynı referansı önce ve sonra ölç.",
                   "Enter the measurement unit after any conversion. For a rate, choose a positive denominator "
                   "from the same row and its fixed unit. Other fields are optional. To check drift, measure the same reference before and after."))
    fields = view.protocol_fields = {}
    body = ttk.Frame(win)
    body.pack(padx=12)
    previous = view.protocol or {"measure_unit":view.controls[2][1].get()}
    for i,(key,label) in enumerate(labels(view.language).items()):
        var = fields[key] = tk.StringVar(win, previous.get(key,""))
        ttk.Label(body,text=label).grid(row=i,column=0,sticky="w",pady=2,padx=6)
        if key == "denominator":
            item = ttk.Combobox(body, textvariable=var, values=["",*view.data.names], state="readonly", width=40)
        else:
            item = ttk.Entry(body, textvariable=var, width=42)
        item.grid(row=i,column=1,sticky="ew")

    def apply(clear=False):
        try:
            settings = None if clear else protocol(**{k:v.get().strip() for k,v in fields.items()})
        except ValueError as exc:
            return view.error(exc)
        view.reset()
        view.protocol = settings
        view.protocol_button.config(text=view.protocol_label + (" ✓" if settings else ""))
        win.destroy()

    actions = ttk.Frame(win)
    actions.pack(pady=10)
    ttk.Button(actions, text=t("Protokolü kaldır", "Remove protocol"), command=lambda: apply(True)).pack(side="left")
    ttk.Button(actions, text=t("Uygula", "Apply"), command=apply).pack(side="left", padx=12)
