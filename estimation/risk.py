"""Conditional scenario risk and reproducible common-shock simulations."""
from collections import defaultdict
from math import isclose, fsum
from random import Random

from .measurement import valid, probability, amount, count


def weights(values):
    valid(isclose(fsum(map(probability, values)), 1, rel_tol=0, abs_tol=1e-10),
          "Olasılıkların toplamı 1 olmalı.")


def risk(scenarios, threshold):
    """Input rows (probability, loss). Merge identical losses before taking modes."""
    amount(threshold)
    weights([p for p, x in scenarios])
    mass = defaultdict(float)
    for p, x in scenarios:
        amount(x)
        if p:
            mass[x] += p
    top = max(mass.values())
    return dict(expected=fsum(x*p for x, p in mass.items()),
                modes=sorted(x for x, p in mass.items() if isclose(p, top)),
                worst=max(mass), best=min(mass),
                exceed=fsum(p for x, p in mass.items() if x > threshold))


def simulate(weather, groups, threshold, trials=10000, seed=42):
    """Weather rows (weight, hazard, detection). Groups contain individual
    susceptibilities plus two equally probable shared resilience factors.
    Conditional on both shocks, individual outcomes are independent.
    """
    valid(0 < count(trials) <= 100000 and 0 < len(weather) <= 100)
    amount(threshold)
    weights([p for p, hazard, visible in weather])
    peak = max(amount(h) for _, h, _ in weather)
    for _, _, visible in weather:
        probability(visible)
    valid(groups and trials*sum(len(units) for units, factors in groups) <= 12000000,
          "Benzetim için daha az birim veya tekrar seç.")
    for units, factors in groups:
        valid(units and len(factors) == 2)
        probability(max(map(probability, units))*peak*max(map(amount, factors)))
    rng = Random(seed)
    losses, detections = [], []
    for _, hazard, rate in rng.choices(weather, weights=[r[0] for r in weather], k=trials):
        total = visible = 0
        for units, factors in groups:
            factor = hazard*rng.choice(factors)
            for p in units:
                if rng.random() < p*factor:
                    total += 1
                    visible += rng.random() < rate
        losses.append(total)
        detections.append(visible)
    losses.sort()
    return dict(expected=sum(losses)/trials, visible=sum(detections)/trials,
                median=losses[(trials-1)//2], interval=[losses[(trials-1)//20], losses[(trials-1)*19//20]],
                exceed=sum(x > threshold for x in losses)/trials, trials=trials, seed=seed)


def damage(features, coefficients):
    """User-specified linear scenario, including an optional depth × duration term."""
    valid(features.keys() == coefficients.keys() and len(features) > 0)
    return fsum(amount(x)*amount(coefficients[k]) for k, x in features.items())
