"""Conditional Fisher randomization check for a fixed-size, completely randomized design."""
from fractions import Fraction
from itertools import combinations
from math import comb, lcm
from . import blocked

CHECKS = ("randomized", "prior", "independent_units", "consistent", "prespecified")
LIMIT = 20
MEMBER_LIMIT = 500


def required_checks(rule):
    return CHECKS + (("membership_fixed",) if rule.get("cluster") else ()) + (
        ("blocked",) if rule.get("stratum") else ())


def roster(table, settings, cluster="", stratum=""):
    """Read only the prespecified ID, optional source and group columns. Never import outcomes here."""
    key = settings["origin"]["identifier"]
    group = settings["group"]
    columns = [c for c in (key,cluster,stratum,group) if c]
    if (set(table.names)!=set(columns) or len(columns)!=len(set(columns))
            or len(table.rows)>(MEMBER_LIMIT if cluster else LIMIT)):
        raise ValueError("roster")
    return [list(entry) for entry in zip(*(table.column(name) for name in columns))]


def validate(table,settings,groups,rule,study):
    if (not groups or "scope" in settings or
            any(k in rule for k in ("frame","baseline","design"))):
        raise ValueError("trial_scope")
    if not isinstance(study,dict) or set(study)!={"checks","roster","challenge"}:
        raise ValueError("trial")
    cluster = rule.get("cluster")
    required = required_checks(rule)
    checks = study["checks"]
    if (not isinstance(checks,dict) or set(checks)!=set(required)
            or any(v is not None and type(v) is not bool for v in checks.values())):
        raise ValueError("trial")
    text = study["challenge"]
    if not isinstance(text,str) or not text.strip() or len(text)>300 or not text.isprintable():
        raise ValueError("challenge")
    entries = study["roster"]
    if entries is not None:
        if not isinstance(entries,list) or not 1<=len(entries)<=(MEMBER_LIMIT if cluster else LIMIT):
            raise ValueError("roster")
        seen = set(table.column(settings["origin"]["identifier"]))
        counts = dict.fromkeys(groups,0)
        prior = set(table.column(cluster)) if cluster else set()
        assignments = {}
        blocks = {}
        block_counts = {}
        width = 2 + bool(cluster) + bool(rule["stratum"])
        for pair in entries:
            if (type(pair) is not list or len(pair)!=width or any(
                    not isinstance(v,str) or not v or v!=v.strip() or not v.isprintable() or len(v)>120 for v in pair)):
                raise ValueError("roster")
            uid,g = pair[0],pair[-1]
            if uid in seen or g not in groups:
                raise ValueError("roster")
            seen.add(uid)
            unit = pair[1] if cluster else uid
            if unit in prior or assignments.get(unit,g)!=g:
                raise ValueError("roster")
            if rule["stratum"]:
                name = pair[-2]
                if blocks.setdefault(unit,name)!=name:
                    raise ValueError("blocks")
                if unit not in assignments:
                    block_counts.setdefault(name,dict.fromkeys(groups,0))[g] += 1
            if unit not in assignments:
                counts[g] += 1
                assignments[unit] = g
        if len(assignments)>LIMIT:
            raise ValueError("roster")
        if rule["stratum"] and (len(block_counts)<2 or any(
                min(cell.values())<rule["minimum"] for cell in block_counts.values())):
            raise ValueError("blocks")
        if min(counts.values())<rule["minimum"]:
            raise ValueError("roster")
    return study


def exact(rows,groups,tests):
    """Enumerate labelled allocations, retaining ties and both tails."""
    a,b = groups
    n = len(rows)
    k = sum(g==b for _,g,_ in rows)
    if n>LIMIT or not 0<k<n or any(g not in groups for _,g,_ in rows):
        raise ValueError("roster")
    scale = lcm(*(x.denominator for _,_,x in rows))
    integers = [int(x*scale) for _,_,x in rows]
    total = sum(integers)
    # Mean B minus mean A = (n * sum_B - k * total) / (scale * k * (n-k)).
    actual = n*sum(x for x,(_,g,_) in zip(integers,rows) if g==b)-k*total
    cutoff = abs(actual)
    count = sum(abs(n*sum(subset)-k*total)>=cutoff for subset in combinations(integers,k))
    possible = comb(n,k)
    p = Fraction(count,possible)
    return dict(null="no_assignment_effect_on_any_unit", statistic="absolute_mean_difference",
                difference=str(Fraction(actual,scale*k*(n-k))), extreme=count, assignments=possible,
                p=str(p), tests=tests, bonferroni=str(min(1,p*tests)))


def assess(plan,fresh,lock,result):
    rule = lock["rule"]
    study = rule["study"]
    cluster = rule.get("cluster")
    required = required_checks(rule)
    reasons = [key for key in required if study["checks"][key] is not True]
    diagnostic = dict(reasons=reasons, declarations_verified=False, causal=False)
    entries = study["roster"]
    if entries is None:
        reasons.append("no_roster")
    else:
        s = lock["settings"]
        expected = {row[0]:row[-1] for row in entries}
        if cluster:
            diagnostic["assignment_unit"] = cluster
            planned = {row[0]:row[1] for row in entries}
            observed = dict(zip(fresh.column(s["origin"]["identifier"]),fresh.column(cluster)))
            moved = sorted(uid for uid in observed.keys() & planned.keys() if observed[uid]!=planned[uid])
            if moved:
                reasons.append("moved")
                diagnostic["moved"] = moved
        record_ids = fresh.column(s["origin"]["identifier"])
        if rule["stratum"]:
            initial = {row[0]:row[-2] for row in entries}
            current = dict(zip(record_ids,fresh.column(rule["stratum"])))
            changed = sorted(uid for uid in initial.keys() & current.keys() if initial[uid]!=current[uid])
            if changed:
                reasons.append("reblocked")
                diagnostic["reblocked"] = changed
        actual = dict(zip(record_ids,fresh.column(s["group"])))
        for key,ids in [("missing",expected.keys()-actual.keys()),
                        ("unexpected",actual.keys()-expected.keys()),
                        ("switched",{i for i in expected.keys() & actual.keys() if expected[i]!=actual[i]})]:
            if ids:
                reasons.append(key)
                diagnostic[key] = sorted(ids)
    if result["reasons"] or plan["excluded"]:
        reasons.append("quality")
    if not reasons:
        rows = plan["accepted"]
        if cluster:
            # Permute intact sources. Repeating a reading cannot increase allocation count.
            rows = [(c["label"],c["group"],Fraction(c["mean"])) for c in result["clusters"]]
            diagnostic.update(unit_count=len(rows),record_count=len(plan["accepted"]))
        if rule["stratum"]:
            labels = ({row[1]:row[-2] for row in entries} if cluster else
                      {i:initial[uid] for i,uid in enumerate(record_ids,1)})
            diagnostic["test"] = blocked.exact(rows,labels,lock["groups"],rule["tests"])
        else:
            diagnostic["test"] = exact(rows,lock["groups"],rule["tests"])
        if cluster and not rule["stratum"]:
            diagnostic["test"]["statistic"] = "absolute_difference_of_equal_weight_cluster_means"
    return diagnostic
