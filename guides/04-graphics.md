# 4. Graphics: scenes synced to the voice

Every Short is one Remotion composition (`video/src/fl/`), 1080×1920 at 30 fps, built from `scenes.json` by
`tools/ai_short.py`. The voice's word timings drive everything: a scene starts at its first sentence, and every
object changes state **on a spoken word** (a cue).

## Brand

`video/src/brand.ts` has one palette per brand (`noscreens`, `avatar`). They are **placeholders** until Eva's
branding files arrive: when they do, set the hex values from her logo colours (one accent, a dark ground that suits
it, a light top and dark bottom of the accent for the 3D look), render stills of the demo
(`tools/demo.py examples/demo work/demo` then `ai_short.py work/demo stills 0 120 300 450`) and show her.
`scenes.json` → `"brand"` picks the palette.

## Structure of a faceless Short

| Part | Share | On screen |
| --- | --- | --- |
| Hook | first 2-4 s | `statement`: kicker + huge 3D words, **readable on frame 0** |
| Body | ~80 % | one scene per idea, 3-5 s each; titles or the karaoke pill carry the words |
| Payoff | 1 scene | the answer lands: an object turns accent, a ✓, the number |
| CTA | last 2-3 s | `cta`: the accent pill, version text from `versions` |

## scenes.json

```json
{
 "slug": "kavgas-othoni", "brand": "noscreens",
 "words": "middle.wav.words.json", "audio": "middle.wav",
 "versions": {"bio": {"text": "Link στο bio"}, "comment": {"text": "Γράψε ΟΘΟΝΗ", "sub": "και σου το στέλνω"}},
 "scenes": [
  {"kind": "statement", "sentences": [0, 0], "data": {"kicker": "ΚΑΘΕ ΒΡΑΔΥ", "big": "Ο ΙΔΙΟΣ", "big2": "ΚΑΒΓΑΣ"}},
  {"kind": "text", "sentences": [1, 2], "enter": "zoom",
   "titles": [{"white": "Δεν φταις εσύ.", "gold": "Φταίει η στιγμή που κλείνει.", "goldAt": "στιγμή"}]},
  {"kind": "three", "sentences": [3, 3], "enter": "slide", "titles": [{"white": "Δοκίμασε", "gold": "τρία πράγματα."}],
   "data": {"items": ["Προειδοποίηση 5' πριν", "Ένα ρολόι που βλέπει", "Κάτι να κάνει μετά"]},
   "cues": {"i1": "προειδοποίηση", "i2": "ρολόι", "i3": "κάνει"}, "sfx": [["i1", "pop_1"], ["i2", "pop_2"], ["i3", "pop_3"]]},
  {"kind": "cta", "sentences": [7, 8], "enter": "zoom", "cues": {"cta": "link"}}
 ]
}
```

- `sentences` [first, last] are sentence numbers of the voice (0 = first). Scenes follow each other with no gap.
- **Cues are spoken words** in those sentences, as written in the script (accents and case don't matter);
  `"λεπτά@2"` = the second time it's said. A cue that isn't said stops the build with a clear message.
- `titles`: `white` = what happens, `gold` = the payoff line in the brand's title colour, landing on `goldAt`.
  More titles in one scene: add `"sentence": N` to each later one. ≤ 6 words a line, sentence case, full stop.
- `pill`: `{"breaks": []}` shows the spoken words as a karaoke pill (spoken = black, coming = grey), phrases broken
  at commas and full stops. Use it on scenes without a title. Never a title and a pill at once.
- `enter`: `cut`, `zoom` (zoom-through, gets a whoosh) or `slide`. Use 2-3 kinds per Short; at most a third hard cuts.
- `sfx`: `[cue, sound]` pairs; sounds are `pop_1-3`, `tick_1-3`, `coin_1-2`, `stamp_1-2`, `swipe_1-2`, `hit_1`
  (whooshes are automatic on zoom entries).

## The scene catalogue (`video/src/fl/scenes.tsx`)

| kind | Use it for | data | cues |
| --- | --- | --- | --- |
| `statement` | the hook, one claim | `kicker?`, `big`, `big2?`, `sub?`, `size?` | `big`, `sub` |
| `text` | a line carried by a title or the pill only | | |
| `three` | 2-4 steps or items, each lights up | `items[]` | `i1` … `i4` |
| `number` | a number counts up | `to`, `unit?`, `label?`, `from?` | `count` |
| `dial` | minutes, hours, a share of something | `value`, `max`, `unit?`, `label?` | `fill` |
| `compare` | before / after, wrong / right | `before`, `beforeLines[]`, `after`, `afterLines[]` | `before`, `after` |
| `checklist` | up to 5 things to tick | `items[]` | `c1` … `c5` |
| `calendar` | days of the challenge filling up | `days` (7/14/28), `head?`, `done?` | `fill`, `done` |
| `aroll` | the avatar on screen (guide 05) | `kicker?`, `big?` | `big` |
| `cta` | the last 2-3 s | `text`, `sub?` (from `versions`) | `cta` |

Big 3D words are Greek caps **without accents** («ΚΑΒΓΑΣ»), and shrink to fit one line on their own.

## Pace and layout

- A new scene every **3-5 s**; inside a scene something changes every **1-1.5 s** (a card lights, a number counts,
  a title's payoff lands). Nothing static for more than 3 s.
- Titles sit top left (y ≈ 400); objects from y ≈ 620 to 1350; the bottom ~30 % stays empty glow (the platforms'
  buttons and captions cover it).
- One accent colour. Inactive = grey, active = accent. Real UI (an app, a phone screen) keeps its own colours.
- **Numbers on screen only if they are in the script.**

## Motion (already in the components; keep it when you write new scenes)

- Arrivals ease out (`OUT`, `OUT4`) in ≤ 0.8 s; exits ease in (`IN3`) and are shorter. Never linear.
- A small overshoot on pops only (`POP`); colour and opacity never bounce.
- Something that has landed stays still: no floating, breathing or pulsing.
- A reveal lands on its word: start = word time − reveal duration.
- Stagger words 60-120 ms, list items 40-80 ms, ≤ 500 ms in total.

## Sound

- Every effect has a visible cause: a pop when a card lands, a tick on a ✓, a whoosh on a zoom entry.
- At most one cue sound per scene, ≈ 8-10 per 50 s. No sound on typing or list items.
- Levels are set by `ai_short.py` (whoosh 0.11, cues 0.14 under the voice). No music in the render: if she wants a
  trending sound, she adds it in the app at low volume.

## Banned on graphics

Gradient text other than the 3D accent words, neon borders, blobs, emoji as icons, ✨ for AI, purple gradients,
exclamation marks, hype words.

## Writing a new scene

When an idea needs a picture the catalogue doesn't have (a phone with a timer, a bedtime routine, a TV turning off):

1. Add a component at the end of `video/src/fl/scenes.tsx`, in the same system: `({t, s}) => …`, times from
   `s.from` and `cue(s, 'name')`, colours from `C`, 3D fills from `S`, motion from `p()`, `rise()`, `pop()`.
2. One object that changes state on a word. Simplified shapes, no real brand logos unless she says so.
3. Register it in `SCENES`, run `cd video && npx tsc --noEmit`, then stills at its cue frames.
4. Add a row to the catalogue table in `08-house-rules.md` (not here) so the next batch knows it exists.
