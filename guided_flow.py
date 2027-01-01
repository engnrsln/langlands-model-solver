"""Offline research notebook. Only local operations assign outcome labels."""
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from fractions import Fraction
import json
from pathlib import Path
from statistics import median
import re
from typing import Optional

from counterexamples import minimum_witness, scan
from research import propose, hypothesis
from lean_claims import theorem
from locales import translate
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


def alternatives(text):
    """Opt-in comparison, one label and one predicted measurement per line."""
    predictions = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        name, sep, raw = line.partition("|")
        name = name.strip()
        if not sep or not name or name in predictions or len(predictions) >= 12:
            return {}
        try:
            predictions[name] = number(raw.strip())
        except ValueError:
            return {}
    return predictions if len(predictions) >= 2 else {}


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
    language: str = "tr"
    question: str = ""
    plan: str = ""
    practice: bool = False

    def begin(self, question, goal=None, *, review=None):
        """Accept a proposal or override it with an explicit user goal."""
        question = question.strip()
        proposal = propose(question) if question else None
        if review is not None:
            if question != review.question or goal is not None:
                raise ValueError("stale interpretation")
            proposal = review.proposal
            goal = GOALS[proposal.goal]
            if proposal.template:
                raise ValueError("use notebook")
        if goal is None:
            if proposal is None or proposal.template or proposal.goal == 5:
                raise ValueError("Choose a goal")
            goal = GOALS[proposal.goal]
        if goal not in GOALS:
            raise ValueError("goal")
        kind = proposal.kind if proposal and goal == GOALS[0] else ""
        evidence = ""
        if question and not kind:
            if goal == GOALS[5]:
                evidence = question
            elif proposal.goal in (2, 3) and goal in GOALS[1:4]:
                evidence = proposal.evidence
            elif proposal.goal == 0 and goal == GOALS[0]:
                evidence = proposal.evidence
        if review is not None or question != self.question or goal != self.goal or not self.evidence:
            self.__init__(language=self.language, goal=goal, question=question, evidence=evidence,
                          plan=self.t(hypothesis(GOALS.index(goal), kind)) if question else "")
        self.stage = "evidence"
        return self.study.get("kind", kind)


    def repeat(self):
        """Keep the measurement form, but require fresh approval and a new observation."""
        self.__init__(language=self.language, stage="evidence", goal=self.goal,
                      question=self.question, plan=self.plan, practice=self.practice,
                      evidence=self.evidence, assumptions=dict.fromkeys(self.assumptions),
                      study=self.study)

    def t(self, message):
        return translate(message, self.language)


    def start_study(self, kind, values, series="", conditions="", practice=False):
        item = studies.prepare(kind, values, series, conditions)
        self.__init__(language=self.language, question=self.question, plan=self.t(hypothesis(0, kind)) if self.question else "",
                      stage="assumptions", practice=practice, goal=GOALS[0], evidence=studies.describe(item, self.t),
                      assumptions=dict.fromkeys(map(self.t, studies.CHECKS[kind])), study=item)

    def _study_result(self, path):
        try:
            report = studies.solve(self.study, list(self.assumptions.values()), None if self.practice else path, self.t)
        except (ValueError, ArithmeticError, TypeError, KeyError, OSError, IndexError) as exc:
            self.recommendation = "evidence"
            self.uncertainty = self.t("Girdi veya kayıt okunamadı")
            self.reasons = [self.t(str(exc))]
            self.result = self.t("Hesaplanamadı · ") + (self.t(str(exc)) if str(exc).endswith(".") else self.t("Örnek biçimini kontrol et."))
            return
        self.study["records"] = report["records"]
        self.result = report["result"]
        self.estimate = report["estimate"]
        self.interval = report["interval"]
        self.uncertainty = report["uncertainty"]
        self.reasons = report["reasons"]
        if self.study["kind"] == "forecast":
            self.reasons.append(self.t("Beklenen değer ile en olası sonuç farklı olabilir. Karar için eşiğin aşılma olasılığını da incele."))
        self.raw = json.dumps(report["details"], ensure_ascii=False, indent=2)
        self.next_step = report["next_step"]
        self.recommendation = "feedback"
        self.unverified = self.t("Koşullar ve bağımsız ölçümle uyum")
        self.confidence = self.t("Koşullu · kapsam dışında bilinmiyor")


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
            self.__init__(language=self.language, goal=goal)

    @property
    def example(self):
        return self.t(EXAMPLES[GOALS.index(self.goal)])

    def submit(self, text, question="", practice=False):
        text = text.strip()
        default = (self.t("Sayılar aynı şeyi aynı birimde ölçüyor mu?") if self.goal == GOALS[0]
                   else self.t("Verdiğin bilgi, incelemek istediğin durumu tam olarak anlatıyor mu?"))
        if self.goal in GOALS[1:4] and re.search(r"\bn\b", text):
            default = self.t("İfaden 1 ile 100 arasındaki tüm tam sayıları kapsıyor mu?")
        if self.goal in GOALS[1:4] and re.search(r"\b[xy]\b", text):
            default = self.t("Yazılı koşullar altında −10 ile 10 arasındaki tam sayı örneklerini sınayalım mı?")
        if self.goal == GOALS[4]:
            default = self.t("Öngörüler aynı olay ve aynı birim için mi?") if alternatives(text) else self.t("Açıklamalar aynı olayı mı anlatıyor?")
        questions = dict.fromkeys([default] + ([question.strip()] if question.strip() else [])) if text else {}
        if practice != self.practice or self.study or text != self.evidence or questions.keys() != self.assumptions.keys():
            self.__init__(language=self.language, stage="evidence", goal=self.goal, evidence=text, practice=practice,
                          question=self.question, plan=self.t(hypothesis(GOALS.index(self.goal))) if self.question else "",
                          assumptions=questions)

    def answer(self, question, value):
        if question not in self.assumptions or (value is not None and type(value) is not bool):
            raise ValueError(question)
        if self.assumptions[question] is not value:
            self.assumptions[question] = value
            self.__init__(language=self.language, stage=self.stage, goal=self.goal, evidence=self.evidence,
                          assumptions=self.assumptions, study=self.study, question=self.question, plan=self.plan, practice=self.practice)

    @property
    def unknown(self):
        return next((q for q, a in self.assumptions.items() if a is None), "")

    def suggestion(self):
        if self.stage == "goal":
            return self.t("Önce bir soru yaz veya doğrudan bir amaç seç.")
        if self.practice and self.stage in STAGES[3:]:
            return self.t("Ölçümleri kendi verilerinle değiştir.")
        if self.stage == "done" and self.study.get("independent"):
            return self.t("Yeni gözlemden sonra aynı koşullardaki tahmini tekrar hesapla.")
        if self.unknown and self.stage in STAGES[2:]:
            return self.t('Kapsamı etkilediği için önce şu soruyu kontrol et — {0}').format(self.unknown)
        if self.stage in STAGES[3:] and False in self.assumptions.values():
            return self.t("Bir koşul sağlanmadığı için bilgiyi düzeltip tekrar dene.")
        if self.review and self.stage in ("result", "feedback"):
            return self.t("Farkı açıklamak için işaretli adımları tekrar incele.")
        if self.stage == "done" and self.review:
            return self.t("Kapsamı ve ölçümü tekrar kontrol et. Fark tek başına nedeni göstermez.")
        if self.stage == "result" and not self.evidence:
            return self.t("Sonuç için bilgi gerekiyor, geri dönüp bir örnek seç.")
        if self.stage == "result" and self.study:
            return self.next_step or self.t("Girilen değerleri örnekle karşılaştırıp düzelt.")
        if self.stage == "result" and self.next_action == "evidence":
            return self.t("Hesap için ölçümleri boşlukla ayrılmış sayılar olarak yeniden gir.")
        if self.stage == "result" and self.next_action == "compare_models":
            return self.t("Farklı yorumları görmek için iki modelin açıklamasını karşılaştır.")
        if self.stage == "result" and self.next_action == "check_nat" and not self.raw:
            return self.t("Yazdığın ifadeyi ve koşullarını yerel olarak denetle.")
        if self.stage == "result" and self.next_action == "check_nat":
            return self.t("Sonlu taramanın ötesine geçmek için ifadenin kendisini biçimsel olarak denetle.")
        if self.stage == "result" and self.next_action == "analyze_with_model":
            return self.t("İddianın koşullarını görmek için onu küçük parçalara ayır.")
        return {
            "goal": self.t("Amacını seç ki uygun bir örnekle başlayabilelim."),
            "evidence": self.t("Koşulları belirlemek için elindekini yaz veya örneği kullan."),
            "assumptions": self.t("Sonucun nerede geçerli olduğunu anlamak için koşulu değerlendir."),
            "result": self.t("Yanılma payını görmek için bağımsız gözlemini gir."),
            "feedback": self.t("Sonuçla karşılaştırmak için gerçekte ne olduğunu kaydet."),
            "done": self.t("Karşılaştırmayı tekrarlayabilmek için kaydını dışa aktar."),
        }[self.stage]

    def evaluate(self, path=None):
        self.confidence = self.t("Düşük")
        self.interval = self.t("Yalnızca girilen bilgi")
        self.result = self.t("Sonuç açık kaldı")
        self.uncertainty = self.t("Bağımsız kontrol eksik")
        self.reasons = [self.t("Bu bilgi tek başına ölçülebilir bir sonuç vermiyor.")]
        if not self.evidence:
            self.reasons = [self.t("Bilgi adımı atlandı.")]
            self.uncertainty = self.t("Girdi yok")
        elif self.study:
            self._study_result(path)
        elif self.goal == GOALS[0]:
            self._mean()
        elif self.goal in GOALS[1:4]:
            self._check()
        elif self.goal == GOALS[4]:
            lines = [s for s in self.evidence.splitlines() if s.strip()]
            self.result = self.t('{0} açıklama girildi, üstünlük belirlenemedi').format(len(lines))
            self.reasons = [self.t("Her satırı ayrı ele aldık. Ayırt edici bir gözlem gerekli.")] + lines
            predictions = alternatives(self.evidence)
            if predictions:
                self.recommendation = "feedback"
                self.result = self.t("Gerçek ölçüm geldiğinde her öngörünün hatasını hesaplayacağız.")
                self.interval = self.t("Öngörüler · ") + " – ".join(display(fn(predictions.values())) for fn in (min, max))
                self.unverified = self.t("Hangi açıklamanın doğru olduğu")
        if self.practice:
            self.result = self.t("Bu bir alıştırma. Sonuç kendi sorun için bir tahmin değildir.") + "\n" + self.result
        if False in self.assumptions.values():
            self.result = self.t("Koşul sağlanmadı · yalnızca varsayımsal hesap") + "\n" + self.result
        if False in self.assumptions.values() or self.unknown:
            self.confidence = self.t("Çok düşük · koşul eksik")
            self.uncertainty = self.unknown or next(q for q, a in self.assumptions.items() if not a)
            self.interval += self.t(" · hedefe uygulanabilirliği belirsiz")

    def _mean(self):
        try:
            values = [number(x) for x in self.evidence.split()]
        except ValueError:
            self.recommendation = "evidence"
            self.reasons = [self.t("Karşılaştırılabilir sayıları boşlukla ayırarak yeniden gir.")]
            return
        mean = sum(values) / len(values)
        self.estimate = str(mean)
        self.recommendation = "feedback"
        self.result = self.t("Koşullu tahmin · ") + display(mean)
        self.interval = self.t('Gözlenen {0} – {1}').format(display(min(values)), display(max(values)))
        self.uncertainty = self.t("Ölçümler bütünü temsil etmeyebilir")
        self.unverified = self.t("Yeni ölçümün bu aralıkta kalacağı")
        self.reasons = [self.t('{0} ölçümün ortalamasını aldık. Uçlar yalnızca gözlenen değerler.').format(len(values))]
        self.reasons.append(self.t("Ortanca · {0}. Uç değerler ortalamayı etkileyebilir.").format(display(median(values))))
        self.raw = f"({self.evidence}) → {sum(values)} / {len(values)} = {mean}"

    def _grid(self):
        # A free-text condition cannot be enforced by the expression parser.
        if len(self.assumptions) != 1 or not all(self.assumptions.values()):
            self.reasons = [self.t("Yalnızca ifadeye yazılan koşullar hesaplanabilir. Kapsamı onayla.")]
            self.recommendation = "evidence"
            return
        try:
            data = minimum_witness(self.evidence)
        except (ValueError, ArithmeticError, RecursionError):
            self.reasons = [self.t("Bu ifadeyi yerel olarak sınayamadık. Örnek biçim: n^2 >= n")]
            return
        self.raw = json.dumps(data,ensure_ascii=False,indent=2)
        self.interval = self.t("−10 ile 10 arasındaki tam sayılar · yazılı koşullarla")
        self.uncertainty = self.t("Taranmayan veya tanımsız değerler")
        self.confidence = self.t("Yalnızca hesaplanan değerler için yüksek")
        self.reasons = [self.t("Mutlak değerler toplamı en küçük olan noktalardan başladık. {0} nokta sınandı.").format(data["checked"])]
        witness = data["witness"]
        if witness:
            point = ", ".join(f"{k}={v}" for k,v in witness["point"].items())
            self.result = self.t("Karşı örnek · {0}, sol {1}, sağ {2}").format(point,witness["left"],witness["right"])
            self.recommendation = "feedback"
        else:
            self.result = self.t("Sınanan değerlerde karşı örnek yok. Genel kanıt yok.")
            self.recommendation = "check_nat"

    def _check(self):
        if re.search(r"\b[xy]\b",self.evidence) and not re.search(r"\bn\b",self.evidence):
            return self._grid()
        try:
            variable = "n" in self.evidence
            report = scan(self.evidence, 1, 100 if variable else 1)
            self.raw = report.report
        except (ValueError, ArithmeticError, RecursionError):
            try:
                theorem(self.evidence)
            except (ValueError, ArithmeticError, SyntaxError, RecursionError):
                pass
            else:
                self.recommendation = "check_nat"
                self.reasons = [self.t("İfade biçimsel denetime uygun. Henüz bir kanıt çalıştırılmadı.")]
                return
            self.reasons = [self.t("Bu ifadeyi yerel olarak sınayamadık. Örnek biçim: n^2 >= n")]
            return
        self.interval = self.t("1–100 arasındaki tam sayılar · ilk karşı örneğe kadar")
        self.uncertainty = self.t("Taranmayan veya tanımsız değerler")
        self.reasons = [self.t('Tam kesirlerle {0} değer sınandı, {1} tanımsız değer atlandı.').format(report.checked, report.skipped)]
        if not variable:
            self.interval = self.t("Yalnızca girilen ifade")
        if report.witness and variable:
            self.reasons.append(self.t("Artan sırada taradık. Bu, aralıkta ifadeyi bozan en küçük tanımlı değerdir."))
        if not report.checked:
            return
        self.confidence = self.t("Yalnızca hesaplanan değerler için yüksek")
        self.recommendation = "feedback"
        if report.witness:
            n, left, right = report.witness
            self.result = (self.t('Karşı örnek bulundu · n={0}, sol {1}, sağ {2}').format(n, left, right)
                           if variable else self.t("Karşılaştırma tutmadı · sol {0}, sağ {1}").format(left, right))
        else:
            self.result = self.t("Sınanan değerlerde karşı örnek yok. Genel kanıt yok.")
            if not variable:
                self.result = self.t("Yerel hesapta karşılaştırma tuttu. Biçimsel denetim yapılmadı.")
            if self.goal == GOALS[3]:
                self.recommendation = "check_nat"

    @property
    def next_action(self):
        if self.practice:
            return "evidence"
        if self.unknown:
            return "assumptions"
        if not self.evidence or False in self.assumptions.values():
            return "evidence"
        if self.goal == GOALS[4] and self.recommendation != "feedback":
            return "compare_models"
        return self.recommendation

    def follow_suggestion(self):
        action = self.next_action
        if action in STAGES:
            self.stage = action
            return None
        return action

    def outcome_text(self):
        return "\n".join([self.t("Aralık / kapsam · ") + self.interval,
                          self.t("Güven · ") + self.confidence, self.t("En büyük belirsizlik · ") + self.uncertainty,
                          self.t("Doğrulanmayan · ") + self.t(self.unverified),
                          *[f"{self.t(s)} · {self.t(REVIEW)}" for s in self.review]])

    def summary(self):
        return "\n".join([self.t(self.goal), self.result, self.outcome_text(), self.suggestion()])

    @property
    def problem(self):
        context = [self.question] if self.question and self.question != self.evidence else []
        return "\n".join([*context, self.evidence, *(f"{q} — {self.t(ANSWERS[a])}" for q, a in self.assumptions.items())])

    def evidence_text(self):
        return "\n".join([self.problem,
                          self.t("Gerçek sonuç · ") + (self.actual or self.t("girilmedi")),
                          self.difference or self.t("Fark henüz bilinmiyor")])

    def markdown(self):
        return "\n\n".join([self.t("# Araştırma kaydı"), self.summary(), self.t("## Gerekçe"), *([self.plan] if self.plan else []), *self.reasons,
                            self.t("## Girdiler ve gözlem"), self.evidence_text(), self.t("## Yerel çıktı"), self.raw])

    def record(self, actual, path, refuted=False, independent=False):
        actual = actual.strip()
        if not actual or self.stage != "feedback":
            raise ValueError(self.t("Önce gerçek sonucu gir."))
        delta = self.t("Sayısal fark hesaplanamadı")
        mismatch = False
        if self.estimate is not None:
            try:
                diff = number(actual) - Fraction(self.estimate)
                delta = self.t("Gerçek − tahmin = ") + display(diff)
                mismatch = bool(diff)
            except ValueError:
                pass
        if self.goal == GOALS[4] and all(self.assumptions.values()) and not refuted:
            predictions = alternatives(self.evidence)
            if predictions:
                try:
                    measured = number(actual)
                except ValueError:
                    raise ValueError(self.t("Karşılaştırmak için sayısal bir ölçüm gir.")) from None
                errors = [f"{label} · {display(measured-pred)}" for label, pred in predictions.items()]
                delta = self.t("Gerçek − tahmin · Tek gözlem bir açıklamayı kanıtlamaz.") + "\n" + "\n".join(errors)
        affected_steps = ["Girdi"] if refuted else (["Sonuç"] if mismatch else [])
        review = affected({"Hesap": ["Girdi"], "Sonuç": ["Hesap"]}, affected_steps)
        data = dict(stage="done", actual=actual, difference=delta, review=review)
        if self.study:
            if independent and (self.practice or refuted or not all(self.assumptions.values()) or
                                not self.study["series"] or not self.study["conditions"] or not self.next_step):
                raise ValueError(self.t("Öğrenme için geçerli bir hesap, onaylı koşullar ve seri adı gerekli."))
            data["study"] = studies.observe(self.study, actual, independent)
            if self.study["kind"] == "class" and self.next_step:
                probabilities = json.loads(self.raw)["probabilities"]
                if actual in probabilities:
                    data["difference"] = self.t('Gerçek sınıfa verilen olasılık %{0:.2f}').format(100 * probabilities[actual])
        entry = dict(asdict(self), **data, saved=datetime.now(timezone.utc).isoformat())
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
        self.__dict__.update(data)
