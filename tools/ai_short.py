#!/usr/bin/env python3
"""One Short from a scene list synced to the voice's word timings (guides/04 and 05).

    tools/.venv/Scripts/python.exe -I tools/ai_short.py work/NN props              # write work/NN/props.json
    tools/.venv/Scripts/python.exe -I tools/ai_short.py work/NN stills 30 120 …    # props + bundle + stills (frames)
    tools/.venv/Scripts/python.exe -I tools/ai_short.py work/NN preview            # 720p → work/NN/preview.mp4
    tools/.venv/Scripts/python.exe -I tools/ai_short.py work/NN final              # 1080p, −14 LUFS, one file per CTA version → out/<batch>/

The spec is <dir>/scenes.json:
  brand     "noscreens" | "avatar" (palette in video/src/brand.ts)
  words     word timings: vo_splice.py's <wav>.words.json, or words.py's for an avatar clip
  audio     the voice file (the ElevenLabs middle, or the avatar clip itself)
  video     (avatar brand) the avatar clip, shown during «aroll» scenes
  offset    seconds before the voice starts (0 unless something comes first)
  tail      seconds after the last word (default 0.5)
  versions  {"bio": {...}, "comment": {...}}: data overrides for the «cta» scene per version (default: bio only)
  scenes    [{kind, sentences: [first, last], enter: cut|zoom|slide, titles: [{white, gold, sentence?, goldAt?}],
              cues: {name: "word" | "word@2"}, data: {...}, pill: {breaks: [...]}, sfx: [[cue, "pop_1"]]}]
Media are placed in <dir>/pub, the bundle's public folder.
"""
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FPS, NPX, ROOT, VIDEO, browser_args, bundle_dir, place, run, studio


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^\w%]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def envelope(path, bars=56):
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    e = np.array([np.sqrt(np.mean(c ** 2)) for c in np.array_split(x, bars)])
    e = np.sqrt(e / (e.max() + 1e-9))
    return [round(float(v), 3) for v in e]


def build(d, version=None):
    spec = json.loads((d / "scenes.json").read_text(encoding="utf-8"))
    W = json.loads((d / spec["words"]).read_text(encoding="utf-8"))
    words, dur = W["words"], W["duration"]
    off = spec.get("offset", 0.0)
    pub = d / "pub"
    sent = {}
    for i, w in enumerate(words):
        sent.setdefault(w["sentence"], []).append(i)
    s_start = {k: words[v[0]]["start"] for k, v in sent.items()}
    vdata = (spec.get("versions") or {}).get(version or "", {})
    scenes = []
    for k, sc in enumerate(spec["scenes"]):
        a, b = sc["sentences"]
        for x in (a, b):
            if x not in sent:
                sys.exit(f"scene {k} ({sc['kind']}): sentence {x} doesn't exist (0-{max(sent)})")
        frm = off + (0.0 if k == 0 else s_start[a] - 0.12)
        idx = [i for s in range(a, b + 1) for i in sent[s]]

        def cue(ref, idx=idx, name=sc["kind"]):
            word, n = (ref.split("@") + ["1"])[:2]
            hits = [i for i in idx if norm(words[i]["word"]) == norm(word)]
            if len(hits) < int(n):
                sys.exit(f"{name}: «{ref}» is not said in sentences {a}-{b}")
            return round(off + words[hits[int(n) - 1]]["start"], 3)
        cues = {n: cue(r) for n, r in sc.get("cues", {}).items()}
        titles = []
        for ti, tt in enumerate(sc.get("titles", [])):
            # after a hard cut the title is already half revealed on the first frame (never an empty frame)
            at = (frm - 0.15 if sc.get("enter", "cut") == "cut" and k else frm + 0.05) if ti == 0 \
                else off + s_start[tt["sentence"]] - 0.1
            t2 = dict(white=tt["white"], at=round(at, 3))
            for key in ("gold", "style", "size"):
                if key in tt:
                    t2[key] = tt[key]
            if "goldAt" in tt:
                t2["goldAt"] = cue(tt["goldAt"])
            titles.append(t2)
        data = dict(sc.get("data", {}))
        if sc["kind"] == "cta":
            data.update(vdata)
        if "pill" in sc:   # karaoke pill: the scene's spoken words, phrase breaks after the listed words
            brk = [norm(x) for x in sc["pill"].get("breaks", [])]
            data["words"] = [dict(w=words[i]["word"], s=round(off + words[i]["start"], 3), e=round(off + words[i]["end"], 3),
                                  brk=norm(words[i]["word"]) in brk or bool(re.search(r"[,.;!?…:]$", words[i]["word"])))
                             for i in idx]
        scenes.append(dict(kind=sc["kind"], from_=frm, enter=sc.get("enter", "cut"), titles=titles, cues=cues,
                           data=data, sfx=sc.get("sfx", [])))
    end = off + dur + spec.get("tail", 0.5)
    for k, sc in enumerate(scenes):
        sc["to"] = scenes[k + 1]["from_"] if k + 1 < len(scenes) else end
        sc["exit"] = scenes[k + 1]["enter"] if k + 1 < len(scenes) else "cut"
        for ti, tt in enumerate(sc["titles"]):
            tt["until"] = sc["titles"][ti + 1]["at"] if ti + 1 < len(sc["titles"]) else sc["to"]
    # sound: every SFX has a visible cause. Whoosh only on zoom entries; cue sounds only where the spec lists them
    # (8-10 per 50 s at most), quiet under the voice.
    sfx_dir = VIDEO / "public" / "sfx"
    sfx, n = [], 0
    for sc in scenes:
        if sc["enter"] == "zoom" and sc["from_"] > off:
            f = sfx_dir / f"whoosh_{n % 3 + 1}.wav"
            if f.exists():
                place(f, pub / "sfx" / f.name)
                sfx.append(dict(src=f"sfx/{f.name}", at=round(sc["from_"] - 0.12, 3), volume=0.11))
            n += 1
        for c, name in sc["sfx"]:
            f = sfx_dir / f"{name}.wav"
            if not f.exists():
                print(f"warning: sound {name} missing (tools/sfx.py), skipped", file=sys.stderr)
                continue
            place(f, pub / "sfx" / f.name)
            sfx.append(dict(src=f"sfx/{f.name}", at=round(sc["cues"][c] + 1 / FPS, 3), volume=0.14))
    place(d / spec["audio"], pub / "vo" / Path(spec["audio"]).name)
    audio = [dict(src="vo/" + Path(spec["audio"]).name, at=off)]
    video = []
    if spec.get("video"):
        place(d / spec["video"], pub / "av" / Path(spec["video"]).name)
        video = [dict(src="av/" + Path(spec["video"]).name, at=off)]
    if any(sc["kind"] == "aroll" for sc in scenes) and not video:
        sys.exit("«aroll» scenes need \"video\": the avatar clip")
    waves = {k: envelope(d / v) for k, v in spec.get("waves", {}).items()}
    out = []
    for sc in scenes:
        sc["from"] = round(sc.pop("from_"), 3)
        sc["to"] = round(sc["to"], 3)
        sc.pop("sfx")
        out.append(sc)
    tl = dict(fps=FPS, durationInFrames=int(round(end * FPS)), brand=spec.get("brand", "noscreens"), audio=audio,
              video=video, scenes=out, waves=waves, sfx=sfx)
    name = f"props-{version}.json" if version else "props.json"
    (d / name).write_text(json.dumps({"tl": tl}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{name}: {len(out)} scenes, {len(sfx)} sfx, {end:.2f} s", file=sys.stderr)
    return d / name


def bundle(d):
    out = bundle_dir()
    shutil.rmtree(out, ignore_errors=True)
    run([NPX, "remotion", "bundle", "src/index.tsx", f"--public-dir={d / 'pub'}", f"--out-dir={out}"], cwd=VIDEO, quiet=True)
    if not (out / "index.html").exists():
        sys.exit("bundle failed")
    return out


def stills(d, props, frames):
    st = d / "stills"
    st.mkdir(exist_ok=True)
    b = bundle(d)
    for f in frames:
        run([NPX, "remotion", "still", b, "FlShort", st / f"f{f:05d}.png", f"--props={props}", f"--frame={f}",
             "--log=error", *browser_args()], cwd=VIDEO, quiet=True)
    print(st)


def render(d, props, out, scale=1.0, crf=18):
    b = bundle(d)
    run([NPX, "remotion", "render", b, "FlShort", out, f"--props={props}", f"--scale={scale}", f"--crf={crf}",
         "--color-space=bt709", "--log=error", *browser_args()], cwd=VIDEO, quiet=True)


def master(src, dst):
    """Two-pass loudnorm to −14 LUFS, true peak ≤ −1 dBTP; video copied."""
    import subprocess
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = json.loads(r.stderr[r.stderr.rfind("{"):])
    af = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-c:v", "copy", "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", dst], quiet=True)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    d = Path(sys.argv[1]).resolve()
    step = sys.argv[2] if len(sys.argv) > 2 else "props"
    spec = json.loads((d / "scenes.json").read_text(encoding="utf-8"))
    if step == "props":
        build(d)
    elif step == "stills":
        stills(d, build(d), [int(x) for x in sys.argv[3:]] or [0])
    elif step == "preview":
        render(d, build(d), d / "preview.mp4", scale=2 / 3, crf=20)
        print(d / "preview.mp4")
    elif step == "final":
        outdir = ROOT / "out" / d.parent.name      # out/<batch>/, the batch folder's name (a date)
        outdir.mkdir(parents=True, exist_ok=True)
        slug = spec.get("slug", d.name)
        for v in (spec.get("versions") or {"bio": {}}):
            props = build(d, v)
            raw = d / f"render-{v}.mp4"
            render(d, props, raw)
            dst = outdir / f"{slug}-{v}.mp4"
            master(raw, dst)
            print(dst)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
