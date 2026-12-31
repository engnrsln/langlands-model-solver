"""Offline research notebook. Only local operations assign outcome labels."""
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from fractions import Fraction
import json
from pathlib import Path
import re
from typing import Optional

from counterexamples import scan
from estimation import study as studies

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
    recommendation: str = "analyze_with_model"
    estimate: Optional[str] = None
    actual: str = ""
    difference: str = ""
    review: list[str] = field(default_factory=list)
    study: dict = field(default_factory=dict)
    next_step: str = ""

    def start_study(self, kind, values, series="", conditions=""):
        item = studies.prepare(kind, values, series, conditions)
        self.__init__(stage="assumptions", goal=GOALS[0], evidence=studies.describe(item),
                      assumptions=dict.fromkeys(studies.CHECKS[kind]), study=item)

    def _study_result(self, path):
        try:
            report = studies.solve(self.study, list(self.assumptions.values()), path)
        except (ValueError, ArithmeticError, TypeError, KeyError, OSError, IndexError) as exc:
            self.recommendation = "evidence"
            self.uncertainty = "Girdi veya kayıt okunamadı"
            self.reasons = [str(exc)]
            self.result = "Hesaplanamadı · " + (str(exc) if str(exc).endswith(".") else "Örnek biçimini kontrol et.")
            return
        self.study["records"] = report["records"]
        self.result = report["result"]
        self.estimate = report["estimate"]
        self.interval = report["interval"]
        self.uncertainty = report["uncertainty"]
        self.reasons = report["reasons"]
        self.raw = json.dumps(report["details"], ensure_ascii=False, indent=2)
        self.next_step = report["next_step"]
        self.recommendation = "feedback"
        self.unverified = "Koşullar ve bağımsız ölçümle uyum"
        self.confidence = "Koşullu · kapsam dışında bilinmiyor"


    @property
    def position(self):
        return STAGES.index(self.stage) + 1

    def back(self):
        self.stage = STAGES[max(0, self.position - 2)]

    def advance(self, path=None):
        if self.stage == "assumptions" and not self.result:
            self.evaluate(path)
        self.stage = STAGES[min(self.position, len(STAGES)-1)]

    def skip(self):
        if self.stage == "goal":
            self.choose(GOALS[-1])
        if self.stage == "evidence":
            self.submit("")
        if self.stage == "assumptions":
            for q in self.assumptions:
                self.answer(q, None)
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
        if self.goal in GOALS[1:4] and re.search(r"\bn\b", text):
            default = "İfaden 1 ile 100 arasındaki tüm tam sayıları kapsıyor mu?"
        if self.goal == GOALS[4]:
            default = "Açıklamalar aynı olayı mı anlatıyor?"
        questions = dict.fromkeys([default] + ([question.strip()] if question.strip() else [])) if text else {}
        if text != self.evidence or questions.keys() != self.assumptions.keys():
            self.__init__(stage="evidence", goal=self.goal, evidence=text, assumptions=questions)

    def answer(self, question, value):
        if question not in self.assumptions or (value is not None and type(value) is not bool):
            raise ValueError(question)
        if self.assumptions[question] is not value:
            self.assumptions[question] = value
            self.__init__(stage=self.stage, goal=self.goal, evidence=self.evidence,
                          assumptions=self.assumptions, study=self.study)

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
        if self.stage == "result" and self.study:
            return self.next_step or "Girilen değerleri örnekle karşılaştırıp düzelt."
        if self.stage == "result" and self.next_action == "evidence":
            return "Hesap için ölçümleri boşlukla ayrılmış sayılar olarak yeniden gir."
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

    def evaluate(self, path=None):
        self.confidence = "Düşük"
        self.interval = "Yalnızca girilen bilgi"
        self.result = "Sonuç açık kaldı"
        self.uncertainty = "Bağımsız kontrol eksik"
        self.reasons = ["Bu bilgi tek başına ölçülebilir bir sonuç vermiyor."]
        if not self.evidence:
            self.reasons = ["Bilgi adımı atlandı."]
            self.uncertainty = "Girdi yok"
        elif self.study:
            self._study_result(path)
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
            self.recommendation = "evidence"
            self.reasons = ["Karşılaştırılabilir sayıları boşlukla ayırarak yeniden gir."]
            return
        mean = sum(values) / len(values)
        self.estimate = str(mean)
        self.recommendation = "feedback"
        self.result = "Koşullu tahmin · " + display(mean)
        self.interval = f"Gözlenen {display(min(values))} – {display(max(values))}"
        self.uncertainty = "Ölçümler bütünü temsil etmeyebilir"
        self.unverified = "Yeni ölçümün bu aralıkta kalacağı"
        self.reasons = [f"{len(values)} ölçümün ortalamasını aldık. Uçlar yalnızca gözlenen değerler."]
        self.raw = f"({self.evidence}) → {sum(values)} / {len(values)} = {mean}"

    def _check(self):
        try:
            report = scan(self.evidence, 1, 100)
            self.raw = report.report
        except (ValueError, ArithmeticError, RecursionError):
            self.reasons = ["Bu ifadeyi yerel olarak sınayamadık. Örnek biçim: n^2 >= n"]
            return
        self.interval = "1–100 arasındaki tam sayılar · ilk karşı örneğe kadar"
        self.uncertainty = "Taranmayan veya tanımsız değerler"
        self.reasons = [f"Tam kesirlerle {report.checked} değer sınandı, "
                        f"{report.skipped} tanımsız değer atlandı."]
        if not report.checked:
            return
        self.confidence = "Yalnızca hesaplanan değerler için yüksek"
        self.recommendation = "feedback"
        if report.witness:
            n, left, right = report.witness
            self.result = f"Karşı örnek bulundu · n={n}, sol {left}, sağ {right}"
        else:
            self.result = "Sınanan değerlerde karşı örnek yok. Genel kanıt yok."
            if self.goal == GOALS[3]:
                self.recommendation = "check_nat"

    @property
    def next_action(self):
        if self.unknown:
            return "assumptions"
        if not self.evidence or False in self.assumptions.values():
            return "evidence"
        if self.goal == GOALS[4]:
            return "compare_models"
        return self.recommendation

    def follow_suggestion(self):
        action = self.next_action
        if action in STAGES:
            self.stage = action
            return None
        return action

    def outcome_text(self):
        return "\n".join(["Aralık / kapsam · " + self.interval,
                          "Güven · " + self.confidence, "En büyük belirsizlik · " + self.uncertainty,
                          "Doğrulanmayan · " + self.unverified,
                          *[f"{s} · {REVIEW}" for s in self.review]])

    def summary(self):
        return "\n".join([self.goal, self.result, self.outcome_text(), self.suggestion()])

    @property
    def problem(self):
        return "\n".join([self.evidence, *(f"{q} — {ANSWERS[a]}" for q, a in self.assumptions.items())])

    def evidence_text(self):
        return "\n".join([self.problem,
                          "Gerçek sonuç · " + (self.actual or "girilmedi"),
                          self.difference or "Fark henüz bilinmiyor"])

    def markdown(self):
        return "\n\n".join(["# Araştırma kaydı", self.summary(), "## Gerekçe", *self.reasons,
                            "## Girdiler ve gözlem", self.evidence_text(), "## Yerel çıktı", self.raw])

    def record(self, actual, path, refuted=False, independent=False):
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
        affected_steps = ["Girdi"] if refuted else (["Sonuç"] if mismatch else [])
        review = affected({"Hesap": ["Girdi"], "Sonuç": ["Hesap"]}, affected_steps)
        data = dict(stage="done", actual=actual, difference=delta, review=review)
        if self.study:
            if independent and (refuted or not all(self.assumptions.values()) or
                                not self.study["series"] or not self.study["conditions"] or not self.next_step):
                raise ValueError("Öğrenme için geçerli bir hesap, onaylı koşullar ve seri adı gerekli.")
            data["study"] = studies.observe(self.study, actual, independent)
            if self.study["kind"] == "class" and self.next_step:
                probabilities = json.loads(self.raw)["probabilities"]
                if actual in probabilities:
                    data["difference"] = f"Gerçek sınıfa verilen olasılık %{100*probabilities[actual]:.2f}"
        entry = dict(asdict(self), **data, saved=datetime.now(timezone.utc).isoformat())
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
        self.__dict__.update(data)
