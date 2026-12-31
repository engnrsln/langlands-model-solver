"""Shared field definitions and interpretation for the guided notebook."""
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


def describe(item, t=str):
    title, fields = FORMS[item["kind"]]
    return "\n".join([t(title), item["series"], item["conditions"],
                      *(f"{t(label)} · {v}" for (label, _), v in zip(fields, item["values"]))])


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


def solve(item, answers, path=None, t=str):
    kind, values = item["kind"], item["values"]
    valid(len(answers) == len(CHECKS[kind]))
    prior = history(path, item) if path and kind in LEARN and all(answers) else []
    outcomes = [truth for _, truth in prior]
    next_step = t("Tahmini bağımsız bir gözlemle karşılaştır.")
    scope = t("Yalnızca girilen koşullar")
    if kind == "count":
        info = census(int(values[0]), answers)
        result = t('Gözlenen {0} · ').format(info['observed']) + (t("koşullu tam sayım") if all(answers) else t("toplam bilinmiyor"))
        scope = t("Bildirilen sayım alanı")
        why = t("Tam sayım için beş koşulun birlikte sağlanması gerekir.")
        uncertainty = t("Atlanan veya tekrarlanan birimler")
    elif kind == "balance":
        info = balance(*map(float, values))
        info["estimate"] = info["residual"]
        result = t('Açıklanamayan fark · {0:g}').format(info['residual'])
        why = t('Başlangıç ve eklenenler {0:g}, kayıtlarda açıklanan {1:g}.').format(info['available'], info['accounted'])
        uncertainty = t("Kayıp, çürüme, gizlenme veya sayım hatası")
        if info["residual"]:
            next_step = t("Denge kapanmadığı için önce başlangıç ve çıkış kayıtlarını yeniden say.")
    elif kind == "sample":
        info = sample(unique([(k, dict(size=int(n), cost=float(cost), values=list(map(float, vs))))
                              for k, n, cost, *vs in rows(values[0])]))
        result = t('Tahmini toplam · {0:.6g}').format(info['estimate'])
        why = t("Grup ortalamaları büyüklükleriyle çarpılıp toplandı. Aralık yaklaşık iki standart hata.")
        uncertainty = t("Küçük veya yanlı örneklem")
        if info["next_group"]:
            next_step = t('Belirsizliği maliyete göre azaltmak için {0} grubundan bir ölçüm daha al.').format(info['next_group'])
    elif kind == "visibility":
        seen, rate, low, high = values
        item["observed"] = int(seen)
        info = visibility(int(seen), float(rate), float(low), float(high))
        why = t("Görülen sayı orana bölündü. Aralık girilen oran sınırlarına bağlı.")
        if prior:
            pooled = calibrate(prior)
            valid(pooled["low"] > 0 and pooled["rate"] > 0,
                  t("Önceki sayımlarda hiçbir birim görülmedi. Yeni bir kalibrasyon serisi başlat."))
            info = visibility(int(seen), pooled["rate"], pooled["low"], pooled["high"])
            info["calibration"] = pooled
            why = t("Önceki eşleşmiş sayımlardan oran ve Wilson sınırları kullanıldı. Yeni sayım hatası dahil değil.")
        result = t('Gözlenen {0} · tahmin {1:.6g} · görünürlük %{2:.2f}').format(seen, info['estimate'], 100 * info['rate'])
        uncertainty = t("Görünürlüğün koşullarla değişmesi")
        next_step = t("Görülmeyenleri ölçmek için aynı alanı elle tam say.")
    elif kind == "forecast":
        probs = update(unique(item["scope"]), outcomes, int(values[2]))
        info = risk([(p, x) for x, p in probs.items()], float(values[1]))
        info.update(estimate=info["expected"], probabilities=probs)
        modes = ", ".join(map(str, info["modes"]))
        result = (t('Beklenen {0:.4g} · en olası {1} · en kötü {2} · {3} üstü %{4:.2f}').format(info['expected'], modes, info['worst'], values[1], 100 * info['exceed']))
        scope = t('Senaryolar {0} – {1}').format(info['best'], info['worst'])
        why = t("Kayıplar olasılıklarıyla ağırlıklandırıldı. Eşiğe eşit değerler aşım sayılmadı.")
        uncertainty = t("Eksik senaryo veya değişen olasılıklar")
    elif kind == "simulate":
        weather = [list(map(float, row)) for row in rows(values[0])]
        groups = [(list(map(float, vs)), [float(a), float(b)]) for a, b, *vs in rows(values[1])]
        info = simulate(weather, groups, float(values[2]))
        info["estimate"] = info["expected"]
        result = (t('Beklenen {0:.3g} · ortanca {1} · görülen ortalama {2:.3g} · {3} üstü %{4:.2f}').format(info['expected'], info['median'], info['visible'], values[2], 100 * info['exceed']))
        why = t("10.000 tekrarda ortak olay, grup etkisi, bireysel kayıp ve görünürlük örneklendi. Orta %90 gösterilir.")
        uncertainty = t("Ortak etkilerin ve bireysel risklerin doğruluğu")
    elif kind == "damage":
        factors = unique([(k, (float(x), float(w))) for k, x, w in rows(values[0])])
        estimate = damage({k: x for k, (x, w) in factors.items()}, {k: w for k, (x, w) in factors.items()})
        info = dict(estimate=estimate)
        result = t('Koşullu zarar · {0:.5g}').format(estimate)
        why = t("Her ölçüm kendi katsayısıyla çarpılıp toplandı. Etkileşimler ayrıca girilmeli.")
        uncertainty = t("Katsayıların ve doğrusal ilişkinin geçerliliği")
    elif kind == "class":
        original = classify(unique([(k, p) for k, p, l in item["scope"]]), {k: l for k, p, l in item["scope"]})
        probs = update(original, outcomes, int(values[1]))
        info = dict(probabilities=probs)
        result = " · ".join(t("{0} %{1:.2f}").format(k, p*100) for k, p in probs.items())
        why = t("İlk olasılıklar gözlemle güncellendi. Aynı koşuldaki bağımsız etiketler ağırlıklarına göre eklendi.")
        uncertainty = t("Sınıfların ve gözlem olasılıklarının doğruluğu")
        next_step = t("Tahmin dağılımını sınamak için doğru sınıfı bağımsız olarak belirle.")
    else:
        info = richness(list(map(int, values[0].split())))
        result = t('Görülen tür {0} · tahmini toplam {1:.4g}').format(info['observed'], info['estimate'])
        why = t("Chao1 düzeltmesi tek ve çift görülen türlerden görünmeyen çeşitliliği tahmin eder.")
        uncertainty = t("Çok nadir türler gözden kaçabilir")
        scope = t('En az {0} gözlenen tür · üst sınır bilinmiyor').format(info['observed'])
    if "interval" in info:
        bounds = info["interval"]
        scope = f"{bounds[0]:.6g} – {bounds[1]:.6g} · {why}" if bounds else t("Aralık için veri yetersiz")
    if kind in LEARN:
        why += t(' Kullanılan bağımsız kayıt sayısı {0}.').format(len(prior))
    estimate = info.get("estimate")
    valid(estimate is None or isfinite(estimate))
    return dict(result=result, interval=scope, uncertainty=uncertainty, reasons=[why],
                estimate=str(estimate) if estimate is not None else None, details=info,
                next_step=next_step, records=len(prior))
