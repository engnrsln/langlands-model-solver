"""Portable snapshots of reviewed trials. Import never overwrites or reclassifies."""
from contextlib import closing
import csv
from io import StringIO
import json
import os
from pathlib import Path
import sqlite3
from tempfile import NamedTemporaryFile
from uuid import UUID

from . import history, ledger
from .local import require

COLUMNS = sorted(ledger.FIELDS) + ["parents", "refuted"]
LIMIT = 8_000_000


def unique(items):
    require(len(items) == len(dict(items)))
    return dict(items)


def loads(text):
    return json.loads(text, object_pairs_hook=unique)


def dumps(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True)


def checked(rows):
    require(isinstance(rows, list) and len(rows) <= 10000)
    seen = {}
    for item in rows:
        require(isinstance(item, dict) and set(item) == set(COLUMNS))
        row = ledger.validate({k:item[k] for k in ledger.FIELDS})
        uid = row["id"]
        require(str(UUID(uid)) == uid)
        # Reject UTC overflows before passing a date to the timeline.
        from datetime import datetime, timezone
        datetime.fromisoformat(row["created_at"]).astimezone(timezone.utc)
        for key in ("parents", "refuted"):
            values = item[key]
            require(isinstance(values, list) and all(isinstance(k,str) for k in values))
            require(len(values) == len(set(values)) and not (values and row["is_example"]))
        require(all(p in seen and not seen[p]["is_example"] for p in item["parents"]))
        require(all(row["conditions"].get(k) is not None for k in item["refuted"]))
        if uid in seen:
            require(dumps(seen[uid]) == dumps(item))
        seen[uid] = item
    return list(seen.values())


def snapshot(path):
    rows, damaged = ledger.read(path)
    require(not damaged)
    parents, refuted, _ = history.review(path, rows)
    return checked([dict(r, parents=sorted(parents[r["id"]]), refuted=sorted(refuted[r["id"]]))
                    for r in rows])


def encode(rows, suffix):
    rows = checked(rows)
    if suffix == ".json":
        text = dumps(rows)
    else:
        require(suffix == ".csv")
        stream = StringIO(newline="")
        writer = csv.writer(stream)
        writer.writerow(COLUMNS)
        for row in rows:
            cells = [dumps(row[k]) for k in COLUMNS]
            require(all(len(cell) <= csv.field_size_limit() for cell in cells))
            writer.writerow(cells)
        text = stream.getvalue()
    raw = text.encode("utf-8")
    require(len(raw) <= LIMIT)
    return raw


def export_file(path, destination):
    dest = Path(destination)
    require(dest.resolve() != Path(path).resolve())
    raw = encode(snapshot(path), dest.suffix.lower())
    with NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
        name = Path(tmp.name)
        try:
            tmp.write(raw)
            tmp.close()
            os.replace(name, dest)
        finally:
            name.unlink(missing_ok=True)


def read_file(source):
    source = Path(source)
    with source.open("rb") as handle:
        raw = handle.read(LIMIT+1)
    require(len(raw) <= LIMIT)
    text = raw.decode("utf-8-sig")
    if source.suffix.lower() == ".json":
        return checked(loads(text))
    require(source.suffix.lower() == ".csv")
    reader = csv.reader(StringIO(text, newline=""), strict=True)
    require(next(reader, None) == COLUMNS)
    rows = []
    for cells in reader:
        require(len(cells) == len(COLUMNS))
        rows.append(dict(zip(COLUMNS, map(loads, cells))))
    return checked(rows)


def restore(path, rows, *, confirmed):
    require(confirmed is True)
    rows = checked(rows)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    added = 0
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS trials (id TEXT PRIMARY KEY, payload TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS review_links "
                   "(trial TEXT, kind TEXT, target TEXT, PRIMARY KEY(trial,kind,target))")
        for item in rows:
            row = {k:item[k] for k in ledger.FIELDS}
            uid = row["id"]
            links = {(kind, target) for kind, key in (("parent","parents"),("condition","refuted"))
                     for target in item[key]}
            prior = db.execute("SELECT payload FROM trials WHERE id=?", (uid,)).fetchone()
            if prior:
                require(dumps(loads(prior[0])) == dumps(row))
                require(links == set(db.execute("SELECT kind,target FROM review_links WHERE trial=?", (uid,))))
                continue
            db.execute("INSERT INTO trials VALUES (?,?)", (uid,dumps(row)))
            db.executemany("INSERT INTO review_links VALUES (?,?,?)",
                           [(uid,kind,target) for kind,target in links])
            added += 1
    return added
