"""Rebuild the source-only index from the local pinned Challenge.lean."""
import json
from pathlib import Path
import re
import subprocess
from references import REVISION


def scan(source):
    lines = source.splitlines()
    rows = []
    for i, line in enumerate(lines):
        match = re.match(r"^theorem\s+(\S+)", line)
        if not match:
            continue
        j = i
        while j < len(lines) and lines[j].strip():
            j += 1
        block = "\n".join(lines[i:j])
        rows.append([i+1, match[1], bool(re.search(r"\bsorry\b", block))])
    return rows


if __name__ == "__main__":
    import sys
    source = subprocess.check_output(["git", "-C", sys.argv[1], "show", REVISION + ":Challenge.lean"])
    rows = scan(source.decode("utf8"))
    Path("gln_theorems.json").write_text("[\n" + ",\n".join(
        "  " + json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in rows
    ) + "\n]\n", encoding="utf8")
