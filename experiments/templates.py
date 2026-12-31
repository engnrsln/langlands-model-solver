"""Local experimental predictions and comparisons. No provider output is consumed."""
from dataclasses import dataclass, field

import sympy as sp

from . import geometry
from .local import rank_witness, algebraic, integrality, bound, extension_points, factor_pattern, indices, integer, points, rational, require


@dataclass
class Comparison:
    prediction: dict = field(default_factory=dict)
    observation: dict = field(default_factory=dict)
    difference: dict = field(default_factory=dict)
    missing: list = field(default_factory=list)

    def check(self, key, expected, observed, agrees, gap=None):
        self.prediction[key] = expected
        if observed is not None:
            self.observation[key] = observed
        if agrees is None:
            self.missing.append(key)
        elif not agrees:
            self.difference[key] = dict(expected=expected, observed=observed, gap=gap)

    @property
    def outcome(self):
        if self.difference.keys() - {"inconclusive"}:
            return "mismatched"
        if self.missing or not self.prediction:
            return "inconclusive"
        return "matched"


def at(mapping, n):
    require(isinstance(mapping, dict))
    return mapping.get(str(n))


def elliptic(data, obs, result):
    model = data.get("curve")
    require(model or data.get("label"))
    for p in indices(data["primes"], True):
        key = f"a_p[{p}]"
        if model and p <= 2003:
            rec = points(model, p)
            rec["method"] = "local"
        else:
            rec = dict(points=at(obs.get("counts", {}), p), method="manual")
        count = rec["points"]
        supplied = at(obs.get("counts", {}), p)
        if supplied is not None and rec["method"] == "local":
            integer(supplied, 0)
            result.check(f"count[{p}]", count, supplied, supplied == count, supplied-count)
        if count is not None:
            integer(count, 1)
        ap = None if count is None or rec.get("singular") else p + 1 - count
        coefficient = at(obs.get("coefficients", {}), p)
        if coefficient is not None:
            rec["coefficient"] = integer(coefficient)
        delta = None if ap is None or coefficient is None else coefficient-ap
        result.check(key, ap, rec, None if delta is None else delta == 0, delta)
    rank, found = data.get("analytic_rank"), obs.get("independent_points")
    if "search_radius" in data:
        witness = rank_witness(model, data["search_radius"])
        result.observation["rank_search"] = witness
        if found is not None:
            result.observation["manual_lower_bound"] = integer(found, 0)
        if witness["lower_bound"]:
            found = max(found or 0, witness["lower_bound"])
    if rank is not None or found is not None or "search_radius" in data:
        if rank is not None:
            integer(rank, 0)
        if found is not None:
            integer(found, 0)
        delta = None if rank is None or found is None else found-rank
        # A search supplies a lower bound, never an upper bound.
        result.check("rank_lower_bound", {"at_most": rank}, found,
                     None if delta is None or delta < 0 else delta == 0, delta)


def galois(data, obs, result):
    rule = data.get("representation")
    require(rule in ("permutation", "standard", "manual"))
    poly = data["polynomial"]
    require(isinstance(poly, list) and 2 <= len(poly) <= 13 and integer(poly[0]) != 0)
    for coefficient in poly:
        integer(coefficient)
    for p in indices(data["primes"], True):
        if p <= 2003 and poly[0] % p:
            rec = factor_pattern(poly, p)
            rec["method"] = "local"
        else:
            degrees = at(obs.get("patterns", {}), p)
            if degrees is not None:
                require(isinstance(degrees, list) and degrees and all(integer(x, 1) for x in degrees))
            rec = dict(degrees=degrees, method="manual")
        predicted = None
        if not rec.get("repeated") and rec["degrees"]:
            if rule == "manual":
                predicted = at(data.get("expected", {}), p)
                if predicted is not None:
                    integer(predicted)
            else:
                predicted = rec["degrees"].count(1) - int(rule == "standard")
        value = at(obs.get("coefficients", {}), p)
        if value is not None:
            rec["coefficient"] = integer(value)
        gap = None if predicted is None or value is None else value-predicted
        result.check(f"a_p[{p}]", predicted, rec, None if gap is None else gap == 0, gap)


def growth(data, obs, result):
    coefficients = data.get("coefficients", {})
    require(isinstance(coefficients, dict) and len(coefficients) <= 100)
    require(data.get("form") or coefficients)
    if "zeta_seed" in data:
        from .zeros import investigate
        require(data.get("form") == "Riemann zeta")
        probe = investigate(data["zeta_seed"])
        result.check("numerical_probe", "Re(s)=1/2", probe, None)
    nearest = None
    for key, value in coefficients.items():
        n = integer(int(key), 1, 10**6)
        require(str(n) == key)
        limit = bound(data["bound"], n, data.get("weight"))
        magnitude = abs(sp.Rational(rational(value)))
        margin = limit-magnitude
        require(margin.is_nonnegative is not None)
        result.check(f"abs[{n}]", str(limit), str(magnitude), bool(margin.is_nonnegative), str(-margin))
        if nearest is None or abs(margin) < abs(nearest[1]):
            nearest = (n, margin)
    if nearest:
        result.observation["nearest"] = dict(n=nearest[0], margin=str(nearest[1]))
    if "line" in data or not coefficients:
        line = data.get("line")
        if line is not None:
            rational(line)
        zeros = obs.get("real_parts", [])
        require(isinstance(zeros, list) and len(zeros) <= 100)
        if not zeros or line is None:
            result.check("zeros", line, zeros, None)
        else:
            tolerance = obs.get("tolerance")
            for i, value in enumerate(zeros):
                distance = abs(rational(value)-rational(line))
                if tolerance is not None:
                    require(rational(tolerance) >= 0)
                result.check(f"zero[{i}]", line, value,
                             None if tolerance is None else distance <= rational(tolerance), str(distance))


def variety(data, obs, result):
    # For curves, P(T) is the numerator of Z(T). No such rule is assumed for other varieties.
    model = data.get("curve")
    require(model or data.get("variety"))
    surface = geometry.hypersurface(data.get("variety", ""))
    if surface:
        require(not model and not data.get("numerators"))
    budget = 600_000
    for q in indices(data["q"]):
        require(q >= 2 and len(sp.factorint(q)) == 1)
        rec = None
        if surface:
            rec, budget = geometry.count(surface, q, budget)
        if model and (q <= 125 or sp.isprime(q) and q <= 2003):
            rec = points(model, q) if sp.isprime(q) else extension_points(model, q)
            rec["method"] = "local"
        if rec is None:
            rec = dict(points=at(obs.get("counts", {}), q), method="manual")
        value = rec["points"]
        supplied = at(obs.get("counts", {}), q)
        if supplied is not None and rec["method"] == "local":
            integer(supplied, 0)
            result.check(f"count[{q}]", value, supplied, supplied == value, supplied-value)
        if value is not None:
            integer(value, 0)
        expected = at(data.get("expected", {}), q)
        numerator = at(data.get("numerators", {}), q)
        if numerator is not None:
            require(data.get("dimension") == 1 and isinstance(numerator, list)
                    and 3 <= len(numerator) <= 21 and len(numerator) % 2 == 1)
            a = [integer(c) for c in numerator]
            require(a[0] == 1)
            g = len(a)//2
            require(expected is None)
            expected = q+1+a[1]
            for i in range(g):
                target = q**(g-i)*a[i]
                result.check(f"reciprocity[{q},{i}]", target, a[-1-i],
                             target == a[-1-i], a[-1-i]-target)
        if expected is not None:
            integer(expected, 0)
        delta = None if expected is None or value is None or rec.get("singular") else value-expected
        result.check(f"N[{q}]", expected, rec, None if delta is None else delta == 0, delta)


def weight(data, obs, result):
    if data.get("weight") is not None:
        integer(data["weight"], 0, 1)
    coefficients = data.get("coefficients", {})
    require(data.get("form") or coefficients)
    require(isinstance(coefficients, dict) and len(coefficients) <= 100)
    alphabet = data.get("allowed")
    if alphabet is not None:
        require(isinstance(alphabet, list) and 0 < len(alphabet) <= 100)
        allowed = set(map(algebraic, alphabet))
    for key, raw in coefficients.items():
        value = algebraic(raw)
        integral, evidence = integrality(value)
        result.observation[f"arithmetic[{key}]"] = evidence
        result.check(f"integral[{key}]", "algebraic integer", raw, integral)
        if alphabet is not None:
            result.check(f"trace[{key}]", alphabet, raw, value in allowed)
    if not coefficients:
        result.check("integral", "integer", None, None)
    result.observation["distinct"] = len(set(map(algebraic, coefficients.values())))


TEMPLATES = dict(A=elliptic, B=galois, C=growth, D=variety, E=weight)


def compare(template, inputs, observations):
    require(isinstance(inputs, dict) and isinstance(observations, dict))
    for key in ("dimension", "level", "characteristic", "weight"):
        if inputs.get(key) is not None:
            integer(inputs[key], 1 if key == "level" else 0)
    if inputs.get("curve") is not None:
        require(isinstance(inputs["curve"], list) and len(inputs["curve"]) in (2, 5))
        for c in inputs["curve"]:
            integer(c)
    if template == "D" and inputs.get("characteristic") is not None:
        char = inputs["characteristic"]
        require(sp.isprime(char) and all(q % char == 0 for q in inputs["q"]))
    result = Comparison()
    TEMPLATES[template](inputs, observations, result)
    if result.missing:
        result.difference["inconclusive"] = result.missing
    result.observation["supplied"] = observations
    return result
