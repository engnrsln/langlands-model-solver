"""User-declared dependencies and assumption challenges, separate from original trials."""
from collections import defaultdict
from contextlib import closing
import sqlite3
from pathlib import Path

from . import ledger


def change(path, trial, kind, target, enabled, *, confirmed):
    """Only older trials can be parents. Never infer dependencies by similar names."""
    if confirmed is not True or type(enabled) is not bool:
        raise ValueError("confirmation")
    records, _ = ledger.read(path)
    by_id = {r["id"]: r for r in records if not r["is_example"]}
    if trial not in by_id:
        raise ValueError("trial")
    if kind == "parent":
        if target not in list(by_id)[:list(by_id).index(trial)]:
            raise ValueError("parent")
    elif kind == "condition":
        if by_id[trial]["conditions"].get(target) is None:
            raise ValueError("condition")
    else:
        raise ValueError("kind")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS review_links "
                   "(trial TEXT, kind TEXT, target TEXT, PRIMARY KEY(trial,kind,target))")
        if enabled:
            db.execute("INSERT OR IGNORE INTO review_links VALUES (?,?,?)", (trial, kind, target))
        else:
            db.execute("DELETE FROM review_links WHERE trial=? AND kind=? AND target=?",
                       (trial, kind, target))


def review(path, records):
    """Return direct links, challenged conditions and review reasons in ledger order."""
    parents, challenges, reasons = defaultdict(set), defaultdict(set), {}
    if Path(path).exists():
        with closing(sqlite3.connect(path)) as db:
            if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='review_links'").fetchone():
                for trial, kind, target in db.execute("SELECT trial,kind,target FROM review_links"):
                    if kind == "parent":
                        parents[trial].add(target)
                    elif kind == "condition":
                        challenges[trial].add(target)
    seen = set()
    for row in records:
        key = row["id"]
        if row["is_example"]:
            continue
        affected = {p for p in parents.get(key, ()) if p in reasons or p not in seen}
        if challenges.get(key) or affected:
            reasons[key] = dict(conditions=sorted(challenges.get(key, ())), parents=sorted(affected))
        seen.add(key)
    return parents, challenges, reasons


def recommend(records, reasons):
    """One transparent follow-up. Do not train on examples or treat reruns as proofs."""
    real = [r for r in records if not r["is_example"]]
    if not real:
        return None
    for r in real:
        if r["id"] in reasons:
            return r, "review", reasons[r["id"]]
    groups = defaultdict(list)
    for row in real:
        groups[row["template"], row["theorem"]].append(row)
    candidates = []
    for group in groups.values():
        unresolved = defaultdict(list)
        for row in group:
            for condition, value in row["conditions"].items():
                if value is None:
                    unresolved["unknown", condition].append(row)
            if row["outcome"] == "mismatched":
                unresolved["repeat", row["discrepancy_class"] or "unclassified"].append(row)
            if row["outcome"] == "inconclusive":
                unresolved["missing", ""].append(row)
        for (task, detail), rows in unresolved.items():
            score = ({"unknown": 3, "repeat": 2, "missing": 1}[task],
                     len(rows)/len(group), len(rows))
            candidates.append((score, rows[-1], task, (detail, len(rows), len(group))))
    if candidates:
        return max(candidates, key=lambda item: item[0])[1:]
    group = min(groups.values(), key=len)
    return group[-1], "replicate", ("", len(group), len(real))


def investigate(row, records, pending):
    """Prioritize known gaps, then differences in matched runs with identical inputs."""
    if row["is_example"] or row["id"] in pending or row["outcome"] != "mismatched":
        return None
    for name, answer in row["conditions"].items():
        if answer is None:
            return name, None
    for peer in reversed(records):
        if (peer["is_example"] or peer["id"] in pending or peer["outcome"] != "matched"
                or any(peer[k] != row[k] for k in ("template", "theorem", "input", "prediction"))):
            continue
        for name, answer in peer["conditions"].items():
            if answer is not None and row["conditions"].get(name) != answer:
                return name, peer["id"]
    return None
