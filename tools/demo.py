#!/usr/bin/env python3
"""Test material without ElevenLabs: a quiet tone track and evenly spaced word timings for a script.
Used by doctor.py and for trying scenes before a real voice exists.

    tools/.venv/Scripts/python.exe -I tools/demo.py examples/demo work/demo
copies the example's scenes.json and script.txt into work/demo and writes voice.wav + voice.wav.words.json there.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from words import script_tokens  # noqa: E402


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    for f in ("scenes.json", "script.txt"):
        shutil.copy2(src / f, dst / f)
    toks = script_tokens((dst / "script.txt").read_text(encoding="utf-8"))
    t, words = 0.3, []
    for i, (tok, s) in enumerate(toks):
        d = 0.18 + 0.045 * len(re.sub(r"\W", "", tok))
        words.append(dict(word=tok, start=round(t, 3), end=round(t + d, 3), sentence=s))
        t += d + (0.35 if re.search(r"[.!?…;]$", tok) else 0.08 if tok.endswith(",") else 0.04)
    dur = round(t + 0.2, 3)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"sine=frequency=220:duration={dur}",
                    "-af", "volume=0.02", "-ar", "44100", str(dst / "voice.wav")], check=True)
    (dst / "voice.wav.words.json").write_text(json.dumps(dict(words=words, duration=dur), ensure_ascii=False, indent=1),
                                              encoding="utf-8")
    print(f"{dst}: {len(words)} words, {dur:.1f} s")


if __name__ == "__main__":
    main()
