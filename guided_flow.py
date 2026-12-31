"""Offline research notebook. Only local operations assign outcome labels."""
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from fractions import Fraction
import json
from pathlib import Path
import re
from typing import Optional

from counterexamples import search

STAGES = ("goal", "evidence", "assumptions", "result", "feedback", "done")
GOALS = ("Bir miktarı tahmin et", "Bir iddiayı sına", "Karşı örnek ara",
         "Bir sonucu doğrula", "Açıklamaları karşılaştır", "Keşfet")
EXAMPLES = ("12 15 18", "n^2 >= n", "n^2 > n", "2 * 3 = 6",
            "Sayım arttı çünkü meyve çoğaldı.\nSayım arttı çünkü yapraklar azaldı.",
            "Aynı ağacı iki kişi neden farklı sayar?")
ANSWERS = {True: "Evet", False: "Hayır", None: "Bilmiyorum"}
REVIEW = "yeniden incelenecek"


def number(text):
    if not re.fullmatch(r"[-+]?\d{1,16}([.,]\d{1,10})?", text):
        raise ValueError("Sayı bekleniyor")
    return Fraction(text.replace(",", "."))


def display(value):
    return str(value) if value.denominator == 1 else f"{value} (≈ {float(value):.5g})"


def affected(dependencies, refuted):
    marked = set(refuted)
    while True:
        new = {key for key, parents in dependencies.items() if marked.intersection(parents)}
        if new <= marked:
            return sorted(marked)
        marked.update(new)


@dataclass
class GuidedFlow:
    stage: str = "goal"
    goal: str = GOALS[-1]
    evidence: str = ""
    assumptions: dict[str, Optional[bool]] = field(default_factory=dict)
    result: str = ""
    interval: str = "Henüz belirlenmedi"
    confidence: str = "Henüz değerlendirilmedi"
    uncertainty: str = "Bilgi eksik"
    unverified: str = "Genel geçerlilik"
    reasons: list[str] = field(default_factory=list)
    raw: str = ""
    estimate: Optional[str] = None
    actual: str = ""
    difference: str = ""
    review: list[str] = field(default_factory=list)

    @property
    def position(self):
        return STAGES.index(self.stage) + 1

    def back(self):
        self.stage = STAGES[max(0, self.position - 2)]

    def advance(self):
        if self.stage == "assumptions":
            self.evaluate()
        self.stage = STAGES[min(self.position, len(STAGES)-1)]

    def skip(self):
        if self.stage == "goal":
            self.choose(GOALS[-1])
        if self.stage == "evidence":
            self.submit("")
        if self.stage == "assumptions":
            self.assumptions = dict.fromkeys(self.assumptions)
        self.advance()

    def choose(self, goal):
        if goal not in GOALS:
            raise ValueError(goal)
        if self.goal != goal:
            self.__init__(goal=goal)

    @property
    def example(self):
        return EXAMPLES[GOALS.index(self.goal)]

    def submit(self, text, question=""):
        text = text.strip()
        default = ("Sayılar aynı şeyi aynı birimde ölçüyor mu?" if self.goal == GOALS[0]
                   else "Verdiğin bilgi, incelemek istediğin durumu tam olarak anlatıyor mu?")
        questions = dict.fromkeys([default] + ([question.strip()] if question.strip() else []))
        if text != self.evidence or questions.keys() != self.assumptions.keys():
            self.__init__(stage="evidence", goal=self.goal, evidence=text, assumptions=questions)

    def answer(self, question, value):
        if question not in self.assumptions or (value is not None and type(value) is not bool):
            raise ValueError(question)
        self.assumptions[question] = value

    @property
    def unknown(self):
        return next((q for q, a in self.assumptions.items() if a is None), "")

    def suggestion(self):
        if self.unknown and self.stage in STAGES[2:]:
            return f'Kapsamı etkilediği için önce şu soruyu kontrol et — {self.unknown}'
        if self.stage in STAGES[3:] and False in self.assumptions.values():
            return "Bir koşul sağlanmadığı için bilgiyi düzeltip tekrar dene."
        if self.review and self.stage in STAGES[3:]:
            return "Farkı açıklamak için işaretli adımları tekrar incele."
        if self.stage == "result" and not self.evidence:
            return "Sonuç için bilgi gerekiyor, geri dönüp bir örnek seç."
        if self.stage == "result" and self.next_action == "compare_models":
            return "Farklı yorumları görmek için iki modelin açıklamasını karşılaştır."
        if self.stage == "result" and self.next_action == "check_nat":
            return "Sonlu taramanın ötesine geçmek için ifadenin kendisini biçimsel olarak denetle."
        if self.stage == "result" and self.next_action == "analyze_with_model":
            return "İddianın koşullarını görmek için onu küçük parçalara ayır."
        return {
            "goal": "Amacını seç ki uygun bir örnekle başlayabilelim.",
            "evidence": "Koşulları belirlemek için elindekini yaz veya örneği kullan.",
            "assumptions": "Sonucun nerede geçerli olduğunu anlamak için koşulu değerlendir.",
            "result": "Yanılma payını görmek için bağımsız gözlemini gir.",
            "feedback": "Sonuçla karşılaştırmak için gerçekte ne olduğunu kaydet.",
            "done": "Karşılaştırmayı tekrarlayabilmek için kaydını dışa aktar.",
        }[self.stage]

    def evaluate(self):
        self.__init__(stage=self.stage, goal=self.goal, evidence=self.evidence,
                      assumptions=self.assumptions)
        self.confidence = "Düşük"
        self.interval = "Yalnızca girilen bilgi"
        self.result = "Sonuç açık kaldı"
        self.uncertainty = "Bağımsız kontrol eksik"
        self.reasons = ["Bu bilgi tek başına ölçülebilir bir sonuç vermiyor."]
        if not self.evidence:
            self.reasons = ["Bilgi adımı atlandı."]
            self.uncertainty = "Girdi yok"
        elif self.goal == GOALS[0]:
            self._mean()
        elif self.goal in GOALS[1:4]:
            self._check()
        elif self.goal == GOALS[4]:
            alternatives = [s for s in self.evidence.splitlines() if s.strip()]
            self.result = f"{len(alternatives)} açıklama girildi, üstünlük belirlenemedi"
            self.reasons = ["Her satırı ayrı ele aldık. Ayırt edici bir gözlem gerekli."] + alternatives
        if False in self.assumptions.values() or self.unknown:
            self.confidence = "Çok düşük · koşul eksik"
            self.uncertainty = self.unknown or next(q for q, a in self.assumptions.items() if not a)
            self.interval += " · hedefe uygulanabilirliği belirsiz"

    def _mean(self):
        try:
            values = [number(x) for x in self.evidence.split()]
        except ValueError:
            self.reasons = ["Karşılaştırılabilir sayıları boşlukla ayırarak yeniden gir."]
            return
        mean = sum(values) / len(values)
        self.estimate = str(mean)
        self.result = "Koşullu tahmin ≈ " + display(mean)
        self.interval = f"Gözlenen {display(min(values))} – {display(max(values))}"
        self.uncertainty = "Ölçümler bütünü temsil etmeyebilir"
        self.unverified = "Yeni ölçümün bu aralıkta kalacağı"
        self.reasons = [f"{len(values)} ölçümün ortalamasını aldık. Uçlar yalnızca gözlenen değerler."]
        self.raw = f"({self.evidence}) → {sum(values)} / {len(values)} = {mean}"

    def _check(self):
        try:
            self.raw = search(self.evidence, 1, 100)
        except (ValueError, ArithmeticError, RecursionError):
            self.reasons = ["Bu ifadeyi yerel olarak sınayamadık. Örnek biçim: n^2 >= n"]
            return
        self.interval = "1–100 arasındaki tam sayılar · ilk karşı örneğe kadar"
        self.uncertainty = "Taranmayan veya tanımsız değerler"
        counts = re.search(r"Defined points checked: (\d+). Undefined points skipped: (\d+)", self.raw)
        if not counts:
            return
        checked, skipped = counts.groups()
        self.reasons = [f"Tam kesirlerle {checked} değer sınandı, {skipped} tanımsız değer atlandı."]
        if int(checked):
            self.confidence = "Yalnızca hesaplanan değerler için yüksek"
            hit = re.search(r"Counterexample: n=(\d+), left=(.*), right=(.*)", self.raw)
            self.result = (f"Karşı örnek bulundu · n={hit[1]}, sol {hit[2]}, sağ {hit[3]}" if hit
                           else "Sınanan değerlerde karşı örnek yok. Genel kanıt yok.")

    @property
    def next_action(self):
        if not self.evidence:
            return "evidence"
        if any(a is not True for a in self.assumptions.values()):
            return "assumptions"
        if self.goal == GOALS[4]:
            return "compare_models"
        if self.result == "Sonuç açık kaldı":
            return "analyze_with_model"
        if self.goal == GOALS[3] and "Karşı örnek bulundu" not in self.result:
            return "check_nat"
        return "feedback"

    def outcome_text(self):
        return "\n".join(["Aralık / kapsam · " + self.interval,
                          "Güven · " + self.confidence, "En büyük belirsizlik · " + self.uncertainty,
                          "Doğrulanmayan · " + self.unverified,
                          *[f"{s} · {REVIEW}" for s in self.review]])

    def summary(self):
        return "\n".join([self.goal, self.result, self.outcome_text(), self.suggestion()])

    def evidence_text(self):
        return "\n".join([self.evidence, *(f"{q} — {ANSWERS[a]}" for q, a in self.assumptions.items()),
                          "Gerçek sonuç · " + (self.actual or "girilmedi"),
                          self.difference or "Fark henüz bilinmiyor"])

    def markdown(self):
        return "\n\n".join(["# Araştırma kaydı", self.summary(), "## Gerekçe", *self.reasons,
                            "## Girdiler ve gözlem", self.evidence_text(), "## Yerel çıktı", self.raw])

    def record(self, actual, path, refuted=False):
        actual = actual.strip()
        if not actual or self.stage != "feedback":
            raise ValueError("Önce gerçek sonucu gir.")
        delta = "Sayısal fark hesaplanamadı"
        mismatch = False
        if self.estimate is not None:
            try:
                diff = number(actual) - Fraction(self.estimate)
                delta = "Gerçek − tahmin = " + display(diff)
                mismatch = bool(diff)
            except ValueError:
                pass
        review = affected({"Hesap": ["Girdi"], "Sonuç": ["Hesap"]}, ["Girdi"] if refuted else (["Sonuç"] if mismatch else []))
        data = dict(stage="done", actual=actual, difference=delta, review=review)
        entry = dict(asdict(self), **data, saved=datetime.now(timezone.utc).isoformat())
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
        self.__dict__.update(data)
