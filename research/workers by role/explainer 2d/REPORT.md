# 2D explainer by roles: "how a toilet flushes", 20 s (24 December 2026)

Order: `ORDER.md` (7 narrator lines with seconds, a cut-open view, 13 named parts). Result: a `video.js` for the same
drawing kit as the skill, plus `times.json`. **Nothing was rendered; nobody has seen any of these pictures.**
Quality = faults counted by `check.mjs`, which runs the file on a pretend canvas in Node and measures every named part.

## The runs (round 2: all with the corrected check)
| run | roles (manager) | calls | $ making | manager share | min | faults first > end | $ fix | s fix | $/min of video | fix done |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 1 Sonnet alone | 1 | 0.113 | - | 1.1 | 3 > 3 | 0.049 | 39 | 0.34 | yes |
| B | 1 Haiku alone | 1 | 0.013 | - | 1.9 | 4 > 4 | 0.0017 | 25 | 0.04 | yes, barely; 5 faults |
| C1 | 5 by part (Sonnet) | 13 | 0.085 | 71% | 3.9 | 3 > 2 | 0.017 | 25 | 0.26 | yes |
| C2 | 5 by part (Sonnet) | 12 | 0.084 | 73% | 3.4 | 3 > 0 | 0.046 | 41 | 0.25 | yes |
| D1 | 4 by knowledge, in a chain (Sonnet) | 11 | 0.109 | 64% | 4.5 | 28 > 27 | 0.023 | 47 | 0.33 | no |
| D2 | 4 by knowledge, in a chain (Sonnet) | 10 | 0.118 | 62% | 6.0 | 28 > 0 | 0.022 | 43 | 0.36 | no |
| E1 | 9 small, read only the sheet (Sonnet) | 19 | 0.094 | 74% | 3.4 | 10 > 0 | 0.051 | 34 | 0.28 | yes |
| E2 | 9 small (Sonnet) | 14 | 0.093 | 78% | 2.4 | 1 > 0 | 0.048 | 54 | 0.28 | yes |
| G1 | 5 by part, no last look (Sonnet) | 9 | 0.065 | 71% | 1.7 | 9 > 0 | 0.015 | 27 | 0.19 | no |
| G2 | 5 by part, no last look (Sonnet) | 11 | 0.061 | 68% | 2.2 | 7 > 3 | 0.015 | 26 | 0.18 | yes |
| F1 | 5 by part (Haiku manager) | 12 | 0.024 | 13% | 2.4 | 3 > 2 | 0.0022 | 32 | 0.07 | no |
| F2 | 5 by part (Haiku manager) | 14 | 0.029 | 20% | 2.4 | 27 > 1 | 0.0022 | 25 | 0.09 | yes |
| **F3** | **9 small (Haiku manager)** | 14 | **0.026** | 40% | 2.7 | 1 > **0** | **0.0030** | 26 | **0.08** | yes |

Best row: F3. Worst: D1. No call failed. All tests of the day together, round 1 included: about $3.07 at API prices.

**Against the earlier explainer** (skill's kind, in the app, all Sonnet): 16,580 credits = $16.58 for 45 s, 47 minutes,
so about $22 per minute of video (about $12 had the repeated text been read from the store). F3: $0.08 per minute. Not
like for like: theirs had voice, a render, six stills per shot and judges who looked at them; this has none of that.
`best/` holds F3 in the skill's form (script.txt, times.json, video.js, check.txt) to lay beside `from skill/`.

**The repeated text (the 79x):** a role writes its whole part for the whole video once, so the shared card and sheet are
paid 9 to 19 times, not 79; they sit in the system prompt, one role goes first, and 70 to 82% of all prompt tokens of the
roles were read from the store (measured: F3, E1, C1). One Haiku role call costs $0.0006 to $0.004.

## Which set won
**Nine small roles that read only the sheet: 0, 0, 0 faults** (E1, E2, F3). By part with a timing role: 2, 0, 0, 3, 2, 1.
The chain lost: its last role must assemble everything, and one invented call (`g.level`) left 11 of 13 parts missing.
Why the small set wins (read in the files): a tank-water file is 10 lines and has nothing to get wrong; all "when" is in
the sheet, so two roles cannot disagree about it. Its price: every change of timing is a change of the sheet (the manager).
With a Sonnet manager that is $0.05 a fix; with a Haiku manager $0.003.

**What each file looked like in the winner** (`F3/`). The sheet, in this order: `S.geo` (tank x0 y0 x1 y1, bowl points,
pipe points and width, handle pivot and end, chain ends, flap, float x and r, tap, person x, ground y), `S.col` (every
colour, one `water`), then `S.tankK S.bowlK S.pipeK S.flapUp S.handleTurn S.tapOpen S.floatY`, each a function of the
second. Roles: `shell tankwater bowlwater pipewater float flap chain person labels`, each one `function draw(g, t)`
(labels: `drawTop`), its parts in `g.at({ id })`. The order to a role: the same system text for all (what a worker is, the
order, the card, the sheet), then `YOUR ROLE: name. job`, and in a repair its own file and its own fault lines only.
The join is code: each file in its own function scope, one scene that calls the layers in a fixed order.

## What Haiku does
Well: a small drawing file against a given sheet; a one-number change to its own file; 2 to 30 seconds a call.
Wrong, as types, each seen in a file:
1. **Invents a call that does not exist**: `g.level(...)` (D1 motion), `sm is not defined` (old C1 water and actor).
2. **Writes its own copy of what it was told to read**: old C1 `water.js`, "so this file does not depend on the state
   file's names"; the state role's fix then changed nothing. Code now catches "does not use S.tankK".
3. **Pastes the file it reads into its own**: G1 `actor.js` redefines all of the timing; it runs later, so the fix in
   `state.js` was silently overwritten (fix 0.12 > 0.12). The check did not look for this; it should.
4. **Fixes under a new name**: F1 state added `S.tankLevel`; the water kept calling `S.tankK` (fix 0.02 > 0.02).
5. **Satisfies the number, not the meaning**: old F3 `person.js` drew an extra floating arm up to the height the manager
   asked for.
6. **Changes too slowly for its sentence**: old H5 state emptied the tank over 6.0 to 14.3 s instead of in line 3.
7. **Cut-off answer**: a Haiku manager's sheet ended mid-line (old H1) and nothing could be drawn. Code now asks again.
8. Alone (B): holds the whole video but leaves the handle still and no water in the pipe, and a changed note is done.

## What the manager really needed
Sheet: reads 5,700 tokens (roles, order, card), writes 4,200 to 5,500 (Sonnet, $0.04 to 0.055; it is 60 to 78% of a run).
A Haiku manager wrote it for $0.002 to 0.0085 and in round 2 did as well (3 runs: 2, 1, 0 faults); in round 1 one of its
sheets did not parse. Last look: reads a box summary made by code (3,500 tokens), $0.014 to 0.024; it said "no" 8 times of
9, and code had already found most of it. G1 and G2 without it ended at 0 and 3. **Drop it; call a model only on a fault.**

## What code could check without a picture
Could: parses and runs; 20 s; every part drawn; nothing outside the frame or on the subtitles; water inside its vessel,
float on the surface, chain reaching handle and flap, flap on the floor; same colour and size; every sentence changes its
own part by enough; labels not on each other; a drawer ignoring the timing. It names the owner of nearly every fault.
Could not: whether it looks like a toilet; whether the hand really touches (boxes only overlap); whether a part is hidden
behind another (layer order); whether the water reaches OVER the bend; extra junk; ugliness. **0 faults is not "good".**
My own check was wrong once (water outlines counted as water) and the repair loop obediently chased it: test a check on a
hand-made good file before the first paid run.

## For a full minute of video
Keep: the small roles and code join; sheet in the system part; first role alone. Change: timing as DATA (a table of
`part, from second, to second, value`), owned by one Haiku role, turned into functions by code, so a fix is one row and
no one can rewrite it under another name; geometry checked by code before roles start; refuse a role file that assigns
another's value; per sentence pieces for the person and labels only; then, once, render and look (not done here).

## Measured and guessed
Measured: all dollars, seconds, calls, fault counts, cache share. Read in files: the Haiku types. Guessed: that the small
set stays best (3 runs, one subject), that a Haiku manager is enough (3 runs in round 2), and everything about looks.
Spread is large: the same set gave 0 and 27 first faults. Minutes include runs waiting for each other.
The fix test moved in two steps (first note "one third" was already true in several files, so it was replaced).
