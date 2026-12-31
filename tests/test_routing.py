import unittest
from experiments.routing import suggest


class RoutingTests(unittest.TestCase):
    def test_bilingual(self):
        for kind, texts in zip("ABCDE", [("Eliptik eğri için rank?", "BSD with primes"),
                                         ("ÇARPAN DESENİ", "Galois representation"),
                                         ("Kritik çizgi", "coefficient bound"),
                                         ("Projektif varyete", "zeta numerator"),
                                         ("AĞIRLIK 1", "Weight-one form")]):
            for text in texts:
                self.assertEqual(suggest(text)[0], kind)

    def test_abstains(self):
        for text in ("", "rank", "weight 12", "BSD and Galois", "verified", "katsayı"):
            self.assertIsNone(suggest(text))
