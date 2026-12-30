"""Translate a bounded integer or rational expression into a fixed Lean theorem template."""
import ast
from fractions import Fraction
import re

RELATIONS = {"=": "=", "==": "=", "!=": "≠", "<": "<", ">": ">", "<=": "≤", ">=": "≥"}
OPS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/"}


def domain(claim):
    return "Rat" if "/" in claim or "." in claim else "Int"


def literal(node, source):
    # Read decimal digits from the original token, never from Python's rounded float.
    token = ast.get_source_segment(source, node)
    if not token or not re.fullmatch(r"[0-9]+(?:[.][0-9]{1,12})?", token):
        raise ValueError("Use integer or decimal literals with at most 12 decimal places")
    value = Fraction(token)
    if value > 10**10:
        raise ValueError("Literal too large")
    return value


def theorem(claim):
    if not isinstance(claim, str) or len(claim) > 160 or not re.fullmatch(r"[0-9nxy +*/.()^<>=!-]+", claim):
        raise ValueError("Use numbers, n, x, y and + - * / ^ with one comparison")
    parts = re.split(r"(<=|>=|==|!=|<|>|=)", claim)
    if len(parts) != 3:
        raise ValueError("Expected one comparison")
    variables = set()
    scalar = domain(claim)

    def emit(node, source, powered=False):
        if isinstance(node, ast.Name) and node.id in ("x", "y", "n"):
            variables.add(node.id)
            return node.id
        if isinstance(node, ast.Constant):
            value = literal(node, source)
            if value.denominator == 1:
                return f"({value.numerator} : {scalar})"
            return f"(({value.numerator} : Rat) / ({value.denominator} : Rat))"
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return f"(-{emit(node.operand, source, powered)})"
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Pow):
                exponent = node.right
                if (powered or not isinstance(exponent, ast.Constant) or type(exponent.value) is not int
                        or not 1 <= exponent.value <= 8):
                    raise ValueError("Use non-nested powers with exponents 1–8")
                return f"({emit(node.left, source, True)} ^ {exponent.value})"
            if isinstance(node.op, ast.Div):
                denominator = node.right
                if isinstance(denominator, ast.UnaryOp) and isinstance(denominator.op, ast.USub):
                    denominator = denominator.operand
                if not isinstance(denominator, ast.Constant) or not literal(denominator, source):
                    raise ValueError("Division requires a nonzero numeric literal as denominator")
            op = OPS.get(type(node.op))
            if op:
                return f"({emit(node.left, source, powered)} {op} {emit(node.right, source, powered)})"
        raise ValueError("Unsupported arithmetic expression")

    def side(expr):
        try:
            source = expr.strip().replace("^", "**")
            tree = ast.parse(source, mode="eval")
        except SyntaxError as exc:
            raise ValueError("Invalid arithmetic syntax") from exc
        if sum(1 for _ in ast.walk(tree)) > 48:
            raise ValueError("Expression too large")
        return emit(tree.body, source)

    lhs, rhs = side(parts[0]), side(parts[2])
    relation = RELATIONS[parts[1]]
    if variables and relation != "=":
        raise ValueError("Variables are supported only for polynomial identities")
    binders = f" ({' '.join(sorted(variables))} : {scalar})" if variables else ""
    tactic = "ring1" if variables else "norm_num"
    return ("import Mathlib.Tactic.NormNum\nimport Mathlib.Tactic.Ring.Basic\n"
            "set_option maxHeartbeats 400000\n"
            f"theorem solverClaim{binders} : {lhs} {relation} {rhs} := by {tactic}\n"
            "#print axioms solverClaim\n")
