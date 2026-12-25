# The same videos built once, beside the workflow in the app (lead 4, 25 December, finished 12:40; ended early because the owner asked to run slower)
**Built once** = how Claude made videos before: one strong model (Opus 5.6) gets the script, the word seconds and the voice, plans, builds, films, lays subtitles over; nothing is kept for the next video.
Film 1: I, with three Sonnet helpers. Films 2 and 3: each a fresh Opus that knew nothing of film 1, like a new chat (no helpers). **The workflow** = lead 1's split agents. Script and voice are the same files.
Dollars: real token counts at the app's price table (`count.py`; the workflow's from lead 1's `VIDEOS.md` and `PROGRESS.md`, 1,000 credits = 1 dollar).

| | Video 1, workflow | built once | Video 2, workflow | built once | Video 3, built once |
|---|---|---|---|---|---|
| Minutes of work to a first film | 67 (19 filming at the large size) | 23 | not clean: 08:00 to 12:17 with long stops | 31 + 25 | 31 + 23 |
| Dollars to a first film | 3.30 | 6.97 | 4.33 | 7.06 (15.64 with the stop) | 8.96 (10.85 with the stop) |
| Dollars in all, with its reviewer's rounds | 6.09 | no reviewer | 5.07 | no reviewer | no reviewer |
| Tokens, most of them read again | 1.99 million | about 8 million | 1.68 million | 3.2 million (6.6 with the stop) | 4.9 million (6.2 with the stop) |
| Done again | shots 4 rounds, places 4 | 2 of 21 shots | shots corrected twice before the first film, 3 faults after it | 1 shot, after 2 rounds of test stills | all 21 shots, to the real seconds |
| Also in it | script, voice, music, effects, sounds | picture, subtitles, labels | as video 1 | as film 1, plus speeds | as film 1, plus measures |

The workflow's totals (6.09 and 5.07) are the caller's count of 12:35; lead 1's own lists differ a little by the hour. The workflow's video 3 was not cut when I stopped, so there is no pair for it.
"With the stop": the game stood in its pause menu from 08:31 to 09:02 and the usage limit followed; the helpers went on asking and their long memory was paid for again. The figures without the stop leave out everything from 08:31 to 09:30, also the little real work in it (a round of shot repairs in film 2), so they are a little too low. Setting up my game and the old kit (2.21 dollars, 14 minutes) is not in film 1.

**So built once is faster (video 1: 23 minutes against 67), costs 1.6 to 2 times as much to a first film, and does less.** Against the workflow with its reviewer's rounds it is still 1.1 to 1.4 times as dear, and nobody but its maker has judged it. It was not cheaper from film 1 to film 3: 6.97, 7.06, 8.96. The workflow is not clearly cheaper either: 3.30 then 4.33 to the first film, 6.09 then 5.07 in all.

## The three tests
| | Built once | Workflow |
|---|---|---|
| A note: "subtitles are too low, second shot too fast, opening closer" | film 1, the same chat: 2 minutes, 0.17. Film 3, a new chat: 3.5 minutes, **1.03** (it reads everything first) | the same note was not given. Lead 1's nearest one, about the subtitles of video 2: about 2 minutes, 0.21 |
| What else changed | film 1: nothing (outside shots 1 and 2 at most 1.2 of 255). Film 3: a label moved; the higher subtitles now cover his face for 1.4 seconds in shot 6. Seen, told, not mended | Subtitles read the logs and asked Effects to lift two signs and the Animator to keep the face free; both did |
| A change of the kind: "every video ends with a question" | 0.09 for film 1, about 0.2 for films 2 and 3 together, each film by hand; in film 3 the last word stays on screen beside the question. The next video does not know it | this wish was not given. The owner's "one fixed row for subtitles" was: built in once, the code refuses any other row, video 2 obeys (74 to 78% down) |

## Consistency (the same feel, not "approved"; measured by `measure.py` on the films)
| | once 1 | once 2 | once 3 | workflow 1 | workflow 2 |
|---|---|---|---|---|---|
| A shot, seconds (middle) | 1.63 | 1.77 | 1.60 | 1.50 | 1.47 |
| Camera, % of the width a second (middle) | 4.9 | **22.2** | 10.4 | 9.3 | 8.4 |
| Subtitles from-to, % down | 58-62 | 58-63 | 58-62 | 60-64, wandering | 74-78 (the owner's new rule) |
| Light, 0 to 100 | 59 | 63 | **40** | 56 | 59 |
| Colour strength | 41 | 43 | 39 | 37 | 36 |

- **Camera and light**: the workflow stays closer to itself on the same two topics (9.3 and 8.4, against 4.9 and 22.2). Film 2 is about speed, which explains part of it.
- **Pace of shots and the subtitles' place** were as even in the way built once, though the makers knew nothing of each other: they read the same style page and the same film skill. So the written style carries much of the consistency, not only the workflow.
- **The subtitles' row**: on the sheets it seems to differ, the numbers say no: 58 to 62% in all three as first finished. Only the last line of film 2 sits lower, and after the notes films 1 and 3 have it higher (51 to 55, 47 to 51), film 2 not: a note stays in its own film.
- **By eye** the labels differ from film to film when built once: big yellow on a dark plate in film 1, thin yellow over a line in film 2, small and mostly white in film 3. In the workflow, captions have one look.

## What the stills say (`pictures/`)
Built once: the figure is larger and does more, single pictures are stronger (seesaw, the car, the burning elephant, the red desert). The workflow: more kinds of view, captions, counts, sounds; the figure is smaller; one shot of video 2's first cut was empty; its reviewer found it and it was mended.
Built once, the subtitles lay over the count "64" in film 1: nobody told them where it was. That is the fault the change logs are for.

## Which way for what
Once: one video, fast, a strong picture, notes in the same chat. Workflow: the next videos, a wish that must hold for all of them, a note weeks later, cheaper per video.

## Not proven
Nobody watched a film move or heard one. One film per topic and way, so chance is in every number. Films 2 and 3 are Opus alone, film 1 Opus with Sonnet. The same note and the same question were not put to the workflow. Makers built once were given the script and voice for nothing.
