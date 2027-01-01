import unittest
from review_explanations import score, worksheet


class ExplanationReview(unittest.TestCase):
    def test_synthetic_judgments_only(self):
        for language in ("tr","en"):
            form = worksheet(language)
            with self.assertRaises(ValueError):
                score(form)
            form.update(reader="r", reviewer="s", independent_non_specialist=True)
            for item in form["items"]:
                item.update(finding="fixture", limitation="fixture",
                            finding_understood=True, limitation_understood=True)
            form["items"][1]["limitation_understood"] = False
            with self.assertRaises(ValueError):
                score(form)
            form["items"][1]["misunderstanding"] = "fixture"
            result = score(form)
            self.assertEqual(result["arithmetic_cases"],3)
            self.assertEqual(result["limitation_understood"],2)
            form["items"][0]["text"] += " altered"
            with self.assertRaises(ValueError):
                score(form)
