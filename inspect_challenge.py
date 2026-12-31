"""Inspect the pinned MIT challenge export as data. Does not run upstream Lean."""
from array import array
import hashlib
import json
from pathlib import Path
import subprocess

import clause_index

COMPRESSED = "803c1bed10f74e2dff278e6162e6cc042814573a882150335451a0e18b9c2748"
UNPACKED = "8877c7ea795aab5af1b892d4075718b2ac6d5c36be3914a2c45814faa4363803"


def inspect(lines, selected, digest=None):
    names = [""]
    # Each expression is represented by up to three edges. Negative edges
    # encode constant names. The zero edge is unused (expression 0 is a sort).
    edges = array("i")
    wanted = {}
    meta = None
    for line in lines:
        if digest is not None:
            digest.update(line)
        obj = json.loads(line)
        if "meta" in obj:
            meta = obj["meta"]
        elif "in" in obj:
            if obj["in"] != len(names):
                raise ValueError("Unexpected name index")
            entry = obj.get("str") or obj["num"]
            prefix = names[entry["pre"]]
            suffix = entry["str"] if "str" in entry else str(entry["i"])
            names.append(prefix + "." + suffix if prefix else suffix)
        elif "ie" in obj:
            if obj["ie"] * 3 != len(edges):
                raise ValueError("Unexpected expression index")
            if "app" in obj:
                a = obj["app"]
                children = (a["fn"], a["arg"], 0)
            elif "const" in obj:
                children = (-obj["const"]["name"], 0, 0)
            elif "proj" in obj:
                children = (obj["proj"]["struct"], -obj["proj"]["typeName"], 0)
            elif "forallE" in obj or "lam" in obj or "letE" in obj:
                a = obj.get("forallE") or obj.get("lam") or obj["letE"]
                children = (a["body"], a["type"], a.get("value", 0))
            elif "sort" in obj or "bvar" in obj or "natVal" in obj or "strVal" in obj:
                children = (0, 0, 0)
            else:
                raise ValueError(f"Unknown expression kind {list(obj)}")
            edges.extend(children)
        elif "thm" in obj:
            thm = obj["thm"]
            name = names[thm["name"]]
            if name in selected:
                wanted[name] = thm

    def constants(root):
        stack, visited, result = [root], set(), set()
        while stack:
            idx = stack.pop()
            if idx < 0:
                result.add(names[-idx])
            elif idx and idx not in visited:
                visited.add(idx)
                stack.extend(edges[3*idx:3*idx+3])
        return sorted(result)

    records = {}
    for name, thm in sorted(wanted.items()):
        body = constants(thm["value"])
        records[name] = {"type_constants": constants(thm["type"]),
                         "sorryAx_in_body": "sorryAx" in body}
    return {"metadata": meta, "expressions": len(edges)//3, "results": records,
            "missing": sorted(set(selected) - set(records))}


def from_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024*1024), b""):
            digest.update(block)
    if digest.hexdigest() != COMPRESSED:
        raise ValueError("Compressed export checksum mismatch")
    unpacked = hashlib.sha256()
    selected = {"Results." + item["name"] for item in clause_index.load()}
    with subprocess.Popen(["zstd", "-dc", "--", str(path)], stdout=subprocess.PIPE) as proc:
        with proc.stdout:
            report = inspect(proc.stdout, selected, unpacked)
    if proc.returncode or unpacked.hexdigest() != UNPACKED:
        raise ValueError("Unpacked export checksum mismatch")
    report["sha256"] = UNPACKED
    return report


if __name__ == "__main__":
    import sys
    print(json.dumps(from_file(Path(sys.argv[1])), indent=2, ensure_ascii=False))
