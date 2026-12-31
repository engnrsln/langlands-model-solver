"""Explicit opt-in connectivity tests. No saved session or problem is sent."""
import argparse
import os

from langlands_solver import LanglandsModelGUI
from solver_core import curves


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider", choices=["LMFDB", "OpenAI", "Anthropic", "Ollama", "Custom API"])
    parser.add_argument("--model")
    parser.add_argument("--endpoint")
    args = parser.parse_args()
    if args.provider == "LMFDB":
        rows = curves(lmfdb_label="11.a1")
        if "11.a1 | conductor 11 | rank 0" not in rows:
            raise ValueError("Unexpected curve response")
        print(rows[0])
        return
    if not args.model:
        parser.error("Provide an installed or authorized model ID with --model")
    key_name = {"OpenAI": "OPENAI_API_KEY", "Anthropic": "ANTHROPIC_API_KEY",
                "Custom API": "SOLVER_CUSTOM_API_KEY"}.get(args.provider)
    key = os.environ.get(key_name, "") if key_name else ""
    if args.provider in ("OpenAI", "Anthropic") and not key.strip():
        parser.error(f"Set {key_name} before running the live check")
    if args.provider == "Custom API" and not args.endpoint:
        parser.error("Custom API needs --endpoint")
    endpoint = args.endpoint or "http://localhost:11434/api/generate"
    if args.provider == "Custom API" and key and not endpoint.startswith("https://"):
        parser.error("Use HTTPS for authenticated custom endpoints")
    result = LanglandsModelGUI.call_model("Respond with only the word OK.",
                                         (args.provider, key, args.model, endpoint), tokens=16)
    if not isinstance(result, str) or not result.strip():
        raise ValueError("Unexpected reply to connectivity test")
    print(args.provider, "connectivity OK. Exact instruction followed:", result.strip().upper() == "OK")


if __name__ == "__main__":
    main()
