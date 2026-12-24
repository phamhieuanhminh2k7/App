# Words on screen, cut in LAYERS (24 December 2026, night)

1. Watch `video v2.mp4` (your voice take under it): words plus small drawings that act them. `video v1.mp4` = words only.
2. One Opus call plans each phrase and says which layers work there; Haiku fills small tables; code places everything.
3. Price of one making: v2 $0.121 = $0.157 per video minute. Yesterday in the app about $1.14 (that included writing the script).
4. Opus is 90% of it. Haiku, all jobs and reviewers together: 1.2 cents.
5. From the second video, a rules sheet Opus writes once ($0.072) lets a cheaper planner work: Sonnet plan $0.055, Haiku plan $0.008.
6. Second script (my own, 32 s, silent): `video second.mp4`, $0.094 with Opus planning.
7. Fixes: a tenth of a cent, 4 to 11 seconds. Two of them first went wrong and needed a rule in code (below).
8. Not proven: nobody has watched any of it move or listened. I judged stills. You judge.
9. Drawings come from a library of 12 that I (Sonnet) wrote once; a new subject will need new ones.
10. Yesterday's best (the folding sheet living through the whole film) is still beyond this: each drawing here lives on one screen.
11. The engine that draws the letters is yesterday's, unchanged.
12. Minutes on the clock for one making: models 1 to 1.5, render 1.3 (plus waiting for this PC's lock).

## The agents and their Haiku tasks
| agent | Haiku tasks | why a layer of its own |
|---|---|---|
| READER | `key` (the word that carries the phrase), `volume` (loud or quiet) | meaning only; no place, no time |
| LAYOUT | `lines` (grouping) | only which words share a line; code works out every size |
| COLOUR | `ground` (a named set per turn) | touches no place and no second |
| MOTION | `enter`, `act` | time, tied to words; holds the rhythm too |
| SHAPES | `figure` (mark, bar, dots, pile) | named shapes; code places them in the stack |
| PICTURE | `pick` (which drawing, names on it, on which words) | code keeps a free box for it, so it cannot lie on a word |
| reviewer in each | one Haiku per agent, against Opus's lines | |

RHYTHM is not a layer: holds and clearing are the same seconds as MOTION, and the words already fix them.
Code: cuts the script where a screen may end, lines, sizes, places, hex colours, moments, the handover (ground, way in),
checks (words on words, edge, contrast, marks against words, small screens, gone too soon) and its own repairs.

## Price per seat (API prices, from `runs/*/ledger.jsonl`; my own work as lead is not in it)
| run | video | planner | all Haiku (13 to 17 calls) | total | per video minute |
|---|---|---|---|---|---|
| v1 (words only), one clean pass | 46.1 s | $0.090 Opus | $0.008 | $0.098 | $0.128 |
| v2 (with drawings) | 46.1 s | $0.109 Opus | $0.012 | $0.121 | $0.157 |
| second script | 31.9 s | $0.086 Opus | $0.009 | $0.094 | $0.178 |
Seats in v2: reader $0.0020, layout $0.0018, colour $0.0012, motion $0.0037, shapes $0.0005, picture $0.0030 (workers and reviewer).
Written once, not per video: the engine (yesterday), my `layers.py` and the 12 drawings (`pictures.py`, about 14,000 characters,
roughly 4,000 tokens of Sonnet, about $0.04; my whole work as lead was many times a video's price).

## Fixes (made on v1's tables; stills only)
| note | tables code changed | dollars, seconds | only what was asked? |
|---|---|---|---|
| "memory should be big, not leaks" | reader.key, phrase 5 | $0.0004, 4 s | yes, screen 5 only. First try only recoloured it; code now gives the key word its own line |
| "third moment calmer" | motion.enter, motion.act, reader.volume, phrase 3 | $0.0011, 10 s | yes, screen 3 only. One run the router said phrase 5; code now reads "third" itself. Also the entrances of later words once shifted; fixed |
| "warmer colours" | colour.ground, the 4 turns | $0.0010, 11 s | all screens (asked). Haiku first kept the night ground; code now knows which sets are warm and asks again |

## Planning without Opus (second script, same workers)
| planner | plan $ | plan s | billed out tokens | visible | phrases / drawings | what the stills show |
|---|---|---|---|---|---|---|
| Opus, no sheet | 0.086 | 30 | 3,795 | ~1,560 | 14 / 11 | best: each drawing says something (days ticking while the loaf waits, sunrise for tomorrow); two odd labels ("water", piles named crystals) |
| Sonnet + sheet | 0.055 | 32 | 4,561 | ~1,310 | 14 / 11 | weaker: literal, the sentence's own words put on cards and sheets ("fridge / worse", "the reason") |
| Haiku + sheet | 0.008 | 63 | 14,747 | ~1,370 | 15 / 10 | weakest: the same, more so; three screens of words only; grounds black, cream, blue |
Code found no fault in any of the three; that says nothing about which is best.

## Opus's bill (v2 plan) and a tighter form
| | read | written and seen | hidden thinking | dollars |
|---|---|---|---|---|
| JSON with sentences | 2,728 ($0.011) | ~2,200 | ~2,660 | $0.109 |
| lines and codes (first script again) | 2,859 ($0.011) | ~610 | ~2,180 | $0.067 |
Reading is 10% of the bill, writing 90%, and more than half of what is written is thinking nobody sees. (Visible = characters / 4.)
The short form is 38% cheaper for the same decisions: by stills of the first script it looks like v2 (same drawings, a few small differences). Hidden thinking stays; only the seen part shrinks. Next: fewer choices to think about, or the sheet.

## Where layers collided, and how it was solved
- Shapes against words: shapes are rows of the stack or marks tied to a word; code checks marks against other words.
- Drawings against words: code keeps a box free; at most three text lines beside a drawing; one drawn thing a screen.
- Motion against meaning: `fall` or `scatter` took the key word away ("leaks", "hundreds"); code now keeps the key word.
- Colour: two turns that looked the same (cream after paper); code swaps in a set that is seen. A zoom was a blurred letter; code uses a push.

## What the reviewers caught and missed
- Caught: a few real misses (grouping of lines, a box on one word of two).
- False: asked for "eighteen eighty-five" as one key word, for a squeeze that does not exist. Opus asks for moves that are not on any list; put the lists in the catalogue.
- Missed: everything seen in stills (the word that fell away, a number written "1,885", piles labelled 1 2 3).

## Against yesterday, by stills
- Better: fuller screens, more drawings with names (37% and 47% blocks, night moon struck out, the leaking jar), more colour turns.
- Worse or missing: no one object that lives through the film, no big moment held still and then exploding, no true-scale journey;
  some screens still open with one little word alone ("A", "THE"); drawings are simple flat shapes and repeat (calendar, paper).

The sheet cost $0.072 once. One run each, stills only. Sonnet as planner: not yet, by these stills; it saves only 3 cents and picks literally. Haiku saves 8 cents and is more literal still. A better sheet (more sentence-to-drawing examples) is the thing to try.

## What makes this look (keep it)
- LAYOUT rule in code: every screen is a "poster" (lines share the whole height), one or two words a line, the key word alone and giant.
- PICTURE layer: the orchestrator picks the drawing (not Haiku), with names on it, changing on the spoken word; code keeps its box free.
- MOTION: one act at a time, on the key word, the way in never twice running. COLOUR: a new ground only at a turn, and it must be seen.

## Code checks added after the owner's and the lead's look
- the same word twice at one moment (and copies made by `repeat`, now turned into `punch`);
- words or a drawing of the new phrase over words of the phrase before that are still fading (the change becomes a cut).
- A block that had no word of its own appeared late, so 47% showed before 37%; fixed in `pictures.py`.

## Clock
Start 19:45; v1 at 19:49; the three fixes by 19:58; second script (first form) 19:57; v2 first render 20:09, final about 20:19.
Most of the wait was the PC's one lock. `runs/*/ledger.jsonl` holds every call.

## Run it again
`python "research/night of roles/words B layers/layers.py" make NAME TIMES.json [opus|sonnet|haiku] ["RULES SHEET ....md"] [compact]`
`python ".../layers.py" fix v2 NEWNAME "note"` , `python ".../draw.py" make NAME out.mp4` (waits for the lock).
