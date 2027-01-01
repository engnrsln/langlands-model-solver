"""Local evidence for individual model claims, kept outside model JSON."""
from dataclasses import dataclass
import subprocess
import time

import lean_setup
from lean_claims import split_claim, theorem


@dataclass(frozen=True)
class Evidence:
    status: str
    detail: str = ""


def extract(step):
    claim = step.get("claim", "").strip()
    formula = step["formula"].strip()
    if not claim and (any(sign in formula for sign in "<>=") or formula.startswith(("prime(", "divides(", "congruent(", "remainder("))):
        claim = formula
    return claim


def check_all(claims, budget=90, cancelled=None):
    deadline = time.monotonic() + budget
    results = {}
    for claim in dict.fromkeys(claims):
        if cancelled is not None and cancelled.is_set():
            break
        if not claim:
            continue
        try:
            theorem(claim)
        except ValueError as exc:
            results[claim] = Evidence("Unsupported", str(exc))
            continue
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            results[claim] = Evidence("Skipped", "Time budget exhausted. Retry with Verify Steps.")
            continue
        try:
            if not lean_setup.ready():
                results[claim] = Evidence("Unavailable", "Run Setup Lean, then Verify Steps.")
                continue
            proof = lean_setup.math_check(claim, timeout=min(30, remaining))
        except subprocess.TimeoutExpired as exc:
            results[claim] = Evidence("Timeout", "Attempt 1 failed. Attempt 2 timed out."
                                      if getattr(exc,"attempts",1)==2 else "Attempt 1 timed out.")
        except (OSError, RuntimeError) as exc:
            # Do not include raw subprocess diagnostics in exported or shared reports.
            prefix = "Attempt 1 failed. Attempt 2 failed. " if "Attempt 2 failed" in str(exc) else ""
            if any(msg in str(exc) for msg in ("unsolved goals", "ring failed", "linarith failed")):
                results[claim] = Evidence("Proof failed", prefix + "The tactic did not establish this claim.")
            else:
                results[claim] = Evidence("Check failed", prefix + "Retry the expression with Lean 4 for diagnostics.")
        else:
            assumptions, _ = split_claim(claim)
            results[claim] = Evidence("Verified under assumptions" if assumptions else "Verified", proof)
    return results


def display(claim, evidence):
    if not claim:
        return "Local Lean: no claim supplied."
    item = evidence.get(claim, Evidence("Unchecked"))
    # Quote unsupported model text as an indented Markdown code block.
    quoted = "\n".join("    " + line for line in claim.splitlines())
    return f"Local Lean: {item.status}\n\n{quoted}\n\n{item.detail}".rstrip()
