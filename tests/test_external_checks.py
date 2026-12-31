import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import audit_gln
import live_checks


class ExternalTests(TestCase):
    @patch("urllib.request.urlopen")
    def test_fixed_prompt(self, request):
        for provider, field, response in (
                ("OpenAI","max_completion_tokens",{"choices":[{"message":{"content":"OK"}}]}),
                ("Anthropic","max_tokens",{"content":[{"text":"OK"}]})):
            with self.subTest(provider=provider), patch("sys.argv",["live_checks",provider,"--model","mock"]), \
                    patch.dict("os.environ",{},clear=True) as environ, patch("sys.stderr"), patch("builtins.print"):
                request.reset_mock()
                with self.assertRaises(SystemExit):
                    live_checks.main()
                request.assert_not_called()
                environ[provider.upper()+"_API_KEY"] = "sample"
                request.return_value.__enter__.return_value.read.return_value = json.dumps(response).encode()
                live_checks.main()
                data = json.loads(request.call_args.args[0].data)
                self.assertEqual(data[field],16)
                self.assertEqual(data["messages"],[{"role":"user","content":"Respond with only the word OK."}])

    @patch("audit_gln.subprocess.check_output", side_effect=[audit_gln.REVISION,""])
    def test_mismatched_source(self, git):
        with patch.object(Path,"read_bytes",return_value=b"changed"), self.assertRaises(ValueError):
            audit_gln.validate(Path("."))

    @patch("audit_gln.validate")
    def test_provenance(self, validate):
        with patch("audit_gln.export",return_value=[{"lean":"4.34.1","name":"X"}]):
            row, = audit_gln.audit(Path("."),"Example",["X"])
            self.assertEqual(row["challenge_sha256"],audit_gln.SOURCE_DIGEST)
            self.assertIn("no independent proof replay",row["evidence"])
