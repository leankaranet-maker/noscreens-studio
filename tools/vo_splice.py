#!/usr/bin/env python3
"""Build one clean AI voice-over from several takes, sentence by sentence (guides/03-voice.md).

    tools/.venv/Scripts/python.exe -I tools/vo_splice.py --audit audit.json --out middle.wav [--plan s5:0-4,s42:5-8,s23:9-10]

Reads take_audit.py's JSON (same script, 3+ takes). For every sentence it knows which takes were rejected there.
Without --plan it picks, per sentence, a take that passed, with as few joins as possible (a «listen» note costs a
little). Joins sit at the quietest point between two sentences, with a 20 ms crossfade, so no word is cut.
Writes <out> (WAV 44.1 kHz mono) and <out>.words.json: every script word with start/end on the new timeline, its
sentence and its source take (for syncing graphics and captions).
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SR = 44100
XF = 0.02


def sentence_ids(script):
    sid, k = [], 0
    for _, p in re.findall(r"([\w%]+)([.,;!?…:]?)", script):
        sid.append(k)
        if p and p in ".!?…":
            k += 1
    return sid, k


def nearest(words, t):
    return min(range(len(words)), key=lambda j: abs((words[j] or {"t": -99})["t"] - t))


def quietest(x, a, b, win=0.03, silent=-45):
    """Cut point (s) and its level (dBFS) between a and b seconds: the middle of the longest stretch quieter than
    `silent`, so the cut never sits on the edge of a word; if there is none, the quietest `win`-second spot."""
    n, hop = int(win * SR), int(win * SR) // 3
    starts = list(range(max(0, int(a * SR)), max(int(a * SR) + 1, int(b * SR) - n), hop))
    db = [10 * np.log10(float(np.mean(x[i:i + n] ** 2)) + 1e-12) for i in starts]
    runs, cur = [], []
    for i, v in zip(starts, db):
        if v <= silent:
            cur.append((i, v))
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    if runs:
        r = max(runs, key=len)
        mid = r[len(r) // 2]
        return (mid[0] + n / 2) / SR, max(v for _, v in r)
    k = int(np.argmin(db))
    return (starts[k] + n / 2) / SR, db[k]


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--plan", help="take:first-last sentences, comma separated (take = file name without .mp3)")
    a = ap.parse_args()
    base = os.path.dirname(os.path.abspath(a.audit))
    d = json.load(open(a.audit, encoding="utf-8"))
    tok, script = d["tokens"], d["script"]
    sid, ns = sentence_ids(script)
    assert len(sid) == len(tok), "script and tokens disagree"
    takes = [f for f in d["files"] if f["stress"] is not None]          # text-to-speech takes only
    names = [os.path.splitext(f["file"])[0] for f in takes]
    bad = {n: set() for n in names}
    note = {n: [0] * ns for n in names}
    for f, n in zip(takes, names):
        for r in d["rejects"].get(f["file"], []):
            s = sid[nearest(f["words"], r["t"])]
            if r.get("listen"):
                note[n][s] += 1
            else:
                bad[n].add(s)

    # word times from ElevenLabs' own alignment (exact for the audio, but they run through pauses)
    timing = {n: json.load(open(os.path.join(base, n + ".mp3.timing.json"), encoding="utf-8"))["words"] for n in names}
    for n in names:
        assert len(timing[n]) == len(tok), f"{n}: {len(timing[n])} timed words vs {len(tok)} script words"
    audio = {n: decode(os.path.join(base, n + ".mp3")) for n in names}
    first = [sid.index(s) for s in range(ns)]
    lastw = [len(sid) - 1 - sid[::-1].index(s) for s in range(ns)]

    def bound(n, j):
        """Cut point after sentence j in take n: the quietest spot of the real audio near the boundary."""
        last, nxt = timing[n][lastw[j]], timing[n][first[j + 1]]
        return quietest(audio[n], max(last["start"] + 0.5 * (last["end"] - last["start"]), last["end"] - 0.35),
                        min(nxt["start"] + 0.3, nxt["start"] + 0.6 * (nxt["end"] - nxt["start"])))
    quiet = {n: [bound(n, j) for j in range(ns - 1)] for n in names}
    SILENT = -45                            # dBFS: a join point must be at least this quiet in both takes

    END_FALL, MARGIN = -2.0, 0.5            # take_audit.py's rule; a fall within 0.5 st of it is borderline
    for f, n in zip(takes, names):
        for j in range(ns):
            p = (f["words"][lastw[j]] or {}).get("pitch")
            if p is not None and END_FALL - MARGIN < p <= END_FALL and len([x for x in sid if x == j]) >= 4:
                note[n][j] += 5          # worth an extra join: a weak fall is audible, a join in a pause is not
    if a.plan:
        pick = [None] * ns
        for part in a.plan.split(","):
            n, rng = part.split(":")
            lo, hi = map(int, rng.split("-"))
            for s in range(lo, hi + 1):
                pick[s] = n
        assert None not in pick, "the plan leaves a sentence out"
    else:                                   # fewest joins, only where both takes pause; a «listen» note costs 0.3 (a borderline sentence end 1.5)
        INF = 1e9
        cost = [{n: (INF if 0 in bad[n] else 0.3 * note[n][0]) for n in names}]
        back = [{}]
        for s in range(1, ns):
            c, b = {}, {}
            for n in names:
                if s in bad[n]:
                    c[n] = INF
                    continue
                def sw(m):                  # a join costs 1, and 5 more where either take doesn't pause
                    return 0 if m == n else 1 + 5 * (quiet[m][s - 1][1] > SILENT or quiet[n][s - 1][1] > SILENT)
                prev = min(names, key=lambda m: cost[-1][m] + sw(m))
                c[n] = cost[-1][prev] + sw(prev) + 0.3 * note[n][s]
                b[n] = prev
            cost.append(c)
            back.append(b)
        last = min(names, key=lambda n: cost[-1][n])
        if cost[-1][last] >= INF:
            sys.exit("some sentence has no clean take: generate more seeds")
        pick = [last]
        for s in range(ns - 1, 0, -1):
            pick.append(back[s][pick[-1]])
        pick.reverse()
    for s in range(ns):
        if s in bad[pick[s]]:
            print(f"warning: sentence {s} taken from {pick[s]}, which was rejected there", file=sys.stderr)


    # segments: runs of sentences from one take, cut at the measured quiet points
    runs, s = [], 0
    while s < ns:
        e = s
        while e + 1 < ns and pick[e + 1] == pick[s]:
            e += 1
        runs.append((pick[s], s, e))
        s = e + 1
    out, words, t0 = np.zeros(0, np.float32), [], 0.0
    xf = int(XF * SR)
    for k, (n, s, e) in enumerate(runs):
        w = timing[n]
        start = 0.0 if k == 0 else quiet[n][s - 1][0]
        end = len(audio[n]) / SR if k == len(runs) - 1 else quiet[n][e][0]
        for j in ([s - 1] if k else []) + ([e] if k < len(runs) - 1 else []):
            if quiet[n][j][1] > SILENT:
                print(f"warning: {n} join after sentence {j} is only {quiet[n][j][1]:.0f} dBFS quiet", file=sys.stderr)
        seg = audio[n][int(start * SR):int(end * SR)].copy()
        if k and len(out) >= xf:            # 20 ms crossfade inside the pause
            ramp = np.linspace(0, 1, xf, dtype=np.float32)
            seg[:xf] = seg[:xf] * ramp + out[-xf:] * (1 - ramp)
            out = out[:-xf]
        offset = len(out) / SR - start
        for i in range(first[s], lastw[e] + 1):
            words.append(dict(word=tok[i], start=round(w[i]["start"] + offset, 3), end=round(w[i]["end"] + offset, 3),
                              sentence=sid[i], take=n))
        out = np.concatenate([out, seg])
        print(f"{n:8} sentences {s}-{e}: {start:6.2f}-{end:6.2f}s of the take → {len(out) / SR:6.2f}s", file=sys.stderr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", a.out],
                   input=out.tobytes(), check=True)
    json.dump(dict(plan=[dict(take=n, first=s, last=e) for n, s, e in runs], words=words, duration=len(out) / SR),
              open(a.out + ".words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"wrote {a.out} ({len(out) / SR:.2f} s, {len(runs) - 1} joins)", file=sys.stderr)


if __name__ == "__main__":
    main()
