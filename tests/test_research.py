import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from guided_flow import GOALS, GuidedFlow
from research import propose
from estimation.study import FORMS

GARDEN = "Bahçemde 200 ağaç var. Yarın şiddetli yağmur bekleniyor. Ne kadar ürün kaybedebilirim?"


class ProblemTests(unittest.TestCase):
    def test_routing(self):
        for phrase, kind in [(GARDEN,"forecast"), ("What happens tomorrow?", "forecast"),
                             ("Görünürlük değişirse?", "visibility"), ("sample", "sample"),
                             ("how many species?", "richness"), ("How many fell?", "balance"),
                             ("which class?", "class"), ("common shock", "simulate"),
                             ("damage", "damage"), ("şu an kaç tane?", "count")]:
            self.assertEqual(propose(phrase).kind, kind)
            self.assertFalse(propose(phrase).evidence)
        self.assertEqual(propose("BSD").template,"A")
        self.assertEqual(propose("tomorrow camera").goal,5)
        self.assertEqual(propose("Yarın kaç kWh üreteceğim?").goal, 5)
        self.assertEqual(propose("Will my train arrive tomorrow?").goal, 5)
        self.assertEqual(propose("unknown request").goal,5)
        with self.assertRaises(ValueError):
            GuidedFlow().begin("unrecognized")
        with self.assertRaises(ValueError):
            GuidedFlow().begin("a"*4001)

    def test_forecast_loop(self):
        flow = GuidedFlow()
        with TemporaryDirectory() as folder:
            path = Path(folder)/"test.jsonl"
            self.assertEqual(flow.begin(GARDEN), "forecast")
            self.assertFalse(flow.evidence or flow.assumptions or flow.estimate)
            for trial in range(2):
                flow.start_study("forecast", ["0.8 10\n0.2 60","40","4"], "A", "rain")
                flow.answer(flow.unknown, True)
                flow.advance(path)
                self.assertIn(GARDEN, flow.markdown())
                self.assertEqual(float(flow.estimate), 20 if trial == 0 else 28)
                if not trial:
                    flow.advance()
                    flow.record("60",path,independent=True)
                    record = json.loads(path.read_text())
                    self.assertEqual(record["question"], GARDEN)
                    self.assertTrue(record["plan"])
            flow.begin("prime(97)")
            self.assertFalse(flow.study or flow.actual or flow.assumptions or flow.result)

    def test_review_and_override(self):
        f = GuidedFlow(language="en")
        f.begin("n^2 > n")
        f.submit(f.evidence)
        f.advance()
        f.advance()
        self.assertEqual(f.next_action,"assumptions")
        self.assertIn("n=1", f.result)
        f.begin("prime(97)")
        f.submit(f.evidence)
        f.advance()
        f.answer(f.unknown, True)
        f.advance()
        self.assertEqual(f.next_action,"check_nat")
        self.assertIn("No proof",f.reasons[0])
        self.assertEqual(f.begin(GARDEN, GOALS[2]),"")
        self.assertFalse(f.evidence)
        self.assertIn(GARDEN,f.problem)

    def test_practice(self):
        f = GuidedFlow(language="en")
        f.begin(GARDEN)
        f.start_study("forecast",[v for _,v in FORMS["forecast"][1]],"A","rain",practice=True)
        f.answer(f.unknown, True)
        f.advance()
        self.assertIn("practice run",f.result)
        self.assertEqual(f.next_action,"evidence")
        f.advance()
        with self.assertRaises(ValueError):
            f.record("10",None,independent=True)

    def test_explicit_claim_and_retest(self):
        f = GuidedFlow()
        f.begin("n^2 > n için karşı örnek ara")
        self.assertEqual((f.goal, f.evidence), (GOALS[2],"n^2 > n"))
        self.assertEqual(propose("Verify: x > 0 => x/x = 1").evidence,"x > 0 => x/x = 1")
        self.assertFalse(propose("Verify: n > 2 if n is prime").evidence)
        f.submit(f.evidence)
        f.advance()
        f.answer(f.unknown,True)
        f.advance()
        f.repeat()
        self.assertTrue(f.unknown)
        self.assertFalse(f.result or f.actual)
        self.assertIn("karşı örnek",f.question)

    def test_distinguishing_observation(self):
        f = GuidedFlow(language="en")
        f.begin("Compare explanations")
        f.submit("A | 12\nB | 18")
        f.advance()
        f.answer(f.unknown,True)
        f.advance()
        self.assertEqual(f.next_action,"feedback")
        f.advance()
        with TemporaryDirectory() as folder:
            f.record("14", Path(folder)/"study")
            self.assertIn("A · 2",f.difference)
            self.assertIn("B · -4",f.difference)
            self.assertIn("cannot prove",f.difference)


class InterpretationTests(unittest.TestCase):
    def test_domains_and_unsupported_claims(self):
        from research import interpretation_prompt, parse_interpretation, answer_prompt
        for question, fact, route in [
            ("Yarın üretimi değil, 3 türbinin toplam kaybını tahmin et", "3 türbinin", "forecast"),
            ("Why did traffic slow after 9?", "after 9", "explore"),
            ("Compare explanations of the defect in batch 26", "batch 26", "compare"),
            ("Does BSD hold for this curve?", "BSD", "A"),
        ]:
            self.assertIn(question, interpretation_prompt(question, "tr"))
            fields = dict(intent=question, claim="", facts=[fact], clarify="", route=route)
            review = parse_interpretation(question, json.dumps(fields))
            self.assertIn(question, answer_prompt(review, "en"))
            self.assertFalse(review.proposal.evidence)
            for change in [dict(claim="invented"), dict(facts=["500"]), dict(route="run"),
                           dict(outcome="matched"), dict(prediction=5), dict(conditions={})]:
                with self.assertRaises(ValueError):
                    parse_interpretation(question, json.dumps(dict(fields, **change)))
            unclear = parse_interpretation(question, json.dumps(dict(fields, clarify="What unit?")))
            with self.assertRaises(ValueError):
                answer_prompt(unclear, "en")
            with self.assertRaises(ValueError):
                _ = unclear.proposal
