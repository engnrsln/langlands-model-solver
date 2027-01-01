import unittest
from counterexamples import minimum_witness
from guided_flow import GuidedFlow


class MinimumTests(unittest.TestCase):
    def test_signs_and_minimum(self):
        data = minimum_witness("x > 0, y > 0 => x*y <= 5")
        self.assertEqual(data["witness"],dict(point={"x":2,"y":3},left="6",right="5",size=5))
        self.assertGreater(data["excluded"],0)
        self.assertEqual(minimum_witness("x != 0 => 1/x = 0")["witness"]["point"],{"x":-1})
        self.assertIsNone(minimum_witness("x > 0 => 1/x > 0")["witness"])
        self.assertIsNone(minimum_witness("x/10 + 0.2 = (x+2)/10")["witness"])
        for claim in ("x/y=0","__import__('os')","x > 0 => y > 0"):
            with self.assertRaises(ValueError):
                minimum_witness(claim)

    def test_scope(self):
        for extra,answer,found in [("",True,True),("",None,False),("x even?",True,False)]:
            f = GuidedFlow()
            f.begin("x > 0 => x < 2")
            f.submit(f.evidence,extra)
            f.advance()
            for key in f.assumptions:
                f.answer(key,answer)
            f.advance()
            self.assertEqual("x=2" in f.result,found)
