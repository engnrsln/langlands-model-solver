"""Keep the two walkthroughs aligned with the shared Tk definitions."""
import re
import unittest
from pathlib import Path

from estimation.study import FORMS
from locales import ENGLISH, translate

ROOT = Path(__file__).resolve().parents[1]


class ReadmeTests(unittest.TestCase):
    def test_localized_walkthroughs(self):
        def normalize(text):
            return " ".join(text.split())

        for lang, filename in (("tr", "README.tr.md"), ("en", "README.md")):
            with self.subTest(lang=lang):
                doc = (ROOT / filename).read_text(encoding="utf-8")
                controls = {normalize(s) for s in re.findall(r"\*\*([^*]+)\*\*", doc)}
                wrong = set(ENGLISH.values() if lang == "tr" else ENGLISH)
                right = set(ENGLISH if lang == "tr" else ENGLISH.values())
                self.assertFalse(controls & {normalize(s) for s in wrong - right})
                for label in ("Yol öner", "Öneriyi kullan", "Açıklamaları karşılaştır", "Bir miktarı tahmin et", "Hiçbir şeyim yok, bana yol göster",
                              "Sonucu göster", "Gerçek sonucu gir", "Uzman modu", "Lean kur"):
                    self.assertIn(translate(label, lang), controls)
                for title, _ in FORMS.values():
                    self.assertIn(translate(title, lang), doc)
                for name in ("goals", "forecast"):
                    self.assertIn(f"(docs/{lang}/{name}.png)", doc)
                for link in re.findall(r"\]\(([^)]+)\)", doc):
                    if "://" not in link and not link.startswith("#"):
                        self.assertTrue((ROOT / link.split("#")[0]).is_file(), link)
