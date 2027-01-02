import json
from fractions import Fraction
from itertools import product
from statistics import mean, median
import unittest

from tabular import read, calculate, review
from tabular.coverage import limits
from tabular.followup import evaluate, freeze, recheck


def table(*rows):
    return read(("id,device,value,unit,group\n"+"\n".join(rows)).encode())


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.first = table("a,X,0,ms,A","b,Y,10,ms,B")
        self.options = dict(direction=">",threshold="5",minimum=2,tests=1,bias="Offline",
                            alternative="Conditions")
        self.frame = dict(population="Devices",sizes=[3],lower="0",upper="10",subset=True)
        self.fresh = table("1,P,1,ms,A","2,P,0.003,s,A","3,Q,10,ms,B")

    def lock(self,method="mean",frame=None,**opts):
        report = calculate(review(self.first,"value","unit","ms","group",method,
                                   origin=dict(identifier="id")),True)
        return freeze(self.first,report,frame=self.frame if frame is None else frame,
                      **dict(self.options,**opts))

    def test_enumerated_extremes(self):
        a,b = Fraction(-2),Fraction(3)
        for n in range(2,7):
            for count in range(max(0,n-3),n+1):
                xs = [Fraction(i%3) for i in range(count)]
                for fn in (mean,median):
                    values = [fn(xs+list(map(Fraction,extra))) for extra in product(range(-2,4),repeat=n-count)]
                    self.assertEqual(limits(xs,n,a,b,fn is median),(min(values),max(values)))
        self.assertEqual(limits([Fraction(1)],10**12,a,b,True),(a,b))

    def test_cluster_weighting(self):
        lock = self.lock(cluster="device")
        self.assertEqual(json.loads(lock)["version"],"followup-v5")
        r = evaluate(self.first,lock,self.fresh,"fresh",True)
        self.assertEqual(r["status"],"met")
        self.assertIsNone(r["interval"])
        c = r["coverage"]
        self.assertEqual((c["lower"],c["upper"],c["condition"]),("4","22/3","depends"))
        self.assertEqual(c["parts"][0]["observed"],2)
        self.assertEqual(c["missing_mean_threshold"],"3")
        self.assertTrue(recheck(self.first,lock,self.fresh,r))
        c["condition"]="always"
        with self.assertRaisesRegex(ValueError,"changed"):
            recheck(self.first,lock,self.fresh,r)

    def test_group_difference(self):
        lock = self.lock("compare",dict(self.frame,sizes=[5,3]))
        c = evaluate(self.first,lock,self.fresh,"fresh",True)["coverage"]
        self.assertEqual((c["next_group"],c["width_reduction"]),("B","10/3"))
        vals = [Fraction(10+x+y,3)-Fraction(4+u+v+w,5)
                for x,y,u,v,w in product((0,10),repeat=5)]
        self.assertEqual((c["lower"],c["upper"]),(str(min(vals)),str(max(vals))))

    def test_missing_pair_and_absent_source(self):
        fresh = table("1,P,2,ms,A","2,P,5,ms,B","3,Q,7,ms,A")
        lock = self.lock("compare",cluster="device",baseline="A")
        r = evaluate(self.first,lock,fresh,"fresh",True)
        self.assertEqual(r["status"],"inconclusive")
        c = r["coverage"]
        vals = [Fraction(3+(x-7)+(y-z),3) for x,y,z in product(range(11),repeat=3)]
        self.assertEqual((c["lower"],c["upper"]),(str(min(vals)),str(max(vals))))
        self.assertEqual(c["parts"][0]["partial"],1)
        self.assertEqual(c["parts"][0]["missing"],1)
        dup = evaluate(self.first,lock,self.fresh,"fresh",True)
        self.assertEqual(dup["coverage"]["reason"],"ambiguous_pairs")

    def test_strict_threshold_and_limits(self):
        for op,threshold,expected in [("<","4","never"),(">","4","depends"),(">","3","always")]:
            lock = self.lock(cluster="device",direction=op,threshold=threshold)
            self.assertEqual(evaluate(self.first,lock,self.fresh,"x",True)["coverage"]["condition"],expected)
        for change in [dict(subset=1),dict(sizes=[True]),dict(sizes=[10**12+1]),
                       dict(upper="0"),dict(sizes=[4,2]),dict(population="")]:
            with self.assertRaises(ValueError):
                self.lock(frame=dict(self.frame,**change))
        for data,reason in [(table("1,P,11,ms,A"),"outside_support"),
                            (table("1,P,,ms,A"),"quality"),(self.fresh,"overflow")]:
            lock = self.lock(frame=dict(self.frame,sizes=[2]))
            self.assertEqual(evaluate(self.first,lock,data,"x",True)["coverage"]["reason"],reason)
