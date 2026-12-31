import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from estimation.study import CHECKS, FORMS
from guided_flow import GOALS, GuidedFlow
from locales import ENGLISH


class LanguageTests(TestCase):
    def test_shared_study_definitions(self):
        for kind, (name, fields) in FORMS.items():
            for label in [name, *CHECKS[kind], *(k for k, v in fields)]:
                self.assertIn(label, ENGLISH)
            results = []
            for language in ("tr", "en"):
                f = GuidedFlow(language=language)
                f.start_study(kind, [v for k, v in fields])
                for q in f.assumptions:
                    f.answer(q, True)
                f.advance()
                results.append(json.loads(f.raw))
            self.assertEqual(*results)

    def test_shared_history(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "log"
            for language, expected in [("tr", 400), ("en", 500)]:
                f = GuidedFlow(language=language)
                f.start_study("visibility", ["300", ".75", ".6", ".9"], "Bahçe", "Kuru")
                for q in f.assumptions:
                    f.answer(q, True)
                f.advance(path)
                self.assertEqual(float(f.estimate), expected)
                self.assertIn("Bahçe", f.markdown())
                f.advance()
                f.record("500", path, independent=True)
            self.assertIn("Actual − estimate = 0", f.markdown())

    def test_english_base_goals(self):
        for goal in GOALS:
            f = GuidedFlow(language="en")
            f.choose(goal)
            f.advance()
            f.submit(f.example, "Is it a representative sample?")
            f.advance()
            f.advance()
            self.assertIn("I don't know", f.problem)
            self.assertIn("Check this assumption", f.suggestion())
            self.assertNotRegex(f.markdown(), "[ıİşŞçÇöÖğĞüÜ]")
