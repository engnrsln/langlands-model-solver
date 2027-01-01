import json
import unittest

from tabular import calculate, read, review
from tabular.followup import evaluate, freeze, prepare, recheck


def sample(rows):
    return read(("id,group,value,unit\n" + rows).encode())


class FollowupTests(unittest.TestCase):
    def setUp(self):
        self.old = sample("a,A,1,s\nb,B,2,s")
        self.new = sample("c,B,3,s\nd,A,500,ms\ne,B,2000,ms\nf,A,1,s")
        self.report = calculate(review(self.old,"value","unit","ms","group","compare",
                                       origin=dict(identifier="id",permission="private")),True)
        self.rule = dict(direction=">", threshold="1700", minimum=2, bias="Volunteers",
                         alternative="Different instruments", tests=2)
        self.lock = freeze(self.old,self.report,**self.rule)

    def test_two_sample_replay(self):
        with self.assertRaisesRegex(ValueError,"approval"):
            evaluate(self.old,self.lock,self.new,"new")
        result = evaluate(self.old,self.lock,self.new,"new",True)
        self.assertEqual(result["status"],"met")
        self.assertEqual(result["gap"],"50")
        self.assertEqual(result["report"]["settings"]["origin"]["permission"],"")
        self.assertIsNone(result["interval"])
        self.assertTrue(recheck(self.old,self.lock,self.new,json.loads(json.dumps(result))))
        with self.assertRaisesRegex(ValueError,"changed"):
            recheck(self.old,self.lock.replace("1700","1699"),self.new,result)
        result["gap"] = "49"
        with self.assertRaisesRegex(ValueError,"changed"):
            recheck(self.old,self.lock,self.new,result)

    def test_boundaries(self):
        for direction in ("<",">"):
            lock = freeze(self.old,self.report,**dict(self.rule,direction=direction,threshold="1750"))
            self.assertEqual(evaluate(self.old,lock,self.new,"new",True)["status"],"missed")
        for key,v in [("minimum",1),("tests",True),("threshold","NaN"),("bias",""),("alternative"," ")]:
            with self.assertRaises(ValueError):
                freeze(self.old,self.report,**dict(self.rule,**{key:v}))

    def test_leakage(self):
        for fresh,code in [(self.old,"overlap"),(sample(" a ,A,7,s"),"overlap"),
                           (sample("c,A,1,s\nc,B,3,s"),"ids"),(sample(",A,1,s"),"ids")]:
            with self.assertRaisesRegex(ValueError,code):
                prepare(self.old,self.lock,fresh,"new")

    def test_insufficient_evidence(self):
        for rows,reason in [("c,B,1,s\nd,A,1,s","small"),("c,A,1,s\nd,C,2,s","groups"),
                            ("c,A,,s","incomplete"),("c,A,1.000,s","scale")]:
            data = sample(rows)
            r = evaluate(self.old,self.lock,data,"new",True)
            self.assertEqual(r["status"],"inconclusive")
            self.assertIn(reason,r["reasons"])
            self.assertNotIn("gap",r)
            self.assertTrue(recheck(self.old,self.lock,data,r))

    def test_scope_and_decimal_boundary(self):
        for method in ("mean","median"):
            report = calculate(review(self.old,"value","unit","s",method=method,
                origin=dict(identifier="id"),scope=dict(column="group",operator="=",match="A")),True)
            lock = freeze(self.old,report,**dict(self.rule,threshold="0,74"))
            result = evaluate(self.old,lock,self.new,"new",True)
            self.assertEqual(result["gap"],"1/100")
            self.assertEqual(result["excluded"],{"1":"outside_label","3":"outside_label"})
            with self.assertRaisesRegex(ValueError,"changed"):
                recheck(self.old,lock,sample("c,A,5,s\nd,A,1,s"),result)

    def test_direction_reversal(self):
        def data(rows):
            return read(("id,group,value,unit,site\n"+"\n".join(rows)).encode())
        old = data(["a,A,1,s,X","b,B,1,s,Y"])
        report = calculate(review(old,"value","unit","s","group","compare",
                                  origin=dict(identifier="id")),True)
        lock = freeze(old,report,**dict(self.rule,threshold="0",stratum="site"))
        rows = []
        for site,a,b,n,m in [("X",10,9,2,6),("Y",2,1,6,2)]:
            for g,x,count in [("A",a,n),("B",b,m)]:
                for _ in range(count):
                    rows.append(f"{len(rows)},{g},{x},s,{site}")
        result = evaluate(old,lock,data(rows),"fresh",True)
        self.assertEqual(result["gap"],"3")
        self.assertTrue(result["reversal"])
        self.assertEqual([s["difference"] for s in result["strata"]],["-1","-1"])
        self.assertTrue(recheck(old,lock,data(rows),result))
        sparse = evaluate(old,lock,data(rows[:-1]),"fresh",True)
        self.assertEqual(sparse["reasons"],["stratum_small"])
        self.assertEqual(sparse["status"],"inconclusive")
