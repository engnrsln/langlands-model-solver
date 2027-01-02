"""Local table inspection and reproducible, reviewed descriptive measurements."""
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
import re
from statistics import mean, median
from .relationships import attach
from .methods import CATALOG, METHODS
from .scope import selection, exclusions
from .protocol import protocol as check_protocol, derive
from .quality import diagnostics, metadata, timestamps

LIMIT = 4_000_000
VERSION = "table-v2"
SCALES = {
    "time": {"ms": 1, "s": 1000, "min": 60000, "h": 3600000},
    "mass": {"mg": 1, "g": 1000, "kg": 1000000},
    "length": {"mm": 1, "cm": 10, "m": 1000, "km": 1000000},
    "energy": {"Wh": 1, "kWh": 1000, "MWh": 1000000},
}



def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("header")
    return dict(pairs)


def number(text):
    if re.fullmatch(r"[+-]?[0-9]{1,24}([.,][0-9]{1,15})?", text):
        return Fraction(text.replace(",", "."))
    return None


@dataclass(frozen=True)
class Table:
    digest: str
    names: tuple
    rows: tuple

    def column(self, name):
        i = self.names.index(name)
        return [r[i].strip() for r in self.rows]

    def profile(self):
        result = {}
        for name in self.names:
            values = self.column(name)
            counts = Counter(v for v in values if v)
            offsets = timestamps(values)
            result[name] = dict(offsets=offsets, missing=values.count(""), distinct=len(counts),
                                numeric=sum(n for v, n in counts.items() if number(v) is not None),
                                repeats=sum(counts.values()) - len(counts))
        return result


def read(raw):
    if not 0 < len(raw) <= LIMIT:
        raise ValueError("size")
    text = raw.decode("utf-8-sig")
    if text.lstrip().startswith(("[", "{")):
        records = json.loads(text, object_pairs_hook=unique, parse_float=str, parse_int=str)
        if not isinstance(records, list) or not records or not isinstance(records[0], dict):
            raise ValueError("shape")
        names = tuple(records[0])
        rows = []
        for record in records:
            if not isinstance(record, dict) or record.keys() != records[0].keys():
                raise ValueError("shape")
            if any(v is not None and not isinstance(v, (str, bool)) for v in record.values()):
                raise ValueError("shape")
            rows.append(tuple("" if record[k] is None else str(record[k]) for k in names))
    else:
        header = text.splitlines()[0]
        sep = next((s for s in ("\t", ";", ",") if s in header), ",")
        reader = csv.reader(StringIO(text, newline=""), delimiter=sep, strict=True)
        names = tuple(next(reader, []))
        rows = []
        for row in reader:
            if len(row) != len(names) or len(rows) >= 50000:
                raise ValueError("shape")
            rows.append(tuple(row))
    if not names or all(number(n) is not None for n in names) or len(set(names)) != len(names) or any(
            not n.strip() or n.strip() != n or not n.isprintable() or len(n) > 120 for n in names):
        raise ValueError("header")
    if not rows or len(names) > 100 or len(rows) > 50000 or len(names)*len(rows) > 500000:
        raise ValueError("size")
    if any(len(v) > 2000 or "\x00" in v for row in rows for v in row):
        raise ValueError("cell")
    return Table(sha256(raw).hexdigest(), names, tuple(rows))


def review(table, value, unit="", target="", group="", method="median", question="", origin=None, scope=None, protocol=None, axis="",
           daily_bounds=None, average_days=False, compare_trends=False):
    if not isinstance(question, str) or len(question) > 4000 or "\x00" in question:
        raise ValueError("question")
    origin = metadata(**origin) if origin is not None else metadata()
    if not isinstance(method, str) or method not in CATALOG:
        raise ValueError("mapping")
    if not CATALOG[method].needs_pair:
        group = ""
    fields = [name for name in (value, unit, group) if name]
    if (not value or len(set(fields)) != len(fields) or not set(fields) <= set(table.names)
            or (CATALOG[method].needs_pair and not group)):
        raise ValueError("mapping")
    if (unit and not target) or (not unit and target) or len(target) > 60:
        raise ValueError("unit")
    scale = next((s for s in SCALES.values() if target in s), {target: 1})
    values = table.column(value)
    units = table.column(unit) if unit else [""] * len(values)
    groups = table.column(group) if group else [""] * len(values)
    checked = selection(table, **scope) if scope is not None else {}
    excluded, accepted = exclusions(table, checked), []
    for i, (v, u, g) in enumerate(zip(values, units, groups), 1):
        if str(i) in excluded:
            continue
        x = number(v)
        if x is None:
            excluded[str(i)] = "invalid" if v else "missing"
        elif u not in scale:
            excluded[str(i)] = "unit"
        elif group and not g:
            excluded[str(i)] = "group"
        else:
            accepted.append((i, g, x * Fraction(scale[u], scale[target])))
    settings = dict(value=value, unit=unit, target=target, group=group, method=method, question=question)
    settings["origin"] = origin
    if any(checked.values()):
        settings["scope"] = checked
    plan = dict(version=VERSION, digest=table.digest, settings=settings, total=len(values),
                excluded=excluded, accepted=accepted,
                factors={u: str(Fraction(scale[u], scale[target])) for u in sorted(set(units)) if u in scale})

    if "scope" in settings:
        plan["version"] = "table-v3"
    if protocol is not None:
        derive(table, plan, check_protocol(**protocol), number)
    if CATALOG[method].outputs:
        plan["version"] = "table-v5"
    if CATALOG[method].axis:
        attach(plan, table, axis, CATALOG[method].axis, number)
    if daily_bounds is not None:
        from .gaps import validate
        validate(plan, daily_bounds, number)
    if type(average_days) is not bool or (average_days and method != "trend"):
        raise ValueError("mapping")
    if average_days:
        settings["average_days"] = True
        plan["version"] = "table-v8"
    if type(compare_trends) is not bool or (compare_trends and method != "trend"):
        raise ValueError("mapping")
    if compare_trends:
        from .trend_compare import MAX_DAYS
        if len(set(plan["axis_values"].values())) > MAX_DAYS:
            raise ValueError("comparison_days")
        settings["compare_trends"] = True
        plan["version"] = "table-v9"
    plan["quality"] = diagnostics(table, plan, origin["identifier"])
    return plan


def calculate(plan, approved=False):
    if approved is not True:
        raise ValueError("approval")
    rows = plan["accepted"]
    method = CATALOG[plan["settings"]["method"]]
    issue = method.issue(plan)
    if issue:
        raise ValueError(issue)
    values = [x for _, _, x in rows]
    result = dict(count=len(rows), mean=str(mean(values)), median=str(median(values)),
                  low=str(min(values)), high=str(max(values)))
    if method.extra:
        result.update(method.extra(plan))
    if method.needs_pair:
        groups = defaultdict(list)
        for _, g, x in rows:
            groups[g].append(x)
        if len(groups) != 2:
            raise ValueError("pair")
        a, b = sorted(groups)
        result["groups"] = [[k, len(groups[k]), str(mean(groups[k]))] for k in (a, b)]
        result["difference"] = str(mean(groups[b]) - mean(groups[a]))
    return dict(plan, accepted=[[i, g, str(v)] for i, g, v in rows], result=result)


def replay(table, report):
    if report.get("version") not in ("table-v1", VERSION, "table-v3", "table-v4", "table-v5", "table-v6", "table-v7", "table-v8", "table-v9") or report.get("digest") != table.digest:
        raise ValueError("changed")
    expected = calculate(review(table, **report["settings"]), approved=True)
    if report["version"] == "table-v1":
        if expected["version"] != VERSION:
            raise ValueError("changed")
        expected["version"] = "table-v1"
        del expected["quality"], expected["settings"]["origin"]
    if json.dumps(expected, sort_keys=True) != json.dumps(report, sort_keys=True):
        raise ValueError("changed")
    return True


def suggest_method(question):
    """Conservative menu hint. Never select a column, condition or conversion."""
    words = set(re.findall(r"\w+", question.casefold().replace("i̇", "i")))
    if words & {"not", "except", "exclude", "without", "değil", "hariç", "dışında", "olmadan"}:
        return None
    hints = {
        "median": {"median", "ortanca", "medyan"},
        "range": {"minimum", "maximum", "min", "max", "aralık", "range"},
        "mean": {"mean", "average", "ortalama", "ortalaması"},
        "compare": {"compare", "karşılaştır", "karşılaştırma", "difference", "farkı", "fark"},
    }
    found = {k for k,v in hints.items() if v & words}
    if "compare" in found:
        if not words & {"groups", "group", "grubu", "grupları", "grup", "gruplar", "grupların", "means", "ortalamaları"}:
            return None
        found.discard("mean")
    return next(iter(found)) if len(found) == 1 else None
