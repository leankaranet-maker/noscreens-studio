# 3. The voice (faceless brand)

The faceless Shorts are voiced by **ElevenLabs** in a voice from **Eva's own ElevenLabs account**: her own cloned
voice (best: people trust a real voice) or a Greek voice she picks from the library. The voice id per brand is in
`studio.json`. Never a voice cloned from anyone else.

## Per Short

1. Save the approved script as `script.txt` (UTF-8, one paragraph).
2. **Three takes with different seeds** (the seed changes the melody far more than the settings do):
   ```
   tools/.venv/Scripts/python.exe -I tools/eleven_tts.py --text-file work/D/NN/script.txt --seed 1 --out work/D/NN/take1.mp3
   … --seed 2 --out …/take2.mp3   … --seed 3 --out …/take3.mp3
   ```
   Each writes `<take>.mp3.timing.json` (per-word times from ElevenLabs).
3. **Audit:**
   ```
   tools/.venv/Scripts/python.exe -I tools/take_audit.py --script work/D/NN/script.txt work/D/NN/take1.mp3 work/D/NN/take2.mp3 work/D/NN/take3.mp3 > work/D/NN/audit.json 2> work/D/NN/verdict.txt
   ```
   Whisper reads every take back. It rejects, per sentence:
   - a word that doesn't come back as written;
   - a sentence end that doesn't fall (the last word of a sentence of 4+ words stays above −2 semitones from the
     take's median: it sounds left hanging);
   - a content word 3+ semitones off the other takes' melody;
   - a content word rushed before a comma or full stop (under 0.7 of the takes' median length);
   - wrong stress on a content word of 4+ letters (e.g. «φωνή» said «φώνη»).
   Small pitch moves on short words («το», «θα») and stress flags on «ένα», «από» are measuring noise: ignore them.
4. **Splice the clean sentences into one voice:**
   ```
   tools/.venv/Scripts/python.exe -I tools/vo_splice.py --audit work/D/NN/audit.json --out work/D/NN/middle.wav
   ```
   It takes, per sentence, a take that passed, with as few joins as possible, only where both takes really pause.
   Then run `take_audit.py` once more on `middle.wav` (read-back and sentence ends). A 45 s voice is almost never
   clean end to end in one take: that's what the splice is for.
5. If every take fails one sentence: 3 more seeds. If a word is still wrong, change the spelling in the script
   (stress mark, or write it as it sounds) and add it to `studio.json` → `spelling`.

`middle.wav.words.json` is what `scenes.json` points to (`"words"`), and `middle.wav` is the `"audio"`.

## Settings

Start from `studio.json` (stability 0.65, similarity 0.85, style 0, speed 0.9). After her first batch, ask her to
listen to two takes and say «πιο αργά», «πιο ζωντανά», etc., then adjust the brand's settings in `studio.json` and
note it in `08-house-rules.md`. Stability under 0.4 tends to leave sentence endings unfinished.

## Fixing one line

If one sentence won't come out right, she can record it on her phone and it gets re-voiced in the brand's voice
(keeps her pace and emphasis):
`tools/.venv/Scripts/python.exe -I tools/eleven_tts.py --sts input/line.m4a --out work/D/NN/fix.mp3`
It can add a little noise in pauses and a click at a word start: listen to it before splicing it in by hand.

## Costs

ElevenLabs charges per character. Three takes of a 40 s script ≈ 3 × 450 characters. Tell her the monthly usage
once a week from the replies («cost» in each tool line), so she can pick the right plan.

## Loudness

Raw takes are quiet (≈ −30 LUFS). Don't fix it here: `ai_short.py final` masters every Short to −14 LUFS.
