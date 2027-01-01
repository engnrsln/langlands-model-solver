"""Offline, reversible starting proposals. No extraction of measurements from prose."""
from dataclasses import dataclass
import re

from experiments.routing import normalize, suggest
from lean_claims import theorem


@dataclass(frozen=True)
class Proposal:
    goal: int
    kind: str = ""
    template: str = ""
    cue: str = ""
    evidence: str = ""


# Each hypothesis describes a check, not an assertion about the user's data.
HYPOTHESES = {
    "forecast": "Kayıp senaryoya göre değişebilir. Her olasılığı ve karşılık gelen kaybı gir. En olası sonucu kötü durumla karşılaştıralım.",
    "simulate": "Ortak olay birçok birimi birlikte etkileyebilir. Olayları ve grup risklerini ayrı gir.",
    "visibility": "Görünen sayı toplamı eksik yansıtabilir. Görülme oranını ve sınırlarını bağımsız bir sayımla karşılaştıralım.",
    "sample": "Grupların ortalamaları farklı olabilir. Her grubun büyüklüğünü ve örnek ölçümlerini gir.",
    "balance": "Başlangıç ile kayıtlı hareketler uyuşmayabilir. Farkı kayıp saymadan önce giriş ve çıkışları karşılaştıralım.",
    "damage": "Zarar birden fazla etkene bağlı olabilir. Ölçümleri ve dayanağı olan katsayıları gir.",
    "class": "Aynı gözlem farklı sınıflarla uyumlu olabilir. Sınıfların olasılıklarını karşılaştıralım.",
    "richness": "Az rastlanan türler gözden kaçmış olabilir. Her tür için gözlenen sayıyı gir.",
    "count": "Gözlenen sayı gerçek toplam olabilir. Önce görünmeyen ve iki kez sayılan birimleri sorgulayalım.",
    "mean": "Bu ölçümlerin ortalaması yeni bir ölçümü temsil edebilir. Aynı birimdeki değerleri karşılaştıralım.",
    "claim": "İddiayı bozan bir değer olabilir. İfadeyi ve hangi değerlerde geçerli olması gerektiğini kontrol et.",
    "verify": "İfade hangi koşullarda geçerli? Yazdığın ifadeyi gözden geçirip yerel denetimi seçebilirsin.",
    "compare": "İki açıklama farklı sonuçlar öngörebilir. Her birini ayrı satıra yaz ve onları ayıracak bir gözlem belirle.",
    "notebook": "Bağımsız bir gözlem tahminle uyuşmayabilir. Girdileri ve koşulları deney defterinde incele.",
    "explore": "Neyi gözlemleyerek soruna yanıt verebilirsin? Bir amaç seç veya soruyu daha açık yaz.",
}


def hypothesis(goal, kind="", template=""):
    key = "notebook" if template else kind or ("mean","claim","claim","verify","compare","explore")[goal]
    return HYPOTHESES[key]


CUES = {
    "forecast": ("yarın", "gelecek", "tahmini kayıp", "kaybedebilirim", "tomorrow", "forecast", "next week", "might i lose", "expected loss"),
    "simulate": ("ortak risk", "ortak olay", "birlikte etkilen", "shared risk", "common shock", "monte carlo"),
    "visibility": ("görünürlük", "görülme oranı", "görünmeyen", "kamera", "camera", "visibility", "hidden count"),
    "sample": ("örneklem", "rastgele", "örnekleme", "sample", "sampling", "at random"),
    "balance": ("düştü", "kayboldu", "açıklanamayan", "kayıp miktarı", "were lost", "fell", "unaccounted", "missing stock"),
    "damage": ("zarar katsayısı", "hasar", "damage"),
    "class": ("sınıflandır", "hangi sınıf", "hangisi daha olası", "classify", "classification", "which class"),
    "richness": ("kaç tür", "kaç farklı tür", "tür sayısı", "how many species", "species richness"),
    "count": ("şu an kaç", "şimdi kaç", "tam sayım", "how many are there now", "census"),
    "mean": ("ortalama", "ortalaması", "average", "mean value"),
}


def propose(text):
    text = text.strip()
    if not text or len(text) > 4000:
        raise ValueError("problem")
    words = " " + normalize(text) + " "

    def match(options):
        return next((cue for cue in options if " "+normalize(cue)+" " in words), "")

    # Retain the complete expression, including any user-supplied premises.
    wrapped = re.fullmatch(r"(?:verify|check|counterexample|doğrula|karşı örnek|sına)\s*:\s*(.+)", text, re.I)
    suffix = re.fullmatch(r"(.+?)\s+(?:doğru mu|için karşı örnek ara)\??", text, re.I)
    expression = (wrapped or suffix)[1].strip() if wrapped or suffix else text
    if len(expression) <= 160:
        try:
            theorem(expression)
        except (ValueError, ArithmeticError, SyntaxError, RecursionError):
            pass
        else:
            return Proposal(2 if match(("counterexample","karşı örnek")) else 3, evidence=expression)
    if re.fullmatch(r"[-+]?\d+(?:[.,]\d+)?(?:\s+[-+]?\d+(?:[.,]\d+)?)+", text):
        return Proposal(0, evidence=text)
    pattern = match(("örüntü ara", "dizi örüntüsü", "find a pattern", "sequence pattern"))
    if pattern:
        return Proposal(1, template="free", cue=pattern)
    hit = suggest(text)
    if hit:
        return Proposal(1, template=hit[0], cue=hit[1])
    for goal, cues in ((2, ("karşı örnek", "counterexample", "disprove")),
                       (4, ("açıklamaları karşılaştır", "compare explanations", "compare models")),
                       (3, ("doğrula", "verify", "prove", "kanıtla")),
                       (1, ("iddiayı sına", "test the claim"))):
        cue = match(cues)
        if cue:
            return Proposal(goal, cue=cue)
    matches = [(kind, cue) for kind, options in CUES.items() if (cue := match(options))]
    if len(matches) == 1:
        kind, cue = matches[0]
        return Proposal(0, "" if kind == "mean" else kind, cue=cue)
    return Proposal(5)
