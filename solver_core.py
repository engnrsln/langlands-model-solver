"""Pure validation, bounded arithmetic and optional local checks."""
import ast
import json
import re
import subprocess
import urllib.parse
import urllib.request

import sympy as sp

FRAMEWORK = {
    "Correspondence": "Galois and automorphic objects: specify field, group, hypotheses and known case. General correspondence is conjectural.",
    "GRH": "Conjecture: nontrivial zeros of suitable normalized L-functions have real part 1/2.",
    "Ramanujan": "For normalized holomorphic cuspidal newforms of weight k and trivial character, at good primes p, |a_p| <= 2*p^((k-1)/2). General temperedness is conjectural.",
    "Motives": "General motivic automorphy is conjectural. State all assumptions."
}
STATUSES = ("conditional", "conjectural", "numerically tested", "unverified")
SYMBOLS = dict(zip(("n", "k", "epsilon"), sp.symbols("n k epsilon", positive=True)))


def calculate(source, n=100, k=2, epsilon=0.01):
    if not (1 <= n <= 10**6 and 1 <= k <= 100 and 0 < epsilon <= 1):
        raise ValueError("Example parameters outside supported range")
    expr = _expression(source)
    values = dict(zip(SYMBOLS.values(), map(float, (n, k, epsilon))))
    for power in expr.atoms(sp.Pow):
        exponent = power.exp.evalf(subs=values)
        if exponent.is_real is not True or abs(exponent) > 1000:
            raise ValueError("Invalid or excessive exponent")
    result = expr.evalf(subs=values)
    if result.is_finite is not True or result.is_real is not True:
        raise ValueError("No finite real result")
    return f"{expr}\nExample (n={n}, k={k}, ε={epsilon}): {result}"


def formula_tex(source):
    return sp.latex(_expression(source))


def _expression(source):
    source = source.strip().replace("ε", "epsilon").replace("^", "**")
    source = source.replace("{", "(").replace("}", ")")
    if len(source) > 160 or not re.fullmatch(r"[a-z0-9. +*/()\-]+", source):
        raise ValueError("Unsupported notation")
    tree = ast.parse(source, mode="eval")
    if sum(1 for _ in ast.walk(tree)) > 48:
        raise ValueError("Expression too large")

    def build(node, in_power=False):
        if isinstance(node, ast.Name) and node.id in SYMBOLS:
            return SYMBOLS[node.id]
        if isinstance(node, ast.Constant) and type(node.value) in (int, float) and abs(node.value) <= 10**6:
            return sp.Number(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -build(node.operand, in_power)
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Pow):
                if in_power:
                    raise ValueError("Nested powers disabled")
                a, b = build(node.left, True), build(node.right, True)
                if b.is_number and (b.is_real is not True or abs(b) > 100):
                    raise ValueError("Exponent too large")
                return sp.Pow(a, b, evaluate=False)
            a, b = build(node.left, in_power), build(node.right, in_power)
            if isinstance(node.op, ast.Add):
                return sp.Add(a, b, evaluate=False)
            if isinstance(node.op, ast.Sub):
                return sp.Add(a, sp.Mul(-1, b, evaluate=False), evaluate=False)
            if isinstance(node.op, ast.Mult):
                return sp.Mul(a, b, evaluate=False)
            if isinstance(node.op, ast.Div):
                return sp.Mul(a, sp.Pow(b, -1, evaluate=False), evaluate=False)
        raise ValueError("Use n, k, epsilon, numbers and + - * / ^ only")

    return build(tree.body)


def parse_report(raw):
    raw = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", raw.strip())
    obj = json.loads(raw)
    if not isinstance(obj, dict) or not isinstance(obj.get("conclusion"), str):
        raise ValueError("Expected a JSON report with conclusion")
    steps = obj.get("steps")
    if not isinstance(steps, list) or not 1 <= len(steps) <= 20:
        raise ValueError("Expected 1–20 steps")
    for step in steps:
        if not isinstance(step, dict) or not all(isinstance(step.get(key), str)
                for key in ("title", "content", "formula", "status")):
            raise ValueError("Invalid step fields")
        if not isinstance(step.get("claim", ""), str):
            raise ValueError("Claim must be a string")
        if step["status"] not in STATUSES or not step["content"].strip():
            raise ValueError("Invalid claim status or empty explanation")
    return steps, obj["conclusion"]


def curves(**params):
    url = "https://www.lmfdb.org/api/ec_curvedata/?" + urllib.parse.urlencode(
        dict(params, _format="json", _limit=5))
    with urllib.request.urlopen(url, timeout=15) as response:
        data = json.load(response)
    rows = data.get("data") if isinstance(data, dict) else data
    if not isinstance(rows, list):
        raise ValueError("Unexpected LMFDB response")
    return [f"{r['lmfdb_label']} | conductor {r.get('conductor')} | rank {r.get('rank')}"
            for r in rows[:5]]


def lean_check(equality):
    # Never pass arbitrary model output or user code to Lean.
    if not re.fullmatch(r"\d{1,5} [*+] \d{1,5} = \d{1,10}", equality, re.ASCII):
        raise ValueError("Expected e.g. 2 * 3 = 6")
    code = f"example : {equality} := by decide\n"
    run = subprocess.run(["lean", "--stdin"], input=code, text=True,
                         capture_output=True, timeout=15, check=True)
    return f"Lean checked only: {equality}\n{run.stdout}"
