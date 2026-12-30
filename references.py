"""Small offline reading index. Summaries are editorial, not Lean output."""
import re
import unicodedata

REVISION = "9924a353b78b2920c20fdf585ae0e302d6206451"
BASE = f"https://github.com/constantterm/gln/blob/{REVISION}/Challenge.lean"
GALOIS = "ReciprocityAllWeights.GaloisAwayFromEll."
ENTRIES = (
    (4270, "GeneralLinearForms.Main.SelbergConj",
     ("selberg conjecture", "selberg varsayımı", "spherical at", "infinitesimal character", "selbergconj"),
     "For a spherical form at an embedding, the proposed condition makes each infinitesimal character parameter purely imaginary."),
    (4274, "GeneralLinearForms.Main.Laplace",
     ("maass", "laplace eigenvalue", "laplace özdeğeri", "laplacian", "selberg eigenvalue"),
     "The LapFn clause asks for a real eigenvalue at least (n^3-n)/24. Check the level and cusp conditions in LapFn."),
    (4316, "ArtinSatoTate.FrobeniusExistsAtEveryPlace",
     ("frobenius", "frobat", "frobeniusexistsateveryplace"),
     "For a Galois extension over a number field and a height-one prime of its integers, this asks for a FrobAt witness."),
    (4373, GALOIS + "Matches",
     ("hecke", "frobenius", "satake parameter"),
     "At almost all finite places, compare Hecke data with characteristic roots for an inverse Frobenius lift."),
    (4400, GALOIS + "Reciprocity",
     ("langlands reciprocity", "langlands karşılıklılığı", "galois", "automorphic reciprocity"),
     "Combines IsRecs with ReciprocityFor over number fields, primes ell and positive ranks."),
    (7982, "ReciprocityAllWeights.CorrespondenceIsUnique",
     ("correspondenceisunique", "uniqueness of local langlands", "local langlands uniqueness"),
     "Two local correspondence functions satisfying IsRec must agree on representations satisfying Good."),
)


def normalize(value):
    value = unicodedata.normalize("NFKC", value).casefold().replace("i\u0307", "i")
    return " " + re.sub(r"[^\w]+", " ", value).strip() + " "


def related(problem):
    query = normalize(problem)
    matches = []
    for line, name, keywords, summary in ENTRIES:
        score = sum(normalize(term) in query for term in (*keywords, name))
        if score:
            matches.append((-score, line, name, summary))
    return sorted(matches)[:3]


def reading(problem):
    hits = related(problem)
    if not hits:
        return ""
    lines = ["## Related definitions in constantterm/gln",
             "Keyword matches from the local index. These propositions are definitions, not proof evidence."]
    for _, line, name, summary in hits:
        lines.append(f"- [{name}]({BASE}#L{line}) — {summary}")
    return "\n".join(lines)
