"""Descriptive paired analyses. Preserve original row numbers and all exact inputs."""
from collections import Counter
from fractions import Fraction
from math import sqrt
from statistics import quantiles
from .scope import day


def attach(plan, table, axis, kind, number):
    settings = plan["settings"]
    if not axis or axis not in table.names or axis in (settings["value"], settings["unit"],
                                                       settings.get("protocol", {}).get("denominator")):
        raise ValueError("axis")
    settings["axis"] = axis
    column = table.column(axis)
    accepted, pairs = [], {}
    for row in plan["accepted"]:
        i = row[0]
        text = column[i-1]
        value = day(text) if kind == "date" else number(text)
        if value is None:
            plan["excluded"][str(i)] = "axis_date" if kind == "date" else "axis_number"
        else:
            pairs[str(i)] = str(value)
            accepted.append(row)
    plan["accepted"] = accepted
    plan["axis_values"] = pairs
    plan["version"] = "table-v6"
    if "components" in plan:
        plan["components"] = [c for c in plan["components"] if str(c[0]) in pairs]


def issue(plan, kind):
    xs = plan["axis_values"].values()
    if kind == "date":
        if plan["settings"].get("average_days"):
            return "few_days" if len(set(xs)) < 4 else ""
        if len(set(xs)) != len(xs):
            return "duplicate_day"
    elif len(set(xs)) == 1 or len({y for _,_,y in plan["accepted"]}) == 1:
        return "constant"
    return ""


def centered_ranks(values):
    """Twice the centered midrank, including ties, in original order."""
    counts = Counter(values)
    before = 0
    ranks = {}
    for v in sorted(counts):
        ranks[v] = 2*before + counts[v] - len(values)
        before += counts[v]
    return [ranks[v] for v in values]


def association(plan):
    xs = centered_ranks([Fraction(plan["axis_values"][str(i)]) for i,_,_ in plan["accepted"]])
    ys = centered_ranks([v for _,_,v in plan["accepted"]])
    xy = sum(x*y for x,y in zip(xs,ys))
    xx = sum(x*x for x in xs)
    yy = sum(y*y for y in ys)
    return dict(rho=format(xy / sqrt(xx*yy), ".9g"), rank_products=[xy,xx,yy])


def trend(plan):
    rows = sorted((day(plan["axis_values"][str(i)]), i, y) for i,_,y in plan["accepted"])
    repeated = None
    if plan["settings"].get("average_days"):
        from .repeats import summarize, selection_range
        raw = rows
        rows, repeated = summarize(raw)
    days = [(d-rows[0][0]).days for d,_,_ in rows]
    n = len(rows)
    # Center calendar time exactly. Each observed day has equal weight.
    sum_days = sum(days)
    weights = [n*d-sum_days for d in days]
    denominator = sum(w*d for w,d in zip(weights,days))
    slope = sum(w*r[2] for w,r in zip(weights,rows)) / denominator
    changes = [(b[2]-a[2])/(b[0]-a[0]).days for a,b in zip(rows,rows[1:])]
    flags = []
    if len(changes) >= 8:
        q1, _, q3 = quantiles(changes,n=4,method="inclusive")
        margin = 3*(q3-q1)/2
        for j, rate in enumerate(changes):
            if rate < q1-margin or rate > q3+margin:
                flags.append([rows[j][1],rows[j+1][1],str(rate)])
    result = dict(slope=str(slope), start=str(rows[0][0]), end=str(rows[-1][0]),
                span_days=days[-1], change_flags=flags, changes_screened=len(changes)>=8)
    if plan["settings"].get("compare_trends"):
        from .trend_compare import compare
        result["comparison"] = compare(rows, days, slope)
    if repeated:
        selection_range(repeated, raw, weights, denominator)
        repeated["offset"] = str(sum(r[2]-slope*d for r,d in zip(rows,days))/n)
        result["repeated"] = repeated
    if "daily_bounds" in plan["settings"]:
        from .gaps import sensitivity
        result["daily"] = sensitivity(plan, days, rows)
    return result


def narrative(report, language, display, suffix, details):
    r = report["result"]
    axis = report["settings"]["axis"]
    def t(tr, en):
        return en if language == "en" else tr
    if "rho" in r:
        direction = r["rank_products"][0]
        if direction == 0:
            trend_text = t("Sıralar arasında tek yönde bir ilişki görünmüyor. Başka tür bir ilişki olabilir.",
                           "No monotone association appears in the ranks. Other relationships are possible.")
        else:
            trend_text = (t("Sıralar arasındaki ilişki pozitif.", "The rank correlation is positive.")
                          if direction > 0 else
                          t("Sıralar arasındaki ilişki negatif.", "The rank correlation is negative."))
        lines = [t("İkinci sütun · ", "Second column · ") + axis, trend_text,
                 t("Sıra ilişkisi", "Rank correlation") + " ≈ " + r["rho"] +
                 t(" (−1 ters yön, 0 yön yok, +1 aynı yön). Bu sonuç neden göstermez.",
                   " (−1 opposite, 0 no rank correlation, +1 same direction). This does not establish causation.")]
        if details:
            xy,xx,yy = r["rank_products"]
            lines.append(t("Eşit değerlerin ortalama sırasıyla Spearman katsayısı",
                           "Spearman correlation using midranks for ties") + f" · {xy} / √({xx} × {yy})")
        return lines
    lines = [f"{axis} · {r['start']} — {r['end']}",
             t(f"Ölçümlere uydurulan doğrunun günlük değişimi {display(r['slope'])}{suffix}. Bu bir gelecek tahmini değildir.",
               f"The fitted line changes by {display(r['slope'])}{suffix} per day. This is not a forecast.")]
    if "repeated" in r:
        from fractions import Fraction
        rep = r["repeated"]
        n = len(rep["days"])
        by_day, by_row = display(r["slope"]), display(rep["row_slope"])
        if by_day == by_row and r["slope"] != rep["row_slope"]:
            by_day, by_row = r["slope"], rep["row_slope"]
        lines[1] = t(f"{n} günün ortalamalarına eşit ağırlık verince günlük eğim {by_day}{suffix}. Her ölçümü eşit sayınca {by_row}{suffix}.",
                     f"Equal weight per day across {n} days gives a slope of {by_day}{suffix} per day. Equal weight per reading gives {by_row}{suffix} per day.")
        if Fraction(r["slope"])*Fraction(rep["row_slope"]) < 0:
            lines.append(t("Yön tersine dönüyor. Bazı günlerde neden daha sık ölçüm yapıldığını incele.",
                           "The direction reverses. Check why sampling was more frequent on some days."))
        lo, hi = rep["lower"], rep["upper"]
        if lo != hi:
            a, b = display(lo), display(hi)
            if a == b:
                a, b = lo, hi
            lines.append(t(f"Her gözlenen günden tek ölçüm seçildiğinde en düşük ve en yüksek günlük eğim {a} ve {b}{suffix}.",
                           f"Choosing one reading per observed day gives minimum and maximum daily slopes of {a} and {b}{suffix}."))
        lines.append(t("Bu karşılaştırma güven aralığı veya gelecek tahmini vermez.",
                       "This comparison gives no confidence interval or forecast."))
        if "daily" in r:
            lines.append(t("Eksik gün senaryosunda gözlenen günlerin ortalamaları sabit tutulur.",
                           "The missing-day scenario holds observed day means fixed."))
    if "comparison" in r:
        from .comparison_text import describe
        lines.extend(describe(report, t, display, suffix, details))
    from .gap_text import describe_gaps
    lines.extend(describe_gaps(report, t, display, suffix, details))
    flags = r["change_flags"]
    if not r["changes_screened"]:
        lines.append(t("Sekizden az aralık var. Sıra dışı değişim taranmadı.",
                       "Fewer than eight intervals. Unusual changes were not screened."))
    elif flags:
        lines.append(t(f"{len(flags)} aralıkta sıra dışı değişim var. Ölçüm koşullarını kontrol et.",
                       f"Unusual changes in {len(flags)} intervals. Check measurement conditions."))
        for a,b,rate in flags if details else flags[:3]:
            dates = report["axis_values"]
            pair = (f"{dates[str(a)]} → {dates[str(b)]}" if "repeated" in r else
                    f"#{a} {dates[str(a)]} → #{b} {dates[str(b)]}")
            lines.append(f"{pair} · {display(rate)}{suffix}" +
                         t(" / gün", " / day"))
    else:
        lines.append(t("Günlük değişimler seçilen sınırı aşmadı.", "No daily change exceeded the screening limits."))
    if details:
        lines.append(t("En küçük kareler hesabında gözlenen her gün eşit ağırlıklı. Sıralı iki kayıt arasındaki fark geçen gün sayısına bölünür. Tarama sınırı çeyreklerin 1,5 çeyrekler arası fark ötesidir.",
                       "Least squares weights observed days equally. Adjacent differences are divided by elapsed days. Screening fences extend 1.5 interquartile ranges beyond the quartiles."))
        if "repeated" in r:
            lines.append(t("Tarih · satırlar → ortalama · en düşük / en yüksek eğim için seçilen satırlar",
                           "Date · rows → mean · selected rows for minimum / maximum slope"))
            for cell in rep["days"]:
                refs = ", ".join(f"#{i}" for i in cell["rows"])
                lines.append(f"{cell['date']} · {refs} → {cell['mean']}{suffix} · #{cell['lower_row']} / #{cell['upper_row']}")
    return lines
