#!/usr/bin/env python3
"""ElevenLabs text-to-speech in the brand's voice, with character timings (guides/03-voice.md).

    tools/.venv/Scripts/python.exe -I tools/eleven_tts.py --text-file work/NN/script.txt --seed 1 --out work/NN/take1.mp3
    tools/.venv/Scripts/python.exe -I tools/eleven_tts.py --sts my_line.m4a --out work/NN/fix.mp3   # re-voice a recording
    --brand avatar   uses that brand's voice from studio.json (default: noscreens)

Writes <out> (MP3 44.1 kHz, 192k on Creator tier and up, else 128k) and <out>.timing.json (characters with start/end seconds, plus words
derived from them). The key is read from tools/.elevenlabs_key (or the ELEVENLABS_API_KEY variable) and is never printed.
Voice and settings come from studio.json ("voice" per brand); command-line flags override them.
"""
import argparse, base64, json, os, sys, urllib.error, urllib.request

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = "eleven_multilingual_v2"
ROOT = os.path.dirname(HERE)


def studio():
    for name in ("studio.json", "studio.example.json"):
        f = os.path.join(ROOT, name)
        if os.path.exists(f):
            return json.load(open(f, encoding="utf-8"))
    return {}


def key():
    if os.environ.get("ELEVENLABS_API_KEY"):
        return os.environ["ELEVENLABS_API_KEY"].strip()
    f = os.path.join(HERE, ".elevenlabs_key")
    if not os.path.exists(f):
        sys.exit("No ElevenLabs key: save it in tools/.elevenlabs_key (SETUP.md step 6)")
    with open(f, encoding="utf-8") as fh:
        return fh.read().strip()


def words_from_alignment(al):
    chars, starts, ends = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    words, cur, s = [], "", None
    for c, a, b in zip(chars, starts, ends):
        if c.isspace():
            if cur:
                words.append({"word": cur, "start": round(s, 3), "end": round(prev_end, 3)})
            cur, s = "", None
            continue
        if s is None:
            s = a
        cur += c
        prev_end = b
    if cur:
        words.append({"word": cur, "start": round(s, 3), "end": round(prev_end, 3)})
    return words


def sts(a):
    """Speech-to-speech: your recording, re-voiced in the cloned voice (keeps your pace and emphasis)."""
    boundary = "----elevenlabs" + os.urandom(8).hex()
    settings = json.dumps({"stability": a.stability, "similarity_boost": a.similarity, "style": a.style,
                           "use_speaker_boost": True})
    fields = {"model_id": "eleven_multilingual_sts_v2", "voice_settings": settings,
              "remove_background_noise": "true" if a.denoise else "false"}
    if a.seed is not None:
        fields["seed"] = str(a.seed)
    parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
             for k, v in fields.items()]
    audio = open(a.sts, "rb").read()
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="audio"; filename="{os.path.basename(a.sts)}"\r\n'
                 f'Content-Type: application/octet-stream\r\n\r\n'.encode() + audio + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    url = f"https://api.elevenlabs.io/v1/speech-to-speech/{a.voice}?output_format=mp3_44100_128"
    req = urllib.request.Request(url, data=b"".join(parts), method="POST",
                                 headers={"xi-api-key": key(), "Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:600]}")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, "wb").write(data)
    print(f"wrote {a.out} (speech-to-speech from {a.sts})")


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--text")
    g.add_argument("--text-file")
    g.add_argument("--sts", help="a recording of you to re-voice (speech-to-speech) instead of text")
    ap.add_argument("--denoise", action="store_true", help="speech-to-speech: remove background noise first")
    ap.add_argument("--out", required=True)
    ap.add_argument("--brand", default="noscreens")
    ap.add_argument("--voice")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--stability", type=float)
    ap.add_argument("--similarity", type=float)
    ap.add_argument("--style", type=float)
    ap.add_argument("--speed", type=float)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--previous-text", help="text said just before (context for the delivery; not spoken)")
    ap.add_argument("--next-text", help="text said just after (context for the delivery; not spoken)")
    a = ap.parse_args()
    v = (studio().get("brands", {}).get(a.brand, {}) or {}).get("voice", {})
    a.voice = a.voice or v.get("id")
    if not a.voice or a.voice.startswith("<"):
        sys.exit(f"No voice id for brand «{a.brand}»: set brands.{a.brand}.voice.id in studio.json (guides/03-voice.md)")
    for k, dflt in (("stability", 0.65), ("similarity", 0.85), ("style", 0.0), ("speed", 0.9)):
        if getattr(a, k) is None:
            setattr(a, k, v.get(k, dflt))
    if a.sts:
        return sts(a)

    text =a.text if a.text is not None else open(a.text_file, encoding="utf-8").read().strip()
    body = {
        "text": text,
        "model_id": a.model,
        "language_code": "el",
        "voice_settings": {"stability": a.stability, "similarity_boost": a.similarity,
                           "style": a.style, "use_speaker_boost": True, "speed": a.speed},
    }
    if a.seed is not None:
        body["seed"] = a.seed
    if a.previous_text:
        body["previous_text"] = a.previous_text
    if a.next_text:
        body["next_text"] = a.next_text
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{a.voice}/with-timestamps?output_format=mp3_44100_192"
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": key(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            res = json.load(r)
            cost = r.headers.get("character-cost") or r.headers.get("x-character-count")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:600]
        if "output_format" in detail:      # 192k needs the Creator tier: fall back to 128k
            req.full_url = url.replace("mp3_44100_192", "mp3_44100_128")
            with urllib.request.urlopen(req, timeout=300) as r:
                res = json.load(r)
                cost = r.headers.get("character-cost")
        else:
            sys.exit(f"ElevenLabs HTTP {e.code}: {detail}")

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "wb") as f:
        f.write(base64.b64decode(res["audio_base64"]))
    al = res.get("normalized_alignment") or res.get("alignment") or {}
    timing = {"voice": a.voice, "model": a.model, "text": text, "words": words_from_alignment(al) if al else [],
              "alignment": al}
    with open(a.out + ".timing.json", "w", encoding="utf-8") as f:
        json.dump(timing, f, ensure_ascii=False, indent=1)
    print(f"wrote {a.out} ({len(text)} chars, cost {cost or '?'}), {len(timing['words'])} timed words")


if __name__ == "__main__":
    main()
