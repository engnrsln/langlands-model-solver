"""Recompute recorded outputs from bounded, versioned inputs without fetching data."""
import json
from .local import require
from .specs import evaluate, parse_fields, field_text
from .templates import Comparison
from .patterns import propose


def replay(row):
    data = dict(row["input"])
    require(data.pop("engine",None) == "local-v1")
    data.pop("research_question",None)
    observations = dict(row["observation"])
    observations.pop("lmfdb",None)  # provenance only, never downloaded or executed
    kind = row["template"]
    if data.get("protocol") == "sequence-v1":
        require(kind=="free" and data.get("independent") is True)
        plans = propose(" ".join(data["training"]),data["horizon"])
        plan, = [p for p in plans if p.rule == data["rule"] and p.parameter == data["parameter"]]
        values = " ".join(observations[f"y[{i+1}]"] for i in range(
            len(plan.training),len(plan.training)+len(plan.predictions)))
        new = plan.test("replay",values,row["method"],independent=True).comparison
    elif data.get("manual_comparison"):
        new = Comparison()
        expected = data["manual_expected"]
        actual = observations.get("manual_text")
        new.check("manual_text", expected, actual, None if actual is None else expected==actual)
    else:
        supplied = observations.get("supplied",{}) if kind!="free" else (
            {"observed_text":observations["value"]} if "value" in observations else {})
        def parse(values):
            return parse_fields({k:field_text(v) for k,v in values.items()})
        new = evaluate(kind,parse(data),parse(supplied))
    results = dict(outcome=new.outcome,prediction=new.prediction,observation=new.observation,
                   difference=new.difference)
    old = dict(row,observation=observations)
    changed = {k:{"saved":old[k],"recomputed":v} for k,v in results.items()
               if json.dumps(old[k],sort_keys=True)!=json.dumps(v,sort_keys=True)}
    return dict(id=row["id"],engine="local-v1",changed=changed,outcome=new.outcome)


def panel(book, parent, records):
    from tkinter import ttk, messagebox
    t = book.t
    if not records:
        return
    box = ttk.Frame(parent)
    box.pack(fill="x",pady=5)
    menu = ttk.Combobox(box, state="readonly",values=[
        f"{r['id'][:8]} · {r['theorem']} · {r['created_at'][:19]}" for r in records])
    menu.current(len(records)-1)
    menu.pack(side="left",expand=True,fill="x")

    def run():
        row = records[menu.current()]
        try:
            result = replay(row)
        except (ValueError,TypeError,KeyError,AttributeError,IndexError,RecursionError,ArithmeticError,SyntaxError):
            return messagebox.showerror(book.win.title(),t(
                "Bu kayıt eski, eksik veya desteklenmiyor.",
                "This record is unversioned, incomplete or unsupported."),parent=book.win)
        book.clear()
        ttk.Button(book.body,text=t("İstatistiklere dön","Return to statistics"),command=book.stats).pack(anchor="w")
        status = t("Değişen alanlar","Changed fields") if result["changed"] else t("Aynı çıktı","Same output")
        ttk.Label(book.body,text=status+" · "+t(
            "Kayıt değişmedi. Kaynak ve koşullar yeniden doğrulanmadı.",
            "Record unchanged. Sources and assumptions were not rechecked.")).pack(anchor="w")
        book.show_text(book.body,json.dumps(result,ensure_ascii=False,indent=2))

    ttk.Button(box,text=t("Yeniden hesapla","Replay calculation"),command=run).pack(side="right")
