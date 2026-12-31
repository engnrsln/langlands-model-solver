import unittest

from experiments.session import prepare
from experiments.local import algebraic


class QuadraticTests(unittest.TestCase):
    def test_exact(self):
        result = prepare("E", "pattern", {"allowed": '[[0,2,2],["1/2","1/2",5],1]'},
                         {"coefficients": '1:[0,1,8],2:["1/2","1/2",5],3:[0,"1/2",-1],4:[0,"1/2",4]'},
                         "manual").comparison
        self.assertEqual(set(result.difference), {"integral[3]", "trace[3]"})
        self.assertEqual(result.observation["arithmetic[2]"]["norm"], "-1")
        self.assertEqual(result.observation["arithmetic[3]"]["norm"], "1/4")
        self.assertEqual(algebraic([0,1,-4]), algebraic([0,2,-1]))

    def test_bad_data(self):
        for value in ([1,2], [1,2,True], [1.0,1,2], [1,2,1000001]):
            with self.assertRaises(ValueError):
                algebraic(value)
