from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import package_desktop as packaging


class PackageTests(unittest.TestCase):
    def test_archives(self):
        with TemporaryDirectory() as folder:
            for host, launcher in packaging.HOSTS.items():
                with self.subTest(host=host), patch("platform.system", return_value=host):
                    path = packaging.build(Path(folder))
                    first = path.read_bytes()
                    self.assertEqual(first, packaging.build(Path(folder)).read_bytes())
                    with ZipFile(path) as archive:
                        self.assertIn(b"langlands_solver.py", archive.read(launcher))
                        for name in ("tabular/__init__.py","tabular/ui.py","tabular/quality.py","tabular/scope.py","tabular/methods.py","tabular/relationships.py","tabular/chart.py","tabular/followup.py","tabular/assignment.py","tabular/assignment_ui.py","examples/assigned-readings.csv","examples/assignments.csv","tabular/blocked.py","examples/blocks-first.csv","examples/blocks-assigned.csv","examples/blocks-next.csv","examples/sites-first.csv","examples/sites-assigned.csv","examples/sites-next.csv","tabular/clusters.py","tabular/paired.py","tabular/coverage.py","tabular/coverage_ui.py","examples/paired-first.csv","examples/paired-next.csv","examples/paired-gaps.csv","examples/devices-first.csv","examples/devices-next.csv","tabular/followup_ui.py","tabular/uncertainty.py","tabular/interval_ui.py","tabular/protocol.py","tabular/protocol_ui.py","examples/measurement-followup.csv","examples/trend-comparison.csv","tabular/trend_compare.py","examples/repeated-days.csv","tabular/repeats.py","examples/daily-gaps.csv","tabular/gaps.py","examples/series-readings.csv","examples/measurement-reference.csv","planning/__init__.py","planning/ui.py","examples/regions.csv","research.py","research_metrics.py","experiments/replay.py","experiments/ui.py","estimation/study.py","locales/en.json",
                                     "gln_results.json","requirements.txt"):
                            self.assertIn(name, archive.namelist())
                        self.assertFalse(any(s.endswith((".sqlite3",".pyc",".env")) for s in archive.namelist()))
