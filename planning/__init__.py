"""Local annual resource balances. No implicit trade, probabilities or preferences."""
from collections import defaultdict, deque
import csv
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
import re

FIELDS = "plan scenario year region resource unit supply demand cost links source".split()
LIMIT = 8_000_000


def amount(value, field):
    if not re.fullmatch(r"[0-9]{1,15}", str(value)):
        raise ValueError(field)
    return int(value)


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(key)
        result[key] = value
    return result


def parse(raw):
    if not 0 < len(raw) <= LIMIT:
        raise ValueError("8 MB")
    text = raw.decode("utf-8-sig")
    if text.lstrip().startswith("["):
        rows = json.loads(text, object_pairs_hook=unique)
    else:
        reader = csv.DictReader(StringIO(text), strict=True)
        if reader.fieldnames != FIELDS:
            raise ValueError(",".join(FIELDS))
        rows = reader
    data, units = {}, {}
    for i, row in enumerate(rows, 1):
        if i > 30000 or not isinstance(row, dict) or set(row) != set(FIELDS):
            raise ValueError(f"#{i}")
        for name in ("plan", "scenario", "region", "resource", "unit", "source", "links"):
            s = row[name]
            if (not isinstance(s, str) or s.strip() != s or not s.isprintable()
                    or (not s and name != "links") or len(s) > (2048 if name == "links" else 180)):
                raise ValueError(f"#{i} {name}")
        for name in ("year", "supply", "demand", "cost"):
            row[name] = amount(row[name], f"#{i} {name}")
        if not 1000 <= row["year"] <= 9999:
            raise ValueError(f"#{i} year")
        if units.setdefault(row["resource"], row["unit"]) != row["unit"]:
            raise ValueError(f"#{i} unit")
        links = {}
        for item in row["links"].split(";") if row["links"] else ():
            target, _, capacity = item.rpartition("=")
            if not target or target in links or target == row["region"]:
                raise ValueError(f"#{i} links")
            links[target] = amount(capacity, f"#{i} links")
        row["links"] = links
        key = tuple(row[k] for k in FIELDS[:5])
        if key in data:
            raise ValueError(f"#{i} {key}")
        data[key] = row
    axes = [sorted({key[j] for key in data}) for j in range(5)]
    size = 1
    for name, axis, limit in zip(FIELDS, axes, (60, 100, 100, 200, 30)):
        if not 1 <= len(axis) <= limit:
            raise ValueError(f"{name} ≤ {limit}")
        size *= len(axis)
    if len(data) != size:
        raise ValueError(f"{len(data)} / {size} · plan × scenario × year × region × resource")
    regions = set(axes[3])
    edges = 0
    for row in data.values():
        if row["links"].keys() - regions:
            raise ValueError(f'{row["region"]} links')
        edges += len(row["links"])
    if edges > 100000:
        raise ValueError("links ≤ 100000")
    return dict(sha256=sha256(raw).hexdigest(), axes=dict(zip(FIELDS, axes)), units=units,
                rows=[data[k] for k in sorted(data)])


def balance(rows):
    """Maximum served demand via a deterministic residual network (Dinic)."""
    graph = defaultdict(dict)
    start, end = 0, 1

    def edge(a, b, cap):
        graph[a][b] = cap
        graph[b].setdefault(a, 0)

    for r in rows:
        node = r["region"]
        edge(start, node, max(0, r["supply"] - r["demand"]))
        edge(node, end, max(0, r["demand"] - r["supply"]))
        for target, capacity in sorted(r["links"].items()):
            edge(node, target, capacity)

    while True:
        levels = {start: 0}
        queue = deque([start])
        while queue:
            a = queue.popleft()
            for b, cap in graph[a].items():
                if cap and b not in levels:
                    levels[b] = levels[a] + 1
                    queue.append(b)
        if end not in levels:
            break
        paths = {a: [b for b in graph[a] if levels.get(b) == depth + 1]
                 for a, depth in levels.items()}

        def send(a, amount):
            if a == end:
                return amount
            while paths[a]:
                b = paths[a][-1]
                flow = send(b, min(amount, graph[a][b])) if graph[a][b] else 0
                if flow:
                    graph[a][b] -= flow
                    graph[b][a] += flow
                    return flow
                paths[a].pop()
            return 0

        while send(start, sum(graph[start].values())):
            pass
    gaps = {r["region"]: graph[r["region"]][end] for r in rows}
    return dict(demand=sum(r["demand"] for r in rows), supply=sum(r["supply"] for r in rows),
                gap=sum(gaps.values()), regional_gaps=gaps)


def compare(dataset, budget, cost_unit):
    budget = amount(budget, "budget")
    if not cost_unit.strip() or len(cost_unit) > 60 or not cost_unit.isprintable():
        raise ValueError("cost_unit")
    groups = defaultdict(list)
    costs = defaultdict(int)
    for r in dataset["rows"]:
        p, s = r["plan"], r["scenario"]
        groups[p, s, r["year"], r["resource"]].append(r)
        costs[p, s] += r["cost"]
    worst = defaultdict(dict)
    details = []
    for (p, s, y, resource), rows in groups.items():
        result = balance(rows)
        ratio = Fraction(result["gap"], result["demand"] or 1)
        worst[p][resource] = max(worst[p].get(resource, 0), ratio)
        details.append(dict(plan=p, scenario=s, year=y, resource=resource, **result))
    axes = dataset["axes"]
    scores, plans = {}, {}
    for p in axes["plan"]:
        totals = {s: costs[p, s] for s in axes["scenario"]}
        peak = max(totals.values())
        if peak <= budget:
            scores[p] = (peak, *(worst[p][r] for r in axes["resource"]))
        plans[p] = dict(costs=totals, peak_cost=peak, feasible=peak <= budget,
                        worst_gap_share={k: float(v) for k, v in worst[p].items()})
    for p, values in scores.items():
        plans[p]["dominated_by"] = [q for q, other in scores.items()
                                    if other != values and all(a <= b for a, b in zip(other, values))]
    return dict(model="annual-flow-v1", budget=budget, cost_unit=cost_unit, plans=plans,
                frontier=[p for p in scores if not plans[p]["dominated_by"]], details=details)
