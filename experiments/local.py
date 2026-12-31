"""Bounded exact arithmetic. No source from the UI is passed to eval or sympify."""
from fractions import Fraction
import re

import sympy as sp
from solver_core import _expression, SYMBOLS


def require(ok):
    if not ok:
        raise ValueError("invalid input")


def integer(n, low=-10**9, high=10**9):
    require(type(n) is int and low <= n <= high)
    return n


def rational(x):
    require(type(x) in (str, int, float) and re.fullmatch(r"-?\d{1,16}(?:[./]\d{1,12})?", str(x)))
    return Fraction(str(x))


def indices(xs, prime=False):
    require(isinstance(xs, list) and 1 <= len(xs) <= 40)
    for x in xs:
        integer(x, 2 if prime else 1, 10**6)
        if prime:
            require(sp.isprime(x))
    require(len(xs) == len(set(xs)))
    return xs


def points(coefficients, p):
    """Projective y² + a1 xy + a3 y = x³ + a2 x² + a4 x + a6 over F_p."""
    integer(p, 2, 2003)
    require(sp.isprime(p) and len(coefficients) in (2, 5))
    a1, a2, a3, a4, a6 = ([0, 0, 0] if len(coefficients) == 2 else []) + [
        integer(n) for n in coefficients]
    b2 = a1*a1 + 4*a2
    b4 = 2*a4 + a1*a3
    b6 = a3*a3 + 4*a6
    b8 = (b2*b6 - b4*b4)//4
    disc = -b2*b2*b8 - 8*b4**3 - 27*b6*b6 + 9*b2*b4*b6
    total = 1
    for x in range(p):
        rhs = x**3 + a2*x*x + a4*x + a6
        linear = a1*x+a3
        if p == 2:
            total += sum((y*y+linear*y-rhs) % p == 0 for y in range(2))
        else:
            symbol = pow(linear**2+4*rhs, (p-1)//2, p)
            total += 0 if symbol == p-1 else 1+symbol
    return {"points": total, "singular": disc % p == 0}


def factor_pattern(coefficients, p):
    """Degrees with multiplicity. Repeated factors do not give an unramified test."""
    integer(p, 2, 2003)
    require(sp.isprime(p) and 2 <= len(coefficients) <= 13)
    poly = sp.Poly.from_list([integer(c) for c in coefficients], sp.Symbol("x"), modulus=p)
    require(poly.degree() == len(coefficients)-1)
    factors = poly.factor_list()[1]
    return dict(degrees=sorted(int(f.degree()) for f, m in factors for _ in range(m)),
                repeated=any(m > 1 for _, m in factors),
                factors=[dict(coefficients=[int(x) % p for x in f.all_coeffs()],
                              multiplicity=int(m)) for f, m in factors])


def bound(source, n, k):
    """Allow exact arithmetic and half-integer powers. Reject unknown signs."""
    require(isinstance(source, str) and re.fullmatch(r"[nk0-9+*/^() -]{1,120}", source))
    expr = _expression(source)
    values = {SYMBOLS["n"]: integer(n, 1, 10**6)}
    if k is not None:
        values[SYMBOLS["k"]] = integer(k, 0, 100)
    for power in expr.atoms(sp.Pow):
        exponent = power.exp.subs(values)
        require(exponent.is_Rational and exponent.q <= 2 and abs(exponent) <= 100)
    result = expr.subs(values)
    require(not result.free_symbols and result.is_finite and result.is_nonnegative)
    return result


def extension_points(coefficients, q):
    """Count a Weierstrass model over F_{p^d} using a polynomial quotient."""
    from itertools import product
    from collections import Counter
    from sympy.polys.domains import ZZ
    from sympy.polys.galoistools import gf_irreducible_p

    integer(q, 4, 125)
    factors = sp.factorint(q)
    require(len(factors) == 1)
    p, d = next(iter(factors.items()))
    require(d > 1)
    base = points(coefficients, p)
    elements = list(product(range(p), repeat=d))
    # Coefficient vectors are in ascending order. Choose the first monic modulus.
    modulus = next(v for v in elements if v[0] and
                   gf_irreducible_p([1, *reversed(v)], p, ZZ))

    def constant(n):
        return (n % p,) + (0,)*(d-1)

    def add(*terms):
        return tuple(sum(terms_at_i) % p for terms_at_i in zip(*terms))

    def mul(a, b):
        v = [0]*(2*d-1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                v[i+j] += x*y
        for i in reversed(range(d, 2*d-1)):
            for j, c in enumerate(modulus):
                v[i-d+j] -= v[i]*c
        return tuple(x % p for x in v[:d])

    a1, a2, a3, a4, a6 = map(constant, ([0]*3 if len(coefficients) == 2 else []) + list(coefficients))
    squares = Counter(mul(y, y) for y in elements)
    total = 1
    for x in elements:
        linear = add(mul(a1, x), a3)
        rhs = add(mul(add(mul(add(x, a2), x), a4), x), a6)
        if p == 2:
            total += sum(add(mul(y, y), mul(linear, y)) == rhs for y in elements)
        else:
            total += squares[add(mul(linear, linear), mul(constant(4), rhs))]
    return dict(points=total, singular=base["singular"], characteristic=p, degree=d,
                modulus=[*modulus, 1])


def algebraic(raw):
    """Canonical a+b√d with square-free signed d. Scalars retain rational semantics."""
    if not isinstance(raw, list):
        return rational(raw), 0, 0
    require(len(raw) == 3 and all(type(x) in (str, int) for x in raw))
    a, b = map(rational, raw[:2])
    d = integer(raw[2], -10**6, 10**6)
    if not d or not b:
        return a, 0, 0
    squarefree = -1 if d < 0 else 1
    for p, e in sp.factorint(abs(d)).items():
        b *= int(p)**(e//2)
        squarefree *= int(p)**(e % 2)
    if squarefree == 1:
        return a+b, 0, 0
    return a, b, squarefree


def integrality(value):
    a, b, d = value
    if not b:
        return a.denominator == 1, {"rational": str(a)}
    trace, norm = 2*a, a*a-d*b*b
    return (trace.denominator == norm.denominator == 1,
            {"trace": str(trace), "norm": str(norm), "radicand": d})


def rank_witness(model, radius):
    """Nagell–Lutz: a nonintegral double rules out torsion on a short integral model."""
    from math import isqrt
    integer(radius, 1, 10000)
    require(isinstance(model, list) and len(model) == 2)
    a, b = map(integer, model)
    require(4*a**3+27*b*b != 0)
    result = dict(method="Nagell-Lutz", x_radius=radius, lower_bound=None)
    for x in range(-radius, radius+1):
        rhs = x**3+a*x+b
        if rhs <= 0:
            continue
        y = isqrt(rhs)
        if y*y != rhs:
            continue
        x2 = Fraction(3*x*x+a, 2*y)**2-2*x
        if x2.denominator != 1:
            result.update(point=[x,y], double_x=str(x2), lower_bound=1)
            break
    return result
