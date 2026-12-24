# The drawer 2: a piece right at the first try (24 December 2026, night)

**For the owner, in 10 lines**
1. A drawn piece now passes much more often the first time. The biggest help: show the drawer one finished piece of ANOTHER kind (29 of 100 pass without it, 79 with it).
2. Then code runs the piece and gives the named faults back once: 96 of 100 pass, for about 6 cents a piece.
3. A checklist to answer before drawing helped less than the example and cost more (50 of 100).
4. Sonnet's commonest mistake: dark writing on a dark ground. Code now measures it.
5. Opus draws richer, but costs five times as much and takes three times as long. Not worth it for this.
6. Ready parts (the grey objects, a ready person) saved no money and passed less often.
7. A cheap look at stills works: Haiku was right 24 of 26 times, Sonnet 26 of 26.
8. Cold test, a recipe (never used): 5 of 6 passed at once, 6 of 6 after one retry, $0.37. Watch `cold.mp4`.
9. The skill for this seat: `.claude/skills/drawer/SKILL.md`.
10. Judged by stills and code, by me. Nobody watched a piece move. Nothing is heard. You have judged none.

## The one change under all the ways
The drawer writes only HOW ONE THING LOOKS in every state: `KINDS["id"] = {draw(c,p), box(p), report(p)}`, in a slot code gives,
with inputs as props. It never schedules, never places the piece in the frame, never writes captions. Time and place are
code's. (Tonight's floor had Sonnet write scheduling too, all pieces in one file; the repair then re-sent everything.)

## The test
12 pieces, four kinds (a carried thing with five states; charts that take numbers; a figure that walks and acts; maps with
places). One Sonnet call per kind (3 pieces); ways a, b, c run twice (24 pieces each). PASS = code finds nothing on every
frame, with the example inputs AND with inputs never shown (other names, longer, other numbers, smaller slot, other
ground), and my eye on the settled stills finds nothing. Code's checks: `piececheck.py` (with `the stage/stage_checks.py`).

| way | passed at first | after one retry | $ for 12 pieces | $ a passing piece | clock for 12 |
|---|---|---|---|---|---|
| a order as tonight | 7 of 24 (29%) | | $0.53 | $0.15 | 110 s |
| b + one filled example from another kind | 19 of 24 (79%) | | $0.57 | $0.060 | 120 s |
| c checklist answered before the code | 12 of 24 (50%) | | $0.72 | $0.12 | 130 s |
| d a + one retry | | 22 of 24 (92%) | $1.02 | $0.093 | + 75 s |
| d b + one retry | | **23 of 24 (96%)** | **$0.76** | **$0.066** | + 45 s |
| d c + one retry | | 23 of 24 (96%) | $1.12 | $0.098 | + 57 s |
| f Opus, order b (one run) | 10 of 12 (83%) | | $2.59 | $0.26 | 375 s |
| g order b + ready parts (one run) | 7 of 12 (58%) | | $0.57 | $0.081 | 103 s |

- The example was copied in its HABITS (what colour text is, a contact shadow, how box and report are written), not in its
  shapes. No piece looks like a thermometer.
- The checklist's answers were written well and not always kept (c still drew dark words on the dark ground).
- A retry costs about 7 cents and 35 s for one piece; only the failed piece is sent.
- g: the drawer used the ready person and land in 5 pieces; output was no shorter. A sitting ready person looked wrong.
  The grey clay pictures were not used at all (they cannot act).

## The cheap look (way e)
26 strips of stills with known answers: 10 good, 12 with unreadable writing, 4 with two state lines swapped.
| who | good accepted | bad refused | $ a piece | s |
|---|---|---|---|---|
| Haiku | 8 of 10 (both "no" were strict: no visible bulge, no knock marks) | 16 of 16 | $0.0007 | 7 |
| Sonnet | 10 of 10 | 16 of 16 | $0.0078 | 5 |
The bad cases were plain ones; a dull or weak drawing was not tested. `look.py` calls the program with a picture
(`role_run.py` sends text only); calls are counted in the same ledger form.

## Why pieces needed repair before tonight
`WHY PIECES NEEDED REPAIR.md`: 27 faults in 9 types; 19 of them code can measure.
New types found here: dark ink on a dark ground (the commonest), a word squeezed by the maxWidth argument, a long name cut
inside a word or ended with dots, `globalAlpha` set instead of multiplied (breaks fading).

## What code still does not see
A thin dark shape on a dark ground that is not writing (candle smoke: 4 of 72 pieces); a pose that reads wrong (a figure
"sitting"); whether a state is dull. These stay with the look or the user.

## The cold test and the video (`cold.mp4`, 35 s, silent)
A fifth kind: a recipe told in steps (list of ingredients, bowl, steps rail, oven with timer, loaf, recipe card). Order =
b plus the four rules learned (`form.py` LEARNED). Inputs B never shown: a longer recipe, longer names, other numbers.
| | passed | $ | clock |
|---|---|---|---|
| Sonnet draws, 2 calls of 3 pieces | 5 of 6 | $0.303 | 95 s |
| one retry (the steps rail's box) | 6 of 6 | $0.059 | 32 s |
| Haiku looks once at each | accepted 5, refused the rail (pale quiet labels) | about $0.004 (ledger in `runs/look_cold`) | 10 s |
| total | | **$0.37, $0.061 a piece** | about 2.5 min of models |
The video runs on the floor of `design to film/` unchanged (`job/`, `makejob.py`); plan and timing written by my code,
no leader call. Floor's check: only "much of the frame bare" (4 stretches). Seen in stills: pale quiet labels in the rail,
captions small, pieces simple and flat. My eye on the six: all readable; no dark-on-dark.

## What a new kind's first video should now cost
Pieces: about $0.066 each passing, so 6 to 8 pieces $0.40 to $0.55 (measured for 6: $0.37). With the leader (Opus, about
$0.12) and Haiku workers ($0.01 to $0.03) as measured by others tonight: **about $0.55 to $0.70**, against $0.70 to $0.98
measured by design to film (11 to 13 abilities there, so part of the gap is fewer pieces). The clear gain is the repair:
about a third of the drawing with a piece-by-piece retry (d b: $0.18 on $0.57), against more than the drawing there.

## Limits
One or two runs of each way; 12 pieces that I wrote the state lines for; my eye and code's checks were also what I
improved during the test (contrast, squeeze and broken-word checks added after first seeing a to c; all runs were
checked again with the final checks). The slot test is not a whole video. The floor does not yet read a piece's own
texts in its every-frame check.

## Money and files
Model calls about $12 at API prices (ways a to g, looks, cold; `runs/*/ledger.jsonl`), Opus $2.59 of it. `specs.py`
(the 12 pieces), `form.py`, `draw.py`, `retry.py`, `look.py`, `piececheck.py` + `harness.mjs` + `page.js`, `parts.js`,
`cold_specs.py`, `cold.py`, `makejob.py`, `tally.py`. Sheets: `runs/<way>/sheet_0.png`, `sheet_1.png`. Nothing changed
in `engine/`, `preview/`, `phone/`, `skills/`, `projects/`; the one new folder outside is `.claude/skills/drawer/`.
I made no commit.
