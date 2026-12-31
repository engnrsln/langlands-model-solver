import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from estimation.study import FORMS
from guided_flow import GuidedFlow


class StudyTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "feedback.jsonl"

    def study(self, k, conditions="dry", answer=True):
        flow = GuidedFlow()
        flow.start_study(k, [v for _, v in FORMS[k][1]], "a", conditions)
        for q in flow.assumptions:
            flow.answer(q, answer)
        flow.advance(self.path)
        return flow

    def test_all_examples(self):
        for k in FORMS:
            with self.subTest(k=k):
                f = self.study(k)
                self.assertTrue(f.next_step, f.reasons)
                self.assertTrue(json.loads(f.raw))
                self.assertIn(f.result, f.markdown())
        self.assertIsNone(self.study("count", answer=None).estimate)

    def test_visibility_loop(self):
        f = self.study("visibility")
        self.assertEqual(float(f.estimate), 400)
        f.advance()
        f.record("500", self.path, independent=True)
        self.assertIn("100", f.difference)
        after = self.study("visibility")
        self.assertEqual(float(after.estimate), 500)
        self.assertEqual(after.study["records"], 1)
        self.assertEqual(self.study("visibility", "rain").study["records"], 0)
        self.assertEqual(float(self.study("visibility", "rain").estimate), 400)

    def test_forecast_and_class(self):
        for k, actual, label in [("forecast", "220", "220"), ("class", "Biber", "Biber")]:
            f = self.study(k)
            f.advance()
            f.record(actual, self.path, independent=True)
            before = json.loads(f.raw)["probabilities"]
            after = json.loads(self.study(k).raw)["probabilities"]
            self.assertGreater(after[label], before[label])
            self.assertAlmostEqual(sum(after.values()), 1)

    def test_uncertain_or_refuted_never_teaches(self):
        for answer, refuted in [(None, False), (False, False), (True, True)]:
            f = self.study("visibility", answer=answer)
            f.advance()
            with self.assertRaises(ValueError):
                f.record("500", self.path, refuted, independent=True)
            f.record("500", self.path, refuted)
        self.assertEqual(float(self.study("visibility").estimate), 400)
