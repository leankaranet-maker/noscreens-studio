#!/usr/bin/env python3
"""Word timings for a clip that already has its voice (the avatar video, or any recording), in the format
ai_short.py reads (the same as vo_splice.py's <wav>.words.json). guides/05-avatar.md.

    tools/.venv/Scripts/python.exe -I tools/words.py work/NN/avatar.mp4 --script work/NN/script.txt

Whisper large-v3 (faster-whisper) gives the times. With --script, the words and sentences come from the script you
gave the avatar tool, and Whisper's words are matched to it, so spelling and sentence numbers are exactly yours;
words Whisper heard differently are listed, and words it missed get times between their neighbours.
Writes <clip>.words.json: {"words": [{word, start, end, sentence}], "duration": seconds}.
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def strip(w):
    w = unicodedata.normalize("NFD", w.lower())
    return "".join(c for c in w if c.isalnum() and unicodedata.category(c) != "Mn")


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def whisper(path):
    cache = Path(str(path) + ".whisper.json")
    if not cache.exists():
        from faster_whisper import WhisperModel
        m = None
        try:
            import ctranslate2
            if ctranslate2.get_cuda_device_count() > 0:
                m = WhisperModel("large-v3", device="cuda", compute_type="float16")
        except Exception:
            m = None
        m = m or WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
        segs, _ = m.transcribe(str(path), language="el", word_timestamps=True, condition_on_previous_text=False, beam_size=5)
        ws = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for sg in segs for w in (sg.words or [])]
        cache.write_text(json.dumps(ws, ensure_ascii=False), encoding="utf-8")
    return json.loads(cache.read_text(encoding="utf-8"))


def script_tokens(text):
    """[(word as written incl. trailing punctuation, sentence)]: a sentence ends at . ! ? …"""
    out, k = [], 0
    for tok in text.split():
        if not strip(tok):
            continue
        out.append((tok, k))
        if re.search(r"[.!?…;]$", tok):
            k += 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--script")
    a = ap.parse_args()
    clip = Path(a.clip)
    heard = whisper(clip)
    if a.script:
        toks = script_tokens(Path(a.script).read_text(encoding="utf-8"))
        A, B = [strip(t) for t, _ in toks], [strip(h["w"]) for h in heard]
        t_of = [None] * len(toks)
        sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
                for i, j in zip(range(i1, i2), range(j1, j2)):
                    t_of[i] = (heard[j]["s"], heard[j]["e"])
                    if tag == "replace":
                        print(f"heard «{heard[j]['w']}» for «{toks[i][0]}» at {heard[j]['s']:.2f}s", file=sys.stderr)
            elif tag in ("delete", "replace"):
                print(f"not heard: «{' '.join(t for t, _ in toks[i1:i2])}»", file=sys.stderr)
        # fill gaps between known neighbours, evenly
        i = 0
        while i < len(toks):
            if t_of[i] is None:
                j = i
                while j < len(toks) and t_of[j] is None:
                    j += 1
                lo = t_of[i - 1][1] if i else 0.0
                hi = t_of[j][0] if j < len(toks) else (heard[-1]["e"] if heard else lo + 0.5)
                step = (hi - lo) / (j - i + 1)
                for n in range(i, j):
                    t_of[n] = (round(lo + step * (n - i + 0.5), 3), round(lo + step * (n - i + 1), 3))
                i = j
            i += 1
        words = [dict(word=tok, start=t_of[i][0], end=t_of[i][1], sentence=s) for i, (tok, s) in enumerate(toks)]
    else:
        words, k = [], 0
        for h in heard:
            words.append(dict(word=h["w"], start=h["s"], end=h["e"], sentence=k))
            if re.search(r"[.!?…;]$", h["w"]):
                k += 1
    out = Path(str(clip) + ".words.json")
    out.write_text(json.dumps(dict(words=words, duration=duration(clip)), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {out}: {len(words)} words, {words[-1]['sentence'] + 1 if words else 0} sentences", file=sys.stderr)


if __name__ == "__main__":
    main()
