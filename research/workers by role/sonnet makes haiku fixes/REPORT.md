# Sonnet makes, Haiku fixes (24 December 2026)

1. Test: Sonnet makes the whole video once, in a form with a table and a colour sheet; Haiku does the changes. 9 videos, 72 changes.
2. Price of fixing: yes. A Haiku change is a fifth of a cent and 4 to 20 seconds (Sonnet alone before: 16 to 19 cents, 1 minute).
3. Haiku did 64 of 72 changes itself. Only "add an arrow" mostly needed Sonnet (5 to 7 cents, 20 seconds).
4. But done right: only 43 of 72 (by my eye, on stills). Haiku alone, right: 36 of 72. Half.
5. Always right: a changed sentence, "slower". Mostly right: "earlier", "arrow", "warmer".
6. Never right: "move it to the left". The part moves and its pipes stay behind, in 8 of 9. Code said nothing.
7. Mostly wrong: "simpler" (nothing visible changes) and "bigger and red" (pushed off the screen, or only half done).
8. Look: the app's own fixed template keeps about the look of Sonnet alone, at half the price (25 to 27 cents a video minute).
9. Ordering the form in words cost look in 2 of 3 fridge videos: a moving camera that cuts parts off.
10. Turning a finished video into the form afterwards loses nothing (identical pictures) but costs 25 to 30 cents and 2 minutes more.
11. So: this way gives cheap, fast fixing. It does not yet give trustworthy fixing. The form and the checks must be tighter.
12. Nobody has seen any of these move. No sound. One judge (me). The cures below are not tested.

Sheet: `research/workers by role/pictures/sonnet makes haiku fixes.png`. Before/after stills: `stills/fix <note>.png` here.

## Making (measured; price = model calls at API prices, per minute of video)
| way | runs | $ a video minute | minutes | look against Sonnet alone (my eye) | changes right of those tried |
|---|---|---|---|---|---|
| wave 2, Sonnet alone, no form | 2 | 0.43 / 0.50 | 3.5 / 3.8 | the yardstick | not this test |
| wave 2, Sonnet kit + Haiku fill | 2 | 0.24 / 0.23 | 2.2 / 1.9 | half bare | not this test |
| (a) Sonnet told the form, its own headings | 3 fridge + 1 coffee | 0.62 to 0.74; coffee 0.44 | 3.3 to 5.4 | a1, a2 worse (zoom cuts parts); a3 about equal; coffee big and clear | 21 of 32 |
| (b) free video turned into the form by a second call | 2 | 0.69 / 0.79 | 5.4 / 6.0 (both calls) | identical: 0.0% of points differ on 20 stills | 9 of 16 |
| (c) the app's fixed template and player | 2 fridge + 1 coffee | 0.25 to 0.27 | 1.8 to 2.0 | close; parts a little smaller and paler; still one connected machine | 13 of 24 |

- Does ordering the form cost Sonnet its look? Said in free words: yes, in 2 of 3. Wave 2's two free runs had no camera, 3 of 4 (a) runs
  have one. That the order caused it is a guess (small numbers).
- As a fixed template: hardly, and it is cheaper, because Sonnet writes no player (about 15,000 letters against 24,000 to 32,000).
- Faults by code when making: all ended at 0 except a2 (one). (a) needed 1 to 2 repairs, (c) 1, (b) none.

## The eight notes (9 videos each; medians)
"Right" = did what was asked, by eye on before/after stills, and broke nothing I could see in them.

| note | who did it | $ | seconds | right | unasked changes | broke silently (code said 0) |
|---|---|---|---|---|---|---|
| sentence 12 changed | Haiku, table (2 said "nothing to change", rightly) | 0.0023 | 11 | 9 | a small label renamed or added in 4 | none seen. Old word gone from the table: code sent the fault, Haiku repaired it |
| "bigger and red" | Haiku 8, Sonnet 1 | 0.0043 (Sonnet 0.055) | 22 (19) | 3, half 3 | a1 and a4: 6 to 7 other parts | a4 nothing turns red; Sonnet drew a smiling face on a2 |
| "slower in the middle" | Haiku names lines, code moves seconds | 0.0009 | 4 | 9 | none | a1: a coil stops moving in one line (code named it) |
| "move it left" | Haiku, sheet or table | 0.0026 | 12 | 0 | pipes detached | 7 broken pipes, 1 not moved, 1 barely; code flagged only a1 |
| "cold/coffee earlier" | Haiku, table | 0.0026 | 13 | 7 (often only 1 to 3 s earlier) | a3 touched the valve | 2 changed nothing visible |
| "second scene simpler" | Haiku, table | 0.0031 | 15 | 1 | 4 changed other scenes (5 to 18 s) | 8 look the same or changed elsewhere |
| "arrow from pump to coils" | Sonnet 7, Haiku 2 | 0.054 (Haiku 0.005) | 19 (26) | 7, half 1 | a2: the camera of line 12 changed too | b2: Haiku said done, only a tiny heat arrow appeared |
| "feel warmer" | Haiku, sheet only | 0.0016 | 8 | 7 | none in shapes or words | c1, c2: sheet colours changed, picture did not (colours typed in the drawing) |

- Faults code named and two retries did not clear: "bigger" on a1, c1 (compressor off screen), c3 (pump under the subtitles). I kept
  the result to see it; an app must refuse it and say so.
- Haiku asked back: "simpler" 5 times, "move" 3, "slower" 2, "arrow" 2. It never asked on "warmer": it guessed, and did not overreach.
  After "do what you think" on "simpler" it mostly changed the wrong scene. That note needs choices shown to the user (guess).
- Arrow, how the need was told apart: Haiku may answer `NEEDS DRAWING: <what>`; it did in 7 of 9. Sonnet then gets the files to read
  and returns only the new part and the new table rows; code puts them in. 5 to 7 cents. Returning the whole table cost 15 cents.
- All 72 notes: 64 by Haiku alone, 8 with a Sonnet part. All fixes together $0.64, making all nine $3.84, whole test $4.75.

## What the form must hold
Exact headings (what (c) used; the app owns the player):
- `//== LOOK` -> `const LOOK_SHEET = {"colors": {}, "sizes": {}, "places": {}}` pure JSON
- `//== TABLE` -> `const TABLE = {"rows": []}` pure JSON; times as "6", "6.end", "6:word", "6:word+0.5", never bare seconds
- `//== PARTS` -> `PARTS.name = (g, s) => {}`, each under a `// PART name: what it draws, which states` line
- rows: `part, as, from, to, place, size, color, state, changes[{at,...}], lens` | `word` | `label, point`

Rules the results say are missing (not tested):
1. Pipes, arrows, rings and labels are drawn FROM the places of the parts they join, never typed as numbers. (cures "move it left")
2. No colour typed in a part: c had 36 to 98, so "warmer" failed twice. Code must reject a `#...` in PARTS.
3. The sheet names the main part. Without it Haiku asked, or enlarged the fridge (first try).
4. A part that leaves the screen or lies on the subtitles: the change is refused, not kept.
5. After a fix code compares the pictures: nothing changed = say "I could not", do not say done. (catches warmer, simpler)
6. Code keeps the column notes above the table: Haiku dropped them when it sent the whole file back (first try).
7. A built-in arrow row in the template (from part to part) would make the arrow note a Haiku change (guess).

## Where it fails
- Anything geometric that other things depend on (move, grow).
- Vague taste notes ("simpler"): Haiku removes a little or the wrong thing.
- Code's checks do not see broken connections, a change that changed nothing, or a half-done note.
- (a): each video invents its own columns, so no app code can check the table. Use a fixed template.

## Measured and guessed
- Measured: dollars, seconds, calls, code faults, pixel difference of (b), which parts' boxes changed, warmth (red minus blue) of stills.
- By eye, one judge, stills only: every "right", every look comparison. 3 stills per change, a few extra; a fault elsewhere would be missed.
- Guessed: all cures above; that the form caused the zooming; how notes in other words would go (one wording each).
- Not tested: movement, sound, real voice times (estimated), a user answering back with a real answer, fixes on top of fixes.
- Two tries thrown away and counted in the whole-test price: the first fix round on a1 and c1 (no main part named, comments lost,
  my parser read "D) ASK" as nothing); and a2 "slower" rerun for the same parser.

## Files (`research/workers by role/sonnet makes haiku fixes/`)
`runner.py` (making), `player.js` (the template), `fix.py` (the notes), `check.mjs`, `shots.py` + `stills.mjs` (through the lock),
`arrowshots.py`, `subjects/` (fridge, coffee), `runs/<a1..c3>/`, `fixes/<note>/<run>/fix.json`, `first-try-fixes/`.
