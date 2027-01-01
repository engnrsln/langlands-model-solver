from unittest import TestCase
from experiments.patterns import propose


class Patterns(TestCase):
    def test_predictions(self):
        for text,rule,values in (("1 2 3 4","difference",(5,6,7)),
                                 ("1 4 9 16 25","second_difference",(36,49,64)),
                                 ("1 2 4 8","ratio",(16,32,64)),
                                 ("3 4 3 4","period",(3,4,3))):
            plan, = propose(text,3)
            self.assertEqual((plan.rule,plan.predictions),(rule,values))
        self.assertEqual(len(propose("1 -1 1 -1")),2)
        self.assertEqual(propose("1 4 2 5"),[])

    def test_holdout(self):
        plan, = propose("1 2 3 4",2)
        for independent,obs in ((False,"5 6"),(True,"5")):
            with self.assertRaises(ValueError):
                plan.test("q",obs,"manual",independent=independent)
        trial = plan.test("q","5 13/2","manual",independent=True)
        record = trial.record(dict.fromkeys(trial.questions))
        self.assertEqual(record["difference"]["y[6]"]["gap"],"1/2")
        self.assertEqual(record["input"]["training"],["1","2","3","4"])
        self.assertEqual(record["outcome"],"mismatched")
