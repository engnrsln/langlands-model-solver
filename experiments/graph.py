"""Scrollable user-declared dependencies. Arrows point from evidence to dependents."""
from collections import defaultdict
import tkinter as tk
from tkinter import ttk


def layout(records, parents, selected):
    real = [r for r in records if not r["is_example"]]
    neighbors = defaultdict(set)
    for row in real:
        child = row["id"]
        for parent in parents.get(child, ()):
            neighbors[parent].add(child)
            neighbors[child].add(parent)
    component, queue = {selected}, [selected]
    while queue:
        node = queue.pop()
        for other in neighbors[node] - component:
            component.add(other)
            queue.append(other)
    depth, counts, result = {}, defaultdict(int), {}
    for row in real:
        uid = row["id"]
        if uid not in component:
            continue
        layer = 1 + max((depth.get(p,-1) for p in parents.get(uid,())),default=-1)
        depth[uid] = layer
        result[uid] = (layer, counts[layer])
        counts[layer] += 1
    return result


def show(book, records, links, selected):
    parents, challenges, reasons = links
    t = book.t
    window = tk.Toplevel(book.win)
    window.title(t("Bağlantı grafiği","Dependency graph"))
    window.transient(book.win)
    window.geometry("960x540")
    window.grab_set()
    window.protocol("WM_DELETE_WINDOW",lambda:(window.destroy(),book.win.grab_set()))
    ttk.Label(window,text=t("Dayanak → bağlı deney · Ayrıntılar için deneye tıkla.",
                            "Evidence → dependent trial · Select a trial for details.")).pack(anchor="w",padx=10,pady=8)
    details = book.show_text(window,"")
    details.configure(height=6)
    details.pack_configure(side="bottom",expand=False,fill="x")
    canvas = tk.Canvas(window,background="#f5f9fb",highlightthickness=0)
    for direction,side,fill in (("x","bottom","x"),("y","right","y")):
        bar = ttk.Scrollbar(window,orient="horizontal" if direction=="x" else "vertical",
                            command=getattr(canvas,direction+"view"))
        canvas.configure(**{direction+"scrollcommand":bar.set})
        bar.pack(side=side,fill=fill)
    canvas.pack(fill="both",expand=True)
    positions = layout(records,parents,selected)
    coords = {k:(16+310*i,16+120*j) for k,(i,j) in positions.items()}
    by_id = {r["id"]:r for r in records}

    def inspect(uid):
        r = by_id[uid]
        lines = [uid+" · "+r["theorem"],r["created_at"]+" · "+r["method"],
                 t("Dayanaklar","Dependencies")+" · "+", ".join(sorted(parents.get(uid,())))]
        for key,answer in r["conditions"].items():
            mark = t("Çürütüldü","Refuted") if key in challenges.get(uid,()) else ""
            value = {True:t("Evet","Yes"),False:t("Hayır","No"),None:t("Bilmiyorum","Unknown")}[answer]
            lines.append(f"{book.label(key)} · {value} {mark}")
        details.configure(state="normal")
        details.delete("1.0","end")
        details.insert("1.0","\n".join(lines))
        details.configure(state="disabled")

    for uid,(x,y) in coords.items():
        for p in parents.get(uid,()):
            if p in coords:
                a,b = coords[p]
                canvas.create_line(a+235,b+45,x,y+45,arrow="last",width=2,
                                   fill="#ab4024" if p in reasons else "#41627c",tags="edge")
    for uid,(x,y) in coords.items():
        row = by_id[uid]
        pending = uid in reasons
        status = t("Yeniden incelenecek","Needs review") if pending else book.label(row["outcome"])
        tag = "trial-"+uid
        canvas.create_rectangle(x,y,x+235,y+90,fill="#fff0df" if pending else "#ffffff",
                                width=3 if uid==selected else 1,outline="#176772",tags=tag)
        canvas.create_text(x+10,y+45,anchor="w",width=212,tags=tag,
                           text=f"{uid[:8]} · {row['template']}\n{row['theorem'][:22]}\n{status}")
        canvas.tag_bind(tag,"<Button-1>",lambda event,k=uid:inspect(k))
    canvas.configure(scrollregion=canvas.bbox("all"))
    inspect(selected)
    return window
