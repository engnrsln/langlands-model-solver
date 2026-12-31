"""Shared input contracts for the two desktop languages and offline tests."""
import json

from .local import require, indices
from .templates import compare, Comparison

# Input fields, independent observations, condition keys, illustrative inputs and observations.
SPECS = {
    "A": (
        ("curve", "label", "primes", "level", "analytic_rank", "search_radius"),
        ("coefficients", "counts", "independent_points"),
        ("modular", "rank_known"),
        dict(curve=[-1, 0], primes=[5, 7], level=32, analytic_rank=0),
        dict(coefficients={"5": -2, "7": 0}, independent_points=0)),
    "B": (
        ("polynomial", "primes", "representation", "expected"),
        ("coefficients", "patterns"), ("geometric",),
        dict(polynomial=[1, 0, -2], primes=[5, 7], representation="standard"),
        dict(coefficients={"5": -1, "7": 1})),
    "C": (
        ("form", "weight", "level", "bound", "line", "zeta_seed"),
        ("coefficients", "real_parts", "tolerance"), ("holomorphic", "maass", "normalized"),
        dict(form="Δ", weight=12, level=1, bound="2*n^((k-1)/2)", line="1/2"),
        dict(coefficients={"2": -24, "3": 252}, real_parts=["1/2"], tolerance="1/1000")),
    "D": (
        ("variety", "curve", "dimension", "characteristic", "q", "numerators", "expected"),
        ("counts",), ("smooth", "projective"),
        dict(curve=[-1, 0], dimension=1, characteristic=5, q=[5], numerators={"5": [1, 2, 5]}), {}),
    "E": (
        ("form", "weight", "level", "character", "allowed"),
        ("coefficients",), ("geometric", "finite_expected"),
        dict(form="f", weight=1, level=23, character="χ", allowed=[-2, -1, 0, 1, 2]),
        dict(coefficients={"2": 1, "3": "-1", "5": "3/2"})),
    "free": (("description", "expected_text"), ("observed_text",), (),
             dict(description="2 + 2", expected_text="4"), dict(observed_text="4")),
}

TEXT = {"label", "form", "character", "bound", "variety", "representation",
        "description", "expected_text", "observed_text"}
ARRAYS = {"zeta_seed", "curve", "primes", "q", "polynomial", "real_parts", "allowed"}
MAPS = {"expected", "numerators", "coefficients", "counts", "patterns"}


def field_text(value):
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def parse_field(key, text):
    require(len(text) <= 3000)
    if key in TEXT:
        return text
    if key in ARRAYS:
        return json.loads(text if text.startswith("[") else "[" + text + "]")
    if key in MAPS:
        # Accept 5:-2,7:0 as well as JSON objects, but never discard a duplicate index.
        if not text.startswith("{"):
            import re
            text = "{" + re.sub(r"\b(\d+)\s*:", r'"\1":', text) + "}"

        def mapping(items):
            require(len(dict(items)) == len(items))
            return dict(items)
        value = json.loads(text, object_pairs_hook=mapping)
        require(isinstance(value, dict) and all(k.isdecimal() and str(int(k)) == k for k in value))
        return value
    if key in ("line", "tolerance"):
        return text
    return int(text)


def parse_fields(fields):
    return {key: parse_field(key, text.strip()) for key, text in fields.items() if text.strip()}


def conditions_for(kind, data):
    keys = list(SPECS[kind][2])
    if kind in ("A", "B"):
        prefix = "divides_level" if kind == "A" else "ramified"
        keys.extend(f"{prefix}@{p}" for p in indices(data["primes"], True))
    return keys


def evaluate(kind, data, obs):
    inputs, observations, *_ = SPECS[kind]
    require(data.keys() <= set(inputs) and obs.keys() <= set(observations))
    if kind == "free":
        require(data.get("description") and data.get("expected_text"))
        measured = obs.get("observed_text")
        result = Comparison()
        result.check("value", data["expected_text"], measured,
                     None if not measured else measured == data["expected_text"])
        return result
    if kind in ("A", "B", "D"):
        domain = {str(p) for p in data["q" if kind == "D" else "primes"]}
        for key, values in {**data, **obs}.items():
            if key in MAPS:
                require(isinstance(values, dict) and values.keys() <= domain)
    if kind in ("C", "E"):
        # Coefficients stay on the observation side of the saved record.
        return compare(kind, {**data, "coefficients": obs.get("coefficients", {})}, obs)
    return compare(kind, data, obs)
