"""Finite-population bounds for nonresponse, without a random sampling assumption."""
from fractions import Fraction

from . import number
from .paired import missing_bounds


def validate(frame, groups, rule):
    keys = {"population", "sizes", "lower", "upper", "subset"}
    if not isinstance(frame,dict) or set(frame)!=keys or frame["subset"] is not True:
        raise ValueError("frame")
    name = frame["population"]
    if not isinstance(name,str) or not name.strip() or len(name)>300 or not name.isprintable():
        raise ValueError("population")
    sizes = frame["sizes"]
    count = 2 if groups and "baseline" not in rule else 1
    if (type(sizes) is not list or len(sizes)!=count
            or any(type(n) is not int or not rule["minimum"]<=n<=10**12 for n in sizes)):
        raise ValueError("frame_sizes")
    lo,hi = frame["lower"],frame["upper"]
    if (any(not isinstance(v,str) or number(v) is None for v in (lo,hi)) or number(lo)>=number(hi)):
        raise ValueError("bounds")
    return frame


def limits(values, total, a, b, median):
    """Place every absent observation at one endpoint. Never expand the target frame."""
    missing = total-len(values)
    if median:
        sample = sorted(values)
        def rank(i, lower):
            if lower:
                return a if i<missing else sample[i-missing]
            return sample[i] if i<len(sample) else b
        return tuple((rank((total-1)//2,side)+rank(total//2,side))/2 for side in (True,False))
    subtotal = sum(values,Fraction())
    return (subtotal+missing*a)/total,(subtotal+missing*b)/total


def assess(plan,lock,rows,result):
    """Return bounds and a separate threshold assessment, never overwrite the observed decision."""
    rule = lock["rule"]
    frame = rule["frame"]
    sizes = frame["sizes"]
    a,b = number(frame["lower"]),number(frame["upper"])
    outside = [i for i,_,v in plan["accepted"] if not a<=v<=b]
    if outside:
        return dict(reason="outside_support",rows=outside)
    if set(result["reasons"]) - {"small","groups","unpaired"}:
        return dict(reason="quality")
    if not rows:
        return dict(reason="empty")
    parts = []
    if "pairing" in result:
        pairs = result["pairing"]
        n, = sizes
        seen = len(pairs["complete"])+len(pairs["unresolved"])
        if seen>n:
            return dict(reason="overflow")
        values = {i:v for i,_,v in rows}
        known = missing_bounds(pairs,values,dict(frame,sizes=[seen]))
        if not known:
            return dict(reason="ambiguous_pairs")
        absent = n-seen
        lo = (seen*Fraction(known["lower"])+absent*(a-b))/n
        hi = (seen*Fraction(known["upper"])+absent*(b-a))/n
        parts.append(dict(group="",total=n,observed=seen,missing=absent,partial=len(pairs["unresolved"])))
    else:
        labels = lock["groups"] or [""]
        if any(group not in labels for _,group,_ in rows):
            return dict(reason="unexpected_group")
        ranges = []
        for group,n in zip(labels,sizes):
            values = [x for _,g,x in rows if g==group]
            if len(values)>n:
                return dict(reason="overflow")
            bounds = limits(values,n,a,b,plan["settings"]["method"]=="median")
            ranges.append(bounds)
            parts.append(dict(group=group,total=n,observed=len(values),missing=n-len(values),
                              lower=str(bounds[0]),upper=str(bounds[1])))
        lo,hi = ranges[0]
        if len(ranges)==2:
            lo,hi = ranges[1][0]-hi,ranges[1][1]-lo
    threshold = number(rule["threshold"])
    if rule["direction"]==">":
        always,never = lo>threshold,hi<=threshold
    else:
        always,never = hi<threshold,lo>=threshold
    status = "always" if always else "never" if never else "depends"
    report = dict(kind="finite_population_sensitivity",parts=parts,lower=str(lo),upper=str(hi),
                  condition=status,threshold=rule["threshold"],direction=rule["direction"])
    if status=="depends" and plan["settings"]["method"]=="mean":
        # Solve the frozen condition for the average of the absent units.
        report["missing_mean_threshold"] = str((threshold*sizes[0]-sum(values,Fraction()))/parts[0]["missing"])
    if len(parts)==2 and lo<hi:
        # One additional reading removes (b-a)/N_g of uncertainty for a mean.
        candidates = [p for p in parts if p["missing"]]
        best = min(candidates,key=lambda p:p["total"])
        report.update(next_group=best["group"],width_reduction=str((b-a)/best["total"]))
    return report
