"""Local scatter plot. Coordinates use exact relative offsets before rendering."""
from fractions import Fraction
import tkinter as tk
from tkinter import ttk

from .scope import day


class Chart:
    def __init__(self, parent, report, language):
        def t(tr, en):
            return en if language == "en" else tr
        self.win = w = tk.Toplevel(parent)
        w.geometry("880x540")
        w.minsize(660,420)
        s, result = report["settings"], report["result"]
        trend = "slope" in result
        w.title(t("Ölçümlerin grafiği", "Plot of readings"))
        proto = s.get("protocol", {})
        name = s["value"]
        unit = proto.get("measure_unit", s["target"])
        if proto.get("denominator"):
            name += " / " + proto["denominator"]
            unit += " / " + proto["denominator_unit"]
        title = f"{name} ({unit})" if unit else name
        self.canvas = c = tk.Canvas(w, bg="white", highlightthickness=0)
        self.note = tk.StringVar(w, t("Kaynak satırları görmek için bir noktayı seç.",
                                      "Select a point to see source rows."))
        ttk.Label(w,textvariable=self.note,wraplength=640).pack(side="bottom",pady=10)
        c.pack(fill="both",expand=True)
        axis = report["axis_values"]
        values = [(i, day(axis[str(i)]).toordinal() if trend else Fraction(axis[str(i)]), Fraction(v))
                  for i,_,v in report["accepted"]]
        left, right = min(x for _,x,_ in values), max(x for _,x,_ in values)
        low, high = min(y for _,_,y in values), max(y for _,_,y in values)
        if trend:
            slope = Fraction(result["slope"])
            offset = (Fraction(result["repeated"]["offset"]) if "repeated" in result else
                      sum(y-slope*(x-left) for _,x,y in values)/len(values))
            if "comparison" in result:
                other = result["comparison"]
                for rate,start in ((slope,offset),(Fraction(other["slope"]),Fraction(other["offset"]))):
                    end = start + rate*(right-left)
                    low, high = min(low,start,end), max(high,start,end)
        self.points = {}
        flags = {j for _,j,_ in result.get("change_flags", [])}
        if "repeated" in result:
            flagged = {axis[str(i)] for i in flags}
            flags = {int(i) for i,date in axis.items() if date in flagged}

        def number(x):
            return format(float(x),".6g")

        def draw(event):
            width,height = event.width,event.height
            if width < 200 or height < 180:
                return
            c.delete("all")
            self.points.clear()
            def px(x):
                return round(106 + float((x-left)/(right-left))*(width-150))
            def py(y):
                return round(72 + (float((high-y)/(high-low)) if high!=low else .5)*(height-146))
            c.create_text(22,20,text=title[:70],anchor="w",font=("Arial",14,"bold"),fill="#13364a")
            hint = (t("Çizgi · eğilim    Turuncu · sıra dışı değişimin sonu", "Line · trend    Orange · end of flagged interval")
                    if trend else t("Noktalar eşleşen ölçümlerdir.", "Points show paired observations."))
            if "repeated" in result:
                hint = t("Çizgi günlük ortalamalara dayanır. Noktalar tek tek ölçümlerdir. Turuncu, işaretlenen günü gösterir.",
                         "Line fitted to daily means. Points show individual readings. Orange marks a flagged day.")
            if "comparison" in result:
                hint = t("Mavi kesikli · en küçük kareler    Mor · ortanca eğim    Turuncu · işaretli gün",
                         "Blue dashed · least squares    Purple · median slope    Orange · flagged day")
            c.create_text(22,45,text=hint,anchor="w",fill="#41566d")
            for j in (range(5) if high!=low else [0]):
                tick = low+(high-low)*j/4
                c.create_line(106,py(tick),width-44,py(tick),fill="#dbe6eb")
                c.create_text(96,py(tick),text=number(tick),anchor="e",fill="#34495e")
            c.create_text(106,height-49,text=result["start"] if trend else number(left),anchor="w")
            c.create_text(width-44,height-49,text=result["end"] if trend else number(right),anchor="e")
            c.create_text(width//2,height-22,text=s["axis"][:60],font=("Arial",11,"bold"))
            if trend:
                def line(rate, start, **style):
                    x0,x1 = left,right
                    if rate:
                        a,b = sorted((left+(low-start)/rate,left+(high-start)/rate))
                        x0,x1 = max(left,a),min(right,b)
                    c.create_line(px(x0),py(start+rate*(x0-left)),px(x1),py(start+rate*(x1-left)),
                                  tags="fit", **style)
                if "comparison" in result:
                    line(Fraction(other["slope"]), Fraction(other["offset"]), fill="#873e92", width=3)
                line(slope, offset, fill="#506db6", width=2, dash=(6,4))
            for i,x,y in values:
                self.points.setdefault((px(x),py(y)),[]).append((i,y))
            for (a,b), group in self.points.items():
                color = "#c45619" if any(i in flags for i,_ in group) else "#00756a"
                c.create_oval(a-4,b-4,a+4,b+4,fill=color,outline="white")

        def select(event):
            if not self.points:
                return
            def distance(p):
                return (p[0]-event.x)**2+(p[1]-event.y)**2
            closest = min(self.points,key=distance)
            if distance(closest)>144:
                return
            group = self.points[closest]
            self.note.set("   |   ".join(f"#{i}   {axis[str(i)]} → {y} {unit}" for i,y in group[:5])
                          + (f"   (+{len(group)-5})" if len(group)>5 else ""))
        c.bind("<Configure>",draw)
        c.bind("<Button-1>",select)
