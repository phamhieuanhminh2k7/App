# Product ad made by code: wave 1 (24 December 2026)

Order: `ORDER.md` (20 s, made-up self-watering pot SIPPO, $24, three selling points). Checks: `check.js`. Runs: `runner.py`.
Every run has `RUN.md`, `final.js` (the video as code), `fixed.js`, `fixed2.js`. Nothing was rendered; nobody has seen these.

## The table
Making = before any fix. Faults = what code found (first join -> final). Fix 1: "pot 1.25x as wide". Fix 2: "pot 1.4x as big in p1-p3".
"$/min" is making x 3. All prices are the program's API estimate.

| run | organisation | calls | $ making | min | faults | $ fix 1 / s | $ fix 2 / s | $/min |
|---|---|---|---|---|---|---|---|---|
| A | one Sonnet | 1 | .055 | 0.5 | 0 -> 0 | .046 / 47 | .054 / 42 | .16 |
| B | one Haiku | 1 | .007 | 1.0 | 3 -> 3 | .003 / 44 | .010 / 100 | .02 |
| H1 | Haiku + code checks, no manager | 2 | .014 | 2.2 | 1 -> 0 | .003 / 35 | .008 / 80 | .04 |
| H2 | same | 2 | .012 | 2.2 | 2 -> 0 | .002 / 33 | .009 / 111 | .04 |
| H3 | same | 1 | .010 | 1.8 | 0 -> 0 | .003 / 35 | .017 / 227 | .03 |
| C1 | 5 roles by screen | 7 | .064 | 1.9 | 0 -> 0 | .001 / 20 | .003 / 61 | .19 |
| C2 | same | 7 | .054 | 2.1 | 0 -> 0 | .001 / 51 | .003 / 32 | .16 |
| D1 | 4 roles by knowledge, in a line | 6 | .056 | 2.3 | 0 -> 0 | .002 / 22 | .004 / 74 (not applied) | .17 |
| D2 | same | 6 | .060 | 3.0 | 0 -> 0 | .002 / 20 | .003 / 62 (not applied) | .18 |
| E1 | 8 small roles, sheet only | 10 | .072 | 1.7 | 0 -> 0 | .002 / 55 | .007 / 96 | .22 |
| E2 | same | 12 | .063 | 2.4 | 2 -> 0 | .001 / 50 | .007 / 49 (1 fault left) | .19 |
| F1 | E with a Haiku manager | 13 | .020 | 2.9 | 4 -> 0 | .002 / 61 | .009 / 186 (not applied) | .06 |
| G1 | E, look only if code finds a fault (none left, so no look) | 11 | .049 | 2.3 | 2 -> 0 | .001 / 57 | .004 / 105 | .15 |

Manager's share of making: C 84% and 75%, D 79% and 71%, E 87% and 81%, G 77%, F (Haiku) 23%. A, B, H: no manager.

## Which won, and why
- **Overall for 20 s: H** (one Haiku, code checks, the same Haiku repairs). Final faults 0 three times, a quarter to a fifth of the
  price of Sonnet alone or of any Sonnet-managed team. Roles bought nothing that code can measure at this length.
- **Best set of roles: C** (by what is on screen): first join clean both times, fewest calls, cheapest and fastest fixes
  (fix 2: only `stage` and `pictures` looked again).
- **Where roles beat one worker: the fix.** Fix 1 cost $0.001-0.002 with roles, $0.002-0.003 with one Haiku, $0.046 with Sonnet.
- Quality did NOT separate the organisations: nearly all end at 0 faults. The order or the checks are too easy to rank them.

## The winning role set: what each file held
Sheet (Sonnet): `S.col`, `S.area` (a region per owner), `S.place` (where and how big the pot is), `S.levelAt(t)`, helpers.
| role | its file | reads |
|---|---|---|
| plan | `S.TL = [{name, from, to, move}]` | sheet |
| product | `S.pot(g, level)`, `S.potBox` | sheet |
| stage | `function draw(t, g)`: ground and where the pot stands (calls `S.pot`) | plan, product |
| words | `function draw(t, g)`: headline, sub, price, button, entrances | plan, product |
| pictures | `function draw(t, g)`: pic1, pic2, pic3 | plan, product |
The pot is drawn by ONE function that only one role owns. No run had the product looking different anywhere.

## Haiku's behaviour (types, each with one real example)
Does well: keeps a shared drawing identical; follows colour names, group names and seconds; repairs a fault named with numbers (all
first-join faults of C to H were gone after at most two cheap rounds; one Haiku alone too).
Does wrong:
1. **Grows an entrance from nothing.** H2 first join: `"SIPPO" is only 12 high` (same in E2 16, F1 13, B 33).
2. **Stacks text without measuring it.** H1: headline y 776..926 lies on the sub line y 902..958.
3. **A "moving" picture that stands still.** B `pic3 does not move in p3` (never repaired, B has no loop); G1, E2 `pic2`.
4. **Ignores a box the sheet or another role gave.** D1: `places` enlarged the pot's box, `motion` sets the pot's scale to 1
   in those moments, so the note never reached the screen. 0 faults, note not done. Code saw it only by measuring the pot.
5. **Makes the small picture too small.** pic2 ("the level is read") is under 200 wide on its short side in C1, F1, H3; also D1, D2 (pic3).
6. **Writes a lot of unseen tokens.** Up to 20,000 out for one file of about 150 lines; this is why one Haiku takes 1-4 minutes.

## The manager
- It needed only the order, the card and the role list (sheet), and code's summary (look). It never needed role files.
- Sheet: $0.030-0.050, 2,800-3,800 tokens out, the biggest item of every run. In E it wrote the timeline, boxes, words and
  motion: most of the design was Sonnet's, the eight Haikus filled boxes.
- Final look: about $0.011. Six Sonnet looks and one Haiku look on the counted runs all said "ok". It caught nothing. Drop it.
- Haiku as manager: sheet $0.003, run $0.020 in all. One sample: more first-join faults (4) and fix 2 not applied (a guess that
  this is the manager's doing).

## What code could check without a picture
- Did: parses and steps through 200 times; six moments and their lengths; declared entrance = the real movement of the words;
  no two same moves in a row; price and name; reading time; everything in frame; nothing on anything; five colours only; product
  present, big enough, same shapes and proportions; window on body, water in window, rim on body, plant in pot (all clean);
  whether a note was applied (measure before and after).
- Could not: whether a picture SAYS its sentence ("30 days passing", "no plug"); whether it looks good; balance and empty space;
  real text widths (a letter is taken as 0.58 of its size); draw order hiding a small shape.
- "Nothing found" is not "good". Judging by reading the summaries (my opinion, not measured): A has the richest pictures and the
  clearest layout; H1 and F1 are plainer (F1 shows the name as a small line under a question in the hook).

## For a full minute of video (all guesses)
- Start with one Haiku per part that has its own data (product drawing, words and timing, pictures), C's cut, not E's.
  One Haiku for a whole minute would rewrite a very long file at each repair and fix; that is where roles should pay.
- Sonnet writes a short sheet once; no final look; code repairs. Expected $0.05-0.15 per minute, well under $1.
- Give each role its checks as part of its order (the minimum picture size, the start size of an entrance).
- To rank organisations, the next order must be harder: more things that two roles must agree on (a picture that reads the
  product's water level at the same second, a note that changes a shared size), and a check for what a picture means.

## Measured, read, guessed; and what went wrong on my side
- Measured: every number above (ledgers, `run.json`, `fix.json`, `fix2.json`). Each organisation 1 to 3 runs: small samples.
- All calls under 100,000 tokens (largest Haiku prompt with cache 9,314). No failed calls. Everything spent, thrown-away runs
  included: about $1.08 (236 calls).
- Two mistakes of mine, both repaired, evidence in `void/`: the check script and the joined file used the same name (first wave
  of role runs "crashed"; their valid first answers were reused, marked in the ledgers, minutes include them); the manager's
  verdict file overwrote the role `look` (D run fresh). H was added after the first results (not in the order).
- Fix 1 never made a second role look: the wider pot broke nothing. Fix 2 was added to force it.
- Not done: no render, so nobody has seen these; `good.js` is my hand-made test of the checks, no model saw it.
