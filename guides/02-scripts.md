# 2. Scripts

## Length and shape

- **25-45 s** (≈ 70-120 Greek words at her pace), never over 59 s.
- **Order:** hook → twist → why (one sentence) → the method (2-3 steps) → payoff → CTA.
  Open on the example, the moment or the punchline, then explain. If the strongest line is in the middle, move it to
  the front.
- **The hook (≤ 3 s, one sentence):** the parent's pain as a moment («Κάθε βράδυ ο ίδιος καβγάς για το tablet;»),
  a mistake («Το λάθος που κάνουν όλοι οι γονείς στις 8 το βράδυ»), a number she can stand behind, or a story that
  opens a loop («Χθες ο γιος μου έκλεισε μόνος του την τηλεόραση»). Only stories that are true for her.
- **Standalone:** no «όπως είπα», no «στο προηγούμενο βίντεο». A stranger scrolling must get it.
- **One idea with a payoff.** End on the answer, not mid-thought. If the last line can lead back into the first,
  write it so the video loops.

## Words

- Simple, warm Greek, parent to parent. Short sentences.
- No hype: no exclamation marks, no «μαγικό», «εγγυημένα», «σε δευτερόλεπτα», no list in `studio.json` →
  `banned_words`.
- **No em dashes.** Commas, full stops, colons.
- **Lists for the voice are one sentence** with a colon and commas («Δοκίμασε τρία πράγματα: προειδοποίηση πέντε
  λεπτά πριν, ένα ρολόι που βλέπει, και κάτι να κάνει μετά.»). Separate short sentences make the AI voice hang.
- Write numbers in words for the voice («πέντε λεπτά»); the scene shows the digit.

## Honesty (never bends)

- No invented results, testimonials, parents' quotes, studies, statistics or credentials.
- Claims about the brain or development stay general and careful («Για πολλά παιδιά, το κλείσιμο είναι η πιο
  δύσκολη στιγμή»), never as medical or psychological fact. If unsure, cut it.
- Nothing about "easy results": the programme makes the start easier, not the result guaranteed.
- If a script needs something you don't know (her story, a number, what the programme includes), write [ΑΓΝΩΣΤΟ]
  and ask in checkpoint A.

## The CTA (last 2-3 s), two versions

Every Short is rendered twice from the same `scenes.json` (`versions`):

| Version | Says | Goes to |
| --- | --- | --- |
| `bio` | «Το link είναι στο bio.» / a value CTA | TikTok, YouTube Shorts |
| `comment` | «Γράψε ΟΘΟΝΗ και σου το στέλνω.» | Instagram, Facebook |

The voice line must work for both: keep the spoken CTA neutral («Θες το πρόγραμμα; Δες εδώ.») and let the CTA scene
carry the version text, or record/generate the last sentence twice. The comment keyword lives in `studio.json` →
`cta`. A comment keyword only makes sense if someone (or an automation) answers those comments: ask her once.

## The «AI» line

The avatar brand says what it is, early and plainly, in the profile bio and from time to time in a video
(«Είμαι η AI εκδοχή της Εύας. Η ιστορία και τα βήματα είναι δικά της.»). Never pretend the avatar is filmed.
