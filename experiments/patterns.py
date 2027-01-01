"""Exact next-term conjectures. Selection uses only a training prefix."""
from dataclasses import dataclass

from .local import rational, require
from .session import Preview
from .templates import Comparison


@dataclass(frozen=True)
class Proposal:
    rule: str
    parameter: str
    training: tuple
    predictions: tuple

    def test(self, question, observations, method, *, independent, conditions=()):
        require(question.strip() and method.strip() and independent is True)
        values = parse(observations)
        require(len(values) == len(self.predictions))
        comparison = Comparison()
        for i, (expected, observed) in enumerate(zip(self.predictions, values), len(self.training)+1):
            comparison.check(f"y[{i}]", str(expected), str(observed), expected == observed,
                             str(observed-expected))
        data = dict(research_question=question.strip(), protocol="sequence-v1", rule=self.rule,
                    parameter=self.parameter, training=list(map(str,self.training)),
                    horizon=len(values), independent=True)
        return Preview("free", f"sequence-v1 · {self.rule}", data, method.strip(), comparison,
                       tuple(dict.fromkeys(("same_series", "same_spacing", *conditions))), False)


def parse(text):
    require(isinstance(text,str) and 0 < len(text) <= 3000)
    parts = text.split()
    require(1 <= len(parts) <= 100)
    return tuple(rational(v) for v in parts)


def propose(text, horizon=1):
    """Do not select a rule using its future errors or extrapolate arbitrary interpolants."""
    require(type(horizon) is int and 1 <= horizon <= 10)
    xs = parse(text)
    require(len(xs) >= 4)
    steps = range(1,horizon+1)
    found = []

    def add(rule, parameter, outputs):
        found.append(Proposal(rule, str(parameter), xs, tuple(outputs)))

    diffs = [b-a for a,b in zip(xs,xs[1:])]
    if len(set(diffs)) == 1:
        add("difference", diffs[0], (xs[-1]+i*diffs[0] for i in steps))
    else:
        second = [b-a for a,b in zip(diffs,diffs[1:])]
        if len(xs) >= 5 and len(set(second)) == 1:
            add("second_difference",second[0],
                (xs[-1]+i*diffs[-1]+(i*(i+1)//2)*second[0] for i in steps))
        if xs[0]:
            ratio = xs[1]/xs[0]
            if all(b == ratio*a for a,b in zip(xs,xs[1:])):
                add("ratio",ratio,(xs[-1]*ratio**i for i in steps))
        for period in range(2,min(len(xs)//2,10)+1):
            if xs[period:] == xs[:-period]:
                add("period",period,(xs[-period+(i-1)%period] for i in steps))
                break
    return found
