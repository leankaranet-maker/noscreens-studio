#!/usr/bin/env python3
"""Download and prepare the sound effects (once, at setup). guides/04-graphics.md «Sound».

    tools/.venv/Scripts/python.exe -I tools/sfx.py

Recorded effects from Mixkit (free licence for use in videos; the files themselves are not shared in this repo).
Each one is trimmed so its attack (pops, ticks) or its peak minus 0.15 s (whooshes, swipes) sits at the start, cut to
a maximum length with a fade, levelled on its loudest 100 ms and written as video/public/sfx/<role>_<n>.wav.
"""
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT  # noqa: E402

CACHE = ROOT / "tools" / "sfx-src"
OUT = ROOT / "video" / "public" / "sfx"
SR = 48000
URL = "https://assets.mixkit.co/active_storage/sfx/{i}/{i}-preview.mp3"
# role: align, [(mixkit id, max length s)]
SET = {
    "pop": ("attack", [(2568, 0.25), (3124, 0.45), (2577, 0.5)]),
    "tick": ("attack", [(2857, 0.6), (2858, 0.7), (1382, 0.45)]),
    "coin": ("attack", [(1993, 0.9), (2003, 0.9)]),
    "stamp": ("attack", [(2299, 0.9), (2303, 1.2)]),
    "swipe": ("peak", [(2636, 0.8), (3120, 0.9)]),
    "whoosh": ("peak", [(2634, 1.1), (3114, 0.8), (2639, 1.0)]),
    "hit": ("attack", [(772, 1.1)]),
}
TARGET = -12.0   # dBFS RMS of the loudest 100 ms


def fetch(i):
    f = CACHE / f"{i}.mp3"
    if not f.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(URL.format(i=i), headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            f.write_bytes(r.read())
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def write_wav(path, y):
    pcm = (np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", str(path)],
                   input=pcm, check=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    bad = []
    for role, (align, items) in SET.items():
        for k, (i, maxlen) in enumerate(items, 1):
            try:
                x = fetch(i)
            except Exception as e:
                bad.append(f"{role}_{k} (mixkit {i}): {str(e)[:80]}")
                continue
            a = np.abs(x)
            if align == "attack":
                s = max(0, int(np.argmax(a > a.max() * 0.08)) - int(0.004 * SR))
            else:
                env = np.convolve(a, np.ones(960) / 960, "same")
                s = max(0, int(np.argmax(env)) - int(0.15 * SR))
            y = x[s:s + int(maxlen * SR)].copy()
            fade = min(len(y) // 3, int(0.12 * SR))
            y[-fade:] *= np.linspace(1, 0, fade) ** 2
            y[:48] *= np.linspace(0, 1, 48)
            w = int(0.1 * SR)
            rms = max(np.sqrt(np.mean(y[j:j + w] ** 2)) for j in range(0, max(1, len(y) - w), w // 4))
            y *= 10 ** (TARGET / 20) / max(rms, 1e-6)
            pk = np.abs(y).max()
            if pk > 10 ** (-1 / 20):
                y *= 10 ** (-1 / 20) / pk
            write_wav(OUT / f"{role}_{k}.wav", y)
            print(f"{role}_{k}: mixkit {i}, {len(y) / SR:.2f}s")
    if bad:
        print("could not get:\n  " + "\n  ".join(bad) + "\nThe Shorts still render; those sounds are skipped.", file=sys.stderr)


if __name__ == "__main__":
    main()
