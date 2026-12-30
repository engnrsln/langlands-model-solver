"""Translate a bounded integer or rational expression into a fixed Lean theorem template."""
import ast
from fractions import Fraction
import re
from natural_claims import natural, proof

RELATIONS = {"=": "=", "==": "=", "!=": "≠", "<": "<", ">": ">", "<=": "≤", ">=": "≥"}
OPS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/"}


def domain(claim):
    if natural(claim):
        return "Nat"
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


def split_claim(claim):
    """Accept one explicit sign condition per variable to avoid contradictory premises."""
    if not isinstance(claim, str) or len(claim) > 160:
        raise ValueError("Expected a claim of at most 160 characters")
    claim = claim.replace("≥", ">=").replace("≤", "<=").replace("≠", "!=")
    parts = re.split(r"=>|⇒|→", claim)
    if len(parts) == 1:
        return {}, claim
    if len(parts) != 2:
        raise ValueError("Use one implication arrow")
    assumptions = {}
    for item in parts[0].split(","):
        match = re.fullmatch(r" *([nxy]) *(!=|>=|<=|>|<) *0 *", item)
        if not match or match[1] in assumptions:
            raise ValueError("Use one sign condition per variable, e.g. x > 0, y >= 0 => ...")
        assumptions[match[1]] = RELATIONS[match[2]]
    return dict(sorted(assumptions.items())), parts[1]


def theorem(claim):
    assumptions, claim = split_claim(claim)
    parsed = natural(claim)
    if parsed and not assumptions:
        return proof(parsed)
    denominators = set()
    if not re.fullmatch(r"[0-9nxy +*/.()^<>=!-]+", claim):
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
                if isinstance(denominator, ast.Name) and denominator.id in ("n", "x", "y"):
                    if assumptions.get(denominator.id) not in ("≠", ">", "<"):
                        raise ValueError(f"Missing condition: {denominator.id} != 0")
                    denominators.add(denominator.id)
                elif not isinstance(denominator, ast.Constant) or not literal(denominator, source):
                    raise ValueError("Use a nonzero literal or a variable explicitly assumed nonzero")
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
    for var, sign in assumptions.items():
        if var not in variables:
            raise ValueError(f"Unused variable in assumptions: {var}")
        if var not in denominators and (relation == "=" or sign == "≠"):
            raise ValueError("Use nonzero assumptions only for variable denominators")
    if relation != "=" and any(assumptions[v] != ">" for v in denominators):
        raise ValueError("Inequalities with variable denominators require positive denominators")
    binders = f" ({' '.join(sorted(variables))} : {scalar})" if variables else ""
    binders += "".join(f" (h{v} : {v} {sign} 0)" for v, sign in assumptions.items())
    tactic = "ring1" if variables else "norm_num"
    extra = ""
    if variables and relation != "=":
        extra = "import Mathlib.Tactic.Linarith\n"
        tactic = "(first | linarith | nlinarith)"
    if denominators:
        extra += "import Mathlib.Tactic.FieldSimp\n"
        tactic = "field_simp <;> " + tactic
        for var in sorted(denominators):
            sign = assumptions[var]
            if sign in ("<", ">") and relation == "=":
                lemma = "ne_of_lt" if sign == "<" else "ne_of_gt"
                tactic = f"have h{var}0 : {var} ≠ 0 := {lemma} h{var}; " + tactic
    return ("import Mathlib.Tactic.NormNum\nimport Mathlib.Tactic.Ring.Basic\n"
            f"{extra}set_option maxHeartbeats 400000\n"
            f"theorem solverClaim{binders} : {lhs} {relation} {rhs} := by {tactic}\n"
            "#print axioms solverClaim\n")
