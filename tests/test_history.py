from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from experiments import history, ledger
from tests.test_ledger import sample


class HistoryTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "trials.db"
        self.rows = [sample(conditions={"P": v}, is_example=i==4)
                     for i, v in enumerate((True, False, None, True, True))]
        for row in self.rows:
            ledger.save(row, confirmed=True, path=self.path)

    def action(self, trial, kind, target, enabled=True):
        history.change(self.path, self.rows[trial]["id"], kind, target, enabled, confirmed=True)

    def test_review_propagates_and_reverts(self):
        a,b,c,d,e = [r["id"] for r in self.rows]
        self.action(1, "parent", a)
        self.action(2, "parent", b)
        self.action(0, "condition", "P")
        parents, challenged, reasons = history.review(self.path, self.rows)
        self.assertEqual(set(reasons), {a,b,c})
        self.assertEqual(reasons[c]["parents"], [b])
        self.assertEqual(history.recommend(self.rows, reasons)[0]["id"], a)
        self.assertEqual(ledger.read(self.path)[0], self.rows)
        self.action(0, "condition", "P", False)
        self.assertEqual(history.review(self.path, self.rows)[2], {})
        self.action(1, "parent", a, False)
        self.assertNotIn(b, history.review(self.path, self.rows)[0])

    def test_invalid_links(self):
        for trial, kind, target in [(0,"parent",self.rows[1]["id"]), (3,"parent","missing"),
                                    (4,"condition","P"), (2,"condition","P"), (1,"condition","other")]:
            with self.assertRaises(ValueError):
                self.action(trial, kind, target)
        with self.assertRaises(ValueError):
            history.change(self.path,self.rows[0]["id"],"condition","P",True,confirmed=False)

    def test_priorities_and_examples(self):
        self.assertIsNone(history.recommend(self.rows[4:], {}))
        row, task, detail = history.recommend(self.rows,{})
        self.assertEqual((task,detail), ("unknown", ("P",1,4)))
        self.assertEqual(history.recommend(self.rows[:2],{})[1], "repeat")
        ok = dict(self.rows[0],outcome="matched")
        self.assertEqual(history.recommend([ok],{})[1],"replicate")
        self.assertEqual(history.recommend([ok,dict(ok,outcome="inconclusive")],{})[1],"missing")

    def test_condition_candidates(self):
        row = self.rows[0]
        peer = dict(row,id=self.rows[1]["id"],outcome="matched",conditions={"Q":True})
        original = dict(row["conditions"])
        self.assertEqual(history.investigate(row,[peer],{}),("Q",peer["id"]))
        self.assertIsNone(history.investigate(row,[peer],{peer["id"]}))
        self.assertIsNone(history.investigate(row,[dict(peer,input={"x":2})],{}))
        self.assertIsNone(history.investigate(row,[dict(peer,is_example=True)],{}))
        self.assertEqual(history.investigate(self.rows[2],[peer],{}),("P",None))
        self.assertEqual(original,row["conditions"])

    def test_graph(self):
        from experiments.graph import layout
        a,b,c,d,e = [r["id"] for r in self.rows]
        self.assertEqual(layout(self.rows,{b:{a},c:{a,b}},c),{a:(0,0),b:(1,0),c:(2,0)})
        self.assertEqual(layout(self.rows,{b:{a},c:{a,b}},d),{d:(0,0)})
