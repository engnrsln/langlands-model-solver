"""Generate a reproducible comprehension exercise. No automated grading of prose."""
import argparse
import json
from pathlib import Path
from tabular import calculate, read, review
from tabular.ui import explain

CASES = {
    "flat": (b"id,value\na,4\nb,4\nc,4", ["4", "4", 3]),
    "sparse": (b"id,value\na,\nb,2\nc,", ["2", "2", 1]),
    "repeated": (b"id,value\na,1\na,9\nb,5", ["1", "9", 3]),
}


def worksheet(language):
    if language not in ("en", "tr"):
        raise ValueError("language")
    items = []
    for case, (raw, expected) in CASES.items():
        report = calculate(review(read(raw), "value", method="range", origin={"identifier":"id"}), True)
        result = report["result"]
        if [result[k] for k in ("low","high","count")] != expected:
            raise ValueError("Arithmetic mismatch")
        items.append(dict(case=case, text=explain(report, language), finding="", limitation="",
                          finding_understood=None, limitation_understood=None, misunderstanding=""))
    prompt = ("Kendi sözlerinle anlat. Ne gözlendi? Bu veriden hangi sonucu çıkaramazsın?"
              if language == "tr" else
              "Use your own words. What was observed? What can you not conclude from these data?")
    return dict(language=language, prompt=prompt, reader="", reviewer="", independent_non_specialist=None,
                items=items)


def score(form):
    original = worksheet(form["language"])
    if (form["independent_non_specialist"] is not True or
            not all(isinstance(form[k], str) and form[k].strip() for k in ("reader","reviewer")) or
            form["reader"].strip().casefold() == form["reviewer"].strip().casefold()):
        raise ValueError("Distinct reader and reviewer codes required")
    if form["prompt"] != original["prompt"] or len(form["items"]) != len(CASES):
        raise ValueError("Exercise changed")
    result = dict(language=form["language"], arithmetic_cases=len(CASES),
                  finding_understood=0, limitation_understood=0, misunderstandings=[])
    for row, expected in zip(form["items"], original["items"]):
        if any(row[k] != expected[k] for k in ("case","text")):
            raise ValueError("Exercise changed")
        for field in ("finding","limitation"):
            key = field + "_understood"
            if not isinstance(row[field], str) or not row[field].strip() or type(row[key]) is not bool:
                raise ValueError("Missing response or judgment")
            result[key] += row[key]
        if not (row["finding_understood"] and row["limitation_understood"]):
            if not isinstance(row["misunderstanding"], str) or not row["misunderstanding"].strip():
                raise ValueError("Explain the misunderstanding")
            result["misunderstandings"].append([row["case"],row["misunderstanding"]])
    result["scope"] = "Self-declared independence and manual judgments for this reader only"
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--language", choices=("en","tr"))
    action.add_argument("--score", type=Path)
    args = parser.parse_args()
    result = score(json.loads(args.score.read_text(encoding="utf8"))) if args.score else worksheet(args.language)
    print(json.dumps(result, indent=2, ensure_ascii=False))
