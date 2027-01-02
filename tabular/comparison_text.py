"""Explain method disagreement without inferring which observation is right."""
from fractions import Fraction


def describe(report, t, display, suffix, details):
    result = report["result"]
    alternative = result["comparison"]
    a, b = Fraction(result["slope"]), Fraction(alternative["slope"])
    pairs = alternative["pairs"]
    rate = display(alternative["slope"])
    lines = [t(f"Aynı tarihlerde {pairs} gün çiftinin günlük değişimlerini sıralayınca ortanca değer {rate}{suffix}.",
               f"Across the same dates, the median daily change among {pairs} pairs of days is {rate}{suffix}.")]
    if a*b < 0:
        lines.append(t("İki yöntem ters yön gösteriyor. Tek bir yön söylemek yanıltıcı olabilir.",
                       "The methods point in opposite directions. A single direction could mislead."))
    elif (a == 0) != (b == 0):
        lines.append(t("Yöntemlerden biri sıfır eğim veriyor. Yön seçilen yönteme bağlı.",
                       "One slope is zero. The direction depends on the method."))
    elif a == b == 0:
        lines.append(t("İki eğim de sıfır. Değerler dönem içinde değişmiş olabilir.",
                       "Both slopes are zero. Values may still have varied during the period."))
    else:
        lines.append(t("İki yöntem aynı yönde. Bu, eğilimin süreceğini göstermez.",
                       "Both methods agree on direction. This does not imply the trend will continue."))
    if alternative.get("inspect"):
        date, first, second = alternative["inspect"][0]
        x, y = display(first), display(second)
        lines.append(t(f"Önce {date} kaydını incele. Bu günü dışarıda bırakınca ilk eğim en çok değişiyor. Günlük eğimler {x} ve {y}{suffix} oluyor. Kayıt korundu.",
                       f"Check {date} first. Omitting that day changes the first slope the most. The daily slopes become {x} and {y}{suffix}. The record was retained."))
    if "daily" in result:
        lines.append(t("Eksik gün senaryosu yalnızca ilk eğim için geçerli.",
                       "The missing-day scenario applies only to the first slope."))
    if details:
        lines.append(t("İlk doğru en küçük karelerle hesaplanır. Theil–Sen eğimi, her tarih çiftinin farkını geçen gün sayısına bölüp ortancayı alır. Çift sayısı çiftse ortadaki iki eğimin ortalaması alınır. Çizgi için başlangıç değeri, her ölçümden eğim × geçen gün çıkarılarak bulunan değerlerin ortancasıdır.",
                       "The first line uses least squares. The Theil–Sen slope is the median of all pairwise changes divided by elapsed days. For an even count, average the two middle slopes. The intercept is the median of values minus slope times elapsed days."))
        lines.append(t("Ortadaki çiftler", "Middle pairs") + " · " +
                     ", ".join(f"{start} → {end} ({v})" for start,end,v in alternative["middle"]))
        if alternative.get("inspect"):
            lines.append(t("İlk eğimi en çok değiştiren günler ve o gün olmadan iki eğim",
                           "Most influential dates for the first slope and both slopes without each date"))
            lines.extend(f"{date} · {x}, {y}" for date,x,y in alternative["inspect"])
    return lines
