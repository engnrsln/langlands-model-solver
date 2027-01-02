"""Exact sensitivity of a daily least-squares trend to unobserved dates."""
from fractions import Fraction
from datetime import timedelta


def validate(plan, bounds, number):
    if (plan["settings"]["method"] != "trend" or type(bounds) is not list
            or len(bounds) != 2 or not all(isinstance(v, str) for v in bounds)):
        raise ValueError("daily_bounds")
    low, high = map(number, bounds)
    if low is None or high is None or low > high:
        raise ValueError("daily_bounds")
    if any(not low <= y <= high for _, _, y in plan["accepted"]):
        raise ValueError("daily_support")
    plan["settings"]["daily_bounds"] = list(bounds)
    plan["version"] = "table-v7"


def sensitivity(plan, days, rows):
    low, high = (Fraction(v.replace(",", ".")) for v in plan["settings"]["daily_bounds"])
    span = days[-1]
    # Centered weights 2*d - span for d = 0,...,span. Their positive sum
    # is floor((span+1)^2/4). Subtract observed weights without expanding gaps.
    n = span + 1
    positive = n*n//4
    negative = -positive
    fixed = Fraction(0)
    priority = None
    for i, (d, row) in enumerate(zip(days, rows)):
        weight = 2*d - span
        fixed += weight * row[2]
        positive -= max(weight, 0)
        negative -= min(weight, 0)
        if i and d-days[i-1] > 1:
            # The largest absolute leverage within a gap is at an endpoint.
            for offset in (days[i-1]+1, d-1):
                candidate = (abs(2*offset-span), -offset)
                if priority is None or candidate > priority:
                    priority = candidate
    denominator = n*(n*n-1)//6
    lower = (fixed + negative*high + positive*low)/denominator
    upper = (fixed + negative*low + positive*high)/denominator
    result = dict(missing=n-len(days), lower=str(lower), upper=str(upper),
                  fixed=str(fixed), weights=[negative, positive], denominator=denominator)
    if priority and priority[0] and low < high:
        first = rows[0][0]
        result.update(priority=str(first + timedelta(days=-priority[1])),
                      reduction=str(priority[0]*(high-low)/denominator))
    return result


