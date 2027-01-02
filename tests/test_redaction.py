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

    def test_missing_days(self):
        rows = [f"2024-03-{i:02d},{i}" for i in range(1,12) if i != 4]
        table = read(("day,v\n"+"\n".join(rows)).encode())
        plan = review(table,"v",method="trend",axis="day",daily_bounds=["0","987654"])
        text = summary(table,calculate(plan,True),"en")
        self.assertIn("observed days only",text)
        self.assertNotIn("987654",text)
        self.assertNotIn("2024",text)

    def test_repeated_days(self):
        for n in (9,10):
            rows = [f"2025-01-{i:02d},{i}" for i in range(1,n+1) for _ in range(2)]
            table = read(("day,v\n"+"\n".join(rows)).encode())
            plan = review(table,"v",method="trend",axis="day",average_days=True)
            text = summary(table,calculate(plan,True),"en")
            self.assertIn("Finding withheld" if n<10 else "equal weight",text)
            self.assertNotIn("2025",text)

    def test_trend_disagreement(self):
        rows = [f"2025-01-{i:02d},{10-i if i < 10 else 5000}" for i in range(1,11)]
        table = read(("day,v\n"+"\n".join(rows)).encode())
        plan = review(table,"v",method="trend",axis="day",compare_trends=True)
        text = summary(table,calculate(plan,True),"en")
        self.assertIn("disagree on direction",text)
        self.assertNotIn("2025",text)
        self.assertNotIn("5000",text)
