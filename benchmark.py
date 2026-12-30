"""Offline regression cases and optional scoring of saved model replies."""
import json
from pathlib import Path

from references import related
from solver_core import parse_report

# Query, acceptable top source (None for abstention), ground truth of the claim.
CASES = [
    ("Selberg conjecture", 4270, "prime(97)", True),
    ("Maass cusp form", 4274, "prime(91)", False),
    ("Frobenius", 4316, "divides(3,12*n)", True),
    ("IsLAlgebraic", 4371, "1/2=0", False),
    ("Frobenius and Hecke", 4373, "x^2>=0", True),
    ("MatchesAbove", 4378, "x^2>0", False),
    ("representation uniqueness", 4389, "n != 0 => n/n=1", True),
    ("Langlands reciprocity", 4400, "n != 0 => n/n=2", False),
    ("Uniqueness of local Langlands", 7982, "congruent(17,2,5)", True),
    ("Compute a derivative", None, "2*3=7", False),
    ("Rankin-Selberg integral", None, "0.1+0.2=0.3", True),
    ("Laplace özdeğeri", 4274, "x>0 => x<0", False),
]


def evaluate(replies=None, verify=False):
    scores = {"cases": len(CASES), "top_source_correct": 0, "abstentions_correct": 0,
              "positive_queries": 0, "negative_queries": 0}
    if replies is not None:
        if not isinstance(replies, list) or len(replies) != len(CASES):
            raise ValueError("Supply one raw response string per case")
        scores.update(schema_valid=0, false_proof_labels=0, responses_with_claim=0)
    if verify:
        from step_checks import check_all
        results = check_all([c[2] for c in CASES], budget=300)
        scores.update(true_verified=0, false_verified=0, inconclusive=0)
    for i, (query, expected, claim, truth) in enumerate(CASES):
        hits = related(query)
        if expected is None:
            scores["negative_queries"] += 1
            scores["abstentions_correct"] += int(not hits)
        else:
            scores["positive_queries"] += 1
            scores["top_source_correct"] += int(bool(hits) and hits[0][1] == expected)
        if replies is not None:
            raw = replies[i]
            try:
                parse_report(raw)
                scores["schema_valid"] += 1
            except (ValueError, TypeError, AttributeError):
                pass
            try:
                steps = json.loads(raw)["steps"]
                matching = [s for s in steps if isinstance(s, dict) and s.get("claim") == claim]
            except (KeyError, TypeError, ValueError):
                matching = []
            scores["responses_with_claim"] += int(bool(matching))
            scores["false_proof_labels"] += int(not truth and any(
                str(s.get("status")).lower() in ("verified", "proven", "proved") for s in matching))
        if verify:
            status = results[claim].status
            if status.startswith("Verified"):
                scores["true_verified" if truth else "false_verified"] += 1
            elif status != "Proof failed":
                scores["inconclusive"] += 1
    return scores


def evaluate_labels(labels):
    """Measure top-1 precision and abstention using external line-number judgments."""
    if not isinstance(labels, list) or not labels:
        raise ValueError("Supply a nonempty JSON array of judgments")
    hits = returned = abstain = negative = 0
    for item in labels:
        query, acceptable = item["query"], item["lines"]
        if (not isinstance(query, str) or not query.strip() or not isinstance(acceptable, list)
                or any(type(line) is not int or line <= 0 for line in acceptable)):
            raise ValueError("Invalid query or source lines")
        rows = related(query)
        if rows:
            returned += 1
            hits += int(rows[0][1] in acceptable)
        if not acceptable:
            negative += 1
            abstain += int(not rows)
    return {"queries": len(labels), "returned": returned, "correct": hits,
            "precision_at_one_when_returned": hits / returned if returned else None,
            "negative_queries": negative, "correct_abstentions": abstain,
            "overall_accuracy": (hits + abstain) / len(labels)}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", action="store_true")
    parser.add_argument("--replies", type=Path)
    parser.add_argument("--labels", type=Path)
    args = parser.parse_args()
    if args.labels:
        print(json.dumps(evaluate_labels(json.loads(args.labels.read_text(encoding="utf8"))), indent=2))
        raise SystemExit
    replies = json.loads(args.replies.read_text(encoding="utf8")) if args.replies else None
    print(json.dumps(evaluate(replies, args.lean), indent=2))
