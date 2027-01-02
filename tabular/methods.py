"""Trusted local methods only. User and provider text never define code."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from statistics import quantiles
from typing import Callable
from . import relationships


def sensitivity(plan):
    """Extrema of leave-one-out means, retaining all rows in the primary estimate."""
    rows = plan["accepted"]
    n = len(rows)
    if n < 2:
        return {}
    total = sum(x for _,_,x in rows)
    low = min(x for _,_,x in rows)
    high = max(x for _,_,x in rows)
    return dict(omit_low=str((total-high)/(n-1)), omit_high=str((total-low)/(n-1)),
                omit_low_rows=[i for i,_,x in rows if x == high],
                omit_high_rows=[i for i,_,x in rows if x == low])


def distribution(plan):
    values = [v for _, _, v in plan["accepted"]]
    q1, middle, q3 = quantiles(values, n=4, method="inclusive")
    counts = Counter(values)
    frequency = max(counts.values())
    modes = sorted(v for v, n in counts.items() if n == frequency)
    return dict(q1=str(q1), q3=str(q3), distinct=len(counts), frequency=frequency,
                modes=[str(v) for v in modes[:5]] if frequency > 1 else [],
                mode_count=len(modes) if frequency > 1 else 0)


def pooled(plan):
    numerator = sum(Fraction(x) for _,x,_ in plan["components"])
    denominator = sum(Fraction(y) for _,_,y in plan["components"])
    return dict(numerator=str(numerator), denominator=str(denominator),
                pooled=str(numerator / denominator))


@dataclass(frozen=True)
class Method:
    labels: tuple
    purpose: tuple
    check: tuple
    minimum: int = 1
    needs_pair: bool = False
    needs_base: bool = False
    extra: Callable | None = None
    outputs: tuple = ()
    axis: str = ""

    def issue(self, plan):
        rows = plan["accepted"]
        if len(rows) < self.minimum:
            return "empty" if not rows else "sample"
        if self.axis:
            return relationships.issue(plan, self.axis)
        if self.needs_pair and len({g for _,g,_ in rows}) != 2:
            return "pair"
        if self.needs_base and not plan.get("components"):
            return "base"
        return ""

    def guide(self, language):
        en = language == "en"
        return " ".join((self.purpose[en], self.check[en]))


CATALOG = {
    "median": Method(("Ortanca","Median"),
        ("Tipik bir değeri arıyorsan uç değerlerin etkisini azaltır.",
         "For a typical reading, this reduces the influence of extremes."),
        ("Sıralı değerlerin ortasını kontrol et.", "Check the middle of the ordered values.")),
    "mean": Method(("Ortalama","Mean"),
        ("Her kayıt eşit ağırlık alır. Uç değerler sonucu etkileyebilir.",
         "Every reading has equal weight. Extremes can shift the result."),
        ("Toplamı kayıt sayısına böl.", "Divide the sum by the record count.")),
    "compare": Method(("İki grubun ortalamasını karşılaştır","Compare two group means"),
        ("İki grubun ölçüm koşulları karşılaştırılabilir olmalı.",
         "The two groups need comparable measurement conditions."),
        ("Her grubun ortalamasını ve aradaki farkı kontrol et. Fark neden göstermez.",
         "Check each mean and their difference. A difference cannot establish a cause."),
        needs_pair=True),
    "range": Method(("En küçük ve en büyük","Minimum and maximum"),
        ("Gözlenen sınırları gösterir. Gelecekteki değerleri sınırlamaz.",
         "Shows observed limits. Future readings can fall outside them."),
        ("Sıralı listenin uçlarını kontrol et.", "Check both ends of the sorted list.")),
    "count": Method(("Geçerli ölçümleri say","Count eligible measurements"),
        ("Her uygun satır bir kez sayılır. Aynı kişiye ait kayıtlar birleşmez.",
         "Counts eligible rows once each. Repeated IDs remain separate."),
        ("Dışlanan satırları toplamdan çıkar.", "Subtract excluded rows from the total."),
        outputs=(("Ölçüm sayısı","Measurement count","count"),)),
    "summary": Method(("Ortalama ve ortanca","Mean and median"),
        ("Aynı satırlarda ortalama ve ortancayı karşılaştır. En az iki ölçüm varsa bir satır çıkarıldığında ortalamanın ne kadar değiştiğine de bak.",
         "Compare the mean and median on identical rows. With two or more readings check how omitting one row affects the mean."),
        ("Toplamı sayıya böl ve sıralı listenin ortasıyla karşılaştır.",
         "Divide the sum by the count and compare with the middle of the sorted list."),
        extra=sensitivity, outputs=(("Ortalama","Mean","mean"),("Ortanca","Median","median"))),
    "distribution": Method(("Dağılımı incele","Explore distribution"),
        ("En az dört ölçümle yayılımı ve tekrarları incele.",
         "Explore spread and repeats with at least four readings."),
        ("Sıralı ölçümlerde yüzde 25 ve 75 konumlarına doğrusal ara değerleme uygulanır. Bunlar güven sınırı değildir.",
         "The 25th and 75th percentiles use inclusive linear interpolation. These are not confidence limits."),
        minimum=4, extra=distribution,
        outputs=(("Alt çeyrek","Lower quartile","q1"),("Ortanca","Median","median"),
                 ("Üst çeyrek","Upper quartile","q3"))),
    "pooled": Method(("Toplamların oranı","Ratio of totals"),
        ("Paylar ve pozitif paydalar kendi içinde toplanabilir olmalı. Büyük paydalar daha çok ağırlık alır.",
         "Numerators and positive denominators must each be additive. Larger denominators carry more weight."),
        ("Aynı satırlarda toplam payı toplam paydaya böl. Satır oranlarının ortalamasıyla karşılaştır.",
         "Divide the numerator total by the denominator total on identical rows. Compare with the mean of row rates."),
        needs_base=True, extra=pooled,
        outputs=(("Toplamların oranı","Ratio of totals","pooled"),("Satır oranlarının ortalaması","Mean of row rates","mean"))),
    "association": Method(("İki ölçümün ilişkisi","Association between readings"),
        ("İkinci sayısal sütunu seç. Her sütunda tek bir ölçü birimi kullan.",
         "Select a second numeric column. Use one consistent scale within each column."),
        ("Spearman katsayısı eşit değerlerin sıralarını ortalar. Birlikte değişim neden göstermez.",
         "Spearman correlation averages tied ranks. Association cannot establish cause."),
        minimum=4, axis="number", extra=relationships.association),
    "trend": Method(("Zaman içindeki eğilim","Trend over time"),
        ("Tarih sütunu seç. Aynı günün ölçümlerini birleştirmek için Günlük ortalama seçeneğini kullan.",
         "Select a date column. Use Daily means to combine readings on the same date."),
        ("En küçük kareler doğrusu gerçek gün aralıklarını kullanır. Tahmin üretmez.",
         "Least squares uses elapsed calendar days. It does not make a forecast."),
        minimum=4, axis="date", extra=relationships.trend),
}
METHODS = tuple(CATALOG)


def labels(language):
    return [CATALOG[key].labels[language == "en"] for key in CATALOG]


def suggest(plan):
    """Offer one descriptive starting point without claiming an inferred intent."""
    n = len(plan["accepted"])
    if not n or plan["quality"]["ambiguous"] or (plan.get("drift") or {}).get("exceeds"):
        return None
    if n == 1:
        return "count"
    if plan["quality"]["unusual"]:
        return "median"
    return "distribution" if n >= 4 else "summary"


def reason(code, language):
    messages = {
        "base": ("Ölçüm protokolünde pozitif payda sütununu ve birimini belirt.",
                 "Set a positive denominator column and unit in the measurement protocol."),
        "sample": ("Bu hesap için en az dört geçerli ölçüm seç.", "Select at least four valid readings for this calculation."),
        "constant": ("Sütunlardan biri sabit. Sıra ilişkisi hesaplanamaz.", "A column is constant. Rank correlation is undefined."),
        "few_days": ("En az dört farklı günde geçerli ölçüm gerekli.", "Choose at least four distinct days with valid readings."),
        "duplicate_day": ("Tarihler tekrarlanıyor. Tek bir seriyse Günlük ortalama seçeneğini incele.", "Dates repeat. For a single series, consider Daily means."),
        "pair": ("Seçimde tam iki dolu grup gerekli.", "The selection needs exactly two nonempty groups."),
        "empty": ("Uygun ölçüm bulunamadı. Birimi ve kapsamı incele.", "No eligible readings. Check the units and scope."),
        "mapping": ("Ölçüm sütununu ve gerekiyorsa ayrı bir grup sütununu seç.",
                    "Select a measurement column and a separate group column if required."),
        "ambiguous": ("Önce ondalık ayırıcısını kaynakta kontrol et.", "Check decimal separators against the source first."),
        "drift": ("Önce referans ölçümünü ve cihazın kalibrasyonunu incele.", "Check the reference reading and calibration first."),
    }
    return messages[code][language == "en"]


def rationale(key, language, plan=None):
    en = language == "en"
    method = CATALOG[key]
    lines = [method.labels[en], method.guide(language)]
    if plan is not None:
        n = len(plan["accepted"])
        lines.append(f"{n} of {plan['total']} rows qualify." if en else f"{plan['total']} satırın {n} tanesi uygun.")
        issue = method.issue(plan)
        if issue:
            lines.append(reason(issue, language))
    return "\n".join(lines)


def catalog_text(language):
    en = language == "en"
    intro = ("All methods use local, approved numeric readings on a common scale. Units follow the selected "
             "measurement or rate. Counts are in rows. No paid service or model is called. The shared summary "
             "sorts up to 50,000 readings, or at most 2,000 rates. These are descriptive results only."
             if en else
             "Tüm hesaplarda aynı ölçekteki onaylı sayısal kayıtlar kullanılır. Birim ölçümden veya orandan gelir. "
             "Sayımın birimi satırdır. Ücretli hizmet veya model çağrılmaz. Ortak özet en fazla 50.000 ölçümü veya "
             "2.000 oranı sıralar. Sonuçlar yalnızca seçilen veriyi betimler.")
    return "\n\n".join([intro, *(rationale(key, language) for key in CATALOG)])
