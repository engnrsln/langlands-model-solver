"""Source-only links for Results statements. No Lean proof claims."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re

SOURCE_DIGEST = "7192667d9446d5714487fb3907e57df3184e74b949f0810ab0477fc7f0b54e1d"
INDEX = Path(__file__).with_name("gln_results.json")
QUALIFIED = re.compile(r"(?<![\w.])(?:[A-Z]\w*\.)+[A-Za-z_]\w*")


def build(raw):
    if hashlib.sha256(raw).hexdigest() != SOURCE_DIGEST:
        raise ValueError("Challenge.lean does not match the reviewed revision")
    lines = raw.decode("utf8").splitlines()
    results = []
    inside = False
    for i, text in enumerate(lines):
        if text in ("namespace Results", "end Results"):
            inside = text.startswith("namespace")
        if not inside or not text.startswith("theorem "):
            continue
        end = i
        while end < len(lines) and lines[end].strip():
            end += 1
        statement = "\n".join(lines[i:end])
        if not statement.rstrip().endswith(":= sorry"):
            raise ValueError(f"Review declaration at line {i+1}")
        results.append(dict(name=text.split()[1], line=i+1, end=end,
                            references=sorted(set(QUALIFIED.findall(statement))),
                            aliases=re.findall(r"type_of%\s+@(\w+)", statement),
                            binder_lines=[k+1 for k in range(i, end)
                                          if "∀" in lines[k] or "→" in lines[k]]))
    return results


@lru_cache(maxsize=1)
def load():
    return json.loads(INDEX.read_text(encoding="utf8"))


@lru_cache(maxsize=1)
def elaborated():
    data = json.loads(INDEX.with_name("challenge_metadata.json").read_text(encoding="utf8"))
    return data["results"]


def lookup(query, *, source_only=False):
    tokens = set(QUALIFIED.findall(query.rstrip(".")))
    if not tokens:
        return []
    matches = []
    for row in load():
        common = tokens.intersection(row["references"])
        if common:
            matches.append((-len(common), row["line"], row))
    if not source_only and not matches:
        for row in load():
            data = elaborated().get("Results." + row["name"], {})
            common = tokens.intersection(data.get("type_constants", []))
            if common:
                matches.append((-len(common), row["line"], dict(row, elaborated=True)))
    return [row for _, _, row in sorted(matches)]


def describe(row, base):
    url = f"{base}#L{row['line']}-L{row['end']}"
    lines = ", ".join(map(str, row["binder_lines"]))
    context = f" Quantifier or arrow lines: {lines}." if lines else ""
    if row.get("elaborated"):
        context += " Matched in the exported Lean type (MIT challenge)."
    return f"- [Results.{row['name']}]({url}) — contains sorry.{context}"


if __name__ == "__main__":
    import sys
    rows = build(Path(sys.argv[1]).read_bytes())
    INDEX.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
