"""Offline sensor adapter. Store observations locally and export JSONL by cursor."""
import json
from datetime import datetime, timezone
import sqlite3
from contextlib import closing
from math import isfinite

from .learning import changes
from .measurement import valid


def capture(path, series, sensors, limits, image="", candidates=()):
    valid(series.strip() and sensors and all(type(x) in (int, float) and isfinite(x)
          for x in [*sensors.values(), *limits.values()]) and all(x >= 0 for x in limits.values()))
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, series TEXT, body TEXT)")
        db.execute("BEGIN IMMEDIATE")
        last = db.execute("SELECT body FROM events WHERE series=? ORDER BY id DESC LIMIT 1",
                          (series,)).fetchone()
        previous = json.loads(last[0])["sensors"] if last else {}
        event = dict(series=series, time=datetime.now(timezone.utc).isoformat(),
                     sensors=sensors, image=image, candidates=list(candidates),
                     alerts=changes(sensors, previous, limits))
        return db.execute("INSERT INTO events(series,body) VALUES (?,?)",
                          (series, json.dumps(event, allow_nan=False))).lastrowid


def observations(path, after=0):
    with closing(sqlite3.connect(path)) as db:
        for key, body in db.execute("SELECT id,body FROM events WHERE id>? ORDER BY id", (after,)):
            yield dict(id=key, **json.loads(body))


if __name__ == "__main__":
    import argparse
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database")
    parser.add_argument("--after", type=int, default=0)
    parser.add_argument("--capture", action="store_true", help="Read one JSON record per line on stdin")
    args = parser.parse_args()
    if args.capture:
        for line in sys.stdin:
            print(capture(args.database, **json.loads(line)), flush=True)
    else:
        for event in observations(args.database, args.after):
            print(json.dumps(event, ensure_ascii=False))
