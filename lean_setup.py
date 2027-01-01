"""Opt-in local Lean installation. Run with python lean_setup.py."""
from lean_claims import domain, split_claim, theorem
import hashlib
import re
import time
import io
import os
from pathlib import Path
import platform
import subprocess
import tarfile
import tempfile
import urllib.request
import zipfile
import shutil

TOOLCHAIN = "leanprover/lean4:v4.24.0"
REVISION = "f897ebcf72cd16f89ab4577d0c826cd14afaafc7"
ROOT = Path.home() / ".langlands-solver" / "lean-4.24.0"
ASSETS = {
    "elan-aarch64-apple-darwin.tar.gz": "sha256:168e74a381e01c4d6d322f04dc72ab08fec416cbfb3aaa7805f209231f61acf6",
    "elan-aarch64-unknown-linux-gnu.tar.gz": "sha256:bcbd317af7c5b6a14c55cbaa601045f4bd2513ec36ae38cc0764bd894e270695",
    "elan-x86_64-apple-darwin.tar.gz": "sha256:bc2d0b6e303237480fe03080469f758748775a3f84d84c979e6ecce0517f425e",
    "elan-x86_64-pc-windows-msvc.zip": "sha256:299606d5465efeb44be5601366c4867e668ca0bad96cf3d4e25654f8e271853c",
    "elan-x86_64-unknown-linux-gnu.tar.gz": "sha256:797beeb1244d07a6887942f85b32b5c03339c5a69adbb24ffa6ca747eb6bd5e4"
}
CONFIG = f'''name = "LanglandsVerifier"

[[require]]
name = "mathlib"
git = "https://github.com/leanprover-community/mathlib4.git"
rev = "{REVISION}"
'''


def asset_name():
    arch = platform.machine().lower()
    arch = {"arm64": "aarch64", "amd64": "x86_64"}.get(arch, arch)
    suffix = {"Darwin": "apple-darwin.tar.gz", "Linux": "unknown-linux-gnu.tar.gz",
              "Windows": "pc-windows-msvc.zip"}.get(platform.system())
    name = f"elan-{arch}-{suffix}"
    if name not in ASSETS:
        raise RuntimeError("No bundled Elan installer for this platform")
    return name


def installer(name):
    url = "https://github.com/leanprover/elan/releases/download/v4.5.0/" + name
    with urllib.request.urlopen(url, timeout=90) as response:
        data = response.read(32 * 1024 * 1024)
    if "sha256:" + hashlib.sha256(data).hexdigest() != ASSETS[name]:
        raise ValueError("Elan download checksum mismatch")
    if name.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            return archive.read("elan-init.exe")
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        return archive.extractfile("elan-init").read()


def environment():
    env = os.environ.copy()
    env.pop("ELAN_TOOLCHAIN", None)
    env["ELAN_HOME"] = str(ROOT / "elan")
    env["PATH"] = str(ROOT / "elan/bin") + os.pathsep + env.get("PATH", "")
    env["MATHLIB_NO_CACHE_ON_UPDATE"] = "1"
    return env


def executable(name):
    return ROOT / "elan/bin" / (name + (".exe" if os.name == "nt" else ""))


def run(*args, source=None, timeout=1800, alternate=False):
    env = environment()
    if alternate:
        env["USE_FRO_CACHE"] = "1"
    try:
        return subprocess.run([str(arg) for arg in args], cwd=ROOT, env=env,
                              input=source, text=True, encoding="utf-8", errors="replace",
                              capture_output=True, check=True, timeout=timeout)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"{Path(args[0]).name} failed: {(exc.stdout + exc.stderr)[-1200:]}") from exc


def audit_axioms(output):
    """A successful process alone is insufficient. Require the final declaration audit."""
    tail = output.strip().splitlines()
    if not tail or "sorryAx" in output:
        raise RuntimeError("Missing or incomplete Lean axiom report")
    line = tail[-1].strip()
    match = re.fullmatch(r"(?:'solverClaim'|solverClaim) (?:does not depend on any axioms|depends on axioms: \[(.*?)\])",line)
    if not match:
        raise RuntimeError("Missing or incomplete Lean axiom report")
    axioms = {name.strip() for name in (match[1] or "").split(",") if name.strip()}
    if axioms - {"propext","Classical.choice","Quot.sound"}:
        raise RuntimeError("Unapproved axioms")
    return line


def retry_source(source):
    """Only change the proof body of a generated arithmetic inequality."""
    original = "(first | linarith | nlinarith)"
    if not source.endswith(original+"\n#print axioms solverClaim\n"):
        return None
    statement, _, body = source.partition(" := by ")
    if "field_simp" in body:
        return None
    names = re.search(r"solverClaim \(([nxy ]+) : (?:Int|Rat)\)",statement)
    if not names:
        return None
    squares = [f"sq_nonneg ({v} ^ {i})" for v in names[1].split() for i in (2,3,4)]
    tactic = "nlinarith [" + ", ".join(squares) + "]"
    return statement + " := by " + tactic + "\n#print axioms solverClaim\n"


def math_check(claim, *, timeout=120):
    source = theorem(claim)
    deadline = time.monotonic()+timeout
    attempts = ["Attempt 1"]
    try:
        result = run(executable("lake"), "env", "lean", "--stdin", source=source, timeout=timeout)
    except RuntimeError as exc:
        alternate = retry_source(source)
        remaining = deadline-time.monotonic()
        if (not alternate or remaining <= 0 or
                not any(msg in str(exc) for msg in ("unsolved goals","linarith failed","failed to prove"))):
            raise
        attempts = ["Attempt 1 failed · linarith / nlinarith", "Attempt 2 · explicit square nonnegativity"]
        source = alternate
        try:
            result = run(executable("lake"), "env", "lean", "--stdin", source=source, timeout=remaining)
        except RuntimeError as second:
            raise RuntimeError("Attempt 1 failed. Attempt 2 failed. " + str(second)) from second
        except subprocess.TimeoutExpired as second:
            second.attempts = 2
            raise
    audit = audit_axioms(result.stdout)
    conditions, _ = split_claim(claim)
    scope = ", ".join(f"{v} {sign} 0" for v, sign in conditions.items()) or "none"
    return (f"## Lean 4.24.0 + Mathlib checked only: `{claim.strip()}`\n\n"
            + "\n".join(attempts) + "\n\n"
            + f"Domain: {domain(claim)}. Assumptions: {scope}\n\n"
            f"Replay: save the Lean block as Claim.lean and run `lake env lean Claim.lean` inside the managed project.\n\n"
            f"Mathlib revision: {REVISION}\n\n```lean\n{source}```\n\n{audit}")


MODULES = ("Mathlib.Tactic.NormNum", "Mathlib.Tactic.Ring.Basic", "Mathlib.Tactic.FieldSimp", "Mathlib.Tactic.Linarith", "Mathlib.Tactic.NormNum.Prime", "Mathlib.Tactic.NormNum.ModEq")
STAMP = REVISION + ":number-theory"


def ready():
    marker = ROOT / "ready"
    return (marker.is_file() and marker.read_text(encoding="ascii") == STAMP
            and executable("lake").is_file())


def setup(progress=print):
    if not shutil.which("git"):
        raise RuntimeError("Install Git and restart the application first")
    ROOT.mkdir(parents=True, exist_ok=True)
    if not executable("elan").is_file():
        progress("Downloading and verifying Elan 4.5.0…")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ("elan-init.exe" if os.name == "nt" else "elan-init")
            path.write_bytes(installer(asset_name()))
            path.chmod(0o700)
            run(path, "-y", "--no-modify-path", "--default-toolchain", "none")
    if not ready() and not ((ROOT / "ready").is_file() and (ROOT / "lake-manifest.json").is_file()):
        progress("Installing Lean 4.24.0…")
        run(executable("elan"), "toolchain", "install", TOOLCHAIN)
        (ROOT / "lean-toolchain").write_text(TOOLCHAIN + "\n", encoding="utf-8")
        (ROOT / "lakefile.toml").write_text(CONFIG, encoding="utf-8")
        progress("Fetching Mathlib and dependencies…")
        run(executable("lake"), "update")
    if not ready():
        progress("Downloading Mathlib arithmetic cache…")
        for alternate in (False, True):
            try:
                run(executable("lake"), "exe", "cache", "get", *MODULES,
                    alternate=alternate)
                break
            except RuntimeError:
                if not alternate:
                    progress("Trying the alternate Mathlib cache…")
        progress("Building missing Mathlib modules locally if needed…")
        run(executable("lake"), "build", *MODULES, timeout=7200)
    progress("Testing Lean and Mathlib…")
    try:
        result = math_check("n > 0 => 1/n > 0")
    except Exception:
        (ROOT / "ready").unlink(missing_ok=True)
        raise
    (ROOT / "ready").write_text(STAMP, encoding="ascii")
    return f"{result}\nInstalled in {ROOT}"


if __name__ == "__main__":
    print(setup())
