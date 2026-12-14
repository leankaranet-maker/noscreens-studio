# 1. The daily batch

**Start point:** Eva asks for Shorts ("φτιάξε μου 5 για αύριο", a topic, or nothing: then you propose).
**End point:** finished Shorts in `out/<date>/`, with `posts.md` (titles, captions, which account, when), and her
OK to schedule them in Metricool.

Target: **5-10 Shorts a day across both brands**, mixed. A batch of 5 should take her about 30-45 minutes of her own
time (reading the proposal, choosing, watching previews, scheduling). Everything else is yours.

## Folders

```
work/2026-12-16/            one batch = one date
  PROGRESS.md               the steps below, ticked as they finish (resume here after a crash)
  01-kavgas-othoni/         one Short: NN-short-slug in Latin letters
    script.txt              the approved script
    take1.mp3 … take3.mp3   voice takes (faceless) or avatar.mp4 (avatar, copied from input/)
    middle.wav              the spliced voice (faceless)
    scenes.json             the scene list (guide 04)
    stills/  preview.mp4
out/2026-12-16/             finals (<slug>-bio.mp4, <slug>-comment.mp4) and posts.md
```

## Steps

| Step | What you do | Stop? |
| --- | --- | --- |
| 1. Ideas | 8-12 ideas (below), scored | |
| 2. Scripts | the top 5-10, written to guide 02 | **A**: one message: the batch table |
| 3. Voice / avatar | faceless: takes + audit + splice (guide 03). Avatar: she makes the clips (guide 05) | wait for her clips |
| 4. Scenes | `scenes.json` per Short (guide 04), stills, fix | |
| 5. Review | guide 06 on every Short | |
| 6. Previews | `ai_short.py … preview`, all in one go | **B**: she watches, gives notes |
| 7. Finals | `ai_short.py … final`, both CTA versions | |
| 8. Posts | `out/<date>/posts.md` (guide 07) | **C**: she confirms the schedule |

**Checkpoint A** is one message in Greek with a table: # · brand · hook (verbatim) · angle (pain, mistake, method,
story, myth) · points to the page? · scenes. She can change a hook, drop one, or say «οκ». If she says «μην με
ρωτάς» for a day, skip A and B and say what you chose in `PROGRESS.md`.

## Where ideas come from (in this order)

1. **What already worked for her:** her old TikTok videos with the most views and comments (she knows them; ask once
   and write them in `08-house-rules.md`). Make new versions: same pain, new hook, new example.
2. **Parents' own words:** comments and DMs she forwards. The words parents use go straight into hooks.
3. **Competitors that run ads for months:** the Meta Ad Library (facebook.com/ads/library), country Greece, searches
   like «οθόνες παιδιά», «tablet παιδί». An ad running for months is a hook that sells: take the pain, never the text.
4. **Moments of the year:** holidays and school breaks, back to school, Christmas presents (tablets!), summer.

Score each idea 1-5 on: **Hook** (works alone in 3 s), **Standalone** (a stranger gets it), **One idea with a
payoff**, **Specific** (a real moment: dinner, the car, bedtime, «άλλο ένα βίντεο»). Hook and Standalone must be ≥ 4.

## Mix per day

- Both brands every day. Don't post the same script on both: same idea is fine, different hook and example.
- **1 in 5 points to the page** (`studio.json` → `page`): the CTA says what the programme is in one line. The rest
  end with a value CTA (save, follow, comment a word).
- Formats that already worked for her: «Σταμάτησα να δίνω οθόνη… να τι παρατήρησα», a mistake parents make, one
  small method in steps. Keep these at least half of each batch until the numbers say otherwise.

## Timing

Renders are the slow part (a 40 s Short ≈ 2-5 min on her PC). Start previews in the background as soon as each
`scenes.json` passes its stills, and write the next one meanwhile. Run Whisper and renders one at a time, not in
parallel, so the PC stays usable.
