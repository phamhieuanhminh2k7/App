# The fix: how a note is carried out (night of 24 December 2026)

1. A note is now carried out by one small reading (Haiku) and then code. It costs a quarter of a cent and 5 seconds.
2. On the settings of three videos: 117 of 120 right, 3 wrong. This afternoon's way (old file plus note): 85 right, 32 wrong.
3. On 24 new notes the path had never met: 44 of 48 right (the old way 37).
4. But settings are not the picture. Drawn, 12 more of the 117 were wrong: words ran off the sides, or nothing visible changed.
5. A check on drawn pictures turns those into "I could not": about 105 right, 12 refused, 3 wrong. It is not yet built into the path.
6. Still weak: making words or a picture much bigger, changing the words on screen, a new drawing you dislike (small and plain).
7. The path does not send your note to the agent that made the thing. It changes the setting itself. That changes how your app works today: your call.
8. Sonnet is used only when something new must be drawn (about 1 cent, 12 seconds).
9. Speed, calmer and livelier were checked as settings only. Nobody watched anything move; nothing was heard; one judge (me, a Sonnet).
10. The rules are written as a skill: `.claude/skills/fix-note/SKILL.md`.

## The test
- Videos (read, never changed): D = the folding paper (`words D carried`), R = bees (`the drawer`), E = the talk (`example kind`).
- 60 notes in a user's loose words, 17 types, 20 a video (`notes.py`), each with what must happen and what may differ,
  written before any run. Each run twice. Judged by code, comparing settings ten times a second before and after.
- "Refused" = nothing changed and the user is told. "Wrong" = changed, passed, and not what was asked (or more than that).
- Honest limit: the three videos were first turned into ONE form of rows (`model.py`). The path and the old way both work
  on those rows. The real workflows do not export rows yet, so this is the path as the engine would have to make it.

## The table that was asked for (path, round 3; by settings; 120 results)
| type of note | path right / refused / wrong | $ a fix | s a fix | old way right / refused / wrong |
|---|---|---|---|---|
| change a word or line (6) | 6 / 0 / 0 | .0005 | 4 | 5 / 1 / 0 |
| bigger, smaller (12) | 12 / 0 / 0 | .0004 | 4 | 11 / 0 / 1 |
| colour (10) | 10 / 0 / 0 | .0004 | 3 | 9 / 0 / 1 |
| move (6) | 6 / 0 / 0 | .0004 | 4 | 3 / 1 / 2 |
| earlier (6) | 6 / 0 / 0 | .0006 | 5 | 4 / 0 / 2 |
| later (6) | 6 / 0 / 0 | .0007 | 6 | 5 / 0 / 1 |
| slower, faster (6) | 6 / 0 / 0 | .0004 | 4 | 6 / 0 / 0 |
| calmer (4), livelier (2) | 6 / 0 / 0 | .0005 | 5 | 3 / 0 / 3 |
| simpler (6) | 4 / 0 / 2 | .0005 | 4 | 2 / 0 / 4 |
| remove (6) | 6 / 0 / 0 | .0004 | 3 | 6 / 0 / 0 |
| add a thing (6) | 6 / 0 / 0 | .012 | 12 | 1 / 0 / 5 |
| another idea (6) | 6 / 0 / 0 | .013 | 12 | 3 / 0 / 3 |
| a look for everything (6) | 6 / 0 / 0 | .0004 | 3 | 3 / 0 / 3 |
| keep longer (6) | 6 / 0 / 0 | .0005 | 4 | 6 / 0 / 0 |
| "I don't like this" (6) | 5 / 0 / 1 | .015 | 14 | 3 / 0 / 3 |
| two wishes (8) | 8 / 0 / 0 | .0005 | 4 | 4 / 1 / 3 |
| names what is not there (6) | 6 / 0 / 0 | .0004 | 3 | 6 / 0 / 0 |
| contradicts an earlier note (6) | 6 / 0 / 0 | .0005 | 4 | 5 / 0 / 1 |
| ALL (120) | **117 / 0 / 3** | .0024 | 5.3 | **85 / 3 / 32** ($.0033, 17.8 s) |

A note with no drawing: $0.0005, 4 s. With Sonnet: $0.013, 13 s. Both runs of a note gave the same verdict in 59 of 60
notes (old way 47). Times are model time only; the render after a fix is not in them.

## New notes (`heldout.py`, 24 notes x 2, written after round 1)
| | right | refused | wrong and passed |
|---|---|---|---|
| old way | 37 | 2 | 9 |
| path, first form (r0) | 35 | 6 | 7 |
| path, round 3 | **44** | 1 | 3 |
Round 2 and 3 code never looked at these results. But I wrote both the notes and the code: a stranger's notes will do worse.

## Drawn (D and R only; E was not drawn) (`drawn.py`: before and after at up to 3 seconds of the change)
| | right | refused | wrong and passed |
|---|---|---|---|
| path r3, judged on the pictures, no drawn check | 105 | 0 | 15 |
| path r3 with the drawn check | 105 | 12 | 3 |
| old way, no check (what it really is) | 70 | 3 | 47 |
| path r3, new notes, no drawn check / with it | 36 / 36 | 1 / 11 | 11 / 1 |
The 80 E results count as in the settings table, so these flatter E. 12 of the 60 notes are about movement: stills cannot
judge them, and my still renderer does not draw speed, way-in or act at all.

## What the rounds changed
| round | change | right / refused / wrong (main 120) |
|---|---|---|
| r0 | read, code writes the value, compare allowed against changed, one retry | 90 / 18 / 12 (after fixing two judge errors) |
| r1 | the reading gets the second the user is looking at; the earlier version is kept (undo); words move with a removed picture (allowed); "hold until the word" drops states it passes; a named tag is a state; "the finger part" = where finger is said; code re-reads direction words; a drawing that fails gets one retry | 111 / 4 / 5 |
| r2 | a thing changes for its whole time on screen, not one moment; "the second time"; "later" goes by the word named; removing a word from a label; colour check no longer trips on "why is it red" | 116 / 0 / 4 |
| r3 | label sizes stay with their moment; same code, fresh calls | 117 / 0 / 3 |
| after | the drawn check, found by looking at stills | table above |
Judge corrections made while testing (same for both ways): words may move when a picture comes or goes; a description no
renderer draws is not a change; "the next line" may be the whole next sentence.
The old way was also given its best chance: the list of colours and the second (without: 76 / 2 / 42).

## What still fails
- **Bigger.** Words scaled past the screen edge (D02, R15), a picture past it (R02, H01, H11). The code capped pictures
  loosely and words not at all. Fix: cap by the drawn box. Not run.
- **Words on screen that differ from the voice** (R01) or are hidden (H12): the words tool refuses the whole video.
- **A drawing that types its own colours** ignores "paint it pink" (H10).
- **Text that was never visible** (D01: the label sits on a hairline).
- **A side effect of the renderer**: taking the finger away made the paper huge (D08); its true scale depends on neighbours.
- **By my eye, passed by both checks:** "make the 42 bigger" turned it blue but no bigger (D15); "move it right" moved it a
  little (D04); replacement drawings are tiny and weak, and one broke the one-carried-sheet idea (D11, D14).
- **Which part is meant**: "the ending", "the space part" took one screen too many (R08, H02).

## What the engine needs
| # | need | size |
|---|---|---|
| 1 | Every video exports ROWS: per thing its words from-to, place, size, offset, colour, speed, label, states; per screen its words | large |
| 2 | Every one of those is a setting the renderer obeys: no colour or place typed inside a drawing | medium |
| 3 | The note carries the second the player stands at | small |
| 4 | The earlier version of the rows is kept (the app keeps versions of resources already) | small |
| 5 | The note reader and the code writer of each property (`path.py` is a first one, about 400 lines) | medium |
| 6 | The drawn check: cap sizes, refuse off screen or invisible, on every second of the change | medium |
| 7 | Screen words may differ from the voice (change, hide) | small |
| 8 | The one-sentence answer and refusals in the video's talk | small |
| 9 | A drawing seat for "add" and "another idea", with the video's own look and a looked-at still | medium |

## Price of the night and files
1,041 model calls, $2.35 (all tests, both ways). My own work as lead (about an hour, 900 lines) is in no price.
`model.py` (rows, trace, stills), `path.py` (the path and the old way), `notes.py`, `heldout.py`, `run.py`, `drawn.py`,
`look.py`, `stills/` (before and after), `runs/` (every answer, ledger, verdict).
Run again from the app's folder: `python "research/night of roles/the fix/run.py" path r3`, then `judge path r3`.
No engine, preview or skills code changed except the new skill folder. No render, no sound, no commit.
