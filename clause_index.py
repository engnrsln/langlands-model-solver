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
    rows = {r["name"]: r for r in load()}
    direct = {name: tokens.intersection(row["references"]) for name, row in rows.items()}
    remaining = tokens.difference(*direct.values())
    inferred = {name: set() for name in rows}
    if remaining and not source_only:
        metadata = elaborated()
        for name in rows:
            constants = metadata.get("Results." + name, {}).get("type_constants", ())
            inferred[name] = remaining.intersection(constants)

    # A type_of% wrapper inherits constants from the statements it combines.
    # Preserve the link under its source instead of counting it twice.
    wrappers = {name: [] for name in rows}
    for name, row in rows.items():
        inherited_terms = set()
        for target in row["aliases"]:
            inherited = inferred[name] & inferred[target]
            if inherited:
                wrappers[target].append((name, row["line"], sorted(inherited)))
                inherited_terms.update(inherited)
        inferred[name] -= inherited_terms
    matches = []
    for name, row in rows.items():
        count = len(direct[name]) + len(inferred[name])
        if count:
            hit = dict(row, source_terms=sorted(direct[name]), type_terms=sorted(inferred[name]),
                       wrappers=wrappers[name])
            if inferred[name]:
                hit["elaborated"] = True
            matches.append((-count, -len(direct[name]), row["line"], hit))
    return [item[-1] for item in sorted(matches)]


def describe(row, base, language="en"):
    tr = language == "tr"
    url = f"{base}#L{row['line']}-L{row['end']}"
    lines = ", ".join(map(str, row["binder_lines"]))
    context = ""
    if lines:
        context += f" Niceleyici veya ok içeren satırlar · {lines}." if tr else f" Quantifier or arrow lines: {lines}."
    if row.get("source_terms"):
        context += (" Kaynak metninde · " if tr else " In source text · ") + ", ".join(row["source_terms"]) + "."
    if row.get("type_terms"):
        context += (" MIT dışa aktarımındaki Lean türünde · " if tr else " Matched in the exported Lean type (MIT challenge) · ") + ", ".join(row["type_terms"]) + "."
    for name, line, terms in row.get("wrappers", ()):
        prefix = " type_of% üzerinden dolaylı eşleşme" if tr else " Also included via type_of% in"
        context += f"{prefix} [Results.{name}]({base}#L{line}) · " + ", ".join(terms) + "."
    label = "sorry içeriyor" if tr else "contains sorry"
    return f"- [Results.{row['name']}]({url}) — {label}.{context}"


if __name__ == "__main__":
    import sys
    rows = build(Path(sys.argv[1]).read_bytes())
    INDEX.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
