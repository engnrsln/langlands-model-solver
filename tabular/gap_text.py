"""Separate the observed trend from an optional daily measurement scenario."""
from fractions import Fraction


def describe_gaps(report, t, display, suffix, details):
    r = report["result"]
    n = len(r["repeated"]["days"]) if "repeated" in r else r["count"]
    missing = r["span_days"] + 1 - n
    if not missing:
        return [t("İlk ve son ölçüm arasında boş gün yok.",
                  "Every day from the first to the last reading is covered.")]
    lines = [t(f"İlk ve son ölçüm arasında {missing} gün için geçerli kayıt yok.",
               f"{missing} days between the first and last reading have no usable record.")]
    if "daily" not in r:
        return lines + [t("Her gün ölçüm bekliyorsan olası alt ve üst sınırları girip tekrar incele.",
                          "If you expect daily readings, enter plausible lower and upper limits and review again.")]
    scenario = r["daily"]
    low, high = report["settings"]["daily_bounds"]
    a, b = scenario["lower"], scenario["upper"]
    left, right = display(a), display(b)
    if left == right and a != b:
        left, right = a, b
    lines.append(t(f"Senaryo · Her gün bir değer olsaydı ve değerler {low} ile {high}{suffix} arasında kalsaydı günlük eğim {left} ile {right}{suffix} arasında olurdu.",
                   f"Scenario · With one value per day between {low} and {high}{suffix}, the daily slope would range from {left} to {right}{suffix}."))
    if Fraction(a) < 0 < Fraction(b):
        lines.append(t("Hem düşüş hem yükseliş mümkün.", "Both a decrease and an increase are possible."))
    elif Fraction(a) <= 0 <= Fraction(b):
        lines.append(t("Sıfır eğim mümkün.", "A zero slope is possible."))
    else:
        lines.append(t("Bu sınırlar altında eğimin yönü değişmiyor.",
                       "The direction stays the same under these limits."))
    lines.append(t("Bu bir güven aralığı değildir. Boş günlere ölçüm eklenmedi.",
                   "This is not a confidence interval. No readings were inserted."))
    if "priority" in scenario:
        date = scenario["priority"]
        delta = display(scenario["reduction"])
        lines.append(t(f"Önce {date} kaydını ara. Bu tek ölçüm eğim aralığını en çok daraltır ({delta}{suffix}/gün).",
                       f"Look for the {date} record first. It offers the largest one-day reduction in slope range ({delta}{suffix}/day)."))
    if details:
        neg,pos = scenario["weights"]
        d = scenario["denominator"]
        fixed = scenario["fixed"]
        lines.extend([t("İlk gün 0. Her günün ağırlığı gün numarasının iki katından son gün numarası çıkarılarak bulunur.",
                        "Index days from zero. Each weight is twice the day index minus the last index."),
                      f"({fixed} + ({neg}) × {high} + {pos} × {low}) / {d} = {a}",
                      f"({fixed} + ({neg}) × {low} + {pos} × {high}) / {d} = {b}"])
    return lines
