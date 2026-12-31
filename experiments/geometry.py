"""Exhaustive prime-field counts of small affine or projective hypersurfaces."""
import json
from itertools import product
from math import prod

import sympy as sp

from .local import integer, require


def hypersurface(text):
    prefix, _, body = text.partition(":")
    if prefix not in ("FpAffine", "FpProjective"):
        return None
    require(len(body) <= 2500 and body.count("[") <= 25 and "{" not in body)
    terms = json.loads(body)
    require(isinstance(terms, list) and 1 <= len(terms) <= 24)
    size = degree = None
    for term in terms:
        require(isinstance(term, list) and 2 <= len(term) <= 5)
        require(integer(term[0]) != 0)
        total = sum(integer(i, 0, 12) for i in term[1:])
        if size is None:
            size, degree = len(term), total
        require(size == len(term))
        if prefix == "FpProjective":
            require(total == degree)
    return prefix, terms


def count(surface, p, budget):
    """Return None outside the enumeration budget. Normalize first nonzero coordinate."""
    prefix, terms = surface
    n = len(terms[0])-1
    projective = prefix == "FpProjective"
    size = (p**n-1)//(p-1) if projective else p**n
    cost = size*len(terms)
    if not sp.isprime(p) or p > 2003 or cost > budget:
        return None, budget
    starts = [(0,)*i+(1,) for i in range(n)] if projective else [()]
    total = 0
    for start in starts:
        for rest in product(range(p), repeat=n-len(start)):
            x = start+rest
            value = sum(t[0]*prod(pow(a, b, p) for a, b in zip(x, t[1:])) for t in terms)
            total += value % p == 0
    return dict(method="local", geometry=prefix, tested=size, points=total), budget-cost
