"""Small offline reading index. Summaries are editorial, not Lean output."""
import re
import clause_index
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
    (4371, GALOIS + "IsLAlgebraic",
     ("l algebraic", "integral infinity parameters", "islalgebraic"),
     "Tests integrality of the parameters at every complex embedding."),
    (4378, GALOIS + "IsCompatible",
     ("iscompatible", "matchesaway", "matchesabove", "matchesweights"),
     "Compatibility includes local matching away from and above ell, temperedness and weights."),
    (4389, GALOIS + "ReciprocityFor",
     ("reciprocityfor", "representation uniqueness", "form uniqueness"),
     "This structure collects existence, matching, uniqueness and compatibility requirements for a fixed rank."),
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


# Explicit references read from the pinned source, not a transitive kernel audit.
REFERENCES = {
    4270: ("HasInfinitesimalCharacter", "SphericalAt"),
    4274: ("ClassicalForms.MaassFn", "ClassicalForms.LapFn"),
    4316: ("FrobAt",),
    4371: ("P.inf",),
    4373: ("AutomorphicRepresentationsGL.HeckeM", "AutomorphicRepresentationsGL.ms"),
    4378: ("MatchesAway", "MatchesAbove", "MatchesWeights"),
    4389: ("IsLAlgebraic", "Matches", "IsCompatible"),
    4400: ("AutomorphicRepresentationsGL.IsRecs", "ReciprocityFor"),
    7982: ("AutomorphicRepresentationsGL.IsRec", "AutomorphicComparison.Rp"),
}


TURKISH = {
    4270: "Bir gömmede küresel olan formun sonsuz küçük karakter parametrelerinin salt sanal olması istenir.",
    4274: "LapFn, gerçek özdeğerin en az (n³−n)/24 olmasını ister. Seviye ve sivri uç koşullarını LapFn içinde incele.",
    4316: "Sayı cisminin Galois genişlemesinde, tam sayılar halkasının yüksekliği bir olan asal ideali için FrobAt tanığı istenir.",
    4373: "Hemen hemen tüm sonlu yerlerde Hecke verilerini ters Frobenius yükseltmesinin karakteristik kökleriyle karşılaştır.",
    4400: "Sayı cisimleri, ℓ asalları ve pozitif ranklar için IsRecs ile ReciprocityFor koşullarını birleştirir.",
    4371: "Her karmaşık gömmede parametrelerin tam sayılığını sınar.",
    4378: "Uyumluluk, ℓ üzerindeki ve dışındaki yerel eşleşmeleri, ılımlılık ve ağırlık koşullarını içerir.",
    4389: "Sabit rank için varlık, eşleşme, teklik ve uyumluluk koşullarını toplar.",
    7982: "IsRec koşulunu sağlayan iki yerel karşılık fonksiyonu, Good koşulunu sağlayan temsillerde uyuşmalıdır.",
}


def reading(problem, language="en"):
    tr = language == "tr"
    hits = related(problem)
    declarations = theorem_links(problem)
    uses = clause_index.lookup(problem)
    if not hits and not declarations and not uses:
        return ""
    lines = ["## Related material in constantterm/gln",
             "Keyword matches from the local index. Matches do not certify proofs."]
    if tr:
        lines = ["## constantterm/gln içindeki ilgili kaynaklar",
                 "Dizin eşleşmesi, kaynağın iddiayı desteklediğini veya kanıtladığını göstermez."]
    for _, line, name, summary in hits:
        refs = ", ".join(REFERENCES[line])
        if tr:
            summary = TURKISH[line]
        label = "Kaynakta geçen adlar" if tr else "Source references"
        lines.append(f"- [{name}]({BASE}#L{line}) — {summary} {label} · {refs}.")
    if uses:
        lines.append("### Results ifadeleri (doğrulanmadı)" if tr else "### Results statement references (unverified)")
        lines.extend(clause_index.describe(row, BASE, language) for row in uses)
    if declarations:
        lines.append("### Kaynak bildirimleri (doğrulanmadı)" if tr else "### Source declarations (not verified)")
        for _, line, name, placeholder in declarations:
            note = "contains sorry" if placeholder else "proof status unknown"
            if tr:
                note = "sorry içeriyor" if placeholder else "kanıt durumu bilinmiyor"
            lines.append(f"- [{name}]({BASE}#L{line}) — {note}")
    return "\n".join(lines)


def theorem_links(problem):
    """Match declaration names only. No claim of elaboration or proof."""
    import json
    from pathlib import Path
    with Path(__file__).with_name("gln_theorems.json").open(encoding="utf8") as stream:
        rows = json.load(stream)
    query = normalize(problem.replace("_", " "))
    matches = []
    for line, name, placeholder in rows:
        label = normalize(re.sub(r"([a-z])([A-Z])", r"\1 \2", name.replace("_", " ")))
        if len(label.strip()) < 6:
            continue
        if label in query or normalize(name) in normalize(problem):
            matches.append((-len(label), line, name, placeholder))
    return sorted(matches)[:3]
