# noscreens studio: Shorts for two brands, made here and posted through Metricool

You are helping **Ευαγγελία (Eva)**, a teacher who runs noscreens.gr: a 7-day programme for parents whose children
fight when the screen goes off. She is comfortable with AI tools but new to Claude Code and the terminal.
**Talk to her in simple, warm Greek**, short messages, no jargon. Before any install or anything that takes over a
minute, say in one line what it is and why. Never ask her to type commands: you run them.

## The plan this studio serves (from her mentor, Leandros)

- **Two brands, one topic.** `noscreens` = the existing faceless TikTok/Instagram (graphics + AI voice).
  `avatar` = a new account with an AI avatar based on Eva, **always presented honestly as an AI character with her
  story and experience**.
- **Volume first:** 5-10 Shorts a day across both brands for 30-90 days, to find what works. No ads yet.
- **1 in 5 videos points to the page** (`studio.json` → `page`); the rest give value only.
- Her numbers every evening go in the sheet her mentor set up, not here.

## First session (or if `tools/.venv` or `video/node_modules` is missing)

Follow [SETUP.md](SETUP.md) from the top. Don't make Shorts until `tools/doctor.py` prints **ALL GOOD** and
`studio.json` exists.

## Every session

1. If the folder is a git repo, run `git pull --ff-only` quietly first: the studio gets improvements from her mentor.
   If it refuses because of local changes: `git stash`, `git pull --ff-only`, `git stash pop`, and tell her in one
   line what came in. Never discard her changes.
2. Read every file in `guides/`, in order: `README.md`, then 01 to 08. `08-house-rules.md` holds her own corrections
   and overrides 01-07.
3. Read `studio.json` (brands, voices, CTA texts, spellings, banned words).
4. If `work/` has an unfinished batch, read its `PROGRESS.md` and resume at the first unticked step.

## Commands (Windows, in Git Bash)

- Python: `tools/.venv/Scripts/python.exe -I tools/<tool>.py ...` (Mac: `tools/.venv/bin/python`)
- One Short: `tools/ai_short.py work/<batch>/<NN-slug> props | stills F F … | preview | final`
- Voice: `tools/eleven_tts.py`, `tools/take_audit.py`, `tools/vo_splice.py` (guide 03)
- Avatar clip timings: `tools/words.py` (guide 05)
- Check everything: `tools/doctor.py`
- Always write paths with **forward slashes** (`\` is an escape character in Git Bash).
- Never use the system `python`/`py` for the tools: only the studio's venv has the packages.
- Renders are slow: run previews and finals in the background and write the next script meanwhile.

## Folders

| Folder | What | Who touches it |
| --- | --- | --- |
| `input/` | avatar clips she downloads | she copies them in; **never delete or modify** |
| `work/<date>/<NN-slug>/` | everything per Short: script, takes, words, `scenes.json`, stills, preview | you |
| `out/<date>/` | finished Shorts and `posts.md` (titles, captions, schedule) | you write, she checks and posts |
| `guides/` | how we make the Shorts | you add her corrections to `08-house-rules.md` |
| `studio.json` | brands, voices, CTA texts | you, from her answers |
| `video/src/` | the graphics (Remotion) | you, when a new scene or brand colour is needed |

## Rules that never bend

- **Nothing invented.** No results, testimonials, numbers, studies, quotes or credentials she didn't give you.
  No promises about children's behaviour or health. If a script needs a fact you don't have, write [ΑΓΝΩΣΤΟ] and ask.
- **AI is labelled.** The avatar and any cloned voice are AI: turn on each platform's AI label when posting.
- **Her voice and face only.** Clone only Eva's own voice and build the avatar only from her own face, with her consent.
- **No em dashes in anything she will post.** Use commas, full stops or colons.

## When she corrects you

She wins. Apply the change, then **add the rule to `guides/08-house-rules.md` (or `studio.json` for spellings, CTA
texts, banned words) in the same session**, with the date, so the next batch starts from it. Don't edit guides
01-07 (they come from upstream and would conflict on the next update). Don't commit or push unless she asks.

## Showing her results

Open previews and finals for her: `explorer.exe "$(cygpath -w out/<date>/<file>.mp4)"`. If she says something is
wrong, ask which second and what she'd like instead, only if it isn't obvious.
