"""Conservative intervals for preplanned independent random samples only."""
from decimal import Context, Decimal, localcontext
from fractions import Fraction
from math import isqrt


def design_for(report, minimum, *, random_sample, independent, fixed_sizes,
               population, sizes, lower="", upper="", paired=False):
    from . import number
    if not (random_sample is True and independent is True and fixed_sizes is True):
        raise ValueError("sampling")
    if not isinstance(population, str) or not population.strip() or not population.isprintable() or len(population)>300:
        raise ValueError("population")
    method = report["settings"]["method"]
    if (type(sizes) is not list or len(sizes) != (2 if method == "compare" and not paired else 1)
            or any(type(n) is not int or n < minimum for n in sizes) or sum(sizes)>(25000 if paired else 50000)):
        raise ValueError("sizes")
    if method == "median":
        if lower != "" or upper != "":
            raise ValueError("bounds")
    else:
        if any(not isinstance(v,str) or number(v) is None for v in (lower,upper)):
            raise ValueError("bounds")
        if number(lower) >= number(upper):
            raise ValueError("bounds")
    return dict(random_sample=True, independent=True, fixed_sizes=True,
                population=population, sizes=sizes, lower=lower, upper=upper)


def median_rank(n, tests):
    """Largest k with 2 P(Bin(n, 1/2) < k) <= 0.05 / tests, using integers."""
    limit = (1 << n) // (40 * tests)
    tail, term, k = 0, 1, 0
    while tail + term <= limit:
        tail += term
        term = term * (n-k) // (k+1)
        k += 1
    return k


def multiplier(sizes, tests):
    """Outward bound for sqrt(log(40m) * sum(1/n_i) / 2)."""
    # Correctly rounded ln followed by one step upward. Keep later operations exact.
    with localcontext(Context(prec=40)):
        log_upper = Fraction(Decimal(40*tests).ln().next_plus())
    scale = 10**15
    square = log_upper * sum(Fraction(1,n) for n in sizes) * scale**2 / 2
    return Fraction(isqrt(int(square))+1, scale)


def assess(plan, rule, result):
    """Never overwrite the descriptive status or use observed extrema as support."""
    from . import number
    design = rule["design"]
    m = rule["tests"]
    result["interval_reason"] = None
    if result["reasons"]:
        result["interval_reason"] = "ineligible"
        return
    if result["sizes"] != design["sizes"]:
        result["interval_reason"] = "size_mismatch"
        return
    method = plan["settings"]["method"]
    values = [x for _,_,x in plan["accepted"]]
    info = dict(family_alpha="1/20", alpha=str(Fraction(1,20*m)), checks=m,
                adjustment="bonferroni", conditional=True)
    if method == "median":
        k = median_rank(len(values),m)
        if not k:
            result["interval_reason"] = "few_ranks"
            return
        ordered = sorted(values)
        lo,hi = ordered[k-1], ordered[-k]
        info.update(method="binomial_order_statistics", ranks=[k,len(values)-k+1])
    else:
        a,b = number(design["lower"]),number(design["upper"])
        outside = [i for i,_,x in plan["accepted"] if not a<=x<=b]
        if outside:
            result.update(interval_reason="outside_support", outside_support=outside)
            return
        radius = (b-a)*multiplier(result["sizes"],m)
        metric = "difference" if method == "compare" else "mean"
        if "pairing" in result:
            # D = after - before has support [a-b,b-a]. Only pairs are independent.
            radius *= 2
            estimate = Fraction(result["pairing"]["estimate"])
            info.update(sampling_unit=rule["cluster"],paired=True)
        elif "cluster" in rule:
            estimate = Fraction(result["equal_units"]["estimate"])
            info["sampling_unit"] = rule["cluster"]
        else:
            estimate = Fraction(result["report"]["result"][metric])
        left,right = (a-b,b-a) if method == "compare" else (a,b)
        lo,hi = max(left,estimate-radius),min(right,estimate+radius)
        info.update(method="hoeffding", radius=str(radius), full_support=(lo,hi)==(left,right))
    threshold = number(rule["threshold"])
    relation = "above" if lo > threshold else "below" if hi < threshold else "includes"
    result["interval"] = dict(info, lower=str(lo), upper=str(hi), relative_to_threshold=relation)
