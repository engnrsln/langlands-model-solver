from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch
from experiments.replay import replay
from experiments.specs import SPECS, field_text
from experiments.session import prepare
from experiments.patterns import propose


class ReplayTests(TestCase):
    def check(self,preview):
        row = preview.record(dict.fromkeys(preview.questions))
        original = deepcopy(row)
        self.assertFalse(replay(row)["changed"])
        self.assertEqual(row,original)
        row["prediction"]["tampered"] = True
        self.assertIn("prediction",replay(row)["changed"])
        del row["input"]["engine"]
        with self.assertRaises(ValueError):
            replay(row)

    @patch("urllib.request.urlopen",side_effect=AssertionError("offline"))
    def test_all(self,request):
        for kind,(_,_,_,data,obs) in SPECS.items():
            fields = lambda d:{k:field_text(v) for k,v in d.items()}
            item = prepare(kind,"T",fields(data),fields(obs),"manual")
            item.comparison.observation["lmfdb"] = {"sources":[]}
            self.check(item)
        self.check(prepare("A","T",{"label":"x","primes":"5","expected_text":"1"},
                           {"observed_text":"2"},"manual",manual=True))
        plan, = propose("2 3 4 5")
        self.check(plan.test("q","6","manual",independent=True))
        request.assert_not_called()
