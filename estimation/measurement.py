"""Present counts, stock reconciliation and sampling under explicit assumptions."""
from math import isfinite, sqrt
from statistics import mean, variance


def valid(condition, message="Girdilerin aralığını ve biçimini kontrol et."):
    if not condition:
        raise ValueError(message)


def amount(x):
    valid(type(x) in (float, int) and 0 <= x <= 10**15 and isfinite(x))
    return x


def count(x):
    valid(type(x) is int)
    return amount(x)


def probability(p):
    valid(amount(p) <= 1, "Olasılık 0 ile 1 arasında olmalı.")
    return p


def census(seen, checks):
    """Coverage, uniqueness, class, stability and absence of hidden objects."""
    count(seen)
    valid(len(checks) == 5 and all(x is None or type(x) is bool for x in checks))
    complete = all(checks)
    return dict(observed=seen, estimate=seen if complete else None,
                interval=[seen, seen] if complete else None,
                unresolved=[i for i, ok in enumerate(checks) if not ok])


def balance(initial, remaining, recovered, lost, removed, additions=0):
    """One cohort, mutually exclusive destinations. A residual has no known cause."""
    available = amount(initial) + amount(additions)
    accounted = sum(map(amount, (remaining, recovered, lost, removed)))
    return dict(available=available, accounted=accounted, residual=available-accounted)


def visibility(seen, rate, low, high):
    count(seen)
    valid(0 < probability(low) <= probability(rate) <= probability(high),
          "Görünürlük için 0 < alt sınır ≤ oran ≤ üst sınır ≤ 1 olmalı.")
    return dict(estimate=seen/rate, interval=[seen/high, seen/low], rate=rate)


def sample(groups):
    """Independent simple random samples without replacement within strata.

    Range is a two-standard-error approximation, not a coverage guarantee.
    Rank the expected variance reduction per unit cost of one extra observation.
    """
    valid(bool(groups))
    total = measured = var = 0
    priority = {}
    unknown = False
    for name, group in groups.items():
        size, values = count(group["size"]), group["values"]
        n = len(values)
        valid(0 < n <= size, "Her grupta örnek sayısı bir ile grup büyüklüğü arasında olmalı.")
        cost = amount(group.get("cost", 1))
        valid(cost > 0)
        measured += sum(map(amount, values))
        total += size * mean(values)
        if n == size:
            continue
        if n < 2:
            unknown = True
            priority[name] = None
            continue
        scale = size**2 * variance(values)
        var += scale * (size-n)/(size*n)
        priority[name] = scale/(n*(n+1)*cost)
    radius = 2*sqrt(var)
    target = max(priority, key=lambda key: (priority[key] is None, priority[key] or 0), default=None)
    return dict(estimate=total, interval=None if unknown else [max(measured, total-radius), total+radius],
                priority=priority, next_group=target)
