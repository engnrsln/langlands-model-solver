"""Review the design before collecting outcomes. All answers start unknown."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from . import assignment, read


def questions(t,cluster=False,blocked=False):
    prompts = dict(
        randomized=t("Grup sayıları sabitken her olası atamanın şansı eşit miydi?",
                     "With fixed group sizes, was every allocation equally likely?"),
        prior=t("Atama sonuçlar ölçülmeden önce mi yapıldı?",
                "Did assignment precede outcome measurement?"),
        independent_units=t("Her satır ayrı bir birim mi ve diğerlerinin atamasından etkilenmiyor mu?",
                            "Is each row a distinct unit unaffected by other units’ assignments?"),
        consistent=t("İki grupta sonuç aynı yöntemle ölçülüp ilk atamaya göre mi kaydedildi?",
                     "Were outcomes measured alike in both groups and kept under original assignments?"),
        prespecified=t("Ölçüm, örneklem büyüklüğü ve tüm sınamalar önceden belirlendi mi?",
                       "Were the outcome, sample size and all checks fixed in advance?"))

    if cluster:
        prompts["randomized"] = t("Kaynak sayıları sabitken kaynakların gruplara her dağılımı eş olasılıklı mıydı?",
                                  "With fixed source counts, was each allocation of whole sources equally likely?")
        prompts["independent_units"] = t("Atama kaynak düzeyinde mi yapıldı ve kaynaklar birbirinin atamasından etkilenmiyor mu?",
                                         "Were whole sources assigned without effects between sources?")
        prompts["membership_fixed"] = t("Kaynak üyelikleri ve ölçülecek kayıtlar atamadan önce sabitlendi mi?",
                                       "Were source membership and records to measure fixed before assignment?")
    if blocked:
        prompts["randomized"] = t("Her alt grupta sayılar sabitken tüm atamalar eş olasılıklı mıydı?",
                                  "Within each block, were all allocations with the fixed counts equally likely?")
        prompts["blocked"] = t("Alt gruplar atamadan önce belirlendi mi ve atamalar alt gruplar arasında bağımsız mıydı?",
                               "Were blocks fixed before assignment and assignments independent across blocks?")
    return prompts


def allocation_text(entries):
    return ", ".join(" / ".join(row[:-1])+" → "+row[-1] for row in entries)


def choices(t):
    return [t("Bilmiyorum","Unknown"),t("Evet","Yes"),t("Hayır","No")]


def summary(study,t):
    rows = [t("Araştırma tasarımı · kullanıcı beyanı","Study design · user declarations")]
    for key,label in questions(t,"membership_fixed" in study["checks"],"blocked" in study["checks"]).items():
        rows.append(label+"  "+choices(t)[(None,True,False).index(study["checks"][key])])
    rows.append(t("Açıklamayı zayıflatacak gözlem · ","Observation against the explanation · ")+study["challenge"])
    if study["roster"]:
        rows.append(t("İlk atamalar · ","Original assignments · ")+
                    allocation_text(study["roster"]))
    else:
        rows.append(t("Atama listesi yok.","No assignment list."))
    return "\n".join(rows)


def findings(d,t,unit=""):
    if d["reasons"]:
        hints = {
            "randomized":t("Atama yöntemini kontrol et. Rastgele örnek seçmek grupları rastgele oluşturmaz.",
                           "Check how groups were assigned. Random sampling alone does not randomize groups."),
            "prior":t("Atama ve ölçüm tarihlerini karşılaştır.","Compare assignment and measurement dates."),
            "independent_units":t("Tekrarları ve birimlerin birbirini etkileyip etkilemediğini incele.",
                                  "Check for repeated units and effects between units."),
            "blocked":t("Alt grup sınırlarını ve bağımsız atama kayıtlarını incele.",
                        "Review block definitions and evidence of independent allocations."),
            "reblocked":t("Alt grubu değişen kimlikleri kontrol et.","Review IDs that changed blocks."),
            "membership_fixed":t("Atamadan önceki üye listesini kontrol et.",
                                 "Check the membership list from before assignment."),
            "moved":t("Kaynağı değişmiş kayıtları incele.","Check records moved between sources."),
            "consistent":t("İlk atamaları ve ölçüm yöntemlerini karşılaştır.",
                           "Compare original assignments and measurement methods."),
            "prespecified":t("İlk planı sonuçları görmeden önceki kayıtla karşılaştır.",
                             "Check the plan against a record from before outcomes were seen."),
            "no_roster":t("Sonuçlardan önceki atama listesini bul.","Locate the original assignment list."),
            "missing":t("Eksik sonuçları araştır.","Investigate missing outcomes."),
            "unexpected":t("Listede olmayan kimlikleri kontrol et.","Check IDs outside the original list."),
            "switched":t("Grubu değişen kimlikleri kontrol et.","Check IDs whose groups changed."),
            "quality":t("Dışlanan kayıtları ve ölçüm ölçeğini kontrol et.","Check excluded records and scale.")}
        key = d["reasons"][0]
        lines = [t("Atama hesabı yapılmadı. ","Assignment check withheld. ")+hints[key]]
        if key in d:
            lines[0] += " " + ", ".join(d[key][:10])
        for issue in ("missing","unexpected","switched","moved","reblocked"):
            if issue in d and issue!=key:
                lines.append(hints[issue]+" "+", ".join(d[issue][:10]))
        return lines
    stat = d["test"]
    n,k = stat["assignments"],stat["extreme"]
    lines = []
    if "assignment_unit" in d:
        units,records = d["unit_count"], d["record_count"]
        lines.append(t(f"{records} kayıt {units} kaynağa ait. Her kaynak tek parça olarak yeniden atanıyor.",
                       f"{records} records belong to {units} sources. Each source is reassigned as a whole."))
    if "blocks" in stat:
        lines.append(t("Her alt gruptaki farkı birim sayısına göre ağırlıklandırınca sonuç",
                       "Weighting each within-block difference by its share of units gives") +
                     f" {stat['difference']} {unit}. " +
                     t("Eşik önceki genel farka uygulanır.",
                       "The threshold applies to the earlier pooled difference."))
        counts = " × ".join(str(b["assignments"]) for b in stat["blocks"])
        weights = ", ".join(f"{b['label']} {b['weight']}" for b in stat["blocks"])
        lines.append(t("Alt grup ağırlıkları · ","Block weights · ")+weights+"\n"+
                     t("Olası atamalar · ","Possible allocations · ")+counts+f" = {n}")
        extreme = t(f"{n} olası atamanın {k} tanesinde ağırlıklı farkın büyüklüğü en az gözlenen kadardı.",
                    f"In {k} of {n} possible allocations, the absolute weighted difference was at least as large as observed.")
    else:
        extreme = t(f"{n} eş olasılıklı atamanın {k} tanesinde ortalamalar arasındaki farkın büyüklüğü en az gözlenen kadardı.",
                    f"In {k} of {n} equally likely allocations, the absolute difference of means was at least as large as observed.")
    return lines + [t("Atamanın hiçbir birimde sonucu değiştirmediğini varsayalım.",
                      "Suppose assignment changed no unit’s outcome."), extreme,
            t("İki yönlü p değeri","Two-sided p-value")+f" · {stat['p']}    "+
            t("Bonferroni düzeltmesiyle","Bonferroni adjusted")+f" · {stat['bonferroni']}",
            t("Bu oran nedenin doğru olma olasılığını veya seçtiğin eşiğin aşılmasını ölçmez. Atama yöntemi bağımsız olarak doğrulanmadı.",
              "This does not measure the probability of a cause or test your selected threshold. The assignment procedure is unverified.")]


class StudyDialog:
    def __init__(self,parent):
        self.parent = parent
        t = self.t = parent.t
        self.win = w = tk.Toplevel(parent.win)
        w.title(t("Araştırma tasarımını incele","Review study design"))
        w.transient(parent.win)
        w.grab_set()
        w.protocol("WM_DELETE_WINDOW",self.close)
        self.cluster = parent.fields["cluster"].get() if "cluster" in parent.fields else ""
        self.stratum = parent.fields["stratum"].get()
        old = parent.study if (self.cluster,self.stratum)==(parent.study_column,parent.study_block) else None
        self.entries = old["roster"] if old else None
        self.answers = {}
        pane = ttk.Frame(w,padding=16)
        pane.pack(fill="both",expand=True)
        ttk.Label(pane,wraplength=660,text=t(
            "İki gruba yapılan ilk atamaları incele. Bilmiyorsan boşluğu varsayımla doldurma. "
            "Plan, listedeki kimlikleri ve grupları içerecek.",
            "Review original assignments to two groups. Leave uncertain answers unknown. "
            "The plan will include the IDs and groups in your list.")).grid(row=0,columnspan=2,sticky="w",pady=6)
        items = questions(t,self.cluster,self.stratum)
        for i,(key,label) in enumerate(items.items(),1):
            ttk.Label(pane,text=label,wraplength=512).grid(row=i,column=0,sticky="w",pady=7)
            box = self.answers[key] = ttk.Combobox(pane,state="readonly",values=choices(t),width=14)
            box.grid(row=i,column=1,sticky="e")
            box.current((None,True,False).index(old["checks"][key]) if old else 0)
        last = len(items)
        ttk.Label(pane,text=t("Hangi gözlem açıklamanı zayıflatır?",
                              "Which observation would weaken your explanation?")).grid(row=last+1,columnspan=2,sticky="w")
        self.challenge = ttk.Entry(pane)
        self.challenge.grid(row=last+2,columnspan=2,sticky="ew",pady=6)
        if old:
            self.challenge.insert(0,old["challenge"])
        self.note = ttk.Label(pane,wraplength=660)
        self.note.grid(row=last+3,columnspan=2,sticky="w",pady=6)
        self.preview()
        bar = ttk.Frame(pane)
        bar.grid(row=last+4,columnspan=2,sticky="w")
        for title,command in [(t("Atama listesi aç","Open assignment list"),self.open),
                              (t("Plana ekle","Add to plan"),self.apply),
                              (t("Plandan çıkar","Remove from plan"),self.remove),
                              (t("Vazgeç","Cancel"),self.close)]:
            ttk.Button(bar,text=title,command=command).pack(side="left",padx=2)

    def preview(self):
        s = self.parent.report["settings"]
        text = self.t("Yalnız iki sütun, en çok 20 kayıt · ","Only two columns, up to 20 records · ")
        if self.cluster:
            text = self.t("En çok 20 kaynak ve 500 kayıt. Üç sütun · ",
                          "Up to 20 sources and 500 records. Three columns · ")
        if self.stratum:
            text = self.t("Atama öncesi alt gruplar dahil gerekli sütunlar · ",
                          "Required columns including original blocks · ")
        text += ", ".join(name for name in (s["origin"]["identifier"],self.cluster,self.stratum,s["group"]) if name)
        if self.entries:
            text += "\n"+allocation_text(self.entries)[:240]
        self.note.config(text=text)

    def open(self):
        from .followup_ui import ERRORS, read_file
        name = filedialog.askopenfilename(parent=self.win)
        if not name:
            return
        self.entries = None
        try:
            self.entries = assignment.roster(read(read_file(name,100000)),self.parent.report["settings"],self.cluster,self.stratum)
        except ERRORS:
            messagebox.showerror(self.win.title(),self.t("Sütunları ve kayıt sayısını kontrol et.",
                                                        "Check columns and row count."),parent=self.win)
        self.preview()

    def apply(self):
        text = self.challenge.get().strip()
        if not text or not text.isprintable() or len(text)>300:
            messagebox.showerror(self.win.title(),self.t("Gözlemi 1–300 karakterle belirt.",
                                                       "Describe the observation in 1–300 characters."),parent=self.win)
            return
        checks = {key:(None,True,False)[box.current()] for key,box in self.answers.items()}
        self.parent.study_block = self.stratum
        self.parent.study_column = self.cluster
        self.parent.study = dict(roster=self.entries,checks=checks,challenge=text)
        self.parent.show(summary(self.parent.study,self.t))
        self.close()

    def remove(self):
        self.parent.study_block = ""
        self.parent.study_column = ""
        self.parent.study = None
        self.parent.show(self.parent.description())
        self.close()

    def close(self):
        self.win.destroy()
        self.parent.win.grab_set()
