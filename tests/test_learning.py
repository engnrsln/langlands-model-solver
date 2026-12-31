import json
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from estimation.learning import history, calibrate, update
from estimation.device import capture, observations


class FeedbackTests(unittest.TestCase):
    def test_calibration(self):
        result = calibrate([(60, 75), (20, 25)])
        self.assertEqual(result["rate"], .8)
        self.assertLess(result["low"], .8)
        self.assertGreater(result["high"], .8)
        with self.assertRaises(ValueError):
            calibrate([(11, 10)])
        self.assertEqual(update({"a": .5, "b": .5}, ["a", "a"], 2)["a"], .75)
        with self.assertRaises(ValueError):
            update({"a": 1}, ["other"], 2)

    def test_revisions(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "log"
            study = dict(kind="visibility", id="old", series="a", conditions="wet",
                         scope=[], observed=60, truth=75, independent=True)
            row = dict(study=study, review=[], assumptions={"matched": True})
            path.write_text(json.dumps(row)+"\n"+json.dumps(row)+"\n")
            new = dict(study, id="new")
            self.assertEqual(history(path, new), [(60, 75)])
            self.assertFalse(history(path, study))
            self.assertFalse(history(path, dict(new, conditions="dry")))
            with path.open("a") as stream:
                print(json.dumps(dict(row, review=["Girdi"])), file=stream)
            self.assertFalse(history(path, new))

    def test_offline_queue(self):
        with TemporaryDirectory() as folder:
            db = Path(folder) / "device.db"
            capture(db, "a", {"water": 2}, {"water": 5})
            cursor = capture(db, "b", {"water": 90}, {})
            capture(db, "a", {"water": 10}, {"water": 5}, "frame.jpg", ["x"])
            event, = observations(db, cursor)
            self.assertEqual(event["alerts"], {"water": 8})
            self.assertEqual(event["image"], "frame.jpg")
