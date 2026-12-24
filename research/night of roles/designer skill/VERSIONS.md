# Versions of `.claude/skills/designer/SKILL.md`

Snapshots lie beside this file (`SKILL v1.md` ...). Trials are in `trials/<letter>/` (design files and `gaps in the skill.md`),
their references in `trials/refs/<letter>/` (sheets and words, all from our own videos). Designer in every trial: a fresh Opus 5.6
agent given the skill and its reference, told to open nothing else (it still had the project's CLAUDE.md in its context).

## The trials
| | reference | version | minutes | tokens of the agent | app's builder takes flow.json | cold plan (Sonnet) |
|---|---|---|---|---|---|---|
| A | words on screen (yesterday's paper video) | 1 | 6.5 | 140k | yes | $0.069, run by the lead |
| B | silent Among Us story | 1 | 4 | 129k | NO: one id used for a resource and an agent | $0.074, lead |
| C | data story (our remake) | 1 | 5 | 134k | yes | $0.059, lead |
| D | silent screen tutorial with captions | 2 | 5 | 137k | yes | $0.090, by the designer |
| E | three data stories as "my own" | 2 | 6 | 174k | yes | $0.073, designer |
| F | moving map story | 3 | 10 | 145k | yes | two, $0.43 together |
Token counts are what the harness reports for each agent; their price in dollars is not known to me.

## Were the important decisions found? (judged by the lead, reading; keys written by other work, not for this test)
- A against `words C from yesterday/DETACHED.md`, "the few that made the video good": 5 of 5 (one object; true scale; words become things; still hold; call-backs). Its count of decisions differs (744 against 341: it counts every word's second and size).
- B against wave 3's report and checks: kill in the dark, body found, votes with a reason from what was seen, the final count, camera to the marked one: 5 of 5.
- C against the poster's notes (the maker's notes, a weaker key): one cast and conserved coins, ground colour = whose answer, under one shown in one unit, frame broken at the same scale, hook struck: 6 of 6 read in its KEY table.
- D, E, F: no key; not scored.
Finding them is not building them: nothing was rebuilt or filmed.

## 1 (20:49)
From what existed: the brief, words C (341 decisions, the leak), the example kind, orchestrator and role-workflow skills, reference-to-workflow reports of this morning, the lab's rules.

## 2 (21:00), from trials A, B, C
| change | asked for by |
|---|---|
| every standard check tested against the reference; exceptions named; fixed wording of four checks | A, B, C: each had checks forbidding what the video does on purpose |
| cold text to a cheaper planner before any piece is drawn | the lead's three calls: missing downward acts (A), missing deeds (B), rules fixed to the story's order (C) |
| ability's reverse and absence; no rule fixes the reference's order; three unrelated subjects per line | the same, and words C's leak |
| ability is not the same as agent; `never call` lines | A, B |
| flow.json given as a small true example; ids unique; sheets through `fixed` | B failed the app's check; A, B, C invented fields |
| silent reference, story world, fact table, voice step, one table for shared things | B, C |
| `measure.py`, `check_design.py` | A, B each wrote the same scripts |

## 3 (21:09), from D, E
| change | asked for by |
|---|---|
| silent WITH captions: captions are the script; the word check refuses an empty list | D |
| same script in several videos = one subject; what "mine" does when they disagree | E |
| truth against something outside; would-be shown and taken back | D |
| plan line carries target and settings; per-video data written by one worker | D |
| write sheets, plan lines, cold text, THEN the rest | D |
| exact colours, `--at=` | D, E |

## 4 (21:20), from F
| change | asked for by |
|---|---|
| two sorts of line: a scene that owns view and words, a piece laid on top | F |
| plan lines checked by code (`plan.txt`: known abilities, every word once, joins); tried on a made-up case with three planted faults, all found. Not yet run on a designer's own plan | D, E, F each asked or wrote their own |
| words without seconds; own work folder | F (the seconds were 0.00 by the lead's own fault in making the sheet; the rule stays) |
| cold call: two at most, price range corrected | F ($0.25 and 167 s for one) |

## What the skill does not show
Nothing designed by it has been built, drawn or filmed. No design can RUN in the app: each needs tools (cut, split the plan, check, build, film) that exist only as one kind's code (`engine/flow_tools_night.py`). All six references were our own videos, made by code; none was filmed footage or a stranger's edit. Nobody heard anything or watched anything move.
