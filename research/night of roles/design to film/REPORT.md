# Design to film: two of the designer's designs, run on one floor (24 December 2026, night)

1. Both ran. Watch `first.mp4` (data story: who holds the world's coins) and `second.mp4` (map story: Lesotho).
2. They run on the same tools. No tool was changed for either kind; a few general faults of the new tools were repaired on the way.
3. Sonnet drew all pieces of a design in ONE call, from the designer's papers. Both pages worked at the first call.
4. First video: data $0.70, map $0.98. Of that the pieces, paid once per kind: $0.57 and $0.76.
5. A later video of the same kind: about $0.13 (data) and $0.17 to $0.22 (map). Not run; worked out from this run.
6. A note from you: under a tenth of a cent, 3 to 5 seconds, plus the film (32 s data, 74 s map).
7. Data is close to its reference. The map has the same manner but is emptier and has fewer events.
8. Both are silent. Judged by stills (by me, a Sonnet) and by code on every frame. Nobody watched them move.
9. What was missing from the designs: one machine-readable file (workers' fields, colours, fact form). I wrote it by hand.
10. Lesson for the designer: its papers are enough to draw from, but its checks are prose, so nobody runs them.
11. Lesson for the app: these eight tools are the general floor it lacks. Most are small.
12. `first beside reference.png`, `second beside reference.png`: the reference above, ours below.

## Why these two
C (data story) and F (moving map) differ most among the designs with narrator's words: a still flat frame of counted units against one world seen by a travelling camera; one call after another against scenes with things laid on top; a fact table against geography. B (silent Among Us) has no words at all; the floor's spine is words, so B is the next test and is not proven here.

## New subjects (30 s, 2.6 words a second)
- Data: 75 words. Even split, income, wealth by richest ten / middle forty / poorest fifty. World Inequality Report 2022, 2021 figures, checked by a web search (wealth shares are at purchasing power parity).
- Map: 81 words. Lesotho: one neighbour, about 40 times smaller, sells water north. The tunnel's points are rough and marked unsure.

## Price by seat (`data/out/run`, `map/out/run`; my own work as lead not in it)
| seat | model | data | map |
|---|---|---|---|
| leader | Opus | $0.119, 45 s | $0.138, 53 s + repair $0.056 (false alarm, now gone) |
| workers | Haiku | $0.0086 (19 calls for 11 lines, then headings) | $0.027 (54 calls for 24 lines, then letters) |
| reviewer | Haiku | $0.0017 | $0.0030 |
| pieces, once per kind | Sonnet | $0.272, 158 s | $0.347, 195 s |
| pieces repair, once | Sonnet | $0.298, 145 s | $0.412, 195 s |
| note fix | Haiku | $0.0007, 5 s | $0.0006, 3 s |
| film | code | 32 s | 74 s |
| total first video (30.8 s and 33 s) | | $0.70 | $0.98 |
Clock: from the first model call to the second film, about 16 minutes (21:35 to 21:51). Writing the floor before that: about 20 minutes, about 700 lines.
Workers' double calls: Haiku answered a word ("here") where a number was asked. Code now takes the word (probe: 4 of 4 at the first try, was 0 of 6). Not rerun on a video.

## What still looks wrong (stills)
Data: screen 2 is headed "Wealth by group" while it shows the even split (that was the note fix; `first.mp4` is from before it). The poorest half's coins are not orange, only their people and numbers. The first heading is long and small. Empty lower part on screens 1 and 2.
Map: no trucks, a dashed line (the piece's fault, after a repair); "LESOTHO" lies on Lesotho (the design's own check 3, which nothing runs); lower third empty (the design's safe area); the view holds 3 to 4 s with little happening (18 to 22 s).

## The distance
| | arrived | did not | whose fault |
|---|---|---|---|
| data | the whole frame (stage, label row, line with the spoken word bright, source, people row), huge counting numbers, piles of slabs, old heights dashed, ground by whose answer, two groups lifted | the one colour on the piles; headings that say whose answer; the frame that breaks at the end; the one-unit close-up | colour: designer (never says how "carrier" names a fact id) and pieces; headings: Haiku under a loose rule; ending and close-up: rightly not called (no such facts) |
| map | globe opening, fall to the place, a colour per side held to the end, true-size copies with "40x", names, a course drawn, water moving, same letters and palette | signs, flags, figures, tags, vehicles; a change every 1.5 s; the grain and warmth | most not called (the script is less eventful: the subject); vehicles: pieces; rhythm: designer's check 15 is prose, nothing runs it, and the leader used "Stay" 7 times |

## Floor changes made after the first contact with a design (all general, listed so nobody thinks there were none)
Page load wait and an absolute path (plain bugs). Letter and early-word limits come from design.json. The join check knows "any". The check splits a caption into words. `words_by_name` keys must be ids. A word is taken for its number.
One design file was edited: the map catalogue's "leaves: the view it lands on" became "leaves: any".

## What the designs lacked, or said in a form nothing can read
1. Workers' answers as prose ("Give: {...}"): rewritten by hand into `give` fields (data: 15 jobs). The map's four jobs became two; its ground surveyor and shape fetcher were dropped (pieces read the world file themselves).
2. Two different plan forms in two designs.
3. States as sentences (4 false faults, $0.056).
4. Colours as a table in prose.
5. No form for facts.
6. 12 and 17 checks, written as sentences: none of the kind's own checks ran.
7. No word on how a head name (carrier, side) is matched to an id.
8. What was GOOD ENOUGH as written: CATALOGUE, SHEET, LOOK and PIECES. The leader planned with them unchanged, and Sonnet drew from them.

## Skill `designer`: text to paste (section 5, replacing the flow.json example's job texts)
```
A design RUNS when it leaves, beside its papers, design.json:
- frame, font, colours as {name: #hex} (not only a table), the least letter as a share of the height, captions "word by word" or "whole line";
- plan_head: the head lines the leader writes, one form for all kinds: `key: value`, `fact: a | b | c`, `Name first last | target | settings | idea`, `+ ` for a line on top;
- crew: per worker its text and `give`: each field one of text, word, id, ids, words_by_name, list, or a closed list. No field a worker must compute; no field code already knows.
- facts: the columns of facts.txt, one row a line starting with an id. Every head name and every target is one of these ids.
States are names from one closed list, or any / same. Never a sentence ("the view it lands on" cannot be checked: 4 false faults).
Checks: write each as one of: tag T present / absent between word a and b; colour of all T is C; count of T is N; no text over T; a change at least every N s; T at least X of the frame. Pieces put the tag on their things. A check in any other form will not be run: say so beside it.
Say in PIECES.md, for every head name, which things on screen take it (the colour was lost because "carrier" was never tied to the piles).
Do not design a data fetcher of your own: name the asset (a JSON file) and its form in one line; pieces look names up in it.
```
## Skill `orchestrator`: text to paste (section 6)
```
The plan's one form: head lines `key: value`; `fact:` lines; one line a call `Name first last | target | settings | idea (at most 6 words)`; `+ ` for a line laid on top; `missing:` last.
`target` holds ids from the fact table (or names the pieces can look up), never a description. A head name (carrier, side, the one thing) is an id too.
Write as `missing` what the facts cannot feed (an ending the sheet asks for and the subject lacks): tonight the leader did, rightly.
Count your holding lines: more than one in four lines that change nothing is a slow video (7 of 24 on the map).
```
(Measured: two plans, $0.119 and $0.138, both usable unchanged.)

## The app: what of this floor goes into the engine, in order
| # | tool | size | note |
|---|---|---|---|
| 1 | the page runtime and the thing table (`page.js`), the piece form, and `film` through the engine's own lock | medium | everything else stands on it |
| 2 | `call`: crew with `give` fields, refused twice then plain | small | close to the engine's crew; the fields are new |
| 3 | `cut` and `plan check` with the one plan form | small | words come from the voice maker |
| 4 | `check` on every frame (the stage's checks) plus page errors | small to medium | |
| 5 | `draw`: a resource "pieces" made once per project, kept, with one repair | medium | runs code an agent wrote: `RUNS_CODE`, and it needs a real fence (tonight none) |
| 6 | `fix`: a note to one table field | small | when the note is about the drawing it says `cannot`: route that to `draw`'s repair (not built) |
| 7 | tagged checks written by the designer | medium | not built |
| 8 | the designer leaves design.json | small (skill and a form check) | |
