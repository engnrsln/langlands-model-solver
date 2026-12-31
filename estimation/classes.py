"""Conditional labels and a bias-corrected Chao1 richness estimate."""
from math import fsum
from .risk import weights
from .measurement import valid, probability, count


def classify(prior, likelihood):
    valid(prior.keys() == likelihood.keys())
    weights(prior.values())
    products = {k: p*probability(likelihood[k]) for k, p in prior.items()}
    total = fsum(products.values())
    valid(total > 0, "Gözlem verilen sınıflarla tutarsız.")
    return {k: p/total for k, p in products.items()}


def richness(abundances):
    valid(abundances and all(count(x) > 0 for x in abundances))
    n = sum(abundances)
    single, double = abundances.count(1), abundances.count(2)
    unseen = (n-1)/n * single*(single-1)/(2*(double+1))
    return dict(observed=len(abundances), unseen=unseen, estimate=len(abundances)+unseen,
                singletons=single, doubletons=double)
