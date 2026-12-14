# 6. Review before any preview reaches her

Do this on every Short, from stills and the render, not from memory.

1. **Stills** at frame 0, every scene's first frame + 10, every cue frame, and the last frame:
   `ai_short.py work/D/NN stills 0 …` (frame = seconds × 30; scene times are in `props.json`).
   Look at each one. Frame 0 must show the hook, readable.
2. **Phone size:** every word must read at 360 px wide. If a title needs squinting at that size, shorten it.
3. **On screen = said:** every word, number and list item on screen is in the script.
4. **Nothing over the face** (avatar), nothing in the bottom ~15 % (the platforms' buttons), no title and pill at once.
5. **Spelling:** Greek accents in titles and pills, no accents on 3D caps, names from `studio.json` → `spelling`.
6. **Timing:** no gap ≥ 0.5 s where nothing is on screen, no scene shorter than 1.5 s, a payoff landing on its word.
7. **Sound** (after `final`): `ai_short.py` masters to −14 LUFS, true peak ≤ −1 dB. Report the measured value if
   she asks, never «sounds fine».
8. Notes to yourself as `t=… · where · problem → change`, fix text first, then timing, then details. At most 3
   passes; then show her the preview and list what's left.
