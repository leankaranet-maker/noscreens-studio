"""Checks that everything the studio needs is installed and works.

  tools/.venv/Scripts/python.exe tools/doctor.py              (Windows)
  tools/.venv/bin/python tools/doctor.py                      (Mac)
  ... doctor.py --models     also downloads Whisper large-v3 (~3 GB, once; shared with shorts-kit if it's installed)

Prints one line per check and ALL GOOD at the end, or what to fix.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import NPX, ROOT, VIDEO  # noqa: E402

results = []


def check(name, fn):
    try:
        msg = fn()
        results.append(True)
        print(f"  ok    {name}{' - ' + msg if msg else ''}", flush=True)
    except Exception as e:
        results.append(False)
        print(f"  FAIL  {name} - {str(e)[:400]}", flush=True)


def sh(cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout)[-600:])
    return r.stdout + r.stderr


def python():
    v = sys.version_info
    if (v.major, v.minor) < (3, 10):
        raise RuntimeError(f"Python {v.major}.{v.minor}; need 3.12")
    return f"{v.major}.{v.minor}.{v.micro}"


def packages():
    import faster_whisper
    import numpy
    return f"faster-whisper {faster_whisper.__version__}, numpy {numpy.__version__}"


def tools():
    out = []
    for t in ("ffmpeg", "ffprobe", "node", "git"):
        if not shutil.which(t):
            raise RuntimeError(f"{t} not found on PATH (SETUP.md step 1; restart the Claude app after installing)")
        out.append(t)
    return ", ".join(out)


def node_modules():
    if not (VIDEO / "node_modules" / "remotion").exists():
        raise RuntimeError("run `cd video && npm ci` (SETUP.md step 3)")
    sh([NPX, "tsc", "--noEmit"], cwd=VIDEO)
    return "remotion installed, graphics type-check"


def config():
    f = ROOT / "studio.json"
    if not f.exists():
        raise RuntimeError("studio.json missing (SETUP.md step 7)")
    s = json.loads(f.read_text(encoding="utf-8"))
    todo = [b for b, v in s.get("brands", {}).items() if str(v.get("voice", {}).get("id", "<")).startswith("<")]
    return "voice ids still to set: " + ", ".join(todo) if todo else "brands and voices set"


def eleven():
    import os
    if not ((ROOT / "tools" / ".elevenlabs_key").exists() or os.environ.get("ELEVENLABS_API_KEY")):
        raise RuntimeError("no ElevenLabs key yet (SETUP.md step 6); avatar-only Shorts still work")
    return "key present (not shown)"


def sounds():
    n = len(list((VIDEO / "public" / "sfx").glob("*.wav")))
    if n < 10:
        raise RuntimeError(f"{n} sound effects; run tools/sfx.py (SETUP.md step 4)")
    return f"{n} sound effects"


def render():
    py = sys.executable
    sh([py, "-I", ROOT / "tools" / "demo.py", ROOT / "examples" / "demo", ROOT / "work" / "doctor"])
    sh([py, "-I", ROOT / "tools" / "ai_short.py", ROOT / "work" / "doctor", "stills", "0", "330"])
    st = ROOT / "work" / "doctor" / "stills"
    if not (st / "f00000.png").exists():
        raise RuntimeError("no still rendered")
    return f"test stills in {st} (show her f00000.png and f00330.png)"


def models():
    from faster_whisper import WhisperModel
    WhisperModel("large-v3", device="cpu", compute_type="int8")
    return "Whisper large-v3 ready"


def main():
    print("noscreens studio check")
    check("python", python)
    check("packages", packages)
    check("programs", tools)
    check("graphics (Remotion)", node_modules)
    check("studio.json", config)
    check("ElevenLabs key", eleven)
    check("sound effects", sounds)
    check("test render", render)
    if "--models" in sys.argv:
        check("Whisper model", models)
    print("ALL GOOD" if all(results) else "Fix the FAIL lines above, then run this again.")


if __name__ == "__main__":
    main()
