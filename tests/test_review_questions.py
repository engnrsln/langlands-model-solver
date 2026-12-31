from unittest import TestCase

from review_questions import worksheet, score


class ReviewTests(TestCase):
    def test_blind(self):
        form = worksheet()
        self.assertTrue(all(r["lines"] is None for r in form["questions"]))
        with self.assertRaises(ValueError):
            score(form)
        form.update(reviewer="test", provenance="synthetic")
        with self.assertRaises(ValueError):
            score(form)
        for item in form["questions"]:
            item["lines"] = []
        with self.assertRaises(ValueError):
            score(form)
        form["questions"][0]["lines"] = [4274]
        self.assertEqual(score(form)["positive_mrr_at_3"],1)
        form["questions"][0]["lines"] = [9999]
        with self.assertRaises(ValueError):
            score(form)
