"""Read public, explicitly selected LMFDB labels. No inferred correspondences."""
from datetime import datetime, timezone
import json
import re
from urllib.parse import urlencode
from urllib.request import urlopen

from .local import indices, integer, require

LIMIT = 2_000_000


def source(table, field, label):
    url = "https://www.lmfdb.org/api/" + table + "/?" + urlencode(
        {field: label, "_format": "json", "_limit": 1})
    with urlopen(url, timeout=12) as response:
        raw = response.read(LIMIT+1)
    require(len(raw) <= LIMIT)
    rows = json.loads(raw)["data"]
    require(isinstance(rows, list) and len(rows) == 1 and rows[0][field] == label)
    return rows[0], {"label": label, "url": url,
                     "retrieved": datetime.now(timezone.utc).isoformat()}


def fetch(kind, curve_label, form_label, requested):
    require(kind in ("A", "B", "C", "E"))
    require(curve_label or form_label)
    updates, sources = {}, []
    if curve_label:
        require(kind == "A" and re.fullmatch(r"[1-9][0-9]{0,8}\.[a-z]{1,8}[1-9][0-9]{0,4}", curve_label))
    if form_label:
        require(re.fullmatch(r"[1-9][0-9]{0,8}\.[1-9][0-9]{0,2}\.[a-z]{1,8}\.[a-z]{1,8}", form_label))
        indices(requested, prime=kind in ("A", "B"))
    if curve_label:
        row, info = source("ec_curvedata", "lmfdb_label", curve_label)
        require(len(row["ainvs"]) == 5 and row["conductor"] == int(curve_label.split(".")[0]))
        updates.update(label=curve_label, curve=[integer(c) for c in row["ainvs"]],
                       level=integer(row["conductor"], 1))
        if row.get("analytic_rank") is not None:
            updates["analytic_rank"] = integer(row["analytic_rank"], 0)
        sources.append(info)
    if form_label:
        row, info = source("mf_newforms", "label", form_label)
        level, weight = map(int, form_label.split(".")[:2])
        require(integer(row["level"], 1) == level and integer(row["weight"], 1) == weight)
        # Traces are actual coefficients only in dimension one.
        require(integer(row["dim"]) == 1 and isinstance(row["traces"], list))
        if kind == "A":
            require(weight == 2 and row["char_order"] == 1 and level == updates.get("level"))
        if kind == "E":
            require(weight == 1)
        if kind in ("C", "E"):
            updates.update(form=form_label, weight=weight, level=level)
        traces = row["traces"]
        require(max(requested) <= len(traces))
        updates["coefficients"] = {str(n): integer(traces[n-1]) for n in requested}
        info["indices"] = requested
        sources.append(info)
    return {"values": updates, "sources": sources}


def merge(snapshot, fields, observations):
    """Reject conflicting manual data rather than partially replacing it."""
    merged = dict(fields, **observations)
    for key, value in snapshot["values"].items():
        if key == "coefficients":
            old = merged.get(key, {})
            require(all(old.get(k, v) == v for k, v in value.items()))
            merged[key] = {**old, **value}
        else:
            require(key not in merged or merged[key] == value)
            merged[key] = value
    return merged
