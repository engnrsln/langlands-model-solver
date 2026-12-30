"""Translate a bounded integer expression into a fixed Lean theorem template."""
import ast
import re

RELATIONS = {"=": "=", "==": "=", "!=": "≠", "<": "<", ">": ">", "<=": "≤", ">=": "≥"}
OPS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}


def theorem(claim):
    if not isinstance(claim, str) or len(claim) > 160 or not re.fullmatch(r"[0-9nxy +*()^<>=!-]+", claim):
        raise ValueError("Use integers, n, x, y and + - * ^ with one comparison")
    parts = re.split(r"(<=|>=|==|!=|<|>|=)", claim)
    if len(parts) != 3:
        raise ValueError("Expected one comparison")
    variables = set()

    def emit(node, powered=False):
        if isinstance(node, ast.Name) and node.id in ("x", "y", "n"):
            variables.add(node.id)
            return node.id
        if isinstance(node, ast.Constant) and type(node.value) is int and node.value <= 10**10:
            return f"({node.value} : Int)"
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return f"(-{emit(node.operand, powered)})"
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Pow):
                exponent = node.right
                if (powered or not isinstance(exponent, ast.Constant) or type(exponent.value) is not int
                        or not 1 <= exponent.value <= 8):
                    raise ValueError("Use non-nested powers with exponents 1–8")
                return f"({emit(node.left, True)} ^ {exponent.value})"
            op = OPS.get(type(node.op))
            if op:
                return f"({emit(node.left, powered)} {op} {emit(node.right, powered)})"
        raise ValueError("Unsupported integer expression")

    def side(expr):
        try:
            tree = ast.parse(expr.strip().replace("^", "**"), mode="eval")
        except SyntaxError as exc:
            raise ValueError("Invalid arithmetic syntax") from exc
        if sum(1 for _ in ast.walk(tree)) > 48:
            raise ValueError("Expression too large")
        return emit(tree.body)

    lhs, rhs = side(parts[0]), side(parts[2])
    relation = RELATIONS[parts[1]]
    if variables and relation != "=":
        raise ValueError("Variables are supported only for polynomial identities")
    binders = f" ({' '.join(sorted(variables))} : Int)" if variables else ""
    tactic = "ring1" if variables else "norm_num"
    return ("import Mathlib.Tactic.NormNum\nimport Mathlib.Tactic.Ring.Basic\n"
            "set_option maxHeartbeats 400000\n"
            f"theorem solverClaim{binders} : {lhs} {relation} {rhs} := by {tactic}\n"
            "#print axioms solverClaim\n")
