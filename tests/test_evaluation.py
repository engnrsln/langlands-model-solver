import json
from unittest import TestCase
from experiments.evaluation import backtest, comparable, calibration
from experiments.session import prepare
from tests.test_ledger import sample


class EvaluationTests(TestCase):
    def test_same_inputs(self):
        def trial(name,rule,obs="3"):
            item = prepare("C",name,{"form":"F","bound":rule},{"coefficients":"2:"+obs},"manual")
            return item.record(dict.fromkeys(item.questions,name=="A"))
        a,b,c = trial("A","2"),trial("B","4"),trial("C","4","5")
        self.assertEqual(comparable([a,b,c],{}), [[a,b]])
        self.assertFalse(comparable([a,b,c],{a["id"]}))
        self.assertNotEqual(a["conditions"],b["conditions"])
        self.assertNotEqual(a["outcome"],b["outcome"])

    def test_no_future_selection(self):
        rows = [dict(sample(),theorem=key,conditions={"C":None if i==1 else True},
                     outcome="mismatched" if i in (1,5) else "matched",
                     created_at=f"2026-01-0{i+1}T00:00:00+00:00") for i,key in enumerate("ABABAB")]
        result = backtest(rows,{})
        self.assertEqual(result["suggested"]["rate"],1)
        self.assertEqual(result["first_group"]["rate"],0)
        rows[-1]["outcome"]="matched"
        self.assertEqual(backtest(rows,{})["suggested"]["theorem"],"B")
        rows[-1]["theorem"]="C"
        self.assertIsNone(backtest(rows,{})["suggested"]["rate"])

    def test_issued_forecasts(self):
        def row(i,p,x):
            return dict(study=dict(id=i,series="a",conditions="b",kind="forecast",independent=True,
                                   truth=x,values=["","5",""]),assumptions={"Q":True},raw=json.dumps({"exceed":p}))
        rows=[row("a",0,10),row("a",.2,5),row("b",1,6),dict(row("c",1,0),review=["Girdi"])]
        scores=calibration(rows)
        self.assertAlmostEqual(scores["brier"],.02)
        self.assertEqual(scores["n"],2)
        self.assertEqual(scores["bins"][-1]["bin"],9)
        self.assertLess(scores["bins"][-1]["wilson95"][0],1)
        self.assertIsNone(calibration([])["brier"])
