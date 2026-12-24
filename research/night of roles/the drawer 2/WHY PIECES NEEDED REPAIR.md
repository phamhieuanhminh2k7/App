# Why a first drawing needed repair (read from tonight's run folders, 24 December 2026)

Counted: each fault of a FIRST version, once per drawing it hit. Sources: `the drawer/runs/a|b|c */result.json` and its
report (13 drawings, three ways), `words D carried/runs/*/drawer.txt` against `drawer.again.txt` (2 drawings; the
faults read from the difference), `design to film/data|map/out/repair note.txt` and its report (2 piece files),
`words A orchestrator` and `example kind` reports.

| # | type | count | examples | who found it | can the order prevent it? |
|---|---|---|---|---|---|
| 1 | too small or too thin (the thing, a part, a text) | 5 | a book tiny in one state (twice); a sheet thinner than a pixel; water drops; text under 34 px | code 3, eye 2 | yes: least sizes as numbers |
| 2 | a state is missing or looks like its neighbour | 5 | two states of a stack alike (twice); no dashed place; sides not coloured; no vehicles | code 2, eye 3 | partly: the drawer must name what is new per state |
| 3 | pops or jumps between states | 4 | a plant jumps (twice); a dirt line; units moving too far in 0.1 s | code | partly: "half way" answered before the code |
| 4 | out of the frame, or lying on other text or things | 3 | a falling pile under the heading; a huge value on the heading; a map label on its country | eye 3 | yes: own slot, code gives the box |
| 5 | the same words twice | 3 | a label saying the caption's word; a 3D effect's dark copy of a word; a phone printing two words | code 1, eye 2 | one owner per word |
| 6 | the picture does not match the box the piece reports | 2 | `size()` without the wide part (both carried drawings) | code | yes: code can measure and name it |
| 7 | an input not handled (missing or different from the first video's) | 2 | no piles when a setting lacked; no vehicles without a course | eye | only if the check uses other inputs |
| 8 | a colour role not followed | 2 | a green hill came out orange; coins not in the one colour | eye | palette must name the role |
| 9 | unreadable as the thing | 1 | an ice cube that reads as a box | eye | no: needs a look |
| | **total** | **27** | | code about 12, eye about 15 | |

What this says:
- Most faults are measurable (1, 2, 3, 4, 6 = 19 of 27) but were found by eye or by a repair call written by hand,
  because the piece drew AND scheduled itself (design to film) and nothing tested it alone.
- Design to film's repairs cost more than the first drawing (30 and 41 cents against 27 and 35) because ONE call wrote
  ALL pieces of a design and the repair sent the whole file back (25,000 to 35,000 tokens out).
- So: one piece alone in one small file, a slot instead of the whole frame, timing left to code, a check that runs it
  with inputs the drawer never saw, and a retry that sends back only the piece that failed.
