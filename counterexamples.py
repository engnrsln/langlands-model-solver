"""Finite exact checks for user-supplied arithmetic claims."""
import ast
from typing import NamedTuple, Optional
from fractions import Fraction
from math import isqrt
import operator
import re

OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
       ast.Mult: operator.mul, ast.Div: operator.truediv}
RELATIONS = {"=": operator.eq, "==": operator.eq, "!=": operator.ne,
             "<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}


def arithmetic(source):
    """Validate the entire expression before testing even an empty domain."""
    try:
        tree = ast.parse(source.strip().replace("^", "**"), mode="eval")
    except SyntaxError as exc:
        raise ValueError("Invalid arithmetic expression") from exc
    if sum(1 for _ in ast.walk(tree)) > 48:
        raise ValueError("Expression too large")

    def build(node, inside_power=False):
        if isinstance(node, ast.Name) and node.id == "n":
            return lambda n: n
        if isinstance(node, ast.Constant) and type(node.value) is int and node.value <= 10**6:
            value = Fraction(node.value)
            return lambda n: value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            child = build(node.operand, inside_power)
            return lambda n: -child(n)
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Pow):
                if (inside_power or not isinstance(node.right, ast.Constant)
                        or type(node.right.value) is not int or not 1 <= node.right.value <= 12):
                    raise ValueError("Use a single power with integer exponent 1–12")
                base = build(node.left, True)
                return lambda n: base(n) ** node.right.value
            op = OPS.get(type(node.op))
            if op:
                left = build(node.left, inside_power)
                right = build(node.right, inside_power)
                return lambda n: op(left(n), right(n))
        raise ValueError("Use n, integers up to 1000000, parentheses and + - * / ^")

    return build(tree.body)


class Scan(NamedTuple):
    report: str
    checked: int
    skipped: int
    witness: Optional[tuple[int, Fraction, Fraction]]


def search(claim, start, end, primes=False):
    return scan(claim, start, end, primes).report


def scan(claim, start, end, primes=False):
    if (type(start) is not int or type(end) is not int or type(primes) is not bool
            or not 1 <= start <= end <= 10**6 or end - start >= 5000):
        raise ValueError("Choose up to 5000 consecutive values between 1 and 1000000")
    if not isinstance(claim, str) or len(claim) > 160 or not re.fullmatch(r"[0-9n +*/()^<>=!-]+", claim):
        raise ValueError("Expected one arithmetic comparison in n")
    parts = re.split(r"(<=|>=|==|!=|<|>|=)", claim)
    if len(parts) != 3:
        raise ValueError("Use exactly one comparison")
    left, relation, right = parts
    lhs, rhs = arithmetic(left), arithmetic(right)
    domain = "primes" if primes else "integers"
    lines = ["## Local exact check", f"Claim: `{claim}`",
             f"Domain: {domain}, {start} ≤ n ≤ {end} (inclusive, ascending)"]
    witness = None
    checked = skipped = 0
    for n in range(start, end + 1):
        if primes and (n < 2 or any(n % d == 0 for d in range(2, isqrt(n) + 1))):
            continue
        try:
            a, b = lhs(Fraction(n)), rhs(Fraction(n))
        except ZeroDivisionError:
            if not skipped:
                lines.append(f"First undefined point: n={n} (division by zero)")
            skipped += 1
            continue
        checked += 1
        if not RELATIONS[relation](a, b):
            witness = (n, a, b)
            lines.append(f"Counterexample: n={n}, left={a}, right={b}")
            break
    else:
        lines.append("No counterexample among defined points. No general proof."
                     if checked else "Inconclusive: no defined points tested.")
    lines.append(f"Defined points checked: {checked}. Undefined points skipped: {skipped}.")
    return Scan("\n\n".join(lines), checked, skipped, witness)


def minimum_witness(claim, radius=10):
    """Find a minimum-L1 integer witness for an x/y claim with explicit sign premises."""
    from itertools import product
    from lean_claims import literal, split_claim, theorem
    if type(radius) is not int or not 1 <= radius <= 25:
        raise ValueError("Expected a radius from 1 to 25")
    theorem(claim)  # Same restricted grammar and denominator constraints as the Lean translation.
    conditions, body = split_claim(claim)
    names = sorted(set(re.findall(r"\b[nxy]\b", body)))
    if not names or "n" in names:
        raise ValueError("Expected x or y")
    left, relation, right = re.split(r"(<=|>=|==|!=|<|>|=)",body)
    signs = {"≠":operator.ne, "≥":operator.ge, "≤":operator.le, ">":operator.gt, "<":operator.lt}

    def compile_side(expr):
        source = expr.strip().replace("^","**")

        def visit(node):
            if isinstance(node,ast.Constant):
                value = literal(node,source)
                return lambda point: value
            if isinstance(node,ast.Name):
                return lambda point: point[node.id]
            if isinstance(node,ast.UnaryOp):
                arg = visit(node.operand)
                return lambda point: -arg(point)
            lhs = visit(node.left)
            if isinstance(node.op,ast.Pow):
                return lambda point: lhs(point)**node.right.value
            rhs = visit(node.right)
            op = OPS[type(node.op)]
            return lambda point: op(lhs(point),rhs(point))
        return visit(ast.parse(source,mode="eval").body)

    lhs, rhs = compile_side(left), compile_side(right)
    grid = product(range(-radius,radius+1),repeat=len(names))
    result = dict(claim=claim, radius=radius, conditions=conditions, order="L1, lexicographic",
                  checked=0, excluded=0, witness=None)
    for values in sorted(grid,key=lambda v:(sum(map(abs,v)),v)):
        point = dict(zip(names,values))
        if not all(signs[sign](point[k],0) for k,sign in conditions.items()):
            result["excluded"] += 1
            continue
        exact = {k:Fraction(v) for k,v in point.items()}
        a,b = lhs(exact),rhs(exact)
        result["checked"] += 1
        if not RELATIONS[relation](a,b):
            result["witness"] = dict(point=point,left=str(a),right=str(b),size=sum(map(abs,values)))
            break
    return result
