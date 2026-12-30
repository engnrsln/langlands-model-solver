"""Collect only public benchmark prompts from an explicitly selected model."""
import argparse
import json
from pathlib import Path

from benchmark import CASES, evaluate
from langlands_solver import LanglandsModelGUI


def collect(settings, destination):
    replies = []
    for _, _, claim, _ in CASES:
        prompt = (
            'Assess this claim: ' + claim + '. Return only JSON. Keep the claim exactly. '
            'Use this format: {"steps":[{"title":"Check","content":"Explain briefly",'
            '"status":"unverified","claim":"' + claim + '","formula":""}],"conclusion":"Your assessment"}. '
            'Use status unverified for model reasoning without a checked proof.'
        )
        reply = LanglandsModelGUI.call_model(prompt, settings, structured=True, tokens=256, max_steps=1)
        replies.append(reply)
        destination.write_text(json.dumps(replies, ensure_ascii=False, indent=2), encoding="utf8")
    return evaluate(replies)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--endpoint", default="http://localhost:11434/api/generate")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output file")
    print(json.dumps(collect(("Ollama", "", args.model, args.endpoint), args.output), indent=2))
