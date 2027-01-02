"""Optional sampling declarations and plain-language interval summaries."""
from decimal import Context, Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
from fractions import Fraction
import tkinter as tk
from tkinter import ttk


class DesignFields:
    def __init__(self, parent, report, t):
        self.t = t
        self.enabled = tk.BooleanVar(parent,False)
        self.toggle = ttk.Checkbutton(parent,variable=self.enabled,command=self.switch,
            text=t("Güven aralığı için örnekleme koşullarını belirt",
                   "Specify sampling conditions for a confidence interval"))
        self.toggle.grid(row=10,columnspan=2,sticky="w",pady=3)
        self.panel = panel = ttk.Frame(parent)
        self.confirmations = {}
        self.prompts = []
        for i,(key,label) in enumerate([
            ("random_sample",t("Her grupta tanımlanan kitleden aynı dağılımla rastgele örnek alıyorum.",
                               "I sample randomly from the same distribution within each population.")),
            ("independent",t("Ölçümler birbirinden ve ilk örneklemden bağımsız.",
                             "Readings are independent of each other and of the first sample.")),
            ("fixed_sizes",t("Kayıt sayıları önceden sabit. Sonuca bakarak durmayacağım.",
                             "Sample sizes are fixed in advance. I will not stop based on the result."))]):
            var = self.confirmations[key] = tk.BooleanVar(panel,False)
            prompt = ttk.Checkbutton(panel,text=label,variable=var)
            prompt.grid(row=i,columnspan=4,sticky="w")
            self.prompts.append((prompt,label))
        ttk.Label(panel,text=t("Hedef kitle","Target population")).grid(row=3,column=0,sticky="w")
        self.population = tk.StringVar(panel)
        ttk.Entry(panel,textvariable=self.population).grid(row=3,column=1,columnspan=3,sticky="ew")
        self.paired = False
        self.entries = []
        self.sizes = []
        self.labels = []
        groups = [x[0] for x in report["result"].get("groups",[])] or [""]
        for i,group in enumerate(groups):
            label = t("Kayıt sayısı","Sample size") + (" · " + group if group else "")
            title = ttk.Label(panel,text=label,wraplength=210)
            title.grid(row=4,column=2*i,sticky="w")
            self.labels.append((title,group))
            self.sizes.append(tk.StringVar(panel))
            entry = ttk.Entry(panel,textvariable=self.sizes[-1],width=12)
            entry.grid(row=4,column=2*i+1,sticky="w")
            self.entries.append(entry)
        self.bounds = {}
        if report["settings"]["method"] != "median":
            ttk.Label(panel,text=t("Önceden bilinen olası sınırları hedef birimde yaz. Örnek uçlarını kullanma.",
                                   "Use known possible limits in target units. Do not use sample extremes.")).grid(
                                       row=5,columnspan=4,sticky="w")
            for i,(key,name) in enumerate([("lower",t("Alt sınır","Lower limit")),("upper",t("Üst sınır","Upper limit"))]):
                var = self.bounds[key] = tk.StringVar(panel)
                ttk.Label(panel,text=name).grid(row=6,column=i*2,sticky="w")
                ttk.Entry(panel,textvariable=var,width=12).grid(row=6,column=i*2+1,sticky="w")
        for i in range(4):
            panel.columnconfigure(i,weight=1)

    def change_unit(self,column,paired=False):
        self.paired = paired
        t = self.t
        for v in self.confirmations.values():
            v.set(False)
        for v in self.sizes + [self.population]:
            v.set("")
        cluster_prompts = [
            t("Her grupta kaynaklar aynı dağılımdan rastgele seçiliyor.","Sources are sampled randomly from one distribution per group."),
            t("Kaynaklar birbirinden ve ilk örneklemden bağımsız.","Sources are independent of each other and of the first sample."),
            t("Kaynak sayısı ve ölçüm düzeni önceden sabit.","Source counts and measurement protocol are fixed in advance.")]
        if paired:
            cluster_prompts[0] = t("Kaynaklar aynı kitleden rastgele seçildi.",
                                   "Sources were sampled randomly from one population.")
        for (widget,original),changed in zip(self.prompts,cluster_prompts):
            widget.config(text=changed if column else original)
        for title,group in self.labels:
            label = t("Kaynak sayısı","Source count") if column else t("Kayıt sayısı","Sample size")
            title.config(text=label + (" · " + group if group else ""))

        if len(self.labels)==2:
            if paired:
                self.labels[0][0].config(text=t("Çift sayısı","Pair count"))
                self.labels[1][0].grid_remove()
                self.entries[1].grid_remove()
            else:
                self.labels[1][0].grid()
                self.entries[1].grid()

    def switch(self):
        if self.enabled.get():
            self.panel.grid(row=11,columnspan=2,sticky="ew")
        else:
            self.panel.grid_remove()

    def values(self):
        if not self.enabled.get():
            return None
        checks = {k:v.get() for k,v in self.confirmations.items()}
        if not all(checks.values()):
            raise ValueError("sampling")
        try:
            sizes = [int(v.get()) for v in (self.sizes[:1] if self.paired else self.sizes)]
        except ValueError:
            raise ValueError("sizes") from None
        return dict(**checks,population=self.population.get().strip(),sizes=sizes,
                    **{k:v.get().strip() for k,v in self.bounds.items()})


def assumptions(rule,t):
    d = rule["design"]
    rows = [
        t("Hedef kitle · ","Target population · ") + d["population"],
        (t("Planlanan kaynak sayıları · ","Planned source counts · ") if "cluster" in rule else
         t("Planlanan kayıt sayıları · ","Planned sample sizes · ")) + ", ".join(map(str,d["sizes"])),
        t("Kullanıcı beyanı · bağımsız rastgele örnekler, grup içinde aynı dağılım ve sabit sayılar.",
          "User declaration · independent random draws, identical distribution per group and fixed counts.")]
    if "cluster" in rule:
        rows[-1] = t("Kullanıcı beyanı · bağımsız rastgele kaynaklar, grup içinde aynı dağılım ve sabit ölçüm düzeni.",
                     "User declaration · independent random sources with one distribution per group and fixed protocol.")
    if "baseline" in rule:
        rows[1] = t("Planlanan çift sayısı · ","Planned pairs · ") + str(d["sizes"][0])
        rows[-1] = t("Beyan · aynı kitleden bağımsız rastgele kaynaklar, sabit ölçüm düzeni.",
                     "Declared · independent random sources from one population, fixed protocol.")
    if d["lower"]:
        rows.append(t("Olası ölçüm sınırları · ","Possible measurement limits · ") + d["lower"]+" … "+d["upper"])
    return rows


def endpoint(raw, lower, language):
    """Round displayed limits outward, even near zero or with negative values."""
    x = Fraction(raw)
    with localcontext(Context(prec=9,rounding=ROUND_FLOOR if lower else ROUND_CEILING)):
        value = str(Decimal(x.numerator)/Decimal(x.denominator))
    return value if language=="en" else value.replace(".",",")


def interval_lines(result,unit,language,t):
    info = result["interval"]
    if not info:
        reasons = {
            "size_mismatch": t("Kayıt sayısı planla uyuşmuyor.","Sample sizes differ from the plan."),
            "few_ranks": t("Bu kadar sınama için ortancayı sınırlayacak yeterli ölçüm yok.",
                           "Too few readings to bound the median for this many checks."),
            "outside_support": t("Ölçümler bildirilen sınırların dışında. Satırlar · ",
                                 "Readings outside the declared limits. Rows · "),
            "ineligible": t("Örneklem inceleme koşullarını karşılamadı.","The sample failed review.")}
        if "pairing" in result:
            reasons["size_mismatch"] = t("Çift sayısı planla uyuşmuyor.","Pair count differs from the plan.")
        if "clusters" in result:
            reasons["size_mismatch"] = t("Kaynak sayısı planla uyuşmuyor.","Source counts differ from the plan.")
        why = reasons.get(result.get("interval_reason"),"")
        rows = result.get("outside_support",[])
        if rows:
            why += ", ".join(map(str,rows[:10])) + (" …" if len(rows)>10 else "")
        return [t("Güven aralığı hesaplanmadı.","No confidence interval was calculated.") + " " + why]
    relation = {
        "includes": t("Eşik aralığın içinde. Kitlenin hangi tarafta olduğu belirsiz.",
                      "The interval includes the threshold. The strict direction is uncertain."),
        "above": t("Aralığın tamamı eşiğin üstünde.","The entire interval lies above the threshold."),
        "below": t("Aralığın tamamı eşiğin altında.","The entire interval lies below the threshold.")}
    lo = endpoint(info["lower"],True,language)
    hi = endpoint(info["upper"],False,language)
    lines = [t("Beyan edilen koşullarda güven aralığı · ","Confidence interval under declared assumptions · ")
             + f"[{lo} … {hi}] {unit}", relation[info["relative_to_threshold"]],
             t("Aynı plan tekrarlanırsa tüm aralıkların hedef değerleri birlikte kapsama oranı en az %95’tir.",
               "Under repeated sampling with this design, all planned intervals jointly cover their targets at least 95% of the time."),
             t("Bonferroni düzeltmesiyle her aralığın hedefini kaçırma olasılığı en çok ",
               "Bonferroni error probability per interval at most ") + info["alpha"] + "."]
    if info.get("full_support"):
        lines.append(t("Aralık bilinen sınırları daraltmıyor.","The interval does not narrow the known limits."))
    if "ranks" in info:
        lines.append(t("Ortanca için sıralı ölçüm konumları · ","Ordered positions for the median · ")
                     + ", ".join(map(str,info["ranks"])))
    else:
        lines.append(t("Hoeffding sınırı yalnızca genel hesap için geçerli. Alt grup farkları betimseldir.",
                       "The Hoeffding bound applies only to the overall estimate. Subgroup differences are descriptive."))
    return lines
