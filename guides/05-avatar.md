# 5. The avatar brand

The avatar is an **AI character based on Eva** (her face and voice, made with her consent in the avatar tool named
in `studio.json`), presented honestly: the profile bio and some videos say it is the AI version of Eva, with her
story and her method.

## Shape of an avatar Short

Same graphics system as the faceless brand, with the avatar on screen at the start, sometimes in the middle, and at
the end. **About 20 s of avatar per 60 s**; the rest is full-screen graphics over the avatar's voice.

| Part | Scene | On screen |
| --- | --- | --- |
| Hook | `aroll` with `kicker` + `big` | the avatar, hook words over the chest (never on the face), readable on frame 0 |
| Body | `statement`, `three`, `compare`, … | graphics, the avatar's voice continues |
| Bridge (optional) | `aroll` with `pill` | the avatar for one sentence, karaoke pill |
| CTA | `aroll` with `pill`, or `cta` | the avatar says the CTA, or the accent pill |

## Steps

1. **Script** (guide 02), approved at checkpoint A.
2. **She makes the clip** in the avatar tool: the whole script in one go, **9:16, 1080×1920**, the same avatar look,
   background and framing for the whole batch, plain background (graphics cover the middle). She downloads the MP4
   into `input/` and tells you the name. Give her the script ready to paste, one Short per message.
3. Copy it to `work/<date>/<NN-slug>/avatar.mp4` (never move or change the file in `input/`).
4. **Timings:**
   ```
   tools/.venv/Scripts/python.exe -I tools/words.py work/D/NN/avatar.mp4 --script work/D/NN/script.txt
   ```
   It lists words the avatar said differently from the script. If one matters (a wrong word, a skipped line),
   she regenerates the clip; otherwise carry on.
5. **scenes.json:** `"words": "avatar.mp4.words.json"`, `"audio": "avatar.mp4"`, `"video": "avatar.mp4"`,
   `"brand": "avatar"`, and `aroll` scenes where the avatar shows.
6. Stills, review (guide 06), preview, final, as for the faceless brand.

## Rules

- Hook words on `aroll`: kicker in white caps (≤ 5 words), `big` 1-2 words, Greek caps without accents.
- The avatar's lips must stay visible: no graphic over the face.
- Cut between avatar and graphics only at sentence starts (scenes start at sentences, so this is automatic).
- If the avatar tool's voice says a word wrong, the fix is in the tool (spelling, a pause), not here.
- Label as AI on every platform (guide 07).
