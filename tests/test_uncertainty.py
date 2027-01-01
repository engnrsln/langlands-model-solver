from fractions import Fraction
import json
import math
import unittest

from tabular import calculate, read, review
from tabular.followup import freeze, evaluate, recheck
from tabular.uncertainty import median_rank, multiplier


def table(values):
    rows = [f"{i},{x},ms,{'A' if i%2 else 'B'}" for i,x in enumerate(values)]
    return read(("id,value,unit,group\n"+"\n".join(rows)).encode())


class IntervalTests(unittest.TestCase):
    def setUp(self):
        self.old = read(b"id,value,unit,group\na,2,ms,A\nb,3,ms,B")
        self.base = dict(direction=">", threshold="4", minimum=2, tests=1,
                         bias="Shifts", alternative="Device")
        self.design = dict(independent=True, random_sample=True, fixed_sizes=True,
                           population="New batches", sizes=[10])

    def lock(self,method="median",tests=1,**overrides):
        report = calculate(review(self.old,"value","unit","ms","group",method,
                                  origin={"identifier":"id"}),True)
        return freeze(self.old,report,**dict(self.base,tests=tests),
                      design=dict(self.design,**overrides))

    def test_median_and_replay(self):
        data = table(range(10))
        lock = self.lock()
        self.assertEqual(json.loads(lock)["version"],"followup-v2")
        r = evaluate(self.old,lock,data,"test",True)
        self.assertEqual(r["status"],"met")
        self.assertEqual(r["interval"]["relative_to_threshold"],"includes")
        self.assertEqual(r["interval"]["ranks"],[2,9])
        self.assertEqual((r["interval"]["lower"],r["interval"]["upper"]),("1","8"))
        self.assertTrue(recheck(self.old,lock,data,r))
        r["interval"]["alpha"] = "1/2"
        with self.assertRaisesRegex(ValueError,"changed"):
            recheck(self.old,lock,data,r)

    def test_independent_binomial_enumeration(self):
        for n in range(2,65):
            for tests in (1,2,10,50000):
                expected = max(k for k in range(n//2+1)
                               if 40*tests*sum(math.comb(n,i) for i in range(k))<=2**n)
                self.assertEqual(median_rank(n,tests),expected)
        self.assertEqual(median_rank(6,1),1)
        self.assertEqual(median_rank(6,2),0)

    def test_bounded_means(self):
        for sizes in ([50],[7,23],[2,2]):
            expected = math.sqrt(math.log(40)*sum(1/n for n in sizes)/2)
            self.assertAlmostEqual(float(multiplier(sizes,1)),expected,places=13)
            self.assertGreater(multiplier(sizes,2),multiplier(sizes,1))
        for method,sizes in [("compare",[50,50]),("mean",[100])]:
            lock = self.lock(method,lower="0",upper="10",sizes=sizes,tests=2)
            data = table([10,0]*50)
            r = evaluate(self.old,lock,data,"test",True)
            info = r["interval"]
            self.assertEqual(info["alpha"],"1/40")
            if method=="compare":
                self.assertEqual(info["upper"],"10")
                self.assertEqual(info["relative_to_threshold"],"above")
            else:
                self.assertEqual(Fraction(info["upper"])+Fraction(info["lower"]),10)
                self.assertEqual(info["relative_to_threshold"],"includes")
            self.assertTrue(recheck(self.old,lock,data,r))

    def test_no_unjustified_interval(self):
        for key in ("fixed_sizes","random_sample","independent"):
            for value in (False,None,1):
                with self.assertRaisesRegex(ValueError,"sampling"):
                    self.lock(**{key:value})
        for method,opts in [("compare",dict(sizes=[5])),("mean",dict(lower="2",upper="2")),
                            ("mean",{}),("median",dict(population="")),("median",dict(sizes=[True]))]:
            with self.assertRaises(ValueError):
                self.lock(method,**opts)
        for lock,data,reason in [
            (self.lock(),table(range(8)),"size_mismatch"),
            (self.lock(tests=2,sizes=[6]),table(range(6)),"few_ranks"),
            (self.lock("mean",lower="0",upper="8"),table(range(10)),"outside_support"),
            (self.lock(),table(["bad"]*10),"ineligible")]:
            r = evaluate(self.old,lock,data,"test",True)
            self.assertIsNone(r["interval"])
            self.assertEqual(r["interval_reason"],reason)
            self.assertTrue(recheck(self.old,lock,data,r))
            if reason=="outside_support":
                self.assertEqual(r["outside_support"],[10])
