from fractions import Fraction
from itertools import product
import json
from statistics import mean
import unittest

from tabular import calculate, read, review
from tabular.assignment import CHECKS, roster
from tabular.blocked import exact
from tabular.followup import evaluate, freeze, recheck


def sample(lines):
    return read(("id,site,region,group,value,unit\n"+"\n".join(lines)).encode())


class BlockTests(unittest.TestCase):
    def setUp(self):
        self.first = sample(["a,old1,X,A,0,ms","b,old2,X,B,1,ms"])
        self.report = calculate(review(self.first,"value","unit","ms","group","compare",
                                       origin=dict(identifier="id")),True)
        self.lines = []
        for label,a,b,x in [("E",2,3,0),("W",4,2,10)]:
            for g,n,y in [("A",a,x),("B",b,x+2)]:
                for _ in range(n):
                    i = len(self.lines)
                    self.lines.append(f"{i},S{i},{label},{g},{y},ms")

    def lock(self,lines=None,cluster="",answer=True):
        checks = dict.fromkeys(CHECKS,True)
        checks["blocked"] = answer
        if cluster:
            checks["membership_fixed"] = True
        entries = [row.split(",")[:4] for row in lines or self.lines]
        if not cluster:
            entries = [[i,label,g] for i,_,label,g in entries]
        return freeze(self.first,self.report,direction=">",threshold="0",minimum=2,tests=2,
                      bias="Offline",alternative="Weather",stratum="region",cluster=cluster,
                      study=dict(checks=checks,roster=entries,challenge="Reverse sign"))

    def test_weighted_vs_pooled(self):
        lock = self.lock()
        self.assertEqual(json.loads(lock)["version"],"followup-v8")
        fresh = sample(reversed(self.lines))
        r = evaluate(self.first,lock,fresh,"new",True)
        test = r["study"]["test"]
        self.assertEqual(r["gap"],"-2/3")
        self.assertEqual(r["status"],"missed")
        self.assertTrue(r["reversal"])
        self.assertEqual(test["difference"],"2")
        self.assertEqual(test["assignments"],150)
        self.assertEqual([b["weight"] for b in test["blocks"]],["5/11","6/11"])
        self.assertTrue(recheck(self.first,lock,fresh,r))
        test["blocks"][0]["counts"].reverse()
        with self.assertRaisesRegex(ValueError,"changed"):
            recheck(self.first,lock,fresh,r)

    def test_against_all_binary_vectors(self):
        for values in [[1,1,1,1,1,1,1,1,1],[0,1,2,4,3,5,8,0,1],[2,-3,1,3,7,0,1,2,4]]:
            xs = [Fraction(x,3) for x in values]
            def score(bits):
                def difference(indices):
                    return (mean(xs[i] for i in indices if bits[i]) -
                            mean(xs[i] for i in indices if not bits[i]))
                return (4*difference(range(4))+5*difference(range(4,9)))/9
            obs = [1,1,0,0,1,1,1,0,0]
            all_scores = [score(bits) for bits in product((0,1),repeat=9)
                          if sum(bits[:4])==2 and sum(bits[4:])==3]
            data = [(i,"AB"[obs[i]],x) for i,x in enumerate(xs)]
            stat = exact(data,{i:str(i<4) for i in range(9)},["A","B"],3)
            p = Fraction(sum(abs(s)>=abs(score(obs)) for s in all_scores),len(all_scores))
            self.assertEqual(stat["difference"],str(score(obs)))
            self.assertEqual(stat["p"],str(p))
            self.assertEqual(stat["bonferroni"],str(min(1,3*p)))

    def test_block_integrity(self):
        for lines in [self.lines[1:],self.lines[:5]]:
            with self.assertRaisesRegex(ValueError,"blocks"):
                self.lock(lines)
        moved = [self.lines[0].replace(",E,",",W,")]+self.lines[1:]
        d = evaluate(self.first,self.lock(),sample(moved),"fresh",True)["study"]
        self.assertEqual(d["reblocked"],["0"])
        self.assertNotIn("test",d)
        for answer in (None,False):
            d = evaluate(self.first,self.lock(answer=answer),sample(self.lines),"new",True)["study"]
            self.assertEqual(d["reasons"],["blocked"])
            self.assertNotIn("test",d)
        settings = self.report["settings"]
        self.assertEqual(roster(read(b"group,region,id\nB,R,03"),settings,stratum="region"),[["03","R","B"]])

    def test_cluster_stays_whole(self):
        lines = self.lines+["bonus,S0,E,A,0,ms"]
        lock = self.lock(lines,cluster="site")
        r = evaluate(self.first,lock,sample(lines),"new",True)
        self.assertEqual(r["study"]["unit_count"],11)
        self.assertEqual(r["study"]["test"]["assignments"],150)
        self.assertEqual(r["study"]["test"]["difference"],"2")
        with self.assertRaisesRegex(ValueError,"blocks"):
            self.lock(self.lines+["bonus,S0,W,A,0,ms"],cluster="site")
