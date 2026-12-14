"""Shared paths and helpers for the studio tools (Windows and Mac)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT = Path(__file__).resolve().parent.parent
VIDEO = ROOT / "video"
FPS = 30
NPX = "npx.cmd" if os.name == "nt" else "npx"


def studio():
    """studio.json: voice, brands, CTA texts. Falls back to the example so tools still run before setup."""
    for name in ("studio.json", "studio.example.json"):
        f = ROOT / name
        if f.exists():
            return json.loads(f.read_text(encoding="utf-8"))
    return {}


def run(cmd, cwd=None, check=True, quiet=False):
    """Run a command (a list, never a shell string), raise with its last output on failure."""
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode:
        sys.exit(f"failed: {' '.join(map(str, cmd))[:300]}\n{(r.stdout + r.stderr)[-2000:]}")
    if not quiet and r.stdout.strip():
        print(r.stdout.strip()[-1500:], file=sys.stderr)
    return r


def place(src, dst):
    """Put a media file where the Remotion bundle can serve it: hardlink when possible, copy otherwise."""
    src, dst = Path(src), Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def bundle_dir():
    return Path(os.environ.get("STUDIO_BUNDLE", Path(tempfile.gettempdir()) / "noscreens-bundle"))


def browser_args():
    """Optional: a Chrome to use instead of Remotion's own download (env STUDIO_CHROME)."""
    exe = os.environ.get("STUDIO_CHROME")
    return [f"--browser-executable={exe}"] if exe else []
