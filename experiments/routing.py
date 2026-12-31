"""Offline, bilingual template suggestions. Never infer fields or outcomes."""
import re
import unicodedata

# Only distinctive cues. Shared terms such as "coefficient" are insufficient.
CUES = {
    "A": ("bsd", "elliptic curve", "eliptik eğri", "analytic rank", "analitik rank", "weierstrass"),
    "B": ("galois", "frobenius", "factorization", "factorisation", "çarpan deseni", "polynomial mod", "polinom mod"),
    "C": ("ramanujan", "maass", "critical line", "kritik çizgi", "sıfırlar", "zeros", "coefficient bound", "katsayı sınırı"),
    "D": ("variety", "varyete", "motif", "motive", "zeta numerator", "zeta payı", "projective", "projektif"),
    "E": ("weight zero", "weight one", "weight 0", "weight 1", "ağırlık 0", "ağırlık 1",
          "finite image", "sonlu görüntü", "algebraic integer", "cebirsel tam sayı"),
}


def normalize(text):
    return " ".join(re.findall(r"[a-z0-9]+", unicodedata.normalize(
        "NFKD", text.casefold().replace("ı", "i")).encode("ascii", "ignore").decode()))


def suggest(text):
    """Return a single template and its matched cue or abstain on ties."""
    words = " " + normalize(text) + " "
    matches = [(kind, cue) for kind, cues in CUES.items() for cue in cues
               if " " + normalize(cue) + " " in words]
    if len({kind for kind, cue in matches}) == 1:
        return matches[0]
    return None
