import json
from math import comb
import unittest

from tabular import read, calculate, review
from tabular.assignment import roster, CHECKS
from tabular.followup import freeze, evaluate, recheck


def sample(lines):
    return read(("id,site,group,value,unit\n"+"\n".join(lines)).encode())


class ClusterTrialTests(unittest.TestCase):
    def setUp(self):
        self.first = sample(["01,Old1,A,0,ms","02,Old2,B,1,ms"])
        self.report = calculate(review(self.first,"value","unit","ms","group","compare",
                                       origin=dict(identifier="id")),True)
        self.lines = ["1,P,A,1,ms","2,P,A,0.003,s","3,P,A,2,ms","4,Q,A,6,ms",
                      "5,R,B,9,ms","6,S,B,12,ms","7,S,B,10,ms"]
        self.checks = dict.fromkeys((*CHECKS,"membership_fixed"),True)

    def lock(self,lines=None,checks=None):
        entries = [row.split(",")[:3] for row in (lines or self.lines)]
        return freeze(self.first,self.report,direction=">",threshold="6",minimum=2,tests=1,
                      bias="Missing",alternative="Weather",cluster="site",
                      study=dict(checks=checks or self.checks,roster=entries,challenge="Other sites differ"))

    def test_randomize_sites_only(self):
        text = self.lock()
        self.assertEqual(json.loads(text)["version"],"followup-v7")
        data = sample(list(reversed(self.lines)))
        r = evaluate(self.first,text,data,"new",True)
        self.assertTrue(recheck(self.first,text,data,json.loads(json.dumps(r))))
        stats = r["study"]["test"]
        self.assertEqual((stats["extreme"],stats["assignments"],stats["p"]),(2,6,"1/3"))
        self.assertEqual(stats["difference"],"6")
        self.assertEqual(r["equal_units"]["estimate"],stats["difference"])
        self.assertNotEqual(r["report"]["result"]["difference"],stats["difference"])
        self.assertEqual(r["status"],"missed")
        self.assertEqual(r["study"]["unit_count"],4)
        self.assertEqual(r["study"]["record_count"],7)
        self.assertFalse(r["causal"])
        r["study"]["unit_count"]=7
        with self.assertRaisesRegex(ValueError,"changed"):
            recheck(self.first,text,data,r)

    def test_large_membership_and_ties(self):
        lines = [f"u{i},site{i%6},{'A' if i%6<2 else 'B'},1,ms" for i in range(120)]
        d = evaluate(self.first,self.lock(lines),sample(lines),"new",True)["study"]
        self.assertEqual(d["test"]["assignments"],comb(6,2))
        self.assertEqual(d["test"]["p"],"1")
        self.assertEqual(d["unit_count"],6)

    def test_anomalies(self):
        for changed,reason in [
                (self.lines[1:],"missing"),
                ([self.lines[0].replace(",P,",",Q,")]+self.lines[1:],"moved"),
                ([x.replace(",P,A,",",P,B,") for x in self.lines],"switched"),
                (self.lines+["8,S,B,1,ms"],"unexpected")]:
            d = evaluate(self.first,self.lock(),sample(changed),"new",True)["study"]
            self.assertIn(reason,d["reasons"])
            self.assertNotIn("test",d)
        for extra in ("8,P,B,1,ms","8,Old1,B,1,ms","1,Q,A,4,ms"):
            with self.assertRaisesRegex(ValueError,"roster"):
                self.lock(self.lines+[extra])
        with self.assertRaisesRegex(ValueError,"roster"):
            self.lock([f"u{i},site{i},{'A' if i<3 else 'B'},0,ms" for i in range(21)])
        with self.assertRaisesRegex(ValueError,"trial"):
            self.lock(checks=dict.fromkeys(CHECKS,True))
        d = evaluate(self.first,self.lock(checks=dict(self.checks,membership_fixed=None)),
                     sample(self.lines),"new",True)["study"]
        self.assertEqual(d["reasons"],["membership_fixed"])
        self.assertNotIn("test",d)

    def test_roster_shape(self):
        settings = self.report["settings"]
        self.assertEqual(roster(read(b"site,group,id\nP,A,01"),settings,"site"),[["01","P","A"]])
        for data in [sample(self.lines),read(b"id,group\n1,A")]:
            with self.assertRaisesRegex(ValueError,"roster"):
                roster(data,settings,"site")

    def test_maximum_balanced_design(self):
        lines = [f"u{i},S{i},{'A' if i<10 else 'B'},{int(i>=10)},ms" for i in range(20)]
        r = evaluate(self.first,self.lock(lines),sample(lines),"new",True)
        stats = r["study"]["test"]
        self.assertEqual((stats["extreme"],stats["assignments"]),(2,184756))
        with self.assertRaisesRegex(ValueError,"roster"):
            self.lock([f"m{i},S{i%4},{'A' if i%4<2 else 'B'},0,ms" for i in range(501)])
