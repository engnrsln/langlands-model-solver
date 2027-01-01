"""Run descriptive validation on local records without changing them."""
import argparse
import json
from pathlib import Path

from experiments import ledger, history
from experiments.evaluation import backtest, calibration


def report(db,feedback):
    rows, damaged = ledger.read(db)
    pending = history.review(db,rows)[2]
    scores = calibration([])
    if feedback.exists():
        with feedback.open(encoding="utf-8") as stream:
            scores = calibration(json.loads(line) for line in stream if line.strip())
    return dict(damaged=damaged, pending=len(pending), policy=backtest(rows,pending), calibration=scores,
                limits="Observational comparison only. Independence is user-declared. Wilson bands assume independent trials. No proof.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger",type=Path,default=ledger.DEFAULT)
    parser.add_argument("--feedback",type=Path,default=ledger.DEFAULT.with_name("feedback.jsonl"))
    args = parser.parse_args()
    print(json.dumps(report(args.ledger,args.feedback),indent=2,ensure_ascii=False,allow_nan=False))
