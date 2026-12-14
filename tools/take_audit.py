#!/usr/bin/env python3
"""Audit AI voice takes against the script, the user's reference recording and each other (guides/03-voice.md).

    tools/.venv/Scripts/python.exe -I tools/take_audit.py --script script.txt TAKE1.mp3 TAKE2.mp3 TAKE3.mp3 [--ref mine.m4a] > report.json 2> verdict.txt

For every file (reference included):
  - Whisper large-v3 words with confidence (cached as <file>.whisper.json);
  - word diff against the script (dropped, added or changed words) and low-confidence words;
  - per script word: duration, pitch (semitones from the file's median), loudness (dB from the file's median),
    the pause after it;
  - Greek stress check (takes with ElevenLabs character timings only): is the accented vowel the loudest
    or longest vowel of the word;
  - artefacts: clipped samples, clicks, dropouts inside words.
Then: a pairwise matrix of how alike any two files are in per-word pitch and duration, and per-word outliers.
"""
import argparse, difflib, json, os, re, subprocess, sys, unicodedata
import numpy as np

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SR = 16000
HOP = 0.01
MODEL = "large-v3"   # faster-whisper; the same model shorts-kit downloads (shared Hugging Face cache)
_WHISPER = None


def _model():
    global _WHISPER
    if _WHISPER is None:
        from faster_whisper import WhisperModel
        try:
            import ctranslate2
            if ctranslate2.get_cuda_device_count() > 0:
                _WHISPER = WhisperModel(MODEL, device="cuda", compute_type="float16")
        except Exception:
            _WHISPER = None
        if _WHISPER is None:
            _WHISPER = WhisperModel(MODEL, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
    return _WHISPER


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def strip(w):
    w = unicodedata.normalize("NFD", w.lower())
    return "".join(c for c in w if c.isalnum())


def tokens(text):
    return [t for t in re.findall(r"[\w%]+", text)]


def whisper(path):
    cache = path + ".whisper.json"
    if not os.path.exists(cache):
        segs, _ = _model().transcribe(path, language="el", word_timestamps=True, condition_on_previous_text=False,
                                      beam_size=5)
        r = {"segments": [{"words": [{"word": w.word, "start": w.start, "end": w.end, "probability": w.probability}
                                     for w in (sg.words or [])]} for sg in segs]}
        json.dump(r, open(cache, "w", encoding="utf-8"), ensure_ascii=False)
    d = json.load(open(cache, encoding="utf-8"))
    return [dict(w=w["word"].strip(), s=w["start"], e=w["end"], p=w.get("probability", 1.0))
            for seg in d["segments"] for w in seg["words"]]


def frames(x):
    n, h = int(0.04 * SR), int(HOP * SR)
    lo, hi = int(SR / 300), int(SR / 70)
    f0, db = [], []
    for i in range(0, len(x) - n, h):
        fr = x[i:i + n] - x[i:i + n].mean()
        e = np.sqrt((fr ** 2).mean())
        db.append(20 * np.log10(e + 1e-9))
        if e < 0.01:
            f0.append(np.nan); continue
        ac = np.correlate(fr, fr, "full")[n - 1:]
        ac /= ac[0] + 1e-9
        k = int(np.argmax(ac[lo:hi]))
        f0.append(SR / (lo + k) if ac[lo + k] > 0.45 else np.nan)
    f0 = np.array(f0)
    med = np.nanmedian(f0)                         # fold octave errors back towards the speaker's median
    f0 = np.where(f0 > 1.7 * med, f0 / 2, f0)
    f0 = np.where(f0 < 0.6 * med, f0 * 2, f0)
    return f0, np.array(db)


def span(arr, s, e):
    return arr[int(s / HOP):max(int(e / HOP), int(s / HOP) + 1)]


VOW = set("αεηιουωάέήίόύώϊϋΐΰ")
ACC = set("άέήίόύώΐΰ")


def stress_check(path, script_words):
    tj = path + ".timing.json"
    if not os.path.exists(tj):
        return None
    al = json.load(open(tj))["alignment"]
    chars, cs, ce = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    x = load(path)
    f0, _ = frames(x)
    out, i, n = [], 0, len(chars)
    while i < n:
        if chars[i].isspace():
            i += 1; continue
        j = i
        while j < n and not chars[j].isspace():
            j += 1
        word = "".join(chars[i:j])
        groups, k = [], i
        while k < j:                               # vowel groups = syllable nuclei (rough: diphthongs merged)
            if chars[k].lower() in VOW:
                m = k
                while m < j and chars[m].lower() in VOW:
                    m += 1
                groups.append((k, m))
                k = m
            else:
                k += 1
        acc = [g for g, (a, b) in enumerate(groups) if any(chars[q].lower() in ACC for q in range(a, b))]
        if len(groups) >= 2 and acc:
            stats = []                                 # (dB, duration, pitch Hz) per vowel group
            for a, b in groups:
                seg = x[int(cs[a] * SR):max(int(ce[b - 1] * SR), int(cs[a] * SR) + 160)]
                p = span(f0, cs[a], ce[b - 1]); p = p[~np.isnan(p)]
                stats.append((20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9), ce[b - 1] - cs[a],
                              float(np.median(p)) if len(p) else np.nan))
            st = acc[0]
            best = lambda k: max(range(len(stats)), key=lambda g: -1e9 if np.isnan(stats[g][k]) else stats[g][k])
            loud, longest, high = best(0), best(1), best(2)
            # Greek stress shows as pitch, length and loudness: flag only when all three point elsewhere
            if st not in (loud, longest, high):
                out.append(dict(word=word, t=round(cs[i], 2), stressed=st + 1, loudest=loud + 1, longest=longest + 1,
                                highest=high + 1))
        i = j
    return out


def analyse(path, script_tok, is_ref=False):
    ws = whisper(path)
    x = load(path)
    f0, db = frames(x)
    voiced = f0[~np.isnan(f0)]
    med_f0, med_db = np.median(voiced), np.median(db[db > -45])
    st = [strip(t) for t in script_tok]
    wt = [strip(w["w"]) for w in ws]
    sm = difflib.SequenceMatcher(a=st, b=wt, autojunk=False)
    per = [None] * len(st)
    diffs = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for a, b in zip(range(i1, i2), range(j1, j2)):
                per[a] = ws[b]
        elif tag == "replace" and i2 - i1 == j2 - j1 and all(
                difflib.SequenceMatcher(a=st[a], b=wt[b]).ratio() >= 0.6 for a, b in zip(range(i1, i2), range(j1, j2))):
            for a, b in zip(range(i1, i2), range(j1, j2)):   # spelling only (έστησα/έστεισα): same word
                per[a] = ws[b]
        else:
            diffs.append(dict(kind=tag, script=" ".join(script_tok[i1:i2]), heard=" ".join(w["w"] for w in ws[j1:j2]),
                              t=round(ws[j1]["s"], 2) if j1 < len(ws) else None))
    rows = []
    for i, w in enumerate(per):
        if w is None:
            rows.append(None); continue
        p = span(f0, w["s"], w["e"]); p = p[~np.isnan(p)]
        e = span(db, w["s"], w["e"])
        nxt = next((per[k] for k in range(i + 1, len(per)) if per[k]), None)
        rows.append(dict(t=round(w["s"], 2), dur=round(w["e"] - w["s"], 3),
                         pitch=round(float(12 * np.log2(np.median(p) / med_f0)), 2) if len(p) else None,
                         loud=round(float(np.percentile(e, 90) - med_db), 1) if len(e) else None,
                         pause=round(nxt["s"] - w["e"], 2) if nxt else None, conf=round(w["p"], 2)))
    # dropouts: > 80 ms near-silence inside a word
    drops = []
    for i, w in enumerate(per):
        if not w:
            continue
        e = span(db, w["s"] + 0.03, w["e"] - 0.03)
        run = best = 0
        for v in e:
            run = run + 1 if v < med_db - 30 else 0
            best = max(best, run)
        if best * HOP >= 0.08:
            drops.append(dict(word=script_tok[i], t=round(w["s"], 2), gap=round(best * HOP, 2)))
    clip = int((np.abs(x) > 0.985).sum())
    clicks = int((np.abs(np.diff(x)) > 0.35).sum())
    return dict(file=os.path.basename(path), duration=round(len(x) / SR, 2), heard=" ".join(w["w"] for w in ws),
                diffs=diffs, low_conf=[dict(word=w["w"], t=round(w["s"], 2), p=round(w["p"], 2)) for w in ws if w["p"] < 0.5],
                words=rows, dropouts=drops, clipped=clip, clicks=clicks,
                stress=None if is_ref else stress_check(path, script_tok), f0_median=round(float(med_f0), 1))


# Rules from your ear test of 2026-12-06 (work/ai-voice-test/TAKES.md, «Your marks»). They need no recording of you:
# each take is measured against its own median pitch and against the other takes. What you heard as wrong rejects
# a take; what you heard as natural (small pitch moves on short function words, «ένα»/«από» stress flags,
# speech-to-speech hiss) is ignored.
FUNCTION = set("ο η το τη οι τα τον την των του της τους τις ενα μια ενας και να θα σου μου με σε για απο που πως "
               "ως αν δεν μη μην στο στη στην στα στον στις στους αυτο".split())
FUNCTION = {strip(w) for w in FUNCTION}
END_FALL = -2.0         # semitones from the take's median: the last word of a sentence must end below this,
                        # or it sounds left hanging (spots 1, 2, 7; you yourself end at -3.4 to -5.7)
MIN_SENTENCE = 4        # ...only in sentences of this many words or more, ending on a Greek word
MELODY = 3.0            # semitones from the takes' median on a content word: sounds wrong (spots 3, 4)
RUSHED = 0.7            # content word shorter than this share of the takes' median: rushed. Rejects only before a
                        # comma or full stop, where you'd slow down (spot 9, «AI, από»); mid-phrase it's a «listen» note
MIN_TAKES = 3           # the melody and rushed checks need at least this many takes


def phrase_ends(script):
    return [p != "" for _, p in re.findall(r"([\w%]+)([.,;!?…]?)", script)]


def sentence_ends(script):
    """For every script word: True if it ends a sentence long enough for the fall rule."""
    words = re.findall(r"([\w%]+)([.,;!?…]?)", script)
    out, n = [], 0
    for w, p in words:
        n += 1
        out.append(p != "" and p in ".!…" and n >= MIN_SENTENCE and not re.search(r"[a-z0-9%]", w.lower()))
        if p != "" and p in ".!?…;":
            n = 0
    return out


def verdict(takes, tok, script):
    ends, pends = sentence_ends(script), phrase_ends(script)
    tts = [f for f in takes if f["stress"] is not None]   # speech-to-speech takes copy your own melody and timing:
    med = {}                                               # they stay out of the median and the melody/rushed checks
    for i in range(len(tok)):
        for k in ("pitch", "dur"):
            v = [f["words"][i][k] for f in tts if f["words"][i] and f["words"][i][k] is not None]
            med[i, k] = float(np.median(v)) if len(v) >= MIN_TAKES else None
    out = {}
    for f in takes:
        rej = []
        for i, w in enumerate(tok):
            r = f["words"][i]
            if not r:
                continue
            content = strip(w) not in FUNCTION
            if ends[i] and r["pitch"] is not None and r["pitch"] > END_FALL:
                rej.append(dict(t=r["t"], word=w, rule="sentence end doesn't fall (sounds left hanging)",
                                take=r["pitch"]))
            elif content and f in tts and r["pitch"] is not None and med[i, "pitch"] is not None \
                    and abs(r["pitch"] - med[i, "pitch"]) >= MELODY and not ends[i]:   # a sentence end that falls
                                                                                       # further than the others is fine
                rej.append(dict(t=r["t"], word=w, rule="melody differs from the other takes", take=r["pitch"],
                                takes_median=round(med[i, "pitch"], 2)))
            if content and f in tts and med[i, "dur"] is not None and r["dur"] < RUSHED * med[i, "dur"]:
                rej.append(dict(t=r["t"], word=w, rule="rushed" if pends[i] else "a bit quick (listen)",
                                take=r["dur"], takes_median=round(med[i, "dur"], 3), listen=not pends[i]))
        for s in f["stress"] or []:
            if len(strip(s["word"])) >= 4 and strip(s["word"]) not in FUNCTION:
                rej.append(dict(t=s["t"], word=s["word"], rule="stress on the wrong syllable (confirm by ear)"))
        out[f["file"]] = rej
    return out


def corr(a, b):
    m = [(x, y) for x, y in zip(a, b) if x is not None and y is not None]
    if len(m) < 5:
        return None
    m = np.array(m, float)
    return round(float(np.corrcoef(m.T)[0, 1]), 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--ref", help="optional: a recording of you saying the same script, for comparison only")
    ap.add_argument("takes", nargs="+")
    a = ap.parse_args()
    script = open(a.script, encoding="utf-8").read().strip()
    tok = tokens(script)
    files = ([analyse(a.ref, tok, True)] if a.ref else []) + [analyse(t, tok) for t in a.takes]
    nref = 1 if a.ref else 0
    names = [f["file"] for f in files]
    get = lambda f, k: [r[k] if r else None for r in f["words"]]
    pitch_m = [[corr(get(f, "pitch"), get(g, "pitch")) for g in files] for f in files]
    dur_m = [[corr(get(f, "dur"), get(g, "dur")) for g in files] for f in files]
    # per-word outliers against the other takes (reference excluded from the norm)
    outl = []
    tk = files[nref:]
    for i, w in enumerate(tok):
        for key, thr in (("dur", 2.5), ("pitch", 2.5), ("pause", 2.5)):
            vals = [f["words"][i][key] if f["words"][i] else None for f in tk]
            v = np.array([q for q in vals if q is not None], float)
            if len(v) < 4:
                continue
            med, mad = np.median(v), np.median(np.abs(v - np.median(v))) * 1.4826 + 1e-3
            floor = {"dur": 0.05, "pitch": 1.0, "pause": 0.08}[key]
            for f, q in zip(tk, vals):
                if q is not None and abs(q - med) / max(mad, floor) > thr:
                    ref = files[0]["words"][i][key] if nref and files[0]["words"][i] else None
                    outl.append(dict(file=f["file"], word=w, idx=i, what=key, value=q, takes_median=round(float(med), 3),
                                     you=ref))
    pauses = {}
    for f in files:
        pauses[f["file"]] = [tok[i] for i, r in enumerate(f["words"]) if r and r["pause"] is not None and r["pause"] >= 0.15]
    rejects = verdict(tk, tok, script)
    if len(tk) < MIN_TAKES:
        print(f"note: only {len(tk)} take(s); the melody and rushed checks need {MIN_TAKES}", file=sys.stderr)
    for n, r in rejects.items():   # human summary on stderr, JSON on stdout
        bad = [x for x in r if not x.get("listen")]
        print(f"{n:16} {'REJECT' if bad else 'PASS'}" + "".join(f"\n    {x['t']:6.2f}s  {x['word']}: {x['rule']}" for x in r),
              file=sys.stderr)
    json.dump(dict(script=script, tokens=tok, files=files, names=names, pitch_matrix=pitch_m, dur_matrix=dur_m,
                   outliers=outl, pauses_after=pauses, rejects=rejects), sys.stdout, ensure_ascii=False, indent=1,
              default=lambda o: o.item() if hasattr(o, "item") else str(o))


if __name__ == "__main__":
    main()
