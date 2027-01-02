from fractions import Fraction
from itertools import product
import json
from statistics import mean
import unittest

from tabular import read, review, calculate
from tabular.assignment import CHECKS, exact, roster
from tabular.followup import freeze, evaluate, recheck


def sample(lines):
    return read(("id,group,value,unit\n"+"\n".join(lines)).encode())


class AssignmentTests(unittest.TestCase):
    def setUp(self):
        self.old = sample(["x,A,1,ms","y,B,2,ms"])
        self.report = calculate(review(self.old,"value","unit","ms","group","compare",
                                       origin={"identifier":"id"}),True)
        self.lines = [f"{i},{'A' if i<4 else 'B'},{i},ms" for i in range(8)]
        self.fresh = sample(self.lines)
        self.entries = [[str(i),"A" if i<4 else "B"] for i in range(8)]
        self.checks = dict.fromkeys(CHECKS,True)
        self.study = dict(checks=self.checks,roster=self.entries,challenge="Same trend in control")

    def lock(self,**changes):
        return freeze(self.old,self.report,direction=">", threshold="6", minimum=2,
                      bias="Dropout",alternative="Weather",tests=2,study=dict(self.study,**changes))

    def test_conditional_only(self):
        text = self.lock()
        self.assertEqual(json.loads(text)["version"],"followup-v6")
        with self.assertRaisesRegex(ValueError,"approval"):
            evaluate(self.old,text,self.fresh,"new")
        r = evaluate(self.old,text,self.fresh,"new",True)
        stats = r["study"]["test"]
        self.assertEqual((stats["extreme"],stats["assignments"]),(2,70))
        self.assertEqual((stats["p"],stats["bonferroni"]),("1/35","2/35"))
        self.assertEqual(r["status"],"missed")
        self.assertFalse(r["causal"])
        self.assertFalse(r["study"]["declarations_verified"])
        self.assertTrue(recheck(self.old,text,self.fresh,r))
        r["study"]["test"]["p"]="0"
        with self.assertRaisesRegex(ValueError,"changed"):
            recheck(self.old,text,self.fresh,r)

    def test_independent_enumeration(self):
        for xs in ([1,1,1,1],[0,0,0,3,3],[1,3,4,5,9,9,10]):
            values = [Fraction(x,7) for x in xs]
            observed = mean(values[2:])-mean(values[:2])
            diffs = [mean(x for x,b in zip(values,bits) if b)-mean(x for x,b in zip(values,bits) if not b)
                     for bits in product((0,1),repeat=len(xs)) if sum(bits)==2]
            actual = exact([(i,"A" if i<2 else "B",x) for i,x in enumerate(values)],["A","B"],1)
            self.assertEqual(Fraction(actual["difference"]),observed)
            self.assertEqual(actual["extreme"],sum(abs(d)>=abs(observed) for d in diffs))
            self.assertEqual(actual["assignments"],len(diffs))

    def test_unknown_and_false_are_not_approval(self):
        for key in CHECKS:
            for answer in (None,False):
                lock = self.lock(checks=dict(self.checks,**{key:answer}))
                r = evaluate(self.old,lock,self.fresh,"new",True)
                self.assertEqual(r["study"]["reasons"],[key])
                self.assertNotIn("test",r["study"])
        with self.assertRaises(ValueError):
            self.lock(checks=dict(self.checks,prior=1))
        with self.assertRaises(ValueError):
            self.lock(challenge="")
        r = evaluate(self.old,self.lock(roster=None),self.fresh,"new",True)
        self.assertEqual(r["study"]["reasons"],["no_roster"])

    def test_roster_and_missing_outcomes(self):
        lock = self.lock()
        for lines,reason in [(self.lines[1:],"missing"),(self.lines+["99,A,2,ms"],"unexpected"),
                (["0,B,1,ms","4,A,1,ms"]+[self.lines[i] for i in (1,2,3,5,6,7)],"switched"),
                (["0,A,,ms"]+self.lines[1:],"quality")]:
            r = evaluate(self.old,lock,sample(lines),"new",True)
            self.assertIn(reason,r["study"]["reasons"])
            self.assertNotIn("test",r["study"])
        for extra in [["x","A"],["0","B"],["other","C"]]:
            with self.assertRaises(ValueError):
                self.lock(roster=self.entries+[extra])
        with self.assertRaises(ValueError):
            roster(self.fresh,self.report["settings"])
        with self.assertRaises(ValueError):
            self.lock(roster=[[str(i),"AB"[i%2]] for i in range(21)])
        self.assertEqual(roster(read(b"group,id\nA,01\nB,02"),self.report["settings"]),[["01","A"],["02","B"]])

    def test_mixed_design_and_scope_rejected(self):
        args = dict(direction=">",threshold="0",minimum=2,bias="Missing",alternative="Weather",
                    tests=1,study=self.study)
        for opts in [dict(design=dict(random_sample=True,independent=True,fixed_sizes=True,
                                      population="Test",sizes=[4,4],lower="0",upper="100")),
                     dict(frame=dict(population="Tests",sizes=[4,4],lower="0",upper="100",subset=True))]:
            with self.assertRaisesRegex(ValueError,"trial_scope"):
                freeze(self.old,self.report,**args,**opts)
        report = calculate(review(self.old,"value","unit","ms","group","compare",
                                  origin=dict(identifier="id"),
                                  scope=dict(column="unit",operator="=",match="ms")),True)
        with self.assertRaisesRegex(ValueError,"trial_scope"):
            freeze(self.old,report,**args)
