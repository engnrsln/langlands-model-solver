import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from experiments import ledger, history, transfer
from tests.test_ledger import sample


class TransferTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.db = self.base/"db"
        a = sample(theorem='=A1,\n"ş"', conditions={"a":True})
        b = sample()
        for row in (a,b,sample(is_example=True)):
            ledger.save(row, confirmed=True, path=self.db)
        history.change(self.db,b["id"],"parent",a["id"],True,confirmed=True)
        history.change(self.db,a["id"],"condition","a",True,confirmed=True)

    def test_roundtrip(self):
        for ext in ("json","csv"):
            dest = self.base/("data."+ext)
            transfer.export_file(self.db,dest)
            rows = transfer.read_file(dest)
            copy = self.base/ext
            self.assertEqual(transfer.restore(copy,rows,confirmed=True),3)
            self.assertEqual(transfer.restore(copy,rows,confirmed=True),0)
            self.assertEqual(transfer.snapshot(copy),transfer.snapshot(self.db))

    def test_atomic(self):
        rows = transfer.snapshot(self.db)
        extra = dict(sample(), parents=[], refuted=[])
        for altered in (dict(rows[0],method="fake"),dict(rows[0],outcome="proven"),
                        dict(rows[0],parents=["missing"]),dict(rows[0],refuted=[])):
            with self.assertRaises(ValueError):
                transfer.restore(self.db,[extra,altered],confirmed=True)
            self.assertEqual(transfer.snapshot(self.db),rows)
        with self.assertRaises(ValueError):
            transfer.restore(self.db,[extra],confirmed=False)
