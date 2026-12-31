import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from guided_flow import GuidedFlow, GOALS, STAGES, affected


class FlowTests(unittest.TestCase):
    def run_case(self, index, text=None, answer=True):
        flow = GuidedFlow(goal=GOALS[index])
        flow.advance()
        flow.submit(text if text is not None else flow.example)
        flow.advance()
        flow.answer(flow.unknown, answer)
        flow.advance()
        self.assertEqual(flow.stage, "result")
        self.assertTrue(all(x in flow.summary() for x in
                            [flow.result, flow.interval, flow.confidence, flow.uncertainty]))
        return flow

    def test_all_paths(self):
        for i in range(6):
            self.run_case(i)
        flow = GuidedFlow()
        for stage in STAGES:
            self.assertEqual(stage, flow.stage)
            flow.skip()
        for stage in reversed(STAGES):
            self.assertEqual(stage, flow.stage)
            flow.back()

    def test_unknown_and_no(self):
        flow = self.run_case(0, answer=None)
        self.assertIn(flow.unknown, flow.suggestion())
        self.assertIn("Çok düşük", flow.confidence)
        flow.back()
        flow.answer(flow.unknown, False)
        flow.advance()
        self.assertIn("belirsiz", flow.interval)
        self.assertIn("düzelt", flow.suggestion())

    def test_scope(self):
        self.assertIn("Genel kanıt yok", self.run_case(1).result)
        self.assertIn("n=1", self.run_case(2).result)
        for text in ("verified", "n/0 = n", "proven"):
            self.assertEqual(self.run_case(3, text).result, "Sonuç açık kaldı")

    def test_feedback(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "feedback.jsonl"
            for actual in ("2", "1,5"):
                flow = self.run_case(0, "1 2")
                flow.advance()
                flow.record(actual, path)
            one, two = map(json.loads, path.read_text().splitlines())
            self.assertIn("1/2", one["difference"])
            self.assertIn("Sonuç", one["review"])
            self.assertEqual(two["review"], [])
            flow.back()
            flow.back()
            flow.back()
            flow.back()
            flow.submit("42")
            self.assertFalse(flow.actual or flow.result)

    def test_refuted_step_and_return(self):
        flow = self.run_case(3)
        self.assertEqual(flow.follow_suggestion(), "check_nat")
        flow.advance()
        with TemporaryDirectory() as folder:
            flow.record("Koşul hatalı", Path(folder) / "log", refuted=True)
        self.assertEqual(set(flow.review), {"Girdi", "Hesap", "Sonuç"})
        for _ in range(3):
            flow.back()
        flow.advance()
        self.assertIn("yeniden incelenecek", flow.markdown())
        flow.back()
        flow.answer(next(iter(flow.assumptions)), None)
        flow.advance()
        self.assertFalse(flow.actual or flow.review)
        flow.follow_suggestion()
        self.assertEqual(flow.stage, "assumptions")

    def test_invalid_measurement_and_failed_write(self):
        flow = self.run_case(0, "ölçüm yok")
        self.assertEqual(flow.next_action, "evidence")
        flow.advance()
        with TemporaryDirectory() as folder, self.assertRaises(OSError):
            flow.record("12", folder)
        self.assertFalse(flow.actual)
        self.assertEqual(flow.stage, "feedback")

    def test_dependencies(self):
        self.assertEqual(affected({"b": ["a"], "c": ["b"], "d": ["other"]}, ["a"]),
                         ["a", "b", "c"])
