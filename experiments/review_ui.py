"""Controls for explicit trial links and history-based follow-up suggestions."""
from tkinter import messagebox, ttk
import sqlite3

from . import history
from .specs import conditions_for, field_text, parse_field


def follow_up(book, row):
    """Reuse an input specification, never an outcome, answer or measurement."""
    book.source = None
    book.question = str(row["input"].get("research_question", ""))
    book.menu.current(book.names.index(row["template"]))
    fields = {key: field_text(v) for key, v in row["input"].items()}
    manual = bool(row["input"].get("manual_comparison"))
    try:
        data = row["input"]
        if manual and row["template"] in ("A", "B"):
            data = {"primes": parse_field("primes", fields["primes"])}
        standard = conditions_for(row["template"], data)
    except (KeyError, ValueError, TypeError):
        standard = ()
    extra = "\n".join(k for k in row["conditions"] if k not in standard)
    book.form(manual=manual, restore=(fields, {}, row["theorem"], "", extra))


def suggestion(book, records, reasons):
    result = history.recommend(records, reasons)
    if not result:
        return
    row, task, evidence = result
    t = book.t
    title = t("Öneri", "Suggestion") + f" · {row['theorem']} · {row['id'][:8]}\n"
    if task == "review":
        text = t("Bir koşul çürütüldü veya bağlı kayıt eksik. Önce bu deneyi yeniden incele.",
                 "An assumption was refuted or a dependency is missing. Review this experiment first.")
    else:
        detail, count, total = evidence
        text = {
            "unknown": t("Bilinmeyen koşulu önce kontrol et", "Check the unresolved condition first"),
            "repeat": t("Farkı ayırmak için bağımsız bir ölçüm yap", "Repeat the measurement independently"),
            "missing": t("Sonuç belirsiz kaldığı için eksik gözlemi tamamla",
                         "Complete the missing observation to resolve an inconclusive result"),
            "replicate": t("En az sınanan grubu yeni bir gözlemle tekrarla",
                           "Repeat the least tested group with a new observation"),
        }[task] + f" ({count}/{total})"
        if detail:
            text += " · " + book.label(detail)
    frame = ttk.Frame(book.body)
    frame.pack(fill="x", pady=5)
    ttk.Button(frame, text=t("Yeni sınama başlat", "Start follow-up"),
               command=lambda: follow_up(book, row)).pack(side="right")
    ttk.Label(frame, text=title+text, wraplength=750, foreground="#006c63").pack(anchor="w")


def review_panel(book, tab, rows, links):
    t = book.t
    parents, challenges, reasons = links
    real = [r for r in rows if not r["is_example"]]
    if not real:
        ttk.Label(tab, text=t("Henüz gerçek deney yok.", "No non-example experiments yet.")).pack()
        return

    def title(row):
        flag = t("Yeniden incelenecek", "Needs review") if row["id"] in reasons else ""
        return f"{row['id'][:8]} · {row['theorem']} · {row['created_at'][:19]}  {flag}"

    def selector(label):
        ttk.Label(tab, text=label).pack(anchor="w", pady=(6, 2))
        field = ttk.Combobox(tab, state="readonly")
        field.pack(fill="x")
        return field

    trial = selector(t("İncelenen deney", "Experiment to review"))
    trial.configure(values=list(map(title, real)))
    trial.current(len(real)-1)
    options = {}

    def edit(kind):
        current = options[kind].current()
        if current < 0:
            return
        row = real[trial.current()]
        key = choices[kind][current]
        active = key in (parents if kind == "parent" else challenges).get(row["id"], ())
        prompt = actions[kind][active] + "?\n" + title(row) + "\n" + options[kind].get()
        if messagebox.askyesno(book.win.title(), prompt, parent=book.win):
            try:
                history.change(book.path, row["id"], kind, key, not active, confirmed=True)
            except (ValueError, OSError, sqlite3.Error) as error:
                return messagebox.showerror(book.win.title(), str(error), parent=book.win)
            book.stats(review=True)

    actions = {
        "condition": (t("Yanıtı çürütüldü olarak işaretle", "Mark answer as refuted"),
                      t("Çürütme işaretini kaldır", "Remove refutation")),
        "parent": (t("Bu eski deneye bağla", "Depend on this earlier trial"),
                   t("Bağlantıyı kaldır", "Remove dependency")),
    }
    choices, buttons = {}, {}
    for kind, caption in (("condition", t("Bu deneydeki yanıt", "Answer in this experiment")),
                          ("parent", t("Dayandığı önceki deney", "Earlier supporting experiment"))):
        options[kind] = selector(caption)
        buttons[kind] = ttk.Button(tab, command=lambda k=kind: edit(k))
        buttons[kind].pack(anchor="e", pady=4)

    def refresh_actions(event=None):
        uid = real[trial.current()]["id"]
        for kind, values in choices.items():
            index = options[kind].current()
            selected = index >= 0 and values[index] in (
                parents if kind == "parent" else challenges).get(uid, ())
            buttons[kind].configure(text=actions[kind][selected], state="normal" if index >= 0 else "disabled")

    def refresh(event=None):
        row = real[trial.current()]
        conditions = row["conditions"]
        choices["condition"] = [k for k, value in conditions.items() if value is not None]
        choices["parent"] = [r["id"] for r in real[:trial.current()]]
        options["condition"].configure(values=[
            book.label(k) + " · " + (t("Evet", "Yes") if conditions[k] else t("Hayır", "No"))
            for k in choices["condition"]])
        linked = parents.get(row["id"], ())
        options["parent"].configure(values=[
            (t("Bağlı · ", "Linked · ") if r["id"] in linked else "") + title(r)
            for r in real[:trial.current()]])
        for field in options.values():
            field.set("")
        refresh_actions()

    trial.bind("<<ComboboxSelected>>", refresh)
    for widget in options.values():
        widget.bind("<<ComboboxSelected>>", refresh_actions)
    refresh()
    text = t("Yeniden incelenecek kayıtlar ve doğrudan nedenleri", "Records needing review and direct causes")
    details = [f"{uid} · " + ", ".join([*map(book.label, reason["conditions"]), *reason["parents"]])
               for uid, reason in reasons.items()]
    book.show_text(tab, "\n".join([text, *details]))
