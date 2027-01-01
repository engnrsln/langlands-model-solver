"""Prepare a read-only preview, then record exactly the reviewed values."""
from dataclasses import dataclass
from . import ledger
from .local import require
from .specs import parse_fields, evaluate, conditions_for
from .templates import Comparison


@dataclass(frozen=True)
class Preview:
    kind: str
    theorem: str
    data: dict
    method: str
    comparison: Comparison
    questions: tuple
    example: bool

    def record(self, answers, classification=None):
        require(set(answers) == set(self.questions))
        c = self.comparison
        return ledger.trial(theorem=self.theorem, template=self.kind, inputs=dict(self.data,engine="local-v1"),
                            conditions=answers, prediction=c.prediction, observation=c.observation,
                            difference=c.difference, outcome=c.outcome, method=self.method,
                            is_example=self.example, discrepancy_class=classification)


def prepare(kind, theorem, fields, observed, method, example=False, extra="", manual=False):
    require(theorem.strip() and method.strip())
    if manual:
        # This fallback preserves unsupported expressions without evaluating them.
        data = {k: v.strip() for k, v in fields.items() if v.strip()}
        expected = data.pop("expected_text", "")
        require(data and expected)
        value = observed.get("observed_text", "").strip()
        c = Comparison()
        c.check("manual_text", expected, value or None, value == expected if value else None)
        questions = list(conditions_for(kind, parse_fields({"primes": data["primes"]})
                         if kind in ("A", "B") else {}))
        data["manual_comparison"] = True
        data["manual_expected"] = expected
    else:
        data = parse_fields(fields)
        c = evaluate(kind, data, parse_fields(observed))
        questions = list(conditions_for(kind, data))
    for name in extra.splitlines():
        name = name.strip()
        if name:
            require(name not in questions)
            questions.append(name)
    return Preview(kind, theorem.strip(), data, method.strip(), c, tuple(questions), example)
