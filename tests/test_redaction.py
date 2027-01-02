import unittest

from tabular import calculate, read, review
from tabular.redaction import summary


class RedactionTests(unittest.TestCase):
    def example(self, size, method="compare"):
        rows = [f"private{i},private{i%2},{998812+i},privateUnit,{i},2025-01-{i+1:02d}"
                for i in range(size)]
        rows.append("private,private,,privateUnit,0,")
        table = read(("id,category,privateValue,u,x,d\n"+"\n".join(rows)).encode())
        plan = review(table, "privateValue", "u", "privateUnit", "category", method,
                      "private question", origin={"identifier":"id","source":"private name"},
                      axis={"association":"x","trend":"d"}.get(method,""))
        return table, calculate(plan, True)

    def test_closed_output(self):
        for method in ("mean","median","range","summary","count","distribution",
                       "association","trend","compare"):
            table, report = self.example(20, method)
            for language in ("tr","en"):
                text = summary(table, report, language)
                self.assertIn("10–99", text)
                for token in ("private", "9988", table.digest, "2025", "category"):
                    self.assertNotIn(token, text)
                self.assertIn("excluded" if language=="en" else "dışlandı", text)
                if method in ("association","trend"):
                    self.assertIn("positive" if language=="en" else "pozitif", text)

    def test_small_group_and_invalid_report(self):
        for n, method in [(19,"compare"), (9,"mean")]:
            table, report = self.example(n, method)
            text = summary(table, report, "en")
            self.assertIn("Finding withheld", text)
            self.assertNotIn("10–99", text)
            with self.assertRaises(ValueError):
                summary(self.example(n+1, method)[0], report, "en")
            report["result"]["count"] = 1000
            with self.assertRaises(ValueError):
                summary(table, report, "tr")

    def test_pooled(self):
        table = read(b"km,h\n" + b"1,1\n6,3\n"*5)
        protocol = dict(measure_unit="km", denominator="h", denominator_unit="h")
        report = calculate(review(table,"km",method="pooled",protocol=protocol),True)
        self.assertIn("higher", summary(table,report,"en"))
        self.assertNotIn("km", summary(table,report,"en"))
