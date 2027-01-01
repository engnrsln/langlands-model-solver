from fractions import Fraction
import unittest

from tabular.interval_ui import endpoint, interval_lines


class IntervalTextTests(unittest.TestCase):
    def test_display_rounds_out(self):
        for x in (Fraction(-2,3), Fraction(1,7), Fraction(1,10**24), Fraction(10**20+1)):
            lo = Fraction(endpoint(str(x),True,"tr").replace(",","."))
            hi = Fraction(endpoint(str(x),False,"en"))
            self.assertLessEqual(lo,x)
            self.assertGreaterEqual(hi,x)

    def test_scope_and_no_interval(self):
        for language in ("tr","en"):
            def text(reason):
                return " ".join(interval_lines(dict(interval=None,interval_reason=reason,
                            outside_support=[3,5] if reason=="outside_support" else []),
                            "ms",language,lambda tr,en: en if language=="en" else tr))
            self.assertIn("3, 5",text("outside_support"))
            self.assertIn("plan",text("size_mismatch"))
            self.assertNotIn("95",text("few_ranks"))
