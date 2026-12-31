"""Inspect selected names in a trusted, independently built gln checkout."""
import argparse
import json
from pathlib import Path
import subprocess

from index_export import export
from clause_index import build, load, SOURCE_DIGEST
from references import REVISION

EXPECTED = "leanprover/lean4:v4.34.1"


def validate(project):
    def git(*args):
        return subprocess.check_output(["git", "-C", project, *args], text=True, timeout=30).strip()
    if git("rev-parse", "HEAD") != REVISION:
        raise ValueError(f"Checkout must be at {REVISION}")
    if git("status", "--porcelain"):
        raise ValueError("Checkout contains local changes")
    if build((project / "Challenge.lean").read_bytes()) != load():
        raise ValueError("Challenge index mismatch")
    if (project / "lean-toolchain").read_text().strip() != EXPECTED:
        raise ValueError("Unexpected Lean toolchain")


def audit(project, module, names):
    validate(project)
    rows = export(project, module, names)
    if not names or len(rows) != len(names):
        raise ValueError("Missing declarations")
    for row, requested in zip(rows, names):
        if row["lean"] != "4.34.1" or row["name"] != requested:
            raise ValueError("Exported name or Lean version mismatch")
        row["challenge_sha256"] = SOURCE_DIGEST
        row["revision"] = REVISION
        row["import"] = module
        row["evidence"] = "compiled environment metadata, no independent proof replay"
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("module")
    parser.add_argument("names", nargs="+")
    args = parser.parse_args()
    for item in audit(args.project.resolve(), args.module, args.names):
        print(json.dumps(item, ensure_ascii=False))
