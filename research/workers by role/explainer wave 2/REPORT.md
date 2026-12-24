# Explainer wave 2: which way looks best for the money (24 December 2026)

1. Test: a 62 s upright explainer, "how a fridge moves heat", 9 parts, 15 lines, no voice. Five ways, each run twice.
2. Sheet: `research/workers by role/pictures/explainer wave 2.png` (10 rows, 10 seconds each). Stills only: nobody has seen it move.
3. BEST TO LOOK AT: one Sonnet alone (best run: b). $0.43 to $0.50 a video minute, 3.5 to 3.8 minutes.
4. Why: the whole machine stays on screen, connected, with zoom bubbles. You understand how it works with the sound off.
5. Its weak points: the same view for a minute, the main part (compressor) is a small dark blob, a floor strip with nothing in it.
6. Sonnet draws the parts + Haiku fills them in: half the price ($0.23), 2 minutes, big bright parts. But half of each picture is bare and the parts are not shown joined up, so it explains badly.
7. Nine Haiku roles (the wave 1 winner): $0.03, and ugly: labels on each other, nothing changes. In one run the compressor never appeared. Do not use.
8. One Haiku with the kit looked as good as two. Haiku's own share is under 1 cent; the Sonnet drawing is the price.
9. Late fixes: with the kit $0.0002 to $0.0008 and 2 to 5 seconds. With Sonnet alone $0.16 to $0.19 and about 1 minute.
10. "Slower in the middle" cost nothing and no model in every way: code moves the seconds.
11. Code's "0 faults" was wrong about what is best, again: it gave four very different ways the same score.
12. The next thing to try (a guess): Sonnet's one connected machine on screen, Haiku only saying what lights up. My try at it (way 5) failed because my camera code cut things off.

## The table (measured)
Price = the run's model calls / 62.3 x 60, at API prices. Minutes = the model calls on the clock, kit included.

| way (run a / b) | $ a minute | minutes | faults by code, first > end | empty share of picture | parts cut off / on subtitles (stills of 10) | by eye |
|---|---|---|---|---|---|---|
| 1 one Sonnet alone | 0.43 / 0.50 | 3.5 / 3.8 | 9>0 / 9>0 | 0.19 / 0.16 | 0 / 0 | best |
| 2 Sonnet kit, 2 Haiku fill | 0.24 / 0.23 | 2.2 / 1.9 | 2>0 / 4>0 | 0.52 / 0.53 | 0 / 0 | big, bare, not joined |
| 3 nine Haiku roles draw | 0.03 / 0.03 | 2.8 / 2.4 | 24>3 / 12>9 | 0.37 / 0.27 | 4 / 0 | worst |
| 4 Sonnet kit, 1 Haiku fills | 0.24 / 0.23 | 2.4 / 2.1 | 1>0 / 1>0 | 0.50 / 0.56 | 0 / 0 | as 2 |
| 5 Sonnet one stage, Haiku camera | 0.25 / 0.24 | 2.4 / 2.0 | 1>0 / 1>0 | 0.16 / 0.22 | 6 to 8 | rich but cut off |

## What is wrong in each row (my eye, on the stills)
- **1** Bare? A little (floor under the subtitles). Tiny? Thermostat and compressor are small. Piled? No; zoom bubbles hide what is behind them. Explains without words? Yes. Run b is richer; run a has a plain compressor. Little changes from second to second.
- **2 and 4** Bare: top and bottom are empty in most frames. Tiny: no, but the whole-machine frames are small. Piled: heat arrows lie on the parts. Explains: each step roughly, the system no. Frames with two parts show a stub of pipe going nowhere; some show the wrong part for the line (compressor under "from the inside air"). The top words are jargon ("THROTTLE", "EXHAUST", "10 BAR", "-1 BAR": numbers nobody gave).
- **3** Bare: less than 2, but dead. Tiny: the soup. Piled: labels over labels, a giant blue pipe over everything. Explains: no.
- **5** Close views cut parts in half, the word plate covers the soup, subtitles lie on the compressor in whole views.

## The added checks against my eye
| check | agrees? |
|---|---|
| empty share (flat cells in the still) | yes: 2 and 4 are twice as empty as 1. But low does not mean good (3, 5). |
| smallest part (box) | nothing was under 127 points; it says nothing here. |
| parts on each other (over a third) | half: catches row 3 run a; misses piled labels (the text check has them) and heat arrows on parts. |
| part cut by the edge / under subtitles | yes, it names row 5. My code check had these switched OFF for camera ways, so it had said 0. |
| nothing checks "does it explain how it works" | the main difference between 1 and 2 has no number. |

One check was wrong at first (a word measured while popping in as "too small"). It sent ways 2, 4, 5 on useless repairs. Fixed, and those six runs made again; the old ones are in `first-check/`.

## Late changes (a: line 12 rewritten; b: "main part bigger and red"; c: lines 6 to 11 a quarter slower)
Checked by code and 3 stills each. $ and model seconds per run; the code check adds about 1 s.

| way | a: $, s, who looked | b: $, s, who looked | c | broke silently |
|---|---|---|---|---|
| 1 | 0.157-0.176, 55, Sonnet, whole file | 0.156-0.186, 55-67, Sonnet, whole file | $0 | a (run a): added a night sky nobody asked for, changed labels of line 11. b (run b): moved the fridge's bottom into the subtitle strip to make room. Code said 0 for both. |
| 2 | 0.0003-0.0004, 3, the 2 Haiku, row 12 only | 0.0002, 1.5, one Haiku reads the note, code applies | $0 | b: the grown compressor covers its neighbours. Code said 0. |
| 3 | 0.0014, 3-5, coolant, heat, labels (all said "unchanged") | 0.0014, 8, compressor role | $0 | b (run b): the compressor file was already broken, so nothing changed on screen. |
| 4 | 0.0003-0.0004, 4, the 1 Haiku | as way 2 | $0 | b as way 2. a (run b): compressor stopped moving in line 13; code named it. |
| 5 | 0.0008, 2-3, 2 Haiku | 0.0002, 1.5, as way 2 | $0 | b: the big red compressor fills the frame and runs under the subtitles. Code said 0. |

- Who code named was right in every case where a picture had to change. In way 3 it named three roles that had nothing to do.
- In a, ways 2 to 5 end with practically the same picture as before, which is right: the new sentence means the same.
- c: three line-13 "does not move" faults (runs 2b, 4a, 4b) are at the edge of the 5-looks-a-second check.

## What Sonnet must do, what Haiku can do
- **Sonnet:** all drawing. Alone: the whole file. With a kit: one call (plus one repair after a code test), 190 to 280 lines, $0.23 to $0.26.
- **Haiku:** per line: which parts, on/off, hot/cold, which way the heat goes, one top word. 15 rows, under 1 cent. Also: read a note and name part, size, colour. Haiku cannot draw this (row 3).
- **Code:** every position and second, pipes and flow, heat moving, word size, subtitles, checks, retiming, applying colour and size.

## What the kit holds (ways 2 and 4; `kit-parts-a/kit.js`)
`P.cabinet` (fridge cut open), `P.food`, `P.thermostat`, `P.evaporator`, `P.compressor`, `P.condenser`, `P.valve`, `P.blob` (coolant drop), `P.heat`, `P.background`. Settings: `t`, `on`, `hot`, `color`. Size and place come from code. A kit test (runs, stays in its box, big enough, on/off and hot/cold visible, colour used) found 1 to 10 faults first time; one repair cleared all four kits.
Code's part (`composer.js`): three layouts (whole loop, two parts, one big), written by me for this subject. It is where rows 2 and 4 are weakest.

## Measured and guessed
- Measured: dollars, seconds, calls, code faults, empty share, boxes, what changed after a fix.
- Read by eye (mine, one judge, stills): which row is best and every "what is wrong" line.
- Guessed: that better layout code would cure rows 2 and 4; that "Sonnet's machine + Haiku lighting it up" beats row 1.
- Not tested: movement, sound, a second subject, a kit reused for another video (then the price would be about 1 cent).
- Not in the prices: the code I wrote (composer, checks, kit test). The list of which part must move in which line was typed by hand for this script.
- Whole experiment: about $2.8 of model calls.

## Files (`research/workers by role/explainer wave 2/`)
`ORDER.md`, `runner.py`, `fix.py`, `check.mjs`, `kittest.mjs`, `composer.js`, `composer_stage.js`, `measure.py`, `stills.mjs` + `shoot.py` (through the lock), `make_sheet.py`, one folder per run, `fixes/`, `stills/`.
