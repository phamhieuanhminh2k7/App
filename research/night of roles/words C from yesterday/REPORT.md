# Words C: yesterday's paper video, taken apart and rebuilt by cheap workers (24 December 2026, evening)

1. Yesterday's video ("Forty-two folds") is 341 decisions: 160 code settles, 128 Haiku can take, 47 needed the director.
2. Rebuilt with the same words and voice: 154 of 189 judged decisions came out the same, 34 different but usable, 1 worse.
3. The pictures you liked (towers, moon, space, finger, hands) are all back in v2: 115 picture decisions, 109 the same, 6 only earlier or later, none missing.
4. v1 had lost YOU, HOUSE, TALLEST BUILDING and the big MOON. Code and my checks counted that as a few small faults. They were the point.
5. Price to make v2: about $0.11 for 47 s ($0.13 a video minute). Render 3.7 minutes, agents about 1 minute.
6. Writing the plan shorter (one line a call) cut the whole price to $0.048 ($0.06 a minute) with the pictures nearly as good.
7. 86% of the money was the Opus plan. Of what Opus is billed for writing, about half is thinking you never see.
8. This is a REBUILD, not an invention: the drawings are yesterday's own page, cut into pieces. A new subject needs new drawings.
9. For a new subject, a rule sheet plus Sonnet planned nearly as well as Opus; Haiku was worse. None had real pictures.
10. Three notes (SEVEN big, a calmer moment, warmer colours): one Haiku call each, about $0.0003 and 2.5 s, plus a render.
11. "Same as yesterday" repairs were made after seeing yesterday beside it, so v2 is not a blind result.
12. Judged by code, stills and one Haiku opinion per difference. Nobody watched it move or listened.

## Files (in this folder)
- `video v2.mp4` (the one to watch), `video v1.mp4`; `side by side v2.png`, `side by side pictures.png` (yesterday above), `side by side.png` (v1).
- `DETACHED.md`: every decision, from what, who can take it, depends on, and how it came out; the picture group first.
- `fixes.png`, `planning sheet.png`, `planning/answers/sheet.txt` (the rule sheet).
- Code: `make_pieces.py` -> `pieces.py`, `cards.py` (catalogue), `run.py` (workflow), `build.py` (layout), `compare.py`, `tight.py`, `second.py`, `fixes.py`, `render.py`.

## The pieces are faithful
`faithful.py`: the pieces with yesterday's settings draw the same pictures as yesterday's page at all 204 frames compared.

## The decisions, by seat (341)
| seat | decisions | what |
|---|---|---|
| code | 160 | where words stand, sizes, grounds, frame offsets, drawn words, fold faces, counted labels |
| Haiku | 128 | the word each move happens on, labels, screen cuts, lines, stressed word, word inside a drawing |
| director (Opus) | 47 | which picture a phrase gets, in what order, what each takes over |
| a piece's rule | 6 | what stands beside the column (first marked "stronger"; Haiku got it with a better field wording) |
Only eyes: words lying on things, clean way in and out of big moments, whether a lead in height can be seen.

## The agents
| agent | task | model |
|---|---|---|
| Director / picture chooser | the one object, colours, which pieces at which words, 2 checkable lines each, what each leaves | Opus, 1 call |
| Picture drawer | 24 drawings with settings | once, ever (here: yesterday's page) |
| Stagers (one per called piece) | on which word it happens; its label; what stands beside | Haiku, 1 call + 1 reviewer call |
| Picture placer | which spoken word goes INTO the drawing (MOON, SPACE) | Haiku, 1 call |
| Screen cutter, Typesetter | screens; lines and the big word | Haiku, 1 + 3 calls |
| Code | handover chain, every place, size and frame, checks | none |

## The few decisions that made it good, and where cheap seats went wrong
- One object lives through everything, true scale, the still hold, the call-backs: the director had all of these (but see the leak below).
- Words becoming things: v1 kept HANDS, lost TALLEST BUILDING and MOON. Causes: the director's line said "not before word 62" and Haiku dropped them for good; nothing offered a place for MOON.
- A cheap judge is blind to this: it called the lost big "42" "sensible". Only the two sheets showed it.

## Worse decisions, then the cheapest seat found (6 tries each)
| decision | as run | cheaper fix | after |
|---|---|---|---|
| which words the paper folds on (director had named the words) | 5 of 7 right | Haiku with a counting rule, list first | 7 of 7, all 6 tries |
| YOU, HOUSE, TALLEST BUILDING beside the column | 0 of 3 | Haiku, field says "also later than your moment" | 3 of 3, all 6 |
| clumsy line breaks | 2 faults | two more rules + code refuses a one-little-word line | 1 fault |
| flat tip late, big 42 gone too soon | Haiku's choice | code: the director's span / stays until the next piece | right |
| MOON, SPACE in the text block | not offered | the piece offers a place, Haiku picks the word | right |
| yellow word on cream, a word said three times on one line | no rule | code | right |
Left worse in v2: one line break ("maybe it is not / failing"). Timing only: the building is beaten on "tallest" not "taller", creases 1 to 3 words early, shrink and tip shifted.
One trap met: "work it out step by step" got a Haiku call refused as asking for internal reasoning. "First list the folds" passed.

## Price (API prices, `ledger.jsonl`)
| run | director | all Haiku | total | per video minute |
|---|---|---|---|---|
| v1 (full plan) | $0.089, 31 s | $0.014 (54 calls) | $0.103 | $0.13 |
| v2 (same plan, repaired seats) | $0.089 | about $0.016 | about $0.105 | $0.13 |
| tight plan, default effort | $0.032, 11 s | $0.018 | $0.050 | $0.063 |
| tight plan, low effort | $0.031, 11 s | $0.017 | $0.048 | $0.061 |
Yesterday's $1.14 a minute was a different, plainer video made inside the app (with script and voice agents). The hand-made paper video was never priced. So "10 times cheaper" is not like for like.
Not in the price: a first plan thrown away ($0.11: its chain did not join; fixed by writing "takes over -> leaves" in the catalogue), judges ($0.02), seat tests ($0.02), planning tests ($0.14), and my own work (45 minutes; a few dollars at Sonnet prices, a guess).

## The director's bill
- v1: read 3,411 tokens ($0.014: instructions, script with seconds, 44 catalogue lines), wrote 3,773 ($0.075).
- Of the written ones the plan is about 1,850 (6,647 characters / 3.6, an estimate); about half is hidden thinking.
- Tight form (`agent from to`, a note of 6 words only where needed): wrote 1,019 to 1,073, of which the lines are about 170: thinking is still most of it, but 3.5 times less in all.
- Pictures with the tight plan: 99 and 105 of 115 the same, 2 worse (v2's full plan: 109, 0). One run each. A sign on the endless row came out "123" instead of "x2": that needs one rule. Low effort made no difference here.
- A saved sheet cannot make Opus much cheaper (input is 15% of the bill). Less writing does, or not calling it.

## A second script without Opus (30 s about bees, silent, `second.py`)
Opus wrote a 45-line rule sheet ONCE from its plan ($0.040). Then each planner got the sheet, a general catalogue (the words tool's counter, dots, bar, disc and word acts), the script.
| planner | price | time | code found | in the stills |
|---|---|---|---|---|
| Sonnet | $0.030 | 17 s | nothing but 2 layout notes | counter, an Earth, a falling "dies", NOT ONE; ends on a weak bar |
| Haiku | $0.004 | 35 s | same picture twice running, 2 layout notes | invents an extra "12"; ends with 2 dots lit for "one bee" |
| Opus (yardstick) | $0.063 | 22 s | 2 layout notes | like Sonnet, and ends on many dots with one lit: the best |
One run each, 10 stills each. All three are far below the paper video: no bees, no jar, only shapes. A cheaper planner is the small question; the drawings for a new subject are the big one (one strong writer, once per subject).

## Fixes (`fixes.py`, checked in `fixes.png`)
| note | what changed | price | time |
|---|---|---|---|
| "SEVEN should be the big one, not FOLD" | that word stands alone, big | $0.0002 | 3 s |
| "make the third moment calmer" | that screen small, no accent; the drawing stays | $0.0002 | 3 s |
| "warmer colours" | colour set "warm" | $0.0002 | 2 s |
A film of the fixed version costs 3 to 4 minutes more. The first try of the SEVEN note only recoloured it, the second laid it over the block: both needed code, seen only in stills.

## Weak, and not proven
- THE LEAK: the catalogue's 24 drawing lines are yesterday's ideas written down (one even names folds 22, 30, 42). The director calling exactly those 24 and none of 20 others says little about inventing.
- Many rules were written after seeing this video's faults. A held-out script of the same kind has not been run.
- The handover here is names of states plus code; speed and direction live inside the drawings, which are one continuous page.
- The one Haiku judge per difference is lenient; read "34 sensible" as "about 25, and some weaker ones".
