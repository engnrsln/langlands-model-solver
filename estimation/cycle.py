"""Read ordered device exports and retain explicit observation/estimate boundaries."""
import json
import sys
from .measurement import balance, count, visibility, valid
from .risk import simulate


def replay(events, settings):
    """Per-series stock transitions. Flows cover the interval since the last snapshot.

    Records with missing flows never get implicit zeroes. Each visibility range
    must be supplied for the event or its explicitly selected condition.
    """
    last = {}
    for event in events:
        series, data = event["series"], event["sensors"]
        valid(series in settings, "Seri için ayar bulunamadı.")
        config = settings[series]
        previous = last.get(series)
        valid(not previous or event["id"] > previous["id"], "Tekrarlanan veya eski ölçüm.")
        current = visibility(count(data["seen"]), *config["visibility"][str(data["condition"])])
        record = dict(id=event["id"], series=series, time=event["time"], sensors=data,
                      alerts=event["alerts"], observation=data["seen"], stock=current,
                      reconciliation=None, risk=None)
        flows = ("recovered", "lost", "removed", "additions")
        if previous and all(k in data for k in flows):
            old = previous["stock"]
            quantities = [data[k] for k in flows]
            ledger = balance(old["estimate"], current["estimate"], *quantities)
            ledger["range"] = [balance(x, y, *quantities)["residual"] for x, y in
                               zip(old["interval"], reversed(current["interval"]))]
            record["reconciliation"] = ledger
        if "simulation" in config:
            record["risk"] = simulate(**config["simulation"])
        if event["alerts"]:
            record["next"] = "Ani değişimi bağımsız sensörle denetle."
        elif previous and not record["reconciliation"]:
            record["next"] = "Eksik giriş ve çıkış miktarlarını ölç."
        elif record["reconciliation"] and record["reconciliation"]["residual"]:
            record["next"] = "Açıklanamayan fark için sayım ve hareket kayıtlarını denetle."
        else:
            record["next"] = "Görünürlüğü eşleşmiş elle sayımla kontrol et."
        last[series] = record
        yield record


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("settings", help="JSON settings keyed by series")
    args = parser.parse_args()
    with open(args.settings, encoding="utf-8") as source:
        for row in replay(map(json.loads, sys.stdin), json.load(source)):
            print(json.dumps(row, ensure_ascii=False, allow_nan=False), flush=True)
