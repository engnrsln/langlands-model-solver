from pathlib import Path
import unittest
from unittest.mock import patch

import clause_index
from evaluate_clauses import evaluate, score
from references import reading


class ClauseTests(unittest.TestCase):
    def test_pinned_results(self):
        rows = clause_index.load()
        self.assertEqual(len(rows), 29)
        self.assertEqual(len({r["name"] for r in rows}), 29)
        for row in rows:
            self.assertGreaterEqual(row["end"], row["line"])
            self.assertTrue(all(row["line"] <= n <= row["end"] for n in row["binder_lines"]))
            self.assertTrue(set(row["aliases"]) <= {r["name"] for r in rows})

    def test_retrieval(self):
        text = reading("Where is GeneralLinearForms.Main.Laplace used?")
        self.assertIn("Results.ramanujan_selberg", text)
        self.assertIn("Challenge.lean#L37630-L37632", text)
        self.assertIn("contains sorry", text)
        self.assertIn("Quantifier or arrow lines", text)
        self.assertFalse(clause_index.lookup("Other.GeneralLinearForms.Main.Laplace"))
        self.assertFalse(clause_index.lookup("Maass forms"))

    def test_external_scoring(self):
        rows = [{"clause":"GeneralLinearForms.Main.Laplace",
                 "used_by_Results_theorems":"ramanujan_selberg"},
                {"clause":"Unknown.Missing","used_by_Results_theorems":"words"}]
        result = score(rows)
        self.assertEqual(result["queries"], 2)
        self.assertEqual(result["exact_sets"], 1)
        self.assertEqual(result["missed"], ["Unknown.Missing"])

    def test_revision_mismatch(self):
        with self.assertRaises(ValueError):
            clause_index.build(b"wrong revision")
        with patch.object(Path, "read_bytes", return_value=b"unrelated"):
            with self.assertRaises(ValueError):
                evaluate(Path("example.csv"))

    def test_export_graph(self):
        import json
        from inspect_challenge import inspect
        data = [
            {"meta": {"lean": {"version": "4.34.1"}}},
            {"in": 1, "str": {"pre": 0, "str": "Results"}},
            {"in": 2, "str": {"pre": 1, "str": "test"}},
            {"in": 3, "str": {"pre": 0, "str": "sorryAx"}},
            {"in": 4, "str": {"pre": 0, "str": "Required"}},
            {"ie": 0, "sort": 0}, {"ie": 1, "const": {"name": 4}},
            {"ie": 2, "const": {"name": 3}},
            {"ie": 3, "app": {"fn": 2, "arg": 1}},
            {"ie": 4, "forallE": {"body": 1, "type": 0}},
            {"thm": {"name": 2, "type": 4, "value": 3}},
        ]
        report = inspect(map(json.dumps, data), ["Results.test", "Results.absent"])
        self.assertEqual(report["missing"], ["Results.absent"])
        row = report["results"]["Results.test"]
        self.assertEqual(row["type_constants"], ["Required"])
        self.assertTrue(row["sorryAx_in_body"])

    def test_elaborated_fallback(self):
        meta = clause_index.elaborated()
        self.assertEqual(set(meta), {"Results." + row["name"] for row in clause_index.load()})
        self.assertTrue(all(row["sorryAx_in_body"] for row in meta.values()))
        query = "ArthurParameters.Chevalley.InSpectrum"
        self.assertEqual(clause_index.lookup(query, source_only=True), [])
        self.assertIn("exported Lean type", reading(query))
        self.assertIn("Results.arthurForm", reading(query))
        self.assertEqual(clause_index.lookup("Unknown.Thing"), [])

    def test_inherited_constants_are_linked_once(self):
        query = "LocalLanglandsTheory.Datum.IsLanglands"
        row, = clause_index.lookup(query)
        self.assertEqual(row["name"], "riemann_hypothesis_automorphic_and_sato_tate")
        self.assertEqual(row["type_terms"], [query])
        self.assertEqual(row["wrappers"], [("grandRiemann", 37736, [query])])
        self.assertIn("type_of% in [Results.grandRiemann]", reading(query))
        self.assertNotIn("wrappers", clause_index.load()[0])

    def test_mixed_queries_keep_export_hits(self):
        explicit = "GeneralLinearForms.Main.Laplace"
        inferred = "ArthurParameters.Chevalley.InSpectrum"
        both = explicit + " and " + inferred
        rows = {r["name"]: r for r in clause_index.lookup(both)}
        self.assertEqual(rows["ramanujan_selberg"]["source_terms"], [explicit])
        self.assertEqual(rows["arthurForm"]["type_terms"], [inferred])
        self.assertNotIn("arthurForm", {r["name"] for r in clause_index.lookup(both, source_only=True)})

    def test_turkish_provenance(self):
        from references import TURKISH, ENTRIES
        self.assertEqual(set(TURKISH), {r[0] for r in ENTRIES})
        report = reading("LocalLanglandsTheory.Datum.IsLanglands ve Maass", "tr")
        self.assertIn("dolaylı eşleşme", report)
        self.assertIn("gerçek özdeğer", report)
        self.assertIn("sorry içeriyor", report)
        self.assertNotIn("exported Lean type", report)
