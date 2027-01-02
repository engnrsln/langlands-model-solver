"""A finite target list needs known totals and support, not random sampling."""
import tkinter as tk
from tkinter import ttk
from .interval_ui import endpoint


class PopulationFields:
    def __init__(self,form,report,t,design):
        self.t = t
        self.design = design
        self.enabled = tk.BooleanVar(form,False)
        self.toggle = ttk.Checkbutton(form,text=t("Eksik katılımın etkisini sına","Check nonresponse"),
                                      variable=self.enabled,command=self.switch)
        self.toggle.grid(row=10,column=1,sticky="e",padx=5)
        self.panel = panel = ttk.Frame(form)
        self.subset = tk.BooleanVar(panel,False)
        ttk.Checkbutton(panel,text=t("Gözlenen birimler tanımladığım kitlenin içinde ve her birini bir kez sayıyorum.",
                                     "Observed units belong to the target population and each counts once."),
                        variable=self.subset).grid(row=0,columnspan=4,sticky="w")
        self.population = tk.StringVar(panel)
        ttk.Label(panel,text=t("Hedef kitle","Target population")).grid(row=1,column=0,sticky="w")
        ttk.Entry(panel,textvariable=self.population).grid(row=1,column=1,columnspan=3,sticky="ew")
        self.groups = [row[0] for row in report["result"].get("groups",[])] or [""]
        self.counts = []
        for i in range(len(self.groups)):
            label = ttk.Label(panel,wraplength=215)
            label.grid(row=2,column=2*i,sticky="w")
            entry = ttk.Entry(panel,width=13)
            entry.grid(row=2,column=2*i+1,sticky="ew")
            self.counts.append((label,entry))
        ttk.Label(panel,text=t("Eksikler dahil toplamı ve tek ölçümün olası sınırlarını hedef birimde gir.",
                               "Include absent units in totals. Use known limits on one reading in target units.")
                  ).grid(row=3,columnspan=4,sticky="w")
        self.bounds = {}
        for i,(key,label) in enumerate([("lower",t("Alt sınır","Lower limit")),("upper",t("Üst sınır","Upper limit"))]):
            ttk.Label(panel,text=label).grid(row=4,column=i*2,sticky="w")
            self.bounds[key] = tk.StringVar(panel)
            ttk.Entry(panel,textvariable=self.bounds[key],width=13).grid(row=4,column=i*2+1,sticky="ew")
        panel.columnconfigure(1,weight=1)
        panel.columnconfigure(3,weight=1)
        self.change_unit(False,False)

    def change_unit(self,cluster,paired):
        self.subset.set(False)
        self.population.set("")
        self.paired = paired
        t = self.t
        for i,(label,entry) in enumerate(self.counts):
            entry.delete(0,"end")
            if paired and i:
                label.grid_remove()
                entry.grid_remove()
            else:
                label.grid()
                entry.grid()
                name = t("Toplam kaynak","Total sources") if cluster else t("Toplam kayıt","Total records")
                group = self.groups[i]
                label.config(text=name + (" · "+group if group and not paired else ""))

    def switch(self):
        if self.enabled.get():
            self.design.toggle.state(["disabled"])
            self.panel.grid(row=11,columnspan=2,sticky="ew")
        else:
            self.design.toggle.state(["!disabled"])
            self.panel.grid_remove()

    def values(self):
        if not self.enabled.get():
            return None
        try:
            sizes = [int(entry.get()) for _,entry in (self.counts[:1] if self.paired else self.counts)]
        except ValueError:
            raise ValueError("frame_sizes") from None
        return dict(subset=self.subset.get(),population=self.population.get().strip(),sizes=sizes,
                    **{key:v.get().strip() for key,v in self.bounds.items()})


def frame_summary(frame,groups,t):
    totals = ", ".join((f"{g} · " if g else "")+str(n)
                       for g,n in zip(groups if len(frame["sizes"])==2 else [""],frame["sizes"]))
    return "\n".join([t("Hedef kitle · ","Target population · ")+frame["population"],
                      t("Eksikler dahil toplam · ","Total including absent units · ")+totals,
                      t("Bildirilen ölçüm sınırları · ","Declared reading limits · ")+frame["lower"]+" … "+frame["upper"],
                      t("Beyan · gözlenen her birim hedef kitlede bir kez sayılıyor.",
                        "Declared · every observed unit counts once in the target population.")])


def coverage_lines(c,unit,language,t):
    if "reason" in c:
        reasons = {
            "outside_support": t("Sınır dışındaki satırları kontrol et.","Check readings outside the declared limits."),
            "quality": t("Geçersiz kayıtları ve ölçeği kontrol et.","Check invalid records and scale."),
            "overflow": t("Gözlenen sayı bildirilen toplamı aşıyor.","Observed count exceeds the declared total."),
            "ambiguous_pairs": t("Yinelenen veya bilinmeyen aşamaları incele.","Review duplicate or unknown phases."),
            "unexpected_group": t("Grup adlarını kontrol et.","Check group labels."),
            "empty": t("Kapsamda geçerli ölçüm yok.","No eligible readings in scope.")}
        return [t("Kitle sınırları hesaplanamadı. ","No population bounds available. ")+reasons[c["reason"]]+
                " "+", ".join("#"+str(i) for i in c.get("rows",[])[:10])]
    lo = endpoint(c["lower"],True,language)
    hi = endpoint(c["upper"],False,language)
    messages = {
        "depends": t("Eksik değerler eşik kararını değiştirebilir.","Missing values could change the threshold decision."),
        "always": t("Koşul tüm olası tamamlamalarda karşılanıyor.","Every possible completion meets the condition."),
        "never": t("Koşul hiçbir olası tamamlamada karşılanmıyor.","No possible completion meets the condition.")}
    lines = [t("Tüm kitle için olası sonuç · ","Possible result for the whole population · ")+f"[{lo} … {hi}] {unit}",
             messages[c["condition"]]]
    for p in c["parts"]:
        n,total,missing = p["observed"],p["total"],p["missing"]
        detail = t(f"{total} birimin {n} tanesi görünüyor. Hiç görünmeyen · {missing}",
                   f"{n} of {total} units appear. Entirely absent · {missing}")
        if "partial" in p:
            detail += t(" · Eksik çift · "," · Incomplete pairs · ")+str(p["partial"])
        lines.append((p["group"]+" · " if p["group"] else "")+detail)
    if "missing_mean_threshold" in c:
        cutoff = c["missing_mean_threshold"]
        lines.append(t("Eksik birimleri ölç. Koşulun sağlanması için bu birimlerin ortalaması",
                       "Measure the absent units. To meet the condition, their mean must satisfy") +
                     f" {c['direction']} {cutoff} {unit}.")
    if "next_group" in c:
        lines.append(t("Tek bir ek ölçümle aralığı en çok daraltan gruplardan biri · ",
                       "A group where one additional observation narrows the range most · ")+c["next_group"]+
                     " (−"+c["width_reduction"]+" "+unit+")")
    lines.append(t("Bu sınırlar bildirilen toplam ve ölçüm sınırlarına bağlıdır. Güven aralığı değildir.",
                   "These bounds depend on declared totals and limits. This is not a confidence interval."))
    return lines
