from fractions import Fraction
import json
from itertools import product
import unittest

from tabular import calculate, read, review, replay
from tabular.followup import freeze, prepare, evaluate, recheck
from tabular.uncertainty import multiplier


def sample(*lines):
    return read(("id,device,value,unit,phase\n"+"\n".join(lines)).encode())


class PairedTests(unittest.TestCase):
    def setUp(self):
        self.first = sample("01,old,2,ms,before","02,old,4,ms,after")
        self.report = calculate(review(self.first,"value","unit","ms","phase","compare",
                                       origin=dict(identifier="id")),True)
        self.rows = ["3,Y,8,ms,after","4,X,1,ms,before","5,X,0.003,s,after","6,Y,4,ms,before"]
        self.design = dict(random_sample=True,independent=True,fixed_sizes=True,
                           population="Screens",sizes=[2],lower="0",upper="10")
        self.rule = dict(direction=">",threshold="2",minimum=2,tests=1,bias="Downtime",
                         alternative="Device",cluster="device",baseline="before")

    def lock(self,**changes):
        return freeze(self.first,self.report,**dict(self.rule,**changes))

    def test_order_and_replay(self):
        data = sample(*self.rows)
        lock = self.lock()
        self.assertEqual(json.loads(lock)["version"],"followup-v4")
        preview = prepare(self.first,lock,data,"new")
        self.assertNotIn("estimate",preview["pairing"])
        with self.assertRaisesRegex(ValueError,"approval"):
            evaluate(self.first,lock,data,"new")
        result = evaluate(self.first,lock,data,"new",True)
        self.assertEqual(result["status"],"met")
        self.assertEqual(result["decision_metric"],"pairing.estimate")
        self.assertEqual(result["report"]["result"]["difference"],"-3")
        self.assertEqual(result["pairing"]["estimate"],"3")
        self.assertEqual(result["pairing"]["complete"][0],dict(source="Y",before=4,after=1,change="4"))
        self.assertEqual(result["gap"],"1")
        self.assertTrue(replay(data,result["report"]))
        self.assertTrue(recheck(self.first,lock,data,json.loads(json.dumps(result))))
        result["pairing"]["complete"][0]["change"]="99"
        with self.assertRaisesRegex(ValueError,"changed"):
            recheck(self.first,lock,data,result)
        other = evaluate(self.first,self.lock(baseline="after"),sample(*reversed(self.rows)),"new",True)
        self.assertEqual(other["pairing"]["estimate"],"-3")
        self.assertEqual(other["status"],"missed")

    def test_no_implicit_matching(self):
        for opts in (dict(baseline="unknown"),dict(cluster=""),dict(design=dict(self.design,sizes=[2,2]))):
            with self.assertRaises(ValueError):
                self.lock(**opts)
        with self.assertRaisesRegex(ValueError,"cluster_overlap"):
            prepare(self.first,self.lock(),sample(*self.rows,"7,old,4,ms,before"),"new")
        for extra in ("7,X,1,ms,before","7,Z,3,ms,other","7,Z,,ms,before","7,Z,1,ms,before"):
            r = evaluate(self.first,self.lock(design=self.design),sample(*self.rows,extra),"new",True)
            self.assertEqual(r["status"],"inconclusive")
            self.assertIn("unpaired",r["reasons"])
            self.assertTrue(r["pairing"]["unresolved"])
            self.assertNotIn("gap",r)
            self.assertNotIn("missing_bounds",r["pairing"])
            self.assertIsNone(r["interval"])

    def test_missing_bounds_by_enumeration(self):
        data = sample(*self.rows,"7,Z,5,ms,before","8,W,2,ms,after")
        lock = self.lock(design=dict(self.design,sizes=[4]))
        r = evaluate(self.first,lock,data,"new",True)
        possible = [Fraction(2+4+(a-5)+(2-b),4) for a,b in product(range(11),repeat=2)]
        bounds = r["pairing"]["missing_bounds"]
        self.assertEqual((bounds["lower"],bounds["upper"]),(str(min(possible)),str(max(possible))))
        self.assertIsNone(r["interval"])
        self.assertTrue(recheck(self.first,lock,data,r))

    def test_one_independent_change_per_source(self):
        data = sample(*(line for i in range(50) for line in
            (f"a{i},D{i},1,ms,before",f"b{i},D{i},2,ms,after")))
        lock = self.lock(design=dict(self.design,sizes=[50]))
        r = evaluate(self.first,lock,data,"new",True)
        info = r["interval"]
        self.assertEqual(r["sizes"],[50])
        self.assertEqual(Fraction(info["radius"]),20*multiplier([50],1))
        self.assertEqual(Fraction(info["upper"])+Fraction(info["lower"]),2)
        self.assertTrue(info["paired"])
        self.assertTrue(recheck(self.first,lock,data,r))
