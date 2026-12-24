# Minecraft story: who should do the work (24 December 2026, wave 1)
Order: `ORDER.md` (20 s, a 1907 bank run, four figures with skins). 28 runs, one order, $1.19 in all. Nothing filmed, no render, no sound.
A result is data (`result.json`); code turns it into the film job (`job.json`, the form `tools/mc_film.py` takes).
"faults" = different faults the code check found: first answer -> after repair and manager.

## The table (measured)
| run | roles | calls | $ making | minutes | faults | manager's share | fix $ | fix s | $/min of video |
|---|---|---|---|---|---|---|---|---|---|
| A / A 2 | one Sonnet | 2 / 2 | .107 / .149 | 1.0 / 1.7 | 1->0 / 7->1 | - | .040 / .029 | 21 / 23 | .32 / .45 |
| B / B 2 | one Haiku | 2 / 2 | .018 / .020 | 2.6 / 3.0 | 5->3 / 2->1 | - | .003 / .002 | 24 / 23 | .06 |
| C 1 / C 2 | 3 big (world, story, direction) | 8 / 8 | .049 / .045 | 2.9 / 1.7 | 8->0 / 10->3 | 60 / 73% | .002 / .005 | 16 / 48 | .15 / .13 |
| C-hm 1 | C, manager Haiku | 8 | .030 | 4.2 | 6->2 | 9% | .002 | 23 | .09 |
| C-nm 1 | C, no manager look at end | 7 | .025 | 1.7 | 8->0 | 45% | .002 | 20 | .08 |
| D 1 / D 2 | 5 by screen, sheet only | 10 / 11 | .042 / .049 | 1.4 / 2.1 | 5->3 / 9->3 | 75 / 66% | .004* / .001 | 32 / 13 | .13 / .15 |
| E 1 / E 2 | 5 by knowledge, in a chain | 10 / 11 | .057 / .043 | 2.3 / 1.2 | 2->2 / 14->13 | 74 / 79% | .003 / .001 | 22 / 17 | .17 / .13 |
| F 1 / F 2 | C saying WHAT, code places | 7 / 8 | .033 / .049 | 1.9 / 3.3 | 1->2 / 5->1 | 66 / 62% | .005* / .004* | 56 / 54 | .10 / .15 |
| G 1 / G 2 | D saying WHAT, code places | 9 / 9 | .045 / .045 | 1.8 / 1.8 | 1->2 / 2->0 | 74 / 77% | .004 / .004* | 65 / 61 | .13 / .14 |
| K 1, 2, 3 | D without camera role: code makes shots from the lines | 7-8 | .042 .035 .039 | 1.2-2.2 | 0->0, 1->0, 0->0 | 76-87% | .001-.002 (K2*) | 38-61 | .11-.13 |
| K-hm 1, 2, 3 | K, manager Haiku | 8-10 | .014 .012 .017 | 2.4-2.6 | 9->6, 1->0, 4->2 | 24-35% | .001 | 18-22 | .04-.05 |
| K-nm 1, 2 | K, no manager look | 5 / 5 | .022 / .016 | 0.9 / 0.5 | 0->0 / 0->0 | 79 / 70% | .003 / .002 | 35 / 41 | .07 / .05 |
| **H 1-4** | **one Haiku, no manager, code makes the camera, 1 repair** | 2 each | **.009-.013** | 1.4-2.0 | **4,1,3,2 -> 0,0,0,0** | - | .001-.002 | 16-36 | **.03** |

\* = the user's note was not applied (see "a note said twice"). Minutes include waiting while other runs shared this PC.

## Which won, and why
**H.** 4 of 4 clean, the cheapest, the fix works 4 of 4. No roles at all. What made the difference was not the organisation:
the camera was taken away from the model. Laid over the saved results of all the other runs, the same code camera removed
every camera fault except in two runs with a broken world (E 2, and K-hm 1/3 one each) and needed no call.
Among real role sets: **K** (narrator, costumes, builder, walker; code camera) then **K-nm** (same, half the price).
By-role sets with a model camera (C, D, E) never beat one Sonnet on faults reliably; E (chain) was worst and dearest:
one bad map file (E 2) poisoned every later role.
**Careful:** "0 camera faults" is by construction: the code camera optimises the very thing the check measures. Its shots are
still, one per line, seen from the street side. Whether they look good is NOT known.

## Role files in the best role set (K); all JSON, these exact keys
- manager's sheet (plain text): PLACE, COLOURS, AT SECOND 0, BEATS, NARRATOR LINE SLOTS
- narrator: `lines[{t0,t1,text,about}]`
- costumes: `characters[{id,name,skin{skin_colour,hair_colour,hair_style,eye_colour,top_colour,top_detail,legs_colour,shoes_colour,mark}}]`
- builder: `door{x,z}`, `sets[commands]`, `events[{t,cmd}]`
- walker: `actors[{id,at,yaw,moves[{t0,t1,to}],looks[{t,at|yaw}],acts[{t,do}]}]`
- code: `shots` from `lines` (`solve.py`: `from_lines`, `place`)
In K the Sonnet sheet already holds every position, path and second: the manager does the blocking, Haiku writes it down.

## Haiku: does well
Valid JSON every time (0 failed calls in all ledgers); skins with every field, different colours; set commands that read;
short true lines; repairs a named fault ("too many words", "stands in a block") usually at once.
## Haiku: does wrong, as types
1. **Where two moving figures end up.** "Pip does not come up to Mara" (B, C 1, D 1, E 1, first answers).
2. **Where a camera must stand.** C 1: "mara is seen only 3% of line 1".
3. **Builds the ground where people stand.** E 2 `map`: `fill 2985 -60 -15 3015 -60 20 minecraft:grass_block` (C 2 too):
   everybody is inside dirt. The order said the ground is there.
4. **A note said twice is done twice.** G 2 fix: walker moved Jonas east (x 3013.5); in the second look, shown the note
   again ("if he came from the west, now east"), it put him back (2992.5). 5 of 5 failed notes were this (D 1, F 1, F 2, G 2, K 2).
   Changed: the second look gets "already made, keep it", not the note. Re-run: 5 of 5 applied (folders `fix2`).
5. **Ignores a counting rule.** E 2 timing: 8 words in 2.2 s on most lines.
6. **Words that do not match the look.** B: "The man in the green apron" while he wears blue.
7. **Dull text** ("A man in blue joins the queue"). No check catches it.

## The manager
- Reads at the start: order, data format, role list (about 2,800-3,000 tokens). At the end: a code-made timeline and the fault
  list (about 2,200). Never a role's file, never a render. Largest call of any run: 6,200 tokens in (limit 100,000).
- Cost: sheet about $0.02, look about $0.01-0.02 (Sonnet writes 500-3,000 billed tokens although asked for 200 words).
  That is 60-87% of a run. Haiku as manager: $0.004-0.005, but long sheets (7,000-9,000 tokens out) and 2 of 3 K-hm runs not clean.
- **The end look never said yes (0 of 17).** It changed something that lowered the faults 4 times, raised them 3 times,
  otherwise nothing. Its points mostly repeat the code's list. Drop it, or call it only when code still finds a fault.
- Cache: the shared sheet in the system part was read back (8,000-20,000 cached tokens a run). Saving small: Haiku is cheap anyway.

## What code checked without a picture
JSON and timeline stepping; allowed commands and block ids; the doorway and wall; speed; inside a block / each other / no floor;
the five story beats by positions; facing; lines overlapping, word count, colour said vs worn; something moving during each
line; "shut" said vs a block change; camera: subject inside the picture, not behind a block, size, face under the subtitles,
camera in a block, holes; the job: every figure summoned before it moves, 600 pictures; a fix: did Jonas change side.
**Not checked / cannot:** whether skins look right or can be painted well; whether the story is moving; whether shots are
varied; readability of the sign; houses (the order asks for one or two; C 1, C 2, D 1, D 2, E 1, G 1, G 2 have none: no check
was in the loop, counted afterwards); that the game really accepts the commands (never run).

## For a full minute (a guess, not tested)
- Keep one caller for cast and sets (made once), then one Haiku call per 20-second scene for lines + walking, code camera,
  one code-fed repair, a manager (Sonnet) only when faults remain. Guess: under $0.15 a minute.
- Put the order's beats into the check per story, or have the manager write them as data: today the beat checks were written by
  hand for THIS story, and they carry much of the quality. That is the largest hidden cost and the next thing to test.
- Give code more of the geometry: walking by named spots (tried in F/G: first answers had fewer faults, 1-5 against 2-10).
- Give the camera variety (angle, move, cut on the verb) in code, and let a model only pick from named styles.
- Skins: a painter step (code draws the 64x64 from the fields) is still missing; `top_detail` is free text.

## Measured / guess
Measured: every number in the table and the fault counts (`numbers.json`, `RUN.md`, `ledger.jsonl` per run). One or two runs
for most rows, so the spread is wide. Read by eye: a few results. Guess: the full-minute price and layout.
Code: `lib.py` (checks, job), `solve.py` (code camera), `run.py` (the organisations), `recount.py` (all numbers, free).
`sample.py` is a hand-made story that was used to test the checks. `FORMAT.md` is the data format.
