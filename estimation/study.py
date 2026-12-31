"""Turkish field definitions and interpretation for the guided notebook."""
from uuid import uuid4
from math import isfinite

from .classes import classify, richness
from .learning import calibrate, history, update
from .measurement import balance, census, sample, valid, visibility
from .risk import damage, risk, simulate


# Each field has an explicit example. None is inserted until the user asks.
FORMS = {
    "count": ("Şu an kaç tane var?", [
        ("Gördüğün sayı", "300")]),
    "balance": ("Ne kadarı açıklanamıyor?", [
        ("Başlangıç", "1000"), ("Kalan", "700"), ("Ayrılan sağlam", "100"),
        ("Bilinen kayıp", "50"), ("Alınan", "80"), ("Sonradan eklenen", "0")]),
    "sample": ("Birkaç ölçümden toplamı tahmin et", [
        ("Her satıra grup adı, grup büyüklüğü, bir ölçümün maliyeti ve ölçümleri yaz", "A 20 1 42 51 47 39 56")]),
    "visibility": ("Görünmeyenleri hesaba kat", [
        ("Görülen sayı", "300"), ("Görülme oranı", "0.75"),
        ("Olası en düşük oran", "0.60"), ("Olası en yüksek oran", "0.90")]),
    "forecast": ("Yarın ne olabilir?", [
        ("Her satıra olasılığı ve kayıp sayısını yaz", "0.50 10\n0.30 35\n0.15 90\n0.05 220"),
        ("Hangi sayının aşılması önemli?", "100"), ("İlk tahmin kaç gözlem ağırlığında olsun?", "10")]),
    "simulate": ("Ortak bir olay riski nasıl değiştirir?", [
        ("Her satıra olay olasılığı, risk çarpanı ve görülme oranını yaz", "0.8 0.5 0.8\n0.2 2 0.4"),
        ("Her grup için iki eş olasılıklı hassasiyet çarpanı ve her birimin riskini yaz",
         "0.8 1.2 0.1 0.2 0.3\n0.7 1.3 0.2 0.3 0.35"),
        ("Hangi sayının aşılması önemli?", "2")]),
    "damage": ("Koşullar zararı nasıl etkiler?", [
        ("Her satıra etken adı, ölçüm ve birim başına zarar katsayısını yaz",
         "derinlik_saat 240 0.5\nakış 2 3\nevre 1 2\ntoprak 1 4")]),
    "class": ("Hangisi daha olası?", [
        ("Her satıra sınıf, ilk olasılık ve o sınıfta gözlemin görülme olasılığını yaz",
         "Domates 0.72 1\nBiber 0.21 1\nPatlıcan 0.07 1"),
        ("İlk tahmin kaç gözlem ağırlığında olsun?", "10")]),
    "richness": ("Kaç farklı tür olabilir?", [
        ("Her tür için gözlenen birey sayısını boşlukla ayır", "1 1 1 2 3 6")]),
}
CHECKS = {
    "count": ["Tüm alanı görebildin mi?", "Her birimi yalnız bir kez mi saydın?",
              "Türleri ayırt edebildin mi?", "Sayım boyunca durum aynı kaldı mı?",
              "Gizlenen birim olmadığından emin misin?"],
    "balance": ["Aynı dönem ve birimi kullandın mı?", "Her birim yalnız bir grupta mı?"],
    "sample": ["Her grupta birimleri rastgele ve tekrarsız seçtin mi?", "Gruplar ayrık ve tümünü kapsıyor mu?"],
    "visibility": ["Her birimin görülme şansı benzer mi?", "Yanlış ve çift sayımları ayıkladın mı?"],
    "forecast": ["Olası sonuçlar ayrık ve tüm durumları kapsıyor mu?"],
    "simulate": ["Ortak etkiler hesaba katılınca birimlerin riskleri birbirinden bağımsız mı?"],
    "damage": ["Katsayıların bu koşullarda geçerli olduğuna dair ölçüm var mı?"],
    "class": ["Sınıflar birbirini dışlıyor ve tüm seçenekleri kapsıyor mu?"],
    "richness": ["Bireyleri aynı topluluktan rastgele ve birer kez örnekledin mi?"],
}
LEARN = {"visibility", "class", "forecast"}


def rows(text):
    return [line.split() for line in text.splitlines() if line.strip()]


def unique(pairs):
    result = dict(pairs)
    valid(len(result) == len(pairs), "Her grup veya sınıf adı yalnız bir kez kullanılmalı.")
    return result


def prepare(kind, values, series="", conditions=""):
    valid(len(values) == len(FORMS[kind][1]) and all(v.strip() for v in values),
          "Tüm ölçüm alanlarını doldur.")
    valid(len(series) < 200 and len(conditions) < 1000 and sum(map(len, values)) <= 10000)
    item = dict(kind=kind, id=uuid4().hex, values=values, series=series.strip(),
                conditions=conditions.strip(), scope=[], observed=None, independent=False)
    if kind == "class":
        item["scope"] = sorted((name, float(p), float(l)) for name, p, l in rows(values[0]))
        item["scope"] = [list(t) for t in item["scope"]]
    if kind == "forecast":
        item["scope"] = sorted([[int(x), float(p)] for p, x in rows(values[0])])
    return item


def describe(item):
    title, fields = FORMS[item["kind"]]
    return "\n".join([title, item["series"], item["conditions"],
                      *(f"{label} · {v}" for (label, _), v in zip(fields, item["values"]))])


def observe(item, actual, independent):
    """Only explicit independent observations enter future calibration."""
    kind = item["kind"]
    truth = actual
    if independent and kind in LEARN:
        if kind == "class":
            valid(actual in {k for k, _, _ in item["scope"]}, "Doğru sınıfın adını gir.")
        else:
            truth = int(actual)
            if kind == "visibility":
                calibrate([(item["observed"], truth)])
            else:
                valid(truth in {x for x, _ in item["scope"]},
                      "Yeni sonuç önceki kapsam dışında. Öğrenmeyi kapatıp senaryoları güncelle.")
    return dict(item, truth=truth, independent=independent and kind in LEARN)


def solve(item, answers, path=None):
    kind, values = item["kind"], item["values"]
    valid(len(answers) == len(CHECKS[kind]))
    prior = history(path, item) if path and kind in LEARN and all(answers) else []
    outcomes = [truth for _, truth in prior]
    next_step = "Tahmini bağımsız bir gözlemle karşılaştır."
    scope = "Yalnızca girilen koşullar"
    if kind == "count":
        info = census(int(values[0]), answers)
        result = f"Gözlenen {info['observed']} · " + ("koşullu tam sayım" if all(answers) else "toplam bilinmiyor")
        scope = "Bildirilen sayım alanı"
        why = "Tam sayım için beş koşulun birlikte sağlanması gerekir."
        uncertainty = "Atlanan veya tekrarlanan birimler"
    elif kind == "balance":
        info = balance(*map(float, values))
        info["estimate"] = info["residual"]
        result = f"Açıklanamayan fark · {info['residual']:g}"
        why = f"Başlangıç ve eklenenler {info['available']:g}, kayıtlarda açıklanan {info['accounted']:g}."
        uncertainty = "Kayıp, çürüme, gizlenme veya sayım hatası"
        if info["residual"]:
            next_step = "Denge kapanmadığı için önce başlangıç ve çıkış kayıtlarını yeniden say."
    elif kind == "sample":
        info = sample(unique([(k, dict(size=int(n), cost=float(cost), values=list(map(float, vs))))
                              for k, n, cost, *vs in rows(values[0])]))
        result = f"Tahmini toplam · {info['estimate']:.6g}"
        why = "Grup ortalamaları büyüklükleriyle çarpılıp toplandı. Aralık yaklaşık iki standart hata."
        uncertainty = "Küçük veya yanlı örneklem"
        if info["next_group"]:
            next_step = f"Belirsizliği maliyete göre azaltmak için {info['next_group']} grubundan bir ölçüm daha al."
    elif kind == "visibility":
        seen, rate, low, high = values
        item["observed"] = int(seen)
        info = visibility(int(seen), float(rate), float(low), float(high))
        why = "Görülen sayı orana bölündü. Aralık girilen oran sınırlarına bağlı."
        if prior:
            pooled = calibrate(prior)
            valid(pooled["low"] > 0 and pooled["rate"] > 0,
                  "Önceki sayımlarda hiçbir birim görülmedi. Yeni bir kalibrasyon serisi başlat.")
            info = visibility(int(seen), pooled["rate"], pooled["low"], pooled["high"])
            info["calibration"] = pooled
            why = "Önceki eşleşmiş sayımlardan oran ve Wilson sınırları kullanıldı. Yeni sayım hatası dahil değil."
        result = f"Gözlenen {seen} · tahmin {info['estimate']:.6g} · görünürlük %{100*info['rate']:.2f}"
        uncertainty = "Görünürlüğün koşullarla değişmesi"
        next_step = "Görülmeyenleri ölçmek için aynı alanı elle tam say."
    elif kind == "forecast":
        probs = update(unique(item["scope"]), outcomes, int(values[2]))
        info = risk([(p, x) for x, p in probs.items()], float(values[1]))
        info.update(estimate=info["expected"], probabilities=probs)
        modes = ", ".join(map(str, info["modes"]))
        result = (f"Beklenen {info['expected']:.4g} · en olası {modes} · en kötü {info['worst']} "
                  f"· {values[1]} üstü %{100*info['exceed']:.2f}")
        scope = f"Senaryolar {info['best']} – {info['worst']}"
        why = "Kayıplar olasılıklarıyla ağırlıklandırıldı. Eşiğe eşit değerler aşım sayılmadı."
        uncertainty = "Eksik senaryo veya değişen olasılıklar"
    elif kind == "simulate":
        weather = [list(map(float, row)) for row in rows(values[0])]
        groups = [(list(map(float, vs)), [float(a), float(b)]) for a, b, *vs in rows(values[1])]
        info = simulate(weather, groups, float(values[2]))
        info["estimate"] = info["expected"]
        result = (f"Beklenen {info['expected']:.3g} · ortanca {info['median']} · "
                  f"görülen ortalama {info['visible']:.3g} · {values[2]} üstü %{100*info['exceed']:.2f}")
        why = "10.000 tekrarda ortak olay, grup etkisi, bireysel kayıp ve görünürlük örneklendi. Orta %90 gösterilir."
        uncertainty = "Ortak etkilerin ve bireysel risklerin doğruluğu"
    elif kind == "damage":
        factors = unique([(k, (float(x), float(w))) for k, x, w in rows(values[0])])
        estimate = damage({k: x for k, (x, w) in factors.items()}, {k: w for k, (x, w) in factors.items()})
        info = dict(estimate=estimate)
        result = f"Koşullu zarar · {estimate:.5g}"
        why = "Her ölçüm kendi katsayısıyla çarpılıp toplandı. Etkileşimler ayrıca girilmeli."
        uncertainty = "Katsayıların ve doğrusal ilişkinin geçerliliği"
    elif kind == "class":
        original = classify(unique([(k, p) for k, p, l in item["scope"]]), {k: l for k, p, l in item["scope"]})
        probs = update(original, outcomes, int(values[1]))
        info = dict(probabilities=probs)
        result = " · ".join(f"{k} %{p*100:.2f}" for k, p in probs.items())
        why = "İlk olasılıklar gözlemle güncellendi. Aynı koşuldaki bağımsız etiketler ağırlıklarına göre eklendi."
        uncertainty = "Sınıfların ve gözlem olasılıklarının doğruluğu"
        next_step = "Tahmin dağılımını sınamak için doğru sınıfı bağımsız olarak belirle."
    else:
        info = richness(list(map(int, values[0].split())))
        result = f"Görülen tür {info['observed']} · tahmini toplam {info['estimate']:.4g}"
        why = "Chao1 düzeltmesi tek ve çift görülen türlerden görünmeyen çeşitliliği tahmin eder."
        uncertainty = "Çok nadir türler gözden kaçabilir"
        scope = f"En az {info['observed']} gözlenen tür · üst sınır bilinmiyor"
    if "interval" in info:
        bounds = info["interval"]
        scope = f"{bounds[0]:.6g} – {bounds[1]:.6g} · {why}" if bounds else "Aralık için veri yetersiz"
    if kind in LEARN:
        why += f" Kullanılan bağımsız kayıt sayısı {len(prior)}."
    estimate = info.get("estimate")
    valid(estimate is None or isfinite(estimate))
    return dict(result=result, interval=scope, uncertainty=uncertainty, reasons=[why],
                estimate=str(estimate) if estimate is not None else None, details=info,
                next_step=next_step, records=len(prior))
