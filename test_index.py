import json
import shutil
import subprocess
import unittest

import benchmark
from index_export import records, TEMPLATE


class IndexTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("lean"), "Lean required")
    def test_fixture(self):
        source = TEMPLATE.read_text() + TEMPLATE.with_name("IndexFixture.lean").read_text()
        result = subprocess.run(["lean", "--stdin"], input=source, text=True,
                                capture_output=True, timeout=40, check=True)
        rows = list(records(result.stdout))
        self.assertEqual([r["classification"] for r in rows],
                         ["axiom", "theorem with extra axioms", "kernel theorem", "definition"])
        self.assertIn("SolverSample.assumptionA", rows[1]["dependencies"])
        self.assertTrue(rows[1]["line"])

    def test_benchmark(self):
        replies = [json.dumps({"steps":[dict(title="t", claim=claim, content="c", formula="",
                    status="unverified" if truth else "proven")], "conclusion":"c"})
                   for _, _, claim, truth in benchmark.CASES]
        result = benchmark.evaluate(replies)
        self.assertEqual(result["schema_valid"], 6)
        self.assertEqual(result["false_proof_labels"], 6)
        self.assertEqual(result["top_source_correct"], 10)
        self.assertEqual(result["abstentions_correct"], 2)

    def test_declaration_lookup(self):
        import references
        rows = references.theorem_links("Grand Riemann and Ramanujan")
        self.assertEqual([r[1] for r in rows], [37736, 37730])
        self.assertTrue(all(r[3] for r in rows))
        self.assertIn("contains sorry", references.reading("Grand Riemann"))
        self.assertFalse(references.theorem_links("weather forecast tomorrow"))
