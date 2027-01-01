"""Descriptive diagnostics. Flags never remove observations."""
from collections import defaultdict
from datetime import date, datetime
from statistics import quantiles
import re


def metadata(source="", acquired="", permission="", identifier=""):
    fields = dict(source=source, acquired=acquired, permission=permission, identifier=identifier)
    if any(not isinstance(v, str) or len(v) > 300 or not v.isprintable() for v in fields.values()):
        raise ValueError("metadata")
    if acquired:
        try:
            if date.fromisoformat(acquired).isoformat() != acquired:
                raise ValueError
        except ValueError:
            raise ValueError("date") from None
    return fields


def timestamps(values):
    offsets = defaultdict(list)
    for i, v in enumerate(values, 1):
        if not re.match(r"^\d{4}-\d\d-\d\d[T ]\d\d:\d\d", v):
            continue
        try:
            stamp = datetime.fromisoformat(v.removesuffix("Z") + ("+00:00" if v.endswith("Z") else ""))
        except ValueError:
            offsets["invalid"].append(i)
        else:
            offsets[stamp.strftime("%z") or "unknown"].append(i)
    return dict(offsets)


def diagnostics(table, plan, identifier):
    settings = plan["settings"]
    if identifier and identifier not in table.names:
        raise ValueError("mapping")
    ids = table.column(identifier) if identifier else []
    indices = defaultdict(list)
    outside = {int(k) for k,v in plan["excluded"].items()
               if v in ("outside_date", "unknown_date", "outside_label", "unknown_label")}
    for i, label in enumerate(ids, 1):
        if label and i not in outside:
            indices[label].append(i)
    repeated = [rows for rows in indices.values() if len(rows) > 1]
    by_row = {i: x for i, _, x in plan["accepted"]}
    differing = [rows for rows in repeated if len({by_row[i] for i in rows if i in by_row}) > 1]
    values = table.column(settings["value"])
    ambiguous = [i for i,v in enumerate(values, 1) if i not in outside and re.fullmatch(r"[+-]?[1-9]\d{0,2}[.,]\d{3}", v)]
    samples = defaultdict(list)
    for i, g, x in plan["accepted"]:
        samples[g].append((i, x))
    flagged, small = [], []
    for g, pairs in samples.items():
        if len(pairs) < 8:
            small.append(g)
            continue
        q1, _, q3 = quantiles([x for _, x in pairs], n=4, method="inclusive")
        margin = 3 * (q3 - q1) / 2
        flagged.extend(i for i,x in pairs if not q1-margin <= x <= q3+margin)
    return dict(row_ids=ids, repeated=repeated, differing=differing,
                missing_id=[i for i,x in enumerate(ids, 1) if not x and i not in outside],
                ambiguous=ambiguous, unusual=sorted(flagged), small_groups=small)


def warnings(plan, lang, details=False):
    q = plan.get("quality")
    if not q:
        return []
    en = lang == "en"
    lines = []
    for key, tr, eng in [
        ("differing","Aynı kimlikte farklı ölçümler var. Tekrar ölçüm olup olmadığını kontrol et.",
         "The same ID has different readings. Check whether these are repeated measurements."),
        ("repeated","Tekrarlanan kimlikler var. Her satır ayrı sayılır.",
         "IDs repeat. Each included row counts separately."),
        ("missing_id","Bazı kayıtların kimliği eksik.", "Some records have no ID."),
        ("ambiguous","Ondalık işareti binlik ayırıcı olabilir. Ölçeği kaynaktan kontrol et.",
         "A decimal mark could be a thousands separator. Check the scale against the source."),
        ("unusual","Sıra dışı değerler hesapta tutuldu. Ölçüm koşullarını kontrol et.",
         "Unusual values were retained. Check the measurement conditions.")]:
        rows = q[key]
        if not rows:
            continue
        if key in ("repeated", "differing"):
            rows = sorted(i for group in rows for i in group)
        shown = rows if details else rows[:6]
        lines.append((eng if en else tr) + "  " + ", ".join(f"#{r}" for r in shown)
                     + (" …" if len(shown) < len(rows) else ""))
    if q["small_groups"]:
        lines.append("Fewer than eight readings in at least one set. No outlier screen for those sets."
                     if en else "En az bir kümede sekizden az ölçüm var. Bu kümelerde sıra dışı değer taranmadı.")
    if details:
        lines.append("Outlier screen per set of at least eight readings: inclusive quartiles, 1.5 × IQR."
                     if en else "En az sekiz ölçümlü kümelerde tarama için kapsayıcı çeyrekler ve çeyrekler arası farkın 1,5 katı kullanıldı.")
    return lines
