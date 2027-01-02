"""Lock a descriptive decision rule before opening a second local sample."""
from fractions import Fraction
from hashlib import sha256
import json

from . import clusters, paired, coverage, assignment
from .uncertainty import assess, design_for
from . import calculate, number, replay, review, unique

METRICS = {"mean": "mean", "median": "median", "compare": "difference"}


def encode(record):
    return json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def fingerprint(text):
    return sha256(text.encode("utf8")).hexdigest()


def ids(table, column):
    if not column or column not in table.names:
        raise ValueError("ids")
    values = table.column(column)
    if not all(values) or len(set(values)) != len(values):
        raise ValueError("ids")
    return set(values)


def freeze(table, report, *, direction, threshold, minimum, bias, alternative, tests, stratum="", design=None, cluster="", baseline="", frame=None, study=None):
    """Return immutable JSON. The digest binds settings and exploratory data, not chronology."""
    replay(table, report)
    s = report["settings"]
    if s["method"] not in METRICS or "protocol" in s or not s["target"]:
        raise ValueError("method")
    identifier = s["origin"]["identifier"]
    if identifier in (s["value"], s["unit"], s["group"]):
        raise ValueError("ids")
    ids(table, identifier)
    if direction not in (">", "<") or not isinstance(threshold, str) or number(threshold) is None:
        raise ValueError("threshold")
    if type(minimum) is not int or not 2 <= minimum <= 50000:
        raise ValueError("minimum")
    if type(tests) is not int or not 1 <= tests <= 50000:
        raise ValueError("tests")
    if any(not isinstance(v,str) or not v.strip() or len(v)>300 or not v.isprintable()
           for v in (bias,alternative)):
        raise ValueError("notes")
    groups = [a for a,_,_ in report["result"].get("groups",[])]
    if not isinstance(stratum,str) or (stratum and (
            not groups or stratum not in table.names or stratum in (identifier,s["group"],s["value"],s["unit"]))):
        raise ValueError("stratum")
    rule = dict(direction=direction, threshold=threshold, minimum=minimum,
                bias=bias, alternative=alternative, tests=tests, stratum=stratum)
    if baseline != "":
        if (not isinstance(baseline,str) or baseline not in groups or not cluster
                or stratum or not all(g.isprintable() and len(g)<=120 for g in groups)):
            raise ValueError("baseline")
        rule["baseline"] = baseline
    if design is not None:
        if not isinstance(design,dict):
            raise ValueError("sampling")
        rule["design"] = design_for(report, minimum, paired=bool(baseline), **design)
    version = "followup-v2" if design is not None else "followup-v1"
    if cluster != "":
        clusters.check(table,report,cluster,stratum)
        rule["cluster"] = cluster
        version = "followup-v4" if baseline else "followup-v3"
    if frame is not None:
        if design is not None:
            raise ValueError("frame")
        rule["frame"] = coverage.validate(frame,groups,rule)
        version = "followup-v5"
    if study is not None:
        rule["study"] = assignment.validate(table,s,groups,rule,study)
        version = "followup-v8" if stratum else ("followup-v7" if cluster else "followup-v6")
    frozen = encode(dict(version=version, discovery=table.digest, settings=s, groups=groups, rule=rule))
    if version in ("followup-v7","followup-v8") and len(frozen.encode("utf8"))>200_000:
        raise ValueError("roster_size")
    return frozen


def validate(table, text):
    lock = json.loads(text, object_pairs_hook=unique)
    if lock["discovery"] != table.digest:
        raise ValueError("changed")
    original = calculate(review(table, **lock["settings"]), approved=True)
    if freeze(table, original, **lock["rule"]) != text:
        raise ValueError("changed")
    return lock


def prepare(table, text, fresh, source):
    lock = validate(table, text)
    s = lock["settings"]
    key = s["origin"]["identifier"]
    if fresh.digest == table.digest or ids(table,key) & ids(fresh,key):
        raise ValueError("overlap")
    if lock["rule"]["stratum"] and lock["rule"]["stratum"] not in fresh.names:
        raise ValueError("stratum")
    # Acquisition and permissions from the first sample do not transfer.
    plan = review(fresh, **dict(s, origin=dict(identifier=key, source=source)))
    if "baseline" in lock["rule"]:
        plan["pairing"] = paired.index(table,fresh,lock,plan)
    elif "cluster" in lock["rule"]:
        plan["membership"] = clusters.membership(table,fresh,lock,plan["accepted"])
    return plan


def stratify(plan, fresh, column, groups, minimum):
    """Compare like categories. Never silently drop an unmatched category."""
    labels = fresh.column(column)
    cells = {}
    for i,g,x in plan["accepted"]:
        label = labels[i-1]
        if not label or len(label)>120 or not label.isprintable():
            return [], "stratum_missing"
        if label not in cells:
            if len(cells) >= 30:
                return [], "stratum_limit"
            cells[label] = {key:[] for key in groups}
        cells[label][g].append((i,x))
    if len(cells)<2:
        return [], "stratum_missing"
    details = []
    for label,cell in sorted(cells.items()):
        a,b = [cell[key] for key in groups]
        if min(len(a),len(b)) < minimum:
            return [], "stratum_small"
        difference = sum(x for _,x in b)/len(b) - sum(x for _,x in a)/len(a)
        details.append(dict(label=label, rows=[[i for i,_ in group] for group in (a,b)],
                            difference=str(difference)))
    return details, ""


def evaluate(table, text, fresh, source, approved=False):
    if approved is not True:
        raise ValueError("approval")
    plan = prepare(table, text, fresh, source)
    lock = json.loads(text)
    rule = lock["rule"]
    groups = lock["groups"]
    rows = plan["accepted"]
    if "membership" in plan:
        rows,evidence = clusters.aggregate(plan)
    sizes = [sum(g == label for _,g,_ in rows) for label in groups] or [len(rows)]
    reasons = []
    if "pairing" in plan:
        sizes = [len(plan["pairing"]["complete"])]
        if plan["pairing"]["unresolved"]:
            reasons.append("unpaired")
    if groups and sorted({g for _,g,_ in rows}) != groups:
        reasons.append("groups")
    if min(sizes) < rule["minimum"]:
        reasons.append("small")
    if any(reason not in ("outside_date","outside_label") for reason in plan["excluded"].values()):
        reasons.append("incomplete")
    if plan["quality"]["ambiguous"]:
        reasons.append("scale")
    result = dict(plan_sha256=fingerprint(text), sample_sha256=fresh.digest, source=source,
                  status="inconclusive", reasons=reasons, sizes=sizes, excluded=plan["excluded"],
                  causal=False, interval=None, independence="unverified")
    if "pairing" in plan:
        result["pairing"] = paired.measure(plan,rule,reasons)
    elif "cluster" in rule:
        result["clusters"] = evidence
    if not reasons and rule["stratum"]:
        strata, problem = stratify(dict(plan,accepted=rows),fresh,rule["stratum"],groups,rule["minimum"])
        if problem:
            reasons.append(problem)
    if not reasons:
        # Preserve a standalone, replayable record of the raw row-weighted calculation.
        report = calculate({k:v for k,v in plan.items() if k not in ("membership","pairing")}, approved=True)
        metric = METRICS[plan["settings"]["method"]]
        observed = report["result"][metric]
        if "pairing" in result:
            observed = result["pairing"]["estimate"]
            result["decision_metric"] = "pairing.estimate"
            result["report_role"] = "row_summary_in_sorted_group_order"
        elif "cluster" in rule:
            result["equal_units"] = clusters.estimate(rows,groups)
            observed = result["equal_units"]["estimate"]
        gap = Fraction(observed) - number(rule["threshold"])
        met = gap > 0 if rule["direction"] == ">" else gap < 0
        if rule["stratum"]:
            overall = Fraction(observed)
            if "cluster" in rule:
                members = {c["rows"][0]:c["rows"] for c in evidence}
                for cell in strata:
                    cell["rows"] = [[members[i] for i in side] for side in cell["rows"]]
            result.update(strata=strata, reversal=all(
                overall * Fraction(cell["difference"]) < 0 for cell in strata))
        result.update(report=report, gap=str(gap), status="met" if met else "missed")
    if "design" in rule:
        assess(plan,rule,result)
    if "frame" in rule:
        result["coverage"] = coverage.assess(plan,lock,rows,result)
    if "study" in rule:
        result["study"] = assignment.assess(plan,fresh,lock,result)
    return result


def recheck(table, text, fresh, result):
    expected = evaluate(table, text, fresh, result["source"], approved=True)
    if encode(expected) != encode(result):
        raise ValueError("changed")
    return True
