"""Conditional test under independent complete randomization within frozen blocks."""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb, lcm, prod


def exact(rows, labels, groups, tests):
    """Test the absolute weighted average of within-block differences.

    Each block gets weight n_block / N. Enumerate labelled assignments even
    when values coincide. Scale the weighted contributions to integers once.
    """
    from .assignment import LIMIT
    if not 0 < len(rows) <= LIMIT:
        raise ValueError("roster")
    cells = defaultdict(list)
    for uid,g,value in rows:
        if uid not in labels or g not in groups:
            raise ValueError("roster")
        cells[labels[uid]].append((g,value))
    if len(cells)<2:
        raise ValueError("blocks")
    total_n = len(rows)
    scale = lcm(*(v.denominator for _,_,v in rows))
    distributions, blocks, observed = [], [], []
    for name,cell in sorted(cells.items()):
        n = len(cell)
        k = sum(g==groups[1] for g,_ in cell)
        if not 0<k<n:
            raise ValueError("blocks")
        values = [int(x*scale) for _,x in cell]
        total = sum(values)
        sum_b = sum(x for x,(g,_) in zip(values,cell) if g==groups[1])
        denominator = scale*k*(n-k)
        difference = Fraction(n*sum_b-k*total,denominator)
        weight = Fraction(n,total_n)
        observed.append(weight*difference)
        blocks.append(dict(label=name,counts=[n-k,k],difference=str(difference),
                           weight=str(weight),assignments=comb(n,k)))
        distributions.append((values,k,total,weight/denominator))
    factor = lcm(*(w.denominator for _,_,_,w in distributions))
    possibilities = []
    for values,k,total,w in distributions:
        multiple = int(w*factor)
        possibilities.append([multiple*(len(values)*sum(subset)-k*total)
                              for subset in combinations(values,k)])
    score = sum(observed)
    threshold = abs(score*factor)
    count = sum(abs(sum(draw))>=threshold for draw in product(*possibilities))
    possible = prod(b["assignments"] for b in blocks)
    p = Fraction(count,possible)
    return dict(null="no_assignment_effect_on_any_unit",statistic="absolute_block_weighted_difference",
                blocks=blocks,difference=str(score),extreme=count,assignments=possible,p=str(p),
                tests=tests,bonferroni=str(min(1,p*tests)))
