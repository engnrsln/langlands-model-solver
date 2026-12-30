"""Export named declarations from a trusted, prebuilt Lean project."""
import argparse
import json
from pathlib import Path
import re
import subprocess

TEMPLATE = Path(__file__).with_name("ExportIndex.lean")


def records(stdout):
    for line in stdout.splitlines():
        if line.startswith("SOLVER_INDEX "):
            record = json.loads(line.removeprefix("SOLVER_INDEX "))
            axioms = set(record["axioms"])
            record["classification"] = (
                "incomplete" if "sorryAx" in axioms else
                record["kind"] if record["kind"] != "theorem" else
                "theorem with extra axioms" if axioms - {"propext", "Quot.sound", "Classical.choice"}
                else "kernel theorem")
            yield record


def export(project, module, names):
    for name in [module, *names]:
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_']*(?:[.][A-Za-z_][A-Za-z0-9_']*)*", name):
            raise ValueError("Expected qualified Lean identifiers")
    source = f"import {module}\n" + TEMPLATE.read_text(encoding="utf8")
    source += "\n#solver_index " + " ".join(names) + "\n"
    result = subprocess.run(["lake", "env", "lean", "--stdin"], input=source,
                            cwd=project, text=True, capture_output=True, timeout=180)
    if result.returncode:
        raise RuntimeError((result.stdout + result.stderr)[-1500:])
    rows = list(records(result.stdout))
    if len(rows) != len(names):
        raise RuntimeError("Incomplete declaration export")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("module")
    parser.add_argument("names", nargs="+")
    args = parser.parse_args()
    for item in export(args.project, args.module, args.names):
        print(json.dumps(item, ensure_ascii=False))
