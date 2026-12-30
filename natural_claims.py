"""Small, deliberately limited natural-number proof templates."""
import re

PATTERN = re.compile(r"(prime|divides|congruent|remainder)\(([^()]*)\)")
ARITY = {"prime": 1, "divides": 2, "congruent": 3, "remainder": 3}


def natural(claim):
    match = PATTERN.fullmatch(claim.strip())
    if not match:
        return None
    kind, raw = match.groups()
    args = [a.strip() for a in raw.split(",")]
    if len(args) != ARITY[kind]:
        raise ValueError("Wrong number of natural-number arguments")
    product = kind == "divides" and re.fullmatch(r"([1-9][0-9]{0,3}) *\* *n", args[1])
    if product:
        args[1] = product[1]
    if not all(re.fullmatch(r"0|[1-9][0-9]{0,3}", a) for a in args):
        raise ValueError("Use natural numbers 0–9999 or divides(d, k*n)")
    if (kind == "divides" and args[0] == "0") or (kind == "congruent" and args[2] == "0") or (
            kind == "remainder" and args[1] == "0"):
        raise ValueError("Use a positive divisor or modulus")
    return kind, args, bool(product)


def proof(parsed):
    kind, a, product = parsed
    binder = ""
    tactic = "norm_num"
    if kind == "prime":
        goal = f"Nat.Prime {a[0]}"
    elif kind == "divides":
        goal = f"({a[0]} : Nat) ∣ {a[1]}"
        if product:
            goal += " * n"
            binder = " (n : Nat)"
            tactic = "exact dvd_mul_of_dvd_left (by norm_num) n"
    elif kind == "congruent":
        goal = f"Nat.ModEq {a[2]} {a[0]} {a[1]}"
    else:
        goal = f"({a[0]} : Nat) % {a[1]} = {a[2]}"
    return ("import Mathlib.Tactic.NormNum.Prime\nimport Mathlib.Tactic.NormNum.ModEq\n"
            "import Mathlib.Tactic.NormNum\nset_option maxHeartbeats 400000\n"
            f"theorem solverClaim{binder} : {goal} := by {tactic}\n#print axioms solverClaim\n")
