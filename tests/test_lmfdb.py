import io
import json
import unittest
from unittest.mock import patch

from experiments.lmfdb import fetch, merge


def response(**fields):
    return io.BytesIO(json.dumps({"data":[fields]}).encode())


CURVE = dict(lmfdb_label="11.a1", conductor=11, ainvs=[0,-1,1,-7820,-263580],
             analytic_rank=0, rank=5)
FORM = dict(label="11.2.a.a", dim=1, level=11, weight=2, char_order=1, traces=[1,-2,-1,2,1])


class SourceTests(unittest.TestCase):
    @patch("experiments.lmfdb.urlopen")
    def test_separate_sources(self, get):
        get.side_effect = [response(**CURVE), response(**FORM)]
        info = fetch("A", "11.a1", "11.2.a.a", [2,5])
        self.assertEqual(info["values"]["coefficients"], {"2":-2,"5":1})
        self.assertEqual(info["values"]["analytic_rank"], 0)
        self.assertNotIn("independent_points", info["values"])
        self.assertEqual(len(info["sources"]), 2)
        self.assertIn("ec_curvedata", info["sources"][0]["url"])
        with self.assertRaises(ValueError):
            merge(info, {"curve":[1,2]}, {})
        with self.assertRaises(ValueError):
            merge(info, {}, {"coefficients":{"2":1}})

    @patch("experiments.lmfdb.urlopen")
    def test_rejects_invalid_and_unavailable(self, get):
        with self.assertRaises(ValueError):
            fetch("A", "../other", "", [])
        get.assert_not_called()
        for changes in ({"label":"22.2.a.a"}, {"dim":2}, {"traces":[1]}, {"level":5}):
            get.return_value = response(**dict(FORM, **changes))
            with self.assertRaises(ValueError):
                fetch("C", "", "11.2.a.a", [3])
        get.side_effect = TimeoutError
        with self.assertRaises(TimeoutError):
            fetch("B", "", "11.2.a.a", [5])
