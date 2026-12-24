# Words on screen: the report (24 December 2026, 00:15)
A short in which the narrator's words themselves are the picture. All five steps are done. Real voices, three, each made once through the app's code.

## Best video of each step
| Step | File |
|---|---|
| Tests | `tests/acting/fold.mp4` (a sheet that folds), `tests/flow/hold.mp4` (silence, then a burst) |
| Remakes | **`remake/hero/remake voice.mp4`: the best of all**; second `remake/posters/remake voice.mp4` |
| From the skill alone | `from skill/sonnet 1/film.mp4` (richest), `from skill/haiku 1/film.mp4` (purest, cheapest model) |
| In the app | `app run/video by the agents.mp4` |

## Proven (by pictures opened and numbers)
- One score file, no seconds in it, becomes a film: `tool/kinetic.py` puts every word on its true moment, and checks missing, late, small, covered and unreadable words.
- True word times: the app's word times were up to 1.5 s early after pauses; corrected by the silences of the sound (`voice/make_voice.py`). A second listener agrees within 0.07 to 0.09 s for 9 of 10 words, on three voices.
- The skill `.claude/skills/words-on-screen/SKILL.md`: four fresh cheap agents, four finished films at the first try (two Sonnet, two Haiku). It was repaired after each round.
- The app: the whole workflow ran to its end at the first try, Sonnet only, no gates: 874 credits, 14.5 minutes, much of it waiting for other work on the PC. The engine's checks: 263 passed (with one unrelated fault of a test helper gone round, FAILURES 27).

## Not proven
- **Nobody has watched any film move or listened to one.** The owner has judged none.
- One run in the app, one subject. The repair of the lost silence (FAILURES 25) was not run again with models.
- The model video ("The Girl Effect") was read about, never seen; it has no narrator.
- Other languages, other voices' speeds, scripts longer than 50 seconds.
- A sentence of the study in the app's video rests on `tests/facts.md` (one reader, sources named).

## Weak
- A new screen often shows its first word alone for half a second.
- Cheap agents drift to drawings when allowed, and to screens that only stand there; the skill and the checks push against both.
- "hero" is not reachable by the skill: its folding world is code written by a strong model.

## Wishes
1. `engine/measure.py`: correct word times by silences, for every kind (this one fault touches all of them).
2. `tools/project_standin.py`: do not read `*.words.json` as takes.
3. Haiku as a choice in the engine; a step that says for whom it waits.

`FAILURES.md`: 27 wrong turns as types. `remake/JUDGED.md`: the three remakes side by side.
