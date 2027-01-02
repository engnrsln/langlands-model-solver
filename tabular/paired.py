"""Compare two preselected phases on the same sources in a fresh sample."""
from fractions import Fraction
from statistics import mean

from . import clusters, number


def index(table, fresh, lock, plan):
    rule = lock["rule"]
    column = rule["cluster"]
    names = clusters.labels(fresh,column)
    if set(names).intersection(clusters.labels(table,column)):
        raise ValueError("cluster_overlap")
    phases = fresh.column(lock["settings"]["group"])
    before = rule["baseline"]
    after = next(g for g in lock["groups"] if g != before)
    cells = {}
    for i,(source,phase) in enumerate(zip(names,phases),1):
        if plan["excluded"].get(str(i)) in ("outside_date","outside_label"):
            continue
        entry = cells.setdefault(source,dict(source=source,before=[],after=[],unknown=[]))
        key = "before" if phase==before else "after" if phase==after else "unknown"
        entry[key].append(i)
    valid = {i for i,_,_ in plan["accepted"]}
    complete, unresolved = [], []
    for entry in cells.values():
        a,b = entry["before"],entry["after"]
        if len(a)==len(b)==1 and not entry["unknown"] and a[0] in valid and b[0] in valid:
            complete.append(dict(source=entry["source"],before=a[0],after=b[0]))
        else:
            unresolved.append(entry)
    return dict(baseline=before, followup=after, complete=complete, unresolved=unresolved)


def measure(plan, rule, reasons):
    """Only run after approval. Never drop a partial pair to form a decision."""
    pairs = plan["pairing"]
    values = {i:x for i,_,x in plan["accepted"]}
    records = []
    for row in pairs["complete"]:
        change = values[row["after"]] - values[row["before"]]
        records.append(dict(row,change=str(change)))
    details = dict(pairs,complete=records)
    if records and not reasons:
        details["estimate"] = str(mean(Fraction(row["change"]) for row in records))
    if "design" in rule and pairs["unresolved"] and set(reasons) <= {"unpaired","small","groups"}:
        bounds = missing_bounds(details,values,rule["design"])
        if bounds:
            details["missing_bounds"] = bounds
    return details


def missing_bounds(details,values,design):
    """Worst-case sample averages for missing phases, conditional on known support."""
    n, = design["sizes"]
    unresolved = details["unresolved"]
    if n != len(details["complete"])+len(unresolved):
        return None
    a,b = number(design["lower"]),number(design["upper"])
    if any(not a<=x<=b for x in values.values()):
        return None
    low = high = sum((Fraction(p["change"]) for p in details["complete"]),Fraction())
    for row in unresolved:
        if row["unknown"] or len(row["before"])>1 or len(row["after"])>1:
            return None
        def limits(phase):
            indices = row[phase]
            if not indices:
                return a,b
            x = values.get(indices[0])
            return None if x is None else (x,x)
        before,after = limits("before"),limits("after")
        if not before or not after:
            return None
        low += after[0]-before[1]
        high += after[1]-before[0]
    return dict(lower=str(low/n),upper=str(high/n),kind="missing_phase_sensitivity")
