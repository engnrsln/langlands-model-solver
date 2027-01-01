"""Closed, inspectable table scopes. Never evaluate a question as code."""
from datetime import date
import re


def day(text):
    try:
        value = date.fromisoformat(text)
    except ValueError:
        return None
    return value if value.isoformat() == text else None


def selection(table, column="", operator="", match="", calendar="", start="", end=""):
    fields = dict(column=column, operator=operator, match=match, calendar=calendar, start=start, end=end)
    if any(not isinstance(s, str) or not s.isprintable() or len(s) > 2000 for s in fields.values()):
        raise ValueError("scope")
    if column or operator or match:
        if column not in table.names or operator not in ("=", "!=") or not match.strip() or match != match.strip():
            raise ValueError("condition")
    if calendar or start or end:
        if calendar not in table.names or not day(start) or not day(end) or start > end:
            raise ValueError("window")
    return fields


def exclusions(table, scope):
    checked = selection(table, **scope)
    excluded = {}
    if checked["calendar"]:
        for i, text in enumerate(table.column(checked["calendar"]), 1):
            if not day(text):
                excluded[str(i)] = "unknown_date"
            elif not checked["start"] <= text <= checked["end"]:
                excluded[str(i)] = "outside_date"
    if checked["column"]:
        for i, text in enumerate(table.column(checked["column"]), 1):
            if not text:
                excluded.setdefault(str(i), "unknown_label")
            elif (text == checked["match"]) != (checked["operator"] == "="):
                excluded.setdefault(str(i), "outside_label")
    return excluded


# Require the whole request to fit, including the words after the last clause.
ACTION = (r"(?P<action>trend|eğilim|association|ilişki|count|sayım|summary|özet|distribution|dağılım|ratio of totals|toplamların oranı|"
          r"median|mean|average|range|compare group means|"
          r"ortanca|ortalama|aralık|grupları karşılaştır)")
FIELD = r'(?:"[^"\n]+"|[\w.-]+)'
DATE = r"\d{4}-\d{2}-\d{2}"
LABEL = rf'(?P<column>{FIELD})\s*(?P<op>!=|=|\bis not\s+|\bis\s+)\s*(?P<label>{FIELD})'
WINDOW = rf'(?P<calendar>{FIELD})\s+(?:from\s+)?(?P<start>{DATE})\s+(?:to|ile)\s+(?P<end>{DATE})(?:\s+arasında)?'
PATTERN = re.compile(rf'{ACTION}(?:\s+(?:where|için)\s+{LABEL})?'
                     rf'(?:\s+(?:and|ve|where|için)\s+{WINDOW})?\??', re.I)


TRAILING = re.compile(rf'(?:{LABEL}\s+)?(?:(?:ve\s+)?{WINDOW}\s+)?(?:için\s+)?{ACTION}\??', re.I)


def parse_request(table, text):
    found = PATTERN.fullmatch(text.strip()) or TRAILING.fullmatch(text.strip())
    if not found or (found["label"] or "").casefold() in ("not", "değil", "hariç"):
        return None

    def field(key):
        token = (found[key] or "").strip('"')
        if not token or token in table.names:
            return token
        candidates = [k for k in table.names if k.casefold() == token.casefold()]
        if len(candidates) != 1:
            raise ValueError("scope")
        return candidates[0]

    op = (found["op"] or "").strip().lower()
    action = found["action"].casefold().replace("i̇", "i")
    method = {"eğilim":"trend", "ilişki":"association", "sayım":"count", "özet":"summary", "dağılım":"distribution",
              "ratio of totals":"pooled", "toplamların oranı":"pooled", "ortalama":"mean", "average":"mean", "ortanca":"median", "aralık":"range",
              "compare group means":"compare", "grupları karşılaştır":"compare"}.get(action,action)
    return method, selection(table, field("column"), {"is":"=", "is not":"!="}.get(op,op),
                     (found["label"] or "").strip('"'), field("calendar"),
                     found["start"] or "", found["end"] or "")


def propose_scope(table, text):
    proposal = parse_request(table, text)
    return proposal[1] if proposal else None


def describe(scope, language):
    parts = []
    if scope and scope.get("column"):
        parts.append(f'{scope["column"]} {scope["operator"]} “{scope["match"]}”')
    if scope and scope.get("calendar"):
        parts.append(f'{scope["start"]} ≤ {scope["calendar"]} ≤ {scope["end"]}')
    if language == "en":
        return "Scope · " + (" and ".join(parts) or "All rows before quality checks")
    return "Kapsam · " + (" ve ".join(parts) or "Kalite kontrolünden önce tüm satırlar")
