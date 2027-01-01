"""Optional declared measurement protocol and per-record derived rates."""
from fractions import Fraction
import re
from math import lcm

NOTES = ("sampling", "instrument", "calibration", "precision", "repeats", "uncertainty")
CHECKS = ("before", "after", "tolerance")


def protocol(measure_unit="", denominator="", denominator_unit="", sampling="", instrument="",
             calibration="", precision="", repeats="", uncertainty="", before="", after="", tolerance=""):
    fields = locals().copy()
    if any(not isinstance(v,str) or not v.isprintable() or len(v)>300 or v != v.strip()
           for v in fields.values()):
        raise ValueError("protocol")
    if not measure_unit or len(measure_unit)>60:
        raise ValueError("measure_unit")
    if bool(denominator) != bool(denominator_unit) or len(denominator_unit)>60:
        raise ValueError("denominator")
    if before or after or tolerance:
        if not all(re.fullmatch(r"[+-]?[0-9]{1,24}([.,][0-9]{1,15})?", fields[k]) for k in CHECKS):
            raise ValueError("drift")
        if Fraction(tolerance.replace(",", ".")) < 0:
            raise ValueError("drift")
    return fields


def drift(fields):
    if not fields["before"]:
        return None
    a,b,tolerance = (Fraction(fields[k].replace(",", ".")) for k in CHECKS)
    return dict(change=str(b-a), exceeds=abs(b-a)>tolerance)


def derive(table, plan, fields, parse_number):
    s = plan["settings"]
    if s["target"] and fields["measure_unit"] != s["target"]:
        raise ValueError("measure_unit")
    denom = fields["denominator"]
    if denom:
        if denom not in table.names or denom in (s["value"],s["unit"],s["group"]):
            raise ValueError("denominator")
        column = table.column(denom)
        pairs, rows = [], []
        common = 1
        for i, g, x in plan["accepted"]:
            text = column[i-1]
            y = parse_number(text)
            if y is None:
                reason = "invalid_base" if text else "missing_base"
            elif y <= 0:
                reason = "nonpositive_base"
            else:
                rate = x / y
                common = lcm(common, rate.denominator)
                if common.bit_length() > 1500:
                    raise ValueError("rate_limit")
                rows.append((i,g,rate))
                pairs.append([i,str(x),str(y)])
                continue
            plan["excluded"][str(i)] = reason
        if len(rows) > 2000:
            raise ValueError("rate_limit")
        plan["components"] = pairs
        plan["accepted"] = rows
    plan["version"] = "table-v4"
    s["protocol"] = fields
    plan["drift"] = drift(fields)


def labels(language):
    tr = language == "tr"
    return dict(zip(("measure_unit","denominator","denominator_unit",*NOTES,*CHECKS),
        ("Ölçüm birimi", "Payda sütunu", "Payda birimi", "Örnekleme", "Cihaz veya yöntem",
         "Kalibrasyon", "Çözünürlük ve yuvarlama", "Tekrarlar", "Belirsizlik",
         "Önceki referans ölçümü", "Sonraki referans ölçümü", "İzin verilen değişim") if tr else
        ("Measurement unit", "Denominator column", "Denominator unit", "Sampling", "Instrument or method",
         "Calibration", "Resolution and rounding", "Repeats", "Uncertainty",
         "Reference before", "Reference after", "Allowed change")))


def describe(plan, language, details=False):
    s = plan["settings"]
    fields = s.get("protocol")
    if not fields:
        return []
    tr = language == "tr"
    lines = []
    if fields["denominator"]:
        formula = f'{s["value"]} ({fields["measure_unit"]}) / {fields["denominator"]} ({fields["denominator_unit"]})'
        lines.append(("Her satır ayrı bölünür. " if tr else "Divide each row separately. ") + formula)
        if s["method"] in ("mean","compare"):
            lines.append("Her orana aynı ağırlık verilir. Toplamların oranı farklı olabilir." if tr else
                         "Each rate has equal weight. The ratio of totals may differ.")
    check = plan["drift"]
    if check:
        lines.append(("Referans değişimi · " if tr else "Reference change · ") +
                     f'{check["change"]} {fields["measure_unit"]}')
        if check["exceeds"]:
            lines.append("Sınır aşıldı. Aynı referansı tekrar ölç ve kalibrasyonu kontrol et. Değerler düzeltilmedi."
                         if tr else "Limit exceeded. Remeasure the same reference and check calibration. Readings are uncorrected.")
        else:
            lines.append("Değişim sınır içinde. Bu kontrol tek başına doğruluğu göstermez." if tr else
                         "Change within limit. This check alone does not establish accuracy.")
    if not fields["uncertainty"]:
        lines.append("Ölçüm belirsizliği bildirilmedi." if tr else "Measurement uncertainty was not supplied.")
    if details:
        lines.extend(f"{name} · {fields[key]}" for key,name in labels(language).items() if fields[key])
    return lines
