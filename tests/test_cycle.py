from tempfile import TemporaryDirectory
from pathlib import Path
import unittest

from estimation.device import capture, observations
from estimation.cycle import replay


class CycleTests(unittest.TestCase):
    def test_replay(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "log.db"
            cfg = {"a": {"visibility": {"1": [.75, .6, .9], "2": [.5, .4, .6]},
                         "simulation": dict(weather=[[1, 1, .5]], groups=[[[1], [1, 1]]],
                                            threshold=0, trials=100)}}
            capture(path, "a", dict(seen=300, condition=1), {})
            capture(path, "a", dict(seen=150, condition=2, recovered=40, lost=10,
                                    removed=30, additions=0), {})
            capture(path, "a", dict(seen=200, condition=2), {})
            rows = list(observations(path))
            first, second, third = replay(rows, cfg)
            self.assertEqual(first["stock"]["estimate"], 400)
            self.assertEqual(second["reconciliation"]["residual"], 20)
            self.assertLess(second["reconciliation"]["range"][0], 0)
            self.assertEqual(second["risk"]["exceed"], 1)
            self.assertIsNone(third["reconciliation"])
            with self.assertRaises(ValueError):
                list(replay(rows[::-1], cfg))
