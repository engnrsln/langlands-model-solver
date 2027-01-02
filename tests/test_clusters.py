import json
import unittest
from fractions import Fraction
from tabular import read, calculate, review, replay
from tabular.followup import freeze, evaluate, recheck
from tabular.uncertainty import multiplier


def sample(entries):
    return read(("id,device,value,unit,group,site\n" + "\n".join(entries)).encode())


class ClusterTests(unittest.TestCase):
    def setUp(self):
        self.old = sample(["old1,X,2,ms,A,E","old2,Y,3,ms,B,W"])
        self.data = sample(["1,P,1,ms,A,E","2,P,0.003,s,A,E","3,P,2,ms,A,E","4,Q,10,ms,A,E"])
        self.design = dict(random_sample=True,independent=True,fixed_sizes=True,
                           population="Devices",sizes=[2],lower="0",upper="10")

    def lock(self, method="mean", **kwargs):
        report = calculate(review(self.old,"value","unit","ms","group",method,origin={"identifier":"id"}),True)
        options = dict(direction=">",threshold="5",minimum=2,tests=1,bias="Missing sites",
                       alternative="Instrument",cluster="device")
        return freeze(self.old,report,**dict(options,**kwargs))

    def test_equal_weights_and_replay(self):
        text = self.lock(design=self.design)
        result = evaluate(self.old,text,self.data,"synthetic",True)
        self.assertEqual(json.loads(text)["version"],"followup-v3")
        self.assertEqual(result["sizes"],[2])
        self.assertEqual(result["clusters"][0],dict(label="P",group="",rows=[1,2,3],mean="2"))
        self.assertEqual(result["report"]["result"]["mean"],"4")
        self.assertEqual(result["equal_units"]["estimate"],"6")
        self.assertEqual(result["status"],"met")
        self.assertEqual(Fraction(result["interval"]["radius"]),10*multiplier([2],1))
        self.assertTrue(replay(self.data,result["report"]))
        self.assertTrue(recheck(self.old,text,self.data,json.loads(json.dumps(result))))
        result["clusters"][0]["rows"].pop()
        with self.assertRaisesRegex(ValueError,"changed"):
            recheck(self.old,text,self.data,result)

    def test_center_and_repeated_reading_invariance(self):
        data = sample([f"{i},D{i},4,ms,A,E" for i in range(50)] +
                      [f"b{i},D0,0,ms,A,E" for i in range(3)])
        text = self.lock(design=dict(self.design,sizes=[50]))
        result = evaluate(self.old,text,data,"test",True)
        bounds = result["interval"]
        self.assertEqual(Fraction(bounds["upper"])+Fraction(bounds["lower"]),2*Fraction(197,50))
        self.assertEqual(bounds["sampling_unit"],"device")
        # Repeating every row of D0 must not change its weight or narrow the interval.
        replicated = sample([f"{i},D{i},4,ms,A,E" for i in range(50)] +
                            [f"b{i},D0,0,ms,A,E" for i in range(6)]+["repeat,D0,4,ms,A,E"])
        again = evaluate(self.old,text,replicated,"test",True)
        self.assertEqual(again["interval"],bounds)
        self.assertEqual(again["equal_units"],result["equal_units"])
        self.assertNotEqual(again["report"]["result"]["mean"],result["report"]["result"]["mean"])

    def test_inadequate_or_invalid_samples(self):
        for entries,reason in [(["1,X,3,ms,A,E"],"cluster_overlap"),
                               (["1,,3,ms,A,E"],"cluster_label"),
                               (["1,P,3,ms,A,E","2,P,3,ms,B,E"],"cluster_cross")]:
            with self.assertRaisesRegex(ValueError,reason):
                evaluate(self.old,self.lock("compare"),sample(entries),"test",True)
        for field in ("id","value","invalid","unit","group"):
            with self.assertRaisesRegex(ValueError,"cluster"):
                self.lock("compare",cluster=field)
        with self.assertRaisesRegex(ValueError,"cluster"):
            self.lock("median")
        r = evaluate(self.old,self.lock(minimum=3),self.data,"test",True)
        self.assertEqual(r["reasons"],["small"])
        r = evaluate(self.old,self.lock(design=dict(self.design,sizes=[4])),self.data,"test",True)
        self.assertEqual(r["interval_reason"],"size_mismatch")
        r = evaluate(self.old,self.lock(design=dict(self.design,lower="2")),self.data,"test",True)
        self.assertEqual(r["outside_support"],[1])

    def test_comparison_with_subgroups(self):
        rows = []
        for site in ("E","W"):
            for g,x in [("A",4),("B",7)]:
                for k in range(2):
                    for j in range(k+1):
                        rows.append(f"{len(rows)},{site}{g}{k},{x+k},ms,{g},{site}")
        text = self.lock("compare",stratum="site",design=dict(self.design,sizes=[4,4]))
        r = evaluate(self.old,text,sample(rows),"test",True)
        self.assertEqual(r["equal_units"],dict(estimate="3",group_means=["9/2","15/2"]))
        self.assertEqual(r["sizes"],[4,4])
        self.assertEqual(r["strata"][0]["rows"][0],[[1],[2,3]])
        self.assertEqual(r["strata"][1]["difference"],"3")
        with self.assertRaisesRegex(ValueError,"cluster_cross"):
            evaluate(self.old,text,sample(rows+["extra,EA0,1,ms,A,W"]),"test",True)
