import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import lean_setup as setup


class InstallTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = patch.object(setup, "ROOT", Path(folder.name))
        root.start()
        self.addCleanup(root.stop)

    def test_invalid_download(self):
        with patch("urllib.request.urlopen", return_value=io.BytesIO(b"bad data")):
            with self.assertRaisesRegex(ValueError, "checksum"):
                setup.installer(next(iter(setup.ASSETS)))

    @patch("lean_setup.run")
    @patch("lean_setup.shutil.which", return_value="git")
    def test_resume_and_recheck(self, which, run):
        setup.executable("elan").parent.mkdir(parents=True)
        for name in ("elan", "lake"):
            setup.executable(name).touch()
        run.side_effect = [None, None, RuntimeError("cache error"), RuntimeError("cache error"), RuntimeError("cache error")]
        with self.assertRaisesRegex(RuntimeError, "cache error"):
            setup.setup(lambda _: None)
        self.assertFalse(setup.ready())
        run.side_effect = None
        run.return_value.stdout = "solverClaim depends on axioms: [propext]"
        setup.setup(lambda _: None)
        self.assertTrue(setup.ready())
        run.reset_mock()
        setup.setup(lambda _: None)
        run.assert_called_once()
        self.assertIn("field_simp", run.call_args.kwargs["source"])
        self.assertIn(setup.REVISION, (setup.ROOT / "lakefile.toml").read_text())

    @patch("lean_setup.run")
    def test_constrained_input(self, run):
        with self.assertRaises(ValueError):
            setup.math_check("2 * 3 = 6\n#eval 1")
        run.assert_not_called()

    def test_isolated_environment(self):
        with patch.dict("os.environ", {"ELAN_TOOLCHAIN": "stable"}):
            self.assertNotIn("ELAN_TOOLCHAIN", setup.environment())
            self.assertEqual(setup.environment()["ELAN_HOME"], str(setup.ROOT / "elan"))


class ManagedIntegrationTests(unittest.TestCase):
    @unittest.skipUnless(setup.ready(), "Run python lean_setup.py for managed Lean")
    def test_managed_mathlib(self):
        self.assertIn("Mathlib checked", setup.math_check("2 * 3 = 6"))
        with self.assertRaisesRegex(RuntimeError, "unsolved goals"):
            setup.math_check("2 * 3 = 7")
