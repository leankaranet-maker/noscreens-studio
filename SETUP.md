# First-time setup (Windows)

Claude runs these steps; Eva only approves and answers. Tell her up front: about 30-40 minutes, mostly downloads,
and she can do something else meanwhile. Check each step before moving on; fix a failing step before going on.

**Her other kit first:** if `C:\shorts` (shorts-kit) is already set up, Python, Node, ffmpeg and the Whisper model
are already on this PC: skip step 1 and the `--models` download is instant.

## 0. Where the studio is

- A plain path such as `C:\noscreens-studio`. **Not** inside OneDrive, Desktop or Documents when those sync to
  OneDrive, and no Greek letters in the path. If it's somewhere else, move it with her (close this session, move
  the folder, reopen it in Claude).
- At least 10 GB free on that drive.

## 1. Programs (only what's missing)

Check first: `python --version`, `node --version`, `ffmpeg -version`, `git --version`. Then:

```
winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
winget install -e --id OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements
winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
```

Programs installed by winget are only on PATH in **new** terminals: if they aren't found right after installing,
ask her to restart the Claude app once and continue from here.

## 2. Python environment

```
py -3.12 -m venv tools/.venv
tools/.venv/Scripts/python.exe -m pip install --upgrade pip
tools/.venv/Scripts/python.exe -m pip install -r tools/requirements.txt
```

## 3. Remotion (draws and renders the graphics)

```
cd video
npm ci
```

## 4. Sound effects (once)

```
tools/.venv/Scripts/python.exe -I tools/sfx.py
```

## 5. Check, and download Whisper (~3 GB, once)

```
tools/.venv/Scripts/python.exe tools/doctor.py --models
```

The first test render also downloads a small headless Chrome. Show her `work/doctor/stills/f00000.png` and
`f00330.png`: that's the look (colours are placeholders until her branding is in, guide 04 «Brand»).
At this point only `studio.json` and the ElevenLabs key may still fail: steps 6-7.

## 6. ElevenLabs (the faceless brand's voice)

1. She makes an account at elevenlabs.io (the Starter plan is enough to begin; usage is per character).
2. **Her voice:** Voices → Add voice → Instant Voice Clone, with 1-2 minutes of her speaking Greek calmly, alone, in
   a quiet room (record on the phone, send it to the PC). Or she picks a Greek voice from the library. Only her own
   voice can be cloned.
3. She copies the **voice id** (Voices → the voice → ID) into the chat.
4. **API key:** Profile → API keys → Create (permissions: text to speech, speech to speech, voices read). So the key
   never sits in the chat, open Notepad for her to paste it and save:
   `notepad.exe "$(cygpath -w tools/.elevenlabs_key)"` (create the empty file first with `touch tools/.elevenlabs_key`).
   Never print the key.

## 7. Her studio (`studio.json`)

Copy `studio.example.json` to `studio.json`. Ask in **one message**, with defaults in brackets so she can say «οκ»:

1. The avatar brand's name and handles? [we'll set them when the accounts exist]
2. Which avatar tool and plan? [the one her mentor sent]
3. Comment keyword for Instagram/Facebook? [ΟΘΟΝΗ]
4. Words or names that must be spelled a certain way? [none]
5. Her old videos that did best (a few hooks or links)? → `guides/08-house-rules.md`

Put the voice id from step 6 in `brands.noscreens.voice.id` (and `brands.avatar.voice.id` if the same voice is used
for fixes).

## 8. Final check

`tools/.venv/Scripts/python.exe tools/doctor.py` must print **ALL GOOD**. Then make one demo Short with her real
voice: a 3-sentence script, guide 03, then `ai_short.py … preview`, and open it for her.
