"""Blind relevance worksheet. No ranks or model suggestions in the blank form."""
import argparse
import json
from pathlib import Path

from benchmark import evaluate_labels
from references import BASE, ENTRIES, REVISION, related

QUESTIONS = (
    "Where is the conjectural Laplacian bound for a Maass form encoded?",
    "Küresel bir formun sonsuz küçük karakteri hangi koşula tabi?",
    "Which statement compares Hecke data with the roots of a characteristic polynomial?",
    "Bir asal idealde Frobenius elemanının varlığını nerede aramalıyım?",
    "Which declaration combines local comparisons at and away from ell?",
    "Sonsuzdaki parametrelerin cebirselliğini hangi tanım ifade ediyor?",
    "How is uniqueness of local Langlands phrased?",
    "Tek bir temsil için otomorfik eşleşmenin tekliği nerede tanımlı?",
    "Which definition quantifies reciprocity over number fields and ranks?",
    "Does a rational point search determine the exact rank?",
    "Bir sensör ölçümünün hata aralığını nasıl hesaplarım?",
    "How do I estimate a confidence interval for a sample mean?",
)


def worksheet():
    return {"revision": REVISION, "reviewer": "", "provenance": "",
            "catalog": {str(line): f"{BASE}#L{line}" for line, *_ in ENTRIES},
            "questions": [{"query": q, "lines": None} for q in QUESTIONS]}


def score(form):
    blank = worksheet()
    if form["revision"] != REVISION or form["catalog"] != blank["catalog"]:
        raise ValueError("Source revision or catalog mismatch")
    if not all(isinstance(form[k],str) and form[k].strip() for k in ("reviewer","provenance")):
        raise ValueError("Reviewer and provenance required")
    rows = form["questions"]
    if [row["query"] for row in rows] != list(QUESTIONS):
        raise ValueError("Questions changed")
    for row in rows:
        lines = row["lines"]
        if (not isinstance(lines,list) or any(type(n) != int or str(n) not in blank["catalog"]
                                             for n in lines) or len(set(lines)) != len(lines)):
            raise ValueError("Use distinct catalog lines or an empty list for abstention")
    metrics = evaluate_labels(rows)
    if metrics["negative_queries"] in (0,len(rows)):
        raise ValueError("Both positive and negative judgments required")
    ranks = [next((1/i for i,hit in enumerate(related(row["query"]),1)
                   if hit[1] in row["lines"]),0) for row in rows if row["lines"]]
    return {**metrics, "positive_mrr_at_3":sum(ranks)/len(ranks),
            "revision":REVISION, "reviewer":form["reviewer"], "provenance":form["provenance"],
            "scope":"Reviewer-supplied relevance. Independence not authenticated."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", type=Path)
    args = parser.parse_args()
    result = score(json.loads(args.score.read_text(encoding="utf8"))) if args.score else worksheet()
    print(json.dumps(result, indent=2))
