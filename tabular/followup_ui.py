"""Local two-sample checks, separated from the exploratory inspector."""
import csv
import json
from fractions import Fraction
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from . import LIMIT, read, unique
from . import followup as core, assignment_ui
from .scope import describe
from .methods import CATALOG
from .coverage_ui import PopulationFields, frame_summary, coverage_lines
from .interval_ui import DesignFields, assumptions, interval_lines

ERRORS = (ValueError, TypeError, AttributeError, KeyError, RecursionError, OSError, csv.Error)


def read_file(path, limit):
    with Path(path).open("rb") as stream:
        raw = stream.read(limit+1)
    if len(raw) > limit:
        raise ValueError("size")
    return raw


class Followup:
    def __init__(self, inspector):
        self.table, self.report = inspector.data, inspector.report
        self.language, self.t = inspector.language, inspector.t
        t = self.t
        self.text = self.result = self.fresh = None
        self.win = w = tk.Toplevel(inspector.win)
        w.title(t("Yeni veride sına", "Check on new data"))
        w.geometry("790x660")
        w.transient(inspector.win)
        w.grab_set()
        self.form = form = ttk.Frame(w)
        form.pack(fill="x",padx=14,pady=10)
        ttk.Label(form, wraplength=735, text=t(
            "İlk hesap keşif amaçlı. Yeni ölçümleri görmeden önce beklentini kaydet. "
            "İki dosyada da aynı kimlik sistemini kullan. Plan soru ve kaynak bilgilerini içerir.",
            "The first calculation is exploratory. Save your expectation before seeing the next readings. "
            "Use the same ID system in both files. The plan includes the question and source details."
        )).grid(row=0,columnspan=2,sticky="w",pady=5)
        self.fields = {}
        for i,(key,label) in enumerate([
            ("direction",t("Beklenen yön","Expected direction")),
            ("threshold",t("Eşik (hedef birimde)","Threshold in target units")),
            ("minimum",t("Grup başına en az kayıt (≥ 2)","Minimum per group (≥ 2)")),
            ("tests",t("Planlanan sınama sayısı","Number of planned checks")),
            ("bias",t("Kimler eksik kalabilir?","Who might be missing?")),
            ("alternative",t("Başka ne açıklayabilir?","What else could explain it?"))
        ],1):
            title = ttk.Label(form,text=label)
            title.grid(row=i,column=0,sticky="w",pady=3)
            if key=="minimum":
                self.minimum_label = title
            v = self.fields[key] = tk.StringVar(w)
            field = (ttk.Combobox(form,textvariable=v,values=(">","<"),state="readonly")
                     if key == "direction" else ttk.Entry(form,textvariable=v))
            field.grid(row=i,column=1,sticky="ew")
        form.columnconfigure(1,weight=1)
        s = self.report["settings"]
        exclude = {s["value"],s["group"],s["unit"],s["origin"]["identifier"]}
        names = [name for name in self.table.names if name not in exclude]
        if s["method"] in ("mean","compare") and names:
            ttk.Label(form,text=t("Tekrarlı ölçüm kaynağı (isteğe bağlı)",
                                  "Repeated source ID (optional)")).grid(row=7,column=0,sticky="w")
            cluster = self.fields["cluster"] = tk.StringVar(w)
            self.cluster_box = ttk.Combobox(form,textvariable=cluster,values=["",*names],state="readonly")
            self.cluster_box.grid(row=7,column=1,sticky="ew")
            cluster.trace_add("write",self.change_unit)
        if s["method"] == "compare":
            ttk.Label(form,text=t("Alt grup sütunu (isteğe bağlı)","Subgroup column (optional)")).grid(row=8,column=0,sticky="w")
            var = self.fields["stratum"] = tk.StringVar(w)
            self.strata_box = ttk.Combobox(form,textvariable=var,values=["",*names],state="readonly")
            self.strata_box.grid(row=8,column=1,sticky="ew")
            if names:
                self.phase_label = ttk.Label(form,text=t("Eşleştirme için ilk aşama","Baseline for paired changes"))
                phase = self.fields["baseline"] = tk.StringVar(w)
                choices = [g for g,_,_ in self.report["result"]["groups"]]
                self.phase = ttk.Combobox(form,textvariable=phase,values=["",*choices],state="readonly")
                phase.trace_add("write",self.change_phase)
        self.design = DesignFields(form,self.report,t)
        self.frame = PopulationFields(form,self.report,t,self.design)
        self.design.toggle.config(command=self.toggle_design)
        ttk.Button(form,text=t("Planı kaydet","Save plan"),command=self.save_plan).grid(row=12,column=0,pady=5)
        ttk.Button(form,text=t("Kayıtlı planı aç","Open saved plan"),command=self.load_plan).grid(row=12,column=1)
        self.study = None
        self.study_column = ""
        self.study_block = ""
        if s["method"]=="compare" and "scope" not in s:
            ttk.Button(form,text=t("Araştırma tasarımını incele","Review study design"),
                       command=self.review_study).grid(row=13,columnspan=2,sticky="w")
        self.buttons = bar = ttk.Frame(w)
        bar.pack(fill="x",padx=14)
        self.out = ScrolledText(w,wrap="word",font=("Arial",12),padx=8,pady=8)
        self.out.pack(fill="both",expand=True,padx=14,pady=8)
        self.show(self.description())

    def review_study(self):
        self.study_dialog = assignment_ui.StudyDialog(self)

    def toggle_design(self):
        self.design.switch()
        self.frame.toggle.state(["disabled" if self.design.enabled.get() else "!disabled"])

    def change_unit(self,*_):
        cluster = self.fields["cluster"].get()
        if "baseline" in self.fields:
            self.fields["baseline"].set("")
            if cluster:
                self.phase_label.grid(row=9,column=0,sticky="w")
                self.phase.grid(row=9,column=1,sticky="ew")
            else:
                self.phase_label.grid_remove()
                self.phase.grid_remove()
        else:
            self.change_phase()

    def change_phase(self,*_):
        cluster = self.fields["cluster"].get()
        t = self.t
        baseline = self.fields["baseline"].get() if "baseline" in self.fields else ""
        if baseline or self.design.paired:
            self.fields["direction"].set("")
            self.fields["threshold"].set("")
        self.fields["minimum"].set("")
        self.design.change_unit(cluster,bool(baseline))
        self.frame.change_unit(cluster,bool(baseline))
        if "baseline" in self.fields:
            self.strata_box.config(state="disabled" if baseline else "readonly")
        if baseline:
            self.fields["stratum"].set("")
            self.minimum_label.config(text=t("En az çift sayısı (≥ 2)","Minimum pairs (≥ 2)"))
            self.show(self.description(baseline) + "\n" + t(
                "Her kaynak için iki aşamada da tek ölçüm gerekli.",
                "Each source needs exactly one reading in each phase."))
            return
        self.minimum_label.config(text=t("Grup başına en az kaynak (≥ 2)","Minimum sources per group (≥ 2)")
                                  if cluster else t("Grup başına en az kayıt (≥ 2)","Minimum per group (≥ 2)"))
        self.show(self.description() + ("\n" + t(
            "Her kaynağın ortalamasına eşit ağırlık verilir. Sayıları kaynak adedi olarak gir.",
            "Each source mean gets equal weight. Enter counts of distinct sources.") if cluster else ""))

    def description(self,baseline=""):
        s = self.report["settings"]
        groups = self.report["result"].get("groups")
        measure = s["value"] + " (" + s["target"] + ")"
        if groups:
            a,b = (row[0] for row in groups)
            if baseline==b:
                a,b = b,a
            measure += f" · {s['group']} · {b} − {a}"
        title = self.t("Ortalama değişim","Mean change") if baseline else CATALOG[s["method"]].labels[self.language=="en"]
        return (title + " · " + measure +
                "\n" + describe(s.get("scope"),self.language) + "\n" +
                self.t("Kimlik · ","ID · ") + s["origin"]["identifier"])

    def show(self, text):
        self.out.config(state="normal")
        self.out.delete("1.0","end")
        self.out.insert("1.0",text)
        self.out.config(state="disabled")

    def error(self, exc):
        t = self.t
        msg = {
            "blocks": t("Atama listesinde en az iki alt grup gerekli. Her alt grupta iki kol da asgari sayıyı karşılamalı. Bir kaynak birden çok alt grupta olamaz.",
                        "Use at least two blocks. Both arms in each block must meet the minimum. A source cannot span blocks."),
            "study_column": t("Atama birimi veya alt grup değişti. Tasarımı ve listeyi yeniden incele veya plandan çıkar.",
                              "The assignment unit or block changed. Review the design and list again or remove the design."),
            "roster_size": t("Plan 200.000 baytı aşıyor. Daha kısa kimlikler kullan.",
                             "The plan exceeds 200,000 bytes. Use shorter IDs."),
            "trial_scope": t("Atama hesabı için süzgeçsiz iki grup kullan. Eşleştirme, güven aralığı ve katılım seçeneklerini kapat veya tasarımı plandan çıkar.",
                             "Assignment checks need two unfiltered groups. Turn off pairing, intervals and nonresponse, or remove the study design."),
            "roster": t("İlk listede her grup için yeterli sayıda benzersiz yeni kimlik ve en fazla 20 atama birimi gerekli.",
                        "Use unique new IDs with enough records per group and at most 20 assigned units."),
            "frame": t("Hedef kitleye üyeliği ve tekil sayımı kontrol et.",
                       "Review population membership and unique counting."),
            "frame_sizes": t("Her toplam en az belirlediğin alt sınır kadar, en çok bir trilyon olmalı.",
                             "Each total must meet the minimum and be at most one trillion."),
            "sampling": t("Emin değilsen güven aralığı seçeneğini kapatıp gözlemleri karşılaştır.",
                          "If unsure, turn off the interval option and compare observations only."),
            "population": t("Hedef kitleyi 1–300 karakterle tanımla.", "Describe the population in 1–300 characters."),
            "sizes": t("Her sayı asgari kayıt sayısını karşılamalı. Toplam en fazla 50.000.",
                       "Meet the minimum for each sample. Total limit 50,000."),
            "bounds": t("Önceden bilinen alt ve üst sınırları artan sırada yaz.",
                        "Enter known lower and upper limits in ascending order."),
            "threshold": t("Yönü seç ve geçerli bir eşik yaz.", "Choose a direction and enter a numeric threshold."),
            "baseline": t("Eşleştirme için kaynak ve ilk aşamayı seç. Alt grubu boş bırak.",
                          "Choose a source and baseline phase. Leave the subgroup blank."),
            "cluster": t("Her iki dosyada da ayrı bir kaynak sütunu seç.",
                         "Choose a separate source column present in both files."),
            "cluster_label": t("Her kayıt için 1–120 karakterlik kaynak kimliği gerekli.",
                               "Each row needs a source ID of 1–120 characters."),
            "cluster_overlap": t("Önceki örneklemdeki bir kaynak tekrar kullanıldı.",
                                 "A source from the first sample was reused."),
            "cluster_cross": t("Her kaynağın tek bir grubu ve varsa tek bir alt grubu olmalı.",
                               "Each source must belong to exactly one group and one subgroup if selected."),
            "stratum": t("Alt grup sütununu iki dosyada da kontrol et.", "Check the subgroup column in both files."),
            "ids": t("İki dosyada da ayrı, dolu ve benzersiz bir kimlik sütunu seç.",
                     "Use a separate, complete, unique ID column in both files."),
            "overlap": t("İlk verideki kimlikler yeniden kullanılamaz.", "IDs from the first sample cannot be reused."),
            "method": t("Birim sütunu ve hedef birim seç. Bu adım protokolsüz ortalama, ortanca veya iki grup farkını destekler.",
                        "Choose a unit column and target unit. Use mean, median or two-group difference without a protocol."),
            "changed": t("Planı, ilk hesabı ve yeni dosyayı kontrol et.", "Check the plan, original calculation and new file."),
            "notes": t("İki açıklamayı da 1–300 karakterle yaz.", "Use 1–300 characters for each note."),
        }.get(str(exc), t("Alanları ve dosya biçimini kontrol et. Kayıt için yeni bir dosya adı kullan.",
                           "Check the fields and file format. Use a new filename when saving."))
        messagebox.showerror(self.win.title(),msg,parent=self.win)

    def save(self, text):
        name = filedialog.asksaveasfilename(parent=self.win,defaultextension=".json")
        if name:
            with open(name,"x",encoding="utf8") as stream:
                stream.write(text)
            return True

    def save_plan(self):
        try:
            fields = {k:v.get().strip() for k,v in self.fields.items()}
            if self.study and (fields.get("cluster",""),fields.get("stratum","")) != (self.study_column,self.study_block):
                raise ValueError("study_column")
            for k in ("minimum","tests"):
                fields[k] = int(fields[k])
            text = core.freeze(self.table,self.report,design=self.design.values(),frame=self.frame.values(),study=self.study,**fields)
            if self.save(text):
                self.lock(text)
        except ERRORS as exc:
            self.error(exc)

    def load_plan(self):
        name = filedialog.askopenfilename(parent=self.win)
        if name:
            try:
                text = read_file(name,200_000).decode("utf8")
                lock = core.validate(self.table,text)
                if lock["settings"] != self.report["settings"]:
                    raise ValueError("changed")
                self.lock(text)
            except ERRORS as exc:
                self.error(exc)

    def button(self,label,command):
        b = ttk.Button(self.buttons,text=label,command=command)
        b.pack(side="left",padx=4)
        return b

    def lock(self,text):
        self.text = text
        self.form.destroy()
        t = self.t
        rule = json.loads(text)["rule"]
        self.summary = "\n".join([
            self.description(rule.get("baseline","")),
            t("Beklenti · ","Expectation · ") + f"{rule['direction']} {rule['threshold']} " + self.report["settings"]["target"],
            (t("En az çift sayısı · ","Minimum pairs · ") if "baseline" in rule else
             t("En az kaynak / grup · ","Minimum sources per group · ") if "cluster" in rule else
             t("En az kayıt / grup · ","Minimum per group · ")) + str(rule["minimum"]),
            t("Planlanan sınamalar · ","Planned checks · ") + str(rule["tests"]),
            t("Olası seçim yanlılığı · ","Possible selection bias · ") + rule["bias"],
            t("Alternatif açıklama · ","Alternative explanation · ") + rule["alternative"],
            t("Plan özeti · ","Plan fingerprint · ") + core.fingerprint(text),
            t("Bağımsızlık ve planın ne zaman yazıldığı doğrulanamaz. Eşiğe eşitlik koşulu karşılamaz.",
              "Independence and planning time cannot be verified. Equality does not meet the strict threshold.")])
        if "baseline" in rule:
            self.summary = t("Eşleştirme sütunu · ","Pairing column · ")+rule["cluster"]+"\n"+self.summary
        elif "cluster" in rule:
            self.summary = t("Her kaynak ortalaması eşit ağırlıkta · ","Equal weight per source mean · ") + rule["cluster"] + "\n" + self.summary
        if "study" in rule:
            self.summary += "\n"+assignment_ui.summary(rule["study"],t)
        if "frame" in rule:
            self.summary += "\n" + frame_summary(rule["frame"],json.loads(text)["groups"],t)
        if "design" in rule:
            self.summary += "\n" + "\n".join(assumptions(rule,t))
        if rule["stratum"]:
            self.summary += "\n" + t("Her alt grupta aynı asgari sayı aranır · ",
                                     "The same minimum applies within each subgroup · ") + rule["stratum"]
        if rule["tests"]>1:
            self.summary += "\n"+t("Birden çok deneme tesadüfi uyum riskini artırır. Tüm sonuçları bildir.",
                                   "Multiple checks increase the chance of incidental matches. Report all outcomes.")
        self.show(self.summary)
        self.button(t("Yeni dosyayı aç","Open new sample"),self.load)
        self.run = self.button(t("Onayla ve sına","Approve and check"),self.compute)
        self.verify = self.button(t("Kaydı yeniden sına","Recheck saved result"),self.check)
        self.export = self.button(t("Sonucu kaydet","Save result"),self.save_result)
        for b in (self.run,self.verify,self.export):
            b.config(state="disabled")

    def load(self):
        name = filedialog.askopenfilename(parent=self.win)
        if not name:
            return
        for b in (self.run,self.verify,self.export):
            b.config(state="disabled")
        self.fresh = self.result = None
        self.show(self.summary)
        try:
            fresh = read(read_file(name,LIMIT))
            source = Path(name).name
            plan = core.prepare(self.table,self.text,fresh,source)
        except ERRORS as exc:
            return self.error(exc)
        self.fresh,self.source = fresh,source
        n = len(plan["accepted"])
        count = len(plan.get("membership",[]))
        prefix = self.t(f"Farklı kaynak sayısı · {count}", f"Distinct sources · {count}") if "membership" in plan else ""
        if "pairing" in plan:
            n_pairs = len(plan["pairing"]["complete"])
            missing = len(plan["pairing"]["unresolved"])
            prefix = self.t(f"Tam çift · {n_pairs}   İncelenecek kaynak · {missing}",
                            f"Complete pairs · {n_pairs}   Sources needing review · {missing}")
        self.show(prefix + "\n" + self.summary + "\n\n" + source + self.t(
            f" · {plan['total']} kaydın {n} tanesi uygun. Kimlikler ayrık. Örnekleme koşullarını kontrol et.",
            f" · {n} of {plan['total']} records eligible. IDs are disjoint. Check sampling conditions."))
        self.run.config(state="normal")
        self.verify.config(state="normal")

    def compute(self):
        self.result = core.evaluate(self.table,self.text,self.fresh,self.source,True)
        self.render()
        self.export.config(state="normal")

    def render(self):
        from .ui import explain
        t,r = self.t,self.result
        labels = {
            "met": t("Eşik koşulu karşılandı.","Threshold condition met."),
            "missed": t("Eşik koşulu karşılanmadı.","Threshold condition missed."),
            "inconclusive": t("Sonuç belirsiz.","Inconclusive."),
            "unpaired": t("Her kaynak için her aşamada tek geçerli ölçüm olmalı.",
                          "Each source requires one valid reading per phase."),
            "groups": t("Gruplar değişti.","Group labels changed."),
            "stratum_missing": t("En az iki alt grup ve her kayıt için geçerli etiket gerekli.",
                                 "At least two categories and a valid label for every row are required."),
            "stratum_limit": t("En çok 30 alt grup kullanılabilir.","Use at most 30 subgroups."),
            "stratum_small": t("En az bir alt grupta karşılaştırma için yeterli ölçüm yok.",
                               "At least one subgroup lacks enough readings for comparison."),
            "small": t("Yeterli ölçüm yok.","Too few readings."),
            "scale": t("Ondalık ayırıcıyı kontrol et.","Check the decimal mark."),
            "incomplete": t("Eksik veya geçersiz kayıt var.","Missing or invalid records.")}
        lines = [t("Örneklem · ","Sample · ")+labels[r["status"]]]
        rule = json.loads(self.text)["rule"]
        unit = self.report["settings"]["target"]
        lines.extend(labels[k] for k in r["reasons"])
        if "pairing" in r:
            pairs = r["pairing"]
            lines.append(t("Tam çift sayısı · ","Complete pairs · ")+str(len(pairs["complete"]))+
                         f"   {pairs['followup']} − {pairs['baseline']}")
            for item in pairs["unresolved"]:
                def refs(key):
                    return ", ".join("#"+str(i) for i in item[key]) or "—"
                lines.append(f"{item['source']} · {pairs['baseline']} {refs('before')} · {pairs['followup']} {refs('after')}"
                             + (t(" · Bilinmeyen aşama "," · Unknown phase ")+refs("unknown") if item["unknown"] else ""))
            if "missing_bounds" in pairs:
                bounds = pairs["missing_bounds"]
                lines.append(t("Eksik ölçümler bildirilen sınırlar içindeyse olası örneklem ortalama değişimi",
                               "Possible sample mean change if missing readings lie within the declared limits") +
                             f" · [{bounds['lower']} … {bounds['upper']}] {unit}. " +
                             t("Bu bir güven aralığı değildir.","This is not a confidence interval."))
        if "clusters" in r:
            n = len(r["clusters"])
            count = sum(len(cell["rows"]) for cell in r["clusters"])
            lines.append(t(f"{count} ölçüm, {n} kaynak. Her kaynak ortalaması eşit ağırlıkta.",
                           f"{count} readings from {n} sources. Each source mean gets equal weight."))
        if "gap" in r:
            method = self.report["settings"]["method"]
            metric = core.METRICS[method]
            label = CATALOG[method].labels[self.language=="en"] if method!="compare" else t("Ortalama farkı","Difference of means")
            observed = r["report"]["result"][metric]
            if "pairing" in r:
                label = t("Ortalama değişim","Mean change")
                observed = pairs["estimate"]
            if "equal_units" in r:
                raw = observed
                observed = r["equal_units"]["estimate"]
                if "/" in raw:
                    rounded = format(float(Fraction(raw)),".6g")
                    raw = t("yaklaşık "+rounded.replace(".",","),"about "+rounded)
                lines.append(t("Satırları eşit saysaydık sonuç ","Weighting rows equally would give ")+raw+" "+unit+".")
            lines.append(f"{label} · {observed} {unit}   " + t("Beklenti","Expectation") +
                         f" · {rule['direction']} {rule['threshold']} {unit}   " + t("Fark","Gap") + f" · {r['gap']} {unit}")
        if "strata" in r:
            if r["reversal"]:
                lines.append(t("Tüm alt gruplarda farkın yönü genel sonucun tersi. Grup bileşimlerini incele.",
                               "Every subgroup reverses the overall difference. Check the group composition."))
            a,b = json.loads(self.text)["groups"]
            for cell in r["strata"]:
                n,m = map(len,cell["rows"])
                lines.append(f"{cell['label']} · {b} ({m}) − {a} ({n}) = {cell['difference']} " +
                             self.report["settings"]["target"])
        if "study" in r:
            lines.extend(assignment_ui.findings(r["study"],t,unit))
        if "coverage" in r:
            lines.extend(coverage_lines(r["coverage"],unit,self.language,t))
        else:
            lines.extend(interval_lines(r,unit,self.language,t))
        lines.extend([t("Bu karşılaştırma kanıt veya nedensellik göstermez. Örnekleme yanlılığı sonucu değiştirebilir.",
                        "This comparison cannot establish proof or causation. Sampling bias can change the result."),
                      r["source"],self.summary])
        if "pairing" in r:
            for row in pairs["complete"]:
                lines.append(f"{row['source']} · #{row['before']} → #{row['after']} · {row['change']} {unit}")
        elif "report" in r:
            if "clusters" in r:
                for cell in r["clusters"]:
                    sources = ", ".join("#"+str(i) for i in cell["rows"])
                    lines.append(f"{cell['label']} · {cell['group']}  {sources} → {cell['mean']} {unit}")
                lines.append(t("Satırları eşit sayan karşılaştırma hesabı","Reference calculation with equal row weights"))
            lines.append(explain(r["report"],self.language,True))
        self.show("\n\n".join(lines))

    def save_result(self):
        if messagebox.askyesno(self.win.title(),self.t("Kayıt ve kaynak kimlikleri ile ölçümler dahil kaydedilsin mi?",
                                                      "Save including record IDs, source IDs and readings?"),parent=self.win):
            try:
                self.save(core.encode(self.result))
            except ERRORS as exc:
                self.error(exc)

    def check(self):
        name = filedialog.askopenfilename(parent=self.win)
        if name:
            try:
                result = json.loads(read_file(name,16_000_000),object_pairs_hook=unique)
                core.recheck(self.table,self.text,self.fresh,result)
            except ERRORS as exc:
                return self.error(exc)
            self.result = result
            self.render()
            self.show(self.t("Kayıt yeniden hesaplandı.","Saved result reproduced.")+"\n\n"+self.out.get("1.0","end-1c"))
