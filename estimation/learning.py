"""Replay independent feedback within a declared series and observation context."""
from collections import Counter
from math import sqrt
import json
from pathlib import Path

from .measurement import count, valid
from .risk import weights


def history(path, study):
    """Last revision wins. Never learn from missing context or refuted input."""
    if not study.get("series") or not study.get("conditions") or not Path(path).exists():
        return []
    latest = {}
    with Path(path).open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            previous = row.get("study") or {}
            if previous.get("id"):
                latest[previous["id"]] = row
    result = []
    for key, row in latest.items():
        previous = row["study"]
        if key == study["id"] or "Girdi" in row["review"]:
            continue
        if not previous.get("independent") or not all(row["assumptions"].values()):
            continue
        if all(previous[k] == study[k] for k in ("kind", "series", "conditions", "scope")):
            result.append((previous["observed"], previous["truth"]))
    return result


def calibrate(pairs):
    """Pooled matched counts, Wilson range under a binomial observation model."""
    hits = total = 0
    for seen, actual in pairs:
        valid(count(seen) <= count(actual), "Görülen sayı gerçek toplamı aşıyor.")
        hits += seen
        total += actual
    valid(total > 0, "Görünürlük için sıfırdan büyük bağımsız toplam gerekli.")
    rate = hits/total
    z = 1.96
    centre = rate + z*z/(2*total)
    spread = z*sqrt(rate*(1-rate)/total + z*z/(4*total**2))
    scale = 1+z*z/total
    return dict(rate=rate, low=max(0, (centre-spread)/scale),
                high=min(1, (centre+spread)/scale), total=total)


def update(prior, outcomes, strength):
    """Dirichlet prior mass must be supplied explicitly, in equivalent cases."""
    weights(prior.values())
    valid(count(strength) > 0)
    counts = Counter(outcomes)
    valid(counts.keys() <= prior.keys(), "Yeni sonuç senaryo kümesinin dışında. Kapsamı yeniden kur.")
    return {k: (p*strength+counts[k])/(strength+len(outcomes)) for k, p in prior.items()}


def changes(current, previous, limits):
    """Flag sudden changes for human review without inventing thresholds."""
    return {key: current[key]-previous[key] for key, limit in limits.items()
            if key in current and key in previous and limit >= 0
            and abs(current[key]-previous[key]) > limit}
