"""Offline comparisons, forward-only policy backtests and forecast diagnostics."""
from collections import defaultdict
from datetime import datetime
import json
from math import sqrt, isfinite


def eligible(records, pending):
    return [r for r in records if not r["is_example"] and r["id"] not in pending]


def comparable(records,pending):
    """Group equal contexts, omitting only the tested rule and prose question."""
    parameters = {"A":{"analytic_rank"}, "B":{"representation","expected"}, "C":{"bound","line"},
                  "D":{"numerators","expected"}, "E":{"allowed"}, "free":{"expected_text"}}
    groups = defaultdict(list)
    for r in eligible(records,pending):
        data = r["input"]
        if data.get("manual_comparison") or data.get("protocol") or r["outcome"] == "inconclusive":
            continue
        kind = r["template"]
        common = {k:v for k,v in data.items() if k not in parameters[kind] | {"research_question"}}
        if not common:
            continue
        obs = r["observation"]
        supplied = obs.get("supplied") if kind != "free" else obs.get("value")
        if supplied is None or (kind=="free" and not common.get("description")):
            continue
        key = json.dumps([kind,common,supplied],sort_keys=True,allow_nan=False)
        groups[key].append(r)
    return [rows for rows in groups.values() if len({r["theorem"] for r in rows})>1]


def backtest(records,pending):
    """Compare the recommendation with the first eligible group at a fixed time split.

    The unit of evaluation is a subsequent trial in a chosen theorem/template group.
    Mismatch yield is a descriptive diagnostic, not a causal estimate.
    """
    from .history import recommend
    rows = sorted(eligible(records,pending),key=lambda r: datetime.fromisoformat(r["created_at"]))
    if len(rows)<3:
        return None
    boundary = datetime.fromisoformat(rows[2*len(rows)//3]["created_at"])
    train = [r for r in rows if datetime.fromisoformat(r["created_at"]) < boundary]
    test = rows[len(train):]
    if not train:
        return None

    def measure(chosen):
        sample = [r for r in test if (r["template"],r["theorem"]) == (chosen["template"],chosen["theorem"])]
        gaps = sum(r["outcome"]=="mismatched" for r in sample)
        return dict(template=chosen["template"], theorem=chosen["theorem"], tested=len(sample),
                    mismatched=gaps, inconclusive=sum(r["outcome"]=="inconclusive" for r in sample),
                    rate=gaps/len(sample) if sample else None)
    selected, task, _ = recommend(train,{})
    return dict(train=len(train), held_out=len(test), cutoff=boundary.isoformat(), task=task,
                suggested=measure(selected), first_group=measure(train[0]))


def calibration(records):
    """Evaluate issued threshold probabilities. One last revision per independent observation."""
    latest = {}
    for record in records:
        item = record.get("study") or {}
        if item.get("id"):
            latest[item["id"]] = record
    bins = defaultdict(list)
    losses = []
    for row in latest.values():
        item = row["study"]
        if (item.get("kind")!="forecast" or item.get("independent") is not True or
                not item.get("series") or not item.get("conditions") or row.get("practice") or
                "Girdi" in row.get("review",[]) or not row.get("assumptions") or
                not all(a is True for a in row["assumptions"].values())):
            continue
        p = float(json.loads(row["raw"])["exceed"])
        threshold = float(item["values"][1])
        if not 0 <= p <= 1 or not isfinite(threshold) or type(item["truth"]) is not int:
            raise ValueError("Invalid forecast")
        event = int(item["truth"]>threshold)
        bins[min(9,int(10*p))].append((p,event))
        losses.append((p-event)**2)
    result = []
    for index, pairs in sorted(bins.items()):
        n = len(pairs)
        rate = sum(y for _,y in pairs)/n
        z = 1.96
        center = rate+z*z/(2*n)
        delta = z*sqrt(rate*(1-rate)/n+z*z/(4*n*n))
        scale = 1+z*z/n
        result.append(dict(bin=index,n=n,mean_forecast=sum(p for p,_ in pairs)/n,
                           frequency=rate, wilson95=[max(0,(center-delta)/scale),min(1,(center+delta)/scale)]))
    return dict(n=len(losses),brier=sum(losses)/len(losses) if losses else None,bins=result)
