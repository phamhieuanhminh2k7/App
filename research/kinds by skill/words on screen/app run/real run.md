# The first words-on-screen short made inside the app (23 December 2026, 23:50 to 24 December, 00:05)
**It ran to the end at the first try. 874 credits, 14 minutes 33 seconds, nothing repaired by hand.** One line of subject and two checked facts in; `video by the agents.mp4` out: 46.1 s, 1080 x 1920, with a real voice (Achird). All agents Sonnet 5.6 (the engine does not take Haiku). A test copy of the app with its own skills, projects, settings and port. The voice's price is not in the 874: the engine books it apart (about 12 credits each for the two voices before it).

| Agent | Kind | What it did | Credits | Time |
|---|---|---|---|---|
| Writer | Sonnet | script, voice direction, silences; corrected once | 50 | 0:18 + 0:08 |
| First reader | Sonnet | sent it back once: two sentences nobody understands when hearing them once | 38 | 0:12 + 0:04 |
| Makes the voice | code | one take, true word times, silences | 0 here | 4:42, most of it waiting for the PC's lock |
| Composer | Sonnet | 26 screens in one score; once more after the check (guess: from the credits), corrected twice after the judge | 465 | 2:24 + 0:33 + 0:04 |
| Draws the screens | code | every screen at every new word, three times | 0 | 2 s each |
| Picture judge | Sonnet, crew, one a sheet | 6 faults, then 1, then none | 283 | 0:12 + 0:10 + 0:02 |
| Makes the film | code | the film, measured | 0 | 5:32, with waiting |
| Last eyes | Sonnet, crew of 2 | one real fault, told only | 39 | 0:08 |

A free rehearsal with stand-ins came before it (up to the film, then stopped by me: it waited for the lock).

## Looked at (one picture a second and strips)
Good: it fills the phone, three grounds at the turns of the story, 37 and 47 as giant figures with bars, STACK really splits, NIGHT struck out at the end, "nonsense syllables" shown as DAX BOK YAT.
Weak: several screens begin with one small word in an empty picture (6.5, 8.5, 21.5, 38.5 s ...); "Those are averages, no promise" is honest but slows the last third.

## What broke, and the repair (in the tools, not in the result)
1. At a change the first new word lay over the old words for 2 to 3 frames (seen by the Last eyes at 14.5 s). Repaired; `video, same score, repaired tool.mp4` is the same score filmed again: clean in the strip.
2. The silence of 1.1 s before the last word was not set and nobody was told (FAILURES 25). Repaired in tool, check and the Writer's text; **not run again with models**.
3. A false alarm about a word that flies on to the next screen. Repaired.

## Gaps of the engine this showed
- Only Opus and Sonnet can be chosen; the skill works with Haiku too (`from skill/haiku 1`, `haiku 2`).
- A step that waits for the lock looks as if it worked.
- Only a crew gets pictures, so every judge is a crew and none sees the whole film.
- The Composer sends the whole score again for one changed line (109 credits for the first repair).

**Not proven:** one run, one subject. Nobody watched it move or listened. Again: `python "research/kinds by skill/words on screen/app run/run_in_app.py" rehearse | real | go_on`.
