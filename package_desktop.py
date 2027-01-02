"""Build a reproducible source distribution with a native launcher for this host."""
import argparse
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
HOSTS = {"Windows":"start.cmd", "Darwin":"start.command", "Linux":"start.sh"}
FILES = """research_metrics.py langlands_solver.py guided_ui.py guided_flow.py research.py exploration.py references.py
counterexamples.py custom_response.py ollama_report.py process_limits.py step_checks.py
lean_setup.py lean_claims.py natural_claims.py solver_core.py clause_index.py gln_results.json
challenge_metadata.json gln_theorems.json requirements.txt locales/__init__.py locales/en.json
examples/events.jsonl examples/series.json examples/regions.csv examples/paired-first.csv examples/paired-next.csv examples/paired-gaps.csv examples/blocks-first.csv examples/blocks-assigned.csv examples/blocks-next.csv examples/sites-first.csv examples/sites-assigned.csv examples/sites-next.csv examples/assignments.csv examples/assigned-readings.csv examples/devices-first.csv examples/devices-next.csv examples/measurement-followup.csv examples/trend-comparison.csv examples/repeated-days.csv examples/daily-gaps.csv examples/series-readings.csv examples/measurement-reference.csv""".split()


def build(folder):
    host = platform.system()
    launcher = HOSTS[host]
    script = ('@echo off\r\ncd /d "%~dp0"\r\npython langlands_solver.py\r\n' if host == "Windows"
              else '#!/bin/sh\ncd "$(dirname "$0")" || exit 1\nexec python3 langlands_solver.py\n')
    folder.mkdir(parents=True, exist_ok=True)
    path = folder/f"langlands-{host}.zip"
    files = [ROOT/f for f in FILES]
    for package in ("experiments","estimation","planning","tabular"):
        files.extend((ROOT/package).glob("*.py"))
    entries = {p.relative_to(ROOT).as_posix():p.read_bytes() for p in files}
    entries[launcher] = script.encode()
    entries["START.txt"] = (f"Python 3.10+ with Tk required. Run python -m pip install -r requirements.txt "
                            f"in your virtual environment, then run {launcher} or python langlands_solver.py.\n"
                            "https://github.com/engnrsln/langlands-model-solver\n").encode()
    with ZipFile(path,"w") as archive:
        for name, data in sorted(entries.items()):
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = (0o100755 if name == launcher else 0o100644) << 16
            archive.writestr(info,data,compress_type=ZIP_DEFLATED)
    return path


def smoke(path):
    with TemporaryDirectory() as folder, ZipFile(path) as archive:
        archive.extractall(folder)
        launcher = Path(folder)/HOSTS[platform.system()]
        if not launcher.is_file():
            raise ValueError("Missing host launcher")
        subprocess.run([sys.executable, "-E", "-c", """
from langlands_solver import LanglandsModelGUI, tk
from experiments.ui import Notebook
import clause_index
root = tk.Tk()
app = LanglandsModelGUI(root)
root.update()
assert root.winfo_ismapped() and len(clause_index.load()) == 29
assert app.guide.question_input.winfo_ismapped()
for language in ('en', 'tr'):
    if app.guide.flow.language != language:
        app.guide.switch_language()
        root.update()
    assert app.guide.question_input.winfo_ismapped()
    from research import propose
    assert propose("What happens tomorrow?" if language == "en" else "Yarın ne olur?").kind == "forecast"
    book = Notebook(root, language)
    root.update()
    assert book.win.winfo_ismapped() and len(book.names) == 6
    book.win.destroy()
app.pool.shutdown()
root.destroy()
"""], cwd=folder, check=True, timeout=90)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke",action="store_true")
    parser.add_argument("--output",type=Path,default=Path("dist"))
    args = parser.parse_args()
    package = build(args.output)
    if args.smoke:
        smoke(package)
    print(package)
