"""Conditional Fisher randomization check for a fixed-size, completely randomized design."""
from fractions import Fraction
from itertools import combinations
from math import comb, lcm

CHECKS = ("randomized", "prior", "independent_units", "consistent", "prespecified")
LIMIT = 20


def roster(table, settings):
    """Read only the two assignment columns. Never import outcomes here."""
    key = settings["origin"]["identifier"]
    group = settings["group"]
    if set(table.names) != {key,group} or len(table.rows)>LIMIT:
        raise ValueError("roster")
    return [list(entry) for entry in zip(table.column(key),table.column(group))]


def validate(table,settings,groups,rule,study):
    if (not groups or "scope" in settings or rule["stratum"] or
            any(k in rule for k in ("frame","cluster","design"))):
        raise ValueError("trial_scope")
    if not isinstance(study,dict) or set(study)!={"checks","roster","challenge"}:
        raise ValueError("trial")
    checks = study["checks"]
    if (not isinstance(checks,dict) or set(checks)!=set(CHECKS)
            or any(v is not None and type(v) is not bool for v in checks.values())):
        raise ValueError("trial")
    text = study["challenge"]
    if not isinstance(text,str) or not text.strip() or len(text)>300 or not text.isprintable():
        raise ValueError("challenge")
    entries = study["roster"]
    if entries is not None:
        if not isinstance(entries,list) or not 1<=len(entries)<=LIMIT:
            raise ValueError("roster")
        seen = set(table.column(settings["origin"]["identifier"]))
        counts = dict.fromkeys(groups,0)
        for pair in entries:
            if (type(pair) is not list or len(pair)!=2 or any(
                    not isinstance(v,str) or not v or v!=v.strip() or not v.isprintable() or len(v)>120 for v in pair)):
                raise ValueError("roster")
            uid,g = pair
            if uid in seen or g not in groups:
                raise ValueError("roster")
            seen.add(uid)
            counts[g] += 1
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
    reasons = [key for key in CHECKS if study["checks"][key] is not True]
    diagnostic = dict(reasons=reasons, declarations_verified=False, causal=False)
    entries = study["roster"]
    if entries is None:
        reasons.append("no_roster")
    else:
        s = lock["settings"]
        expected = dict(entries)
        actual = dict(zip(fresh.column(s["origin"]["identifier"]),fresh.column(s["group"])))
        for key,ids in [("missing",expected.keys()-actual.keys()),
                        ("unexpected",actual.keys()-expected.keys()),
                        ("switched",{i for i in expected.keys() & actual.keys() if expected[i]!=actual[i]})]:
            if ids:
                reasons.append(key)
                diagnostic[key] = sorted(ids)
    if result["reasons"] or plan["excluded"]:
        reasons.append("quality")
    if not reasons:
        diagnostic["test"] = exact(plan["accepted"],lock["groups"],rule["tests"])
    return diagnostic
