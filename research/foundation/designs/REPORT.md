# How cheap workers are structured inside one block (designs)
25 December 2026, stopped at 02:11 because the usage limit was near. **UNFINISHED: no winner and no rule is proven.**

## In short
1. Ten designs and 17 jobs are written. The function that runs any design on any job works in its free check (`engine/block_design.py`).
2. Planned: 20 runs of every design on every job. Done: 1 or 2 runs, and none in 36 of the 130 boxes (26 of them are the two designs Haiku refused). That shows a direction, not a result.
3. The clearest direction: **"the worker decides, code writes every number" (form)** was right 18 of 20 times at once, 19 of 20 after one
   repair, for about 0.15 cents. One plain Haiku call: 15 of 21 at once, 21 of 21 after one repair, about 1 cent. One Sonnet: 12 of 12, about 6 cents.
4. That is not a fair win yet. For the form, a strong helper first wrote a kit for each job, and that price is not counted. For the
   drawn jobs the form picks from ready parts, it does not draw. Whether its pictures are as good as Sonnet's: **nobody has looked.**
5. A fix on the tables (Haiku names the cells, code writes them) did what was asked and touched nothing else in 210 of 228 notes, 0.15 cents.
   On the form: only 15 of 36. So the form looks best for making and worst for fixing.

## The table: jobs x designs
Each box: right at first try / right after one repair, of how many runs, then cents a run for the cheap worker's calls (for `strong`: Sonnet's).
"-" = not run. `strongfirst` leaves out the Sonnet layer itself, which is made once and kept.
```
pass at first try / after one repair, of n ; cents a run (first+retry)
                            one       selfcheck           steps          layers            side        reviewer           tries            form     strongfirst          strong
character_act     0/1 of 1 3.21               -               -   0/1 of 1 2.84   0/0 of 1 3.49               -               -   2/2 of 2 0.04               -  1/1 of 1 14.64
drawing_states    1/1 of 1 1.33               -               -   0/1 of 1 2.01   1/1 of 2 1.84   1/1 of 1 2.23   1/1 of 1 4.61   2/2 of 2 0.04               -   1/1 of 1 9.61
diagram           1/2 of 2 1.28               -               -   1/1 of 1 1.59   0/0 of 1 1.56   1/1 of 1 2.07   1/1 of 1 4.64   1/1 of 1 0.14               -   1/1 of 1 6.79
transition        0/1 of 1 0.91               -               -   1/1 of 1 1.50   2/2 of 2 1.07   1/1 of 1 1.27   1/1 of 1 2.75   2/2 of 2 0.06   0/1 of 1 2.95   1/1 of 1 5.64
chart_anim        2/2 of 2 0.56               -               -   0/1 of 2 0.73   0/0 of 1 0.76   0/1 of 1 0.97   1/1 of 1 1.64   1/2 of 2 0.18   0/1 of 1 0.52   1/1 of 1 2.98
ready_motion      0/1 of 1 1.99               -               -   0/0 of 1 2.73   0/1 of 1 2.33               -               -   2/2 of 2 0.06               -               -
camera_path       0/2 of 2 0.97               -               -   1/1 of 2 0.76   0/1 of 1 1.00   1/1 of 1 1.41   1/1 of 1 2.83   2/2 of 2 0.08   0/1 of 1 3.82   1/1 of 1 2.99
effects           2/2 of 2 0.55               -               -   1/2 of 2 0.70   2/2 of 2 0.70   2/2 of 2 0.90   1/1 of 1 1.89   1/1 of 1 0.27   1/1 of 1 0.43   1/1 of 1 3.51
words_screen      1/1 of 1 1.43               -               -   0/1 of 1 1.89   0/1 of 1 2.04   0/1 of 1 2.94   1/1 of 1 4.53   0/0 of 1 0.38               -   1/1 of 1 6.21
captions          2/2 of 2 1.21               -               -   1/1 of 1 1.15   1/2 of 2 1.38   0/1 of 1 2.21   1/1 of 1 3.74   1/1 of 1 0.10   1/1 of 1 0.37   1/1 of 1 4.04
long_cut          2/2 of 2 0.90               -               -   1/1 of 1 1.52   0/0 of 1 2.27   0/1 of 1 2.71   1/1 of 1 3.11   1/1 of 1 0.77   0/0 of 1 6.31   1/1 of 1 7.03
sound_choice      2/2 of 2 0.41               -               -   2/2 of 2 0.58   1/2 of 2 0.66   1/1 of 1 0.72   1/1 of 1 1.31   2/2 of 2 0.15   1/1 of 1 0.34   1/1 of 1 3.43
look_choice       2/2 of 2 0.43               -               -   2/2 of 2 0.41   2/2 of 2 0.41   1/1 of 1 0.74   1/1 of 1 1.26   1/1 of 1 0.17   1/1 of 1 0.23   1/1 of 1 3.03
```
All jobs together. The designs did not run the same boxes: slow boxes are missing more often. So do not rank close numbers.
Cents here hold all calls, also Sonnet repairs.

| design | runs | at once | after one repair at most | cents | seconds |
|---|---|---|---|---|---|
| form | 20 | 18 | 19 | 0.15 | 16 |
| one | 21 | 15 | 21 | 1.02 | 90 |
| tries (3 and a pick) | 11 | 11 | 11 | 2.94 | 103 |
| reviewer | 12 | 8 | 12 | 1.59 | 138 |
| layers | 18 | 10 | 15 | 1.20 | 122 |
| side by side | 19 | 9 | 14 | 1.35 | 72 |
| strongfirst | 8 | 4 | 7 | 1.87 without the Sonnet layer | 56 |
| strong (one Sonnet) | 12 | 12 | 12 | 5.83 | 38 |
| steps, selfcheck | 0 | - | - | - | - |

- Seconds were taken with 40 to 64 calls at once on a full PC. A call alone is faster.
- **Splitting the job (layers, side) was weaker than one call here**, also where the pieces do not share space. A direction only.
- **No use of the ladder's two Sonnet rungs was measured**: these runs stopped after the one repair, on purpose.

## Haiku refused two designs
`steps` (one thinks, the next writes) and `selfcheck` (work it out first) asked Haiku to write out its working. The service refused 31 of
those calls ("looked like a request for Claude's internal reasoning"). I changed both orders to ask for a work sheet and a check list, things a worker
really hands over. The new orders have not been run. Their old runs were deleted, because the order had changed.

## The fixes (3 notes for every result that passed)
| way | notes | taken by code | did what was asked | and touched nothing else | cents | seconds |
|---|---|---|---|---|---|---|
| cells | 228 | 222 | 218 | 210 | 0.15 | 29 |
| choice | 36 | 22 | 17 | 15 | 0.16 | 40 |
| maker | 228 | 225 | 219 | 205 | 0.21 | 33 |

Done and nothing else touched, by job (of n)

| job | cells | choice | maker |
|---|---|---|---|
| camera_path | 17 of 18 | 0 of 3 | 17 of 18 |
| captions | 14 of 21 | 2 of 3 | 17 of 21 |
| character_act | 7 of 9 | 0 of 3 | 7 of 9 |
| chart_anim | 20 of 21 | 1 of 3 | 21 of 21 |
| diagram | 15 of 15 | 0 of 3 | 15 of 15 |
| drawing_states | 15 of 15 | 2 of 3 | 13 of 15 |
| effects | 24 of 24 | 1 of 3 | 24 of 24 |
| long_cut | 12 of 15 | 2 of 3 | 13 of 15 |
| look_choice | 21 of 21 | 3 of 3 | 21 of 21 |
| ready_motion | 6 of 6 | 2 of 3 | 5 of 6 |
| sound_choice | 24 of 24 | 1 of 3 | 21 of 24 |
| transition | 18 of 21 | 1 of 3 | 14 of 21 |
| words_screen | 17 of 18 | 0 of 0 | 17 of 18 |

"Taken by code" = no rule broken. The notes and the test of "done" were written by the same helper as the job: a real user will do worse.
Why the form does badly was not looked into. A likely reason (guess): a small form has no field for what the note asks.

## Winner per job, rule, fresh jobs, looks
- **Winner per job: none named.** The bar is 19 of 20 and stills judged blind. Neither exists.
- **Predictions**, written in each job file before any run: form for 8 jobs, Sonnet first for 4 (the drawn ones), three tries for captions. Not tested.
- **The rule** in `pick()` is the first guess: something new drawn -> Sonnet makes the deciding layer; else -> the form. It does not come from results.
- **The four fresh jobs** were never run, so they are still clean for the test of the rule.
- **Stills:** no result was drawn or judged, so there is no `WHAT I SEE.md`. `pictures/good/` holds only the helpers' hand-made samples.

## How to go on (each command goes on where the last one stopped)
1. `python research/foundation/designs/bench.py run --n 8 --full 2 --at 40` (all boxes to 8 runs; the first two may climb the whole ladder;
   the runs already there stay at one repair)
2. `python research/foundation/designs/bench.py run --n 20 --survivors --at 40` (only boxes with at most one failure go on to 20)
3. `python research/foundation/designs/bench.py fixes --n 6`
4. `python research/foundation/designs/blind.py make <jobs>`, score the letters into `scores.json`, then `blind.py open` (never run yet)
5. Set `pick()`, then `bench.py run --jobs fresh`
Step 1 is about 900 more runs: at tonight's prices roughly 15 to 25 dollars (worked out, not measured).

## The money
Haiku $2.98 (1,201 calls, 252 of them a speed test), Sonnet $1.41 (30 calls), together **$4.39**. Not in it: the eight Opus helpers who wrote
the jobs (about 1.2 million tokens) and my own work.

## Decided by me
- Ten designs instead of seven: added a self check, thinking before writing, and one Sonnet as the measure.
- The Sonnet layer is made four times and reused, because "draws once" means a library.
- A box with two failures stops at 8 runs: it can no longer reach 19 of 20.
- **My mistake:** a wrong line in `bench.py` started the notes in place of the runs to 8. That is why there are many fixes and few runs.
  The line is changed; the changed script has not been run.

## Needs the owner
Nothing yet. Later: which pictures he finds good enough, once there are blind sheets.

## What is not proven
Everything about looks. Every winner. The rule. The ladder's Sonnet rungs with real models. Steps and selfcheck. That a kit for the form can be
written cheaply for a new job. Known weak spots of the jobs: the chart's population numbers are from memory; the captions' talk is invented with
computed seconds; what counts as "on the question" in the long cut is the helper's reading.

## Where things are
| What | Where |
|---|---|
| The function: designs as data, `run`, `fix`, `pick` | `engine/block_design.py` (joined to nothing in the app) |
| Its free check, 79 passed | `python tools/test_block_design.py` |
| How a job is written, the jobs, their free test | `JOB_SPEC.md`, `jobs/`, `try_job.py` |
| The big run, stills, blind sheets | `bench.py`, `stills.py`, `blind.py` |
| Every run and every call's price | `runs/<job>/` |

Before a commit: the long cut reads somebody's podcast from `cache/longtalk/words.json`. Leave `runs/long_cut/` out, it may hold its words.
