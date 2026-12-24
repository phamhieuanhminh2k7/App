---
name: drawer
description: How the one that draws (Sonnet by default) makes a drawn PIECE for any kind of video so that it is right at the first try - what it is handed, the fixed form, the rules, what code checks, the one retry, the cheap look, when to reuse and when to draw, and how a piece is redrawn by the user's note. Use when a video or a kind needs a thing, chart, figure, map, card or any other drawing that no existing piece shows, or the user wants one changed.
---
# The drawer: one piece, right the first time

Marks: (M) = measured, with the report; (M2) = `research/night of roles/the drawer 2/REPORT.md`; (W) = owner's word;
(G) = guess. All judged from stills and code. Nothing was watched moving by the owner.

## 1. What the drawer is, and is not
- It writes HOW ONE THING LOOKS in every state. Nothing else. (M2: the form below took 96 of 100 to a pass)
- It never schedules, never places the piece in the frame, never counts seconds or words, never writes captions. Code
  does all of that. (M: design to film - pieces that scheduled themselves needed a repair dearer than the drawing)
- Model: Sonnet. Haiku does not draw (M: the drawer, 1 good of 13). Opus only if the user asks for richer drawing:
  10 of 12 first try, 5 times the price, 3 times the time (M2). The owner's rule that a new kind is Opus's was about the
  plan and design; if he means drawing too, it wins over this line. (W)

## 2. Before drawing: is a drawing needed?
1. An existing piece that shows every state line: use it with new inputs. Price 0. (M2: pieces run with unseen inputs)
2. "Similar" is refused. A missing state = a new piece or a redraw. (M: the drawer)
3. Library objects and ready parts: only for a still object as it is. Do not offer them to save drawing money - they
   saved none and passed less often, 7 of 12 (M2, one run). A carried thing that changes is always drawn. (G)
4. Do not hope the library fills quickly: unlike subjects shared 0 of 4 drawings. (M: the drawer)

## 3. What the drawer is handed (code builds the order; `the drawer 2/form.py`)
- The fixed form (4), the four rules (5), ONE filled example of another kind (6), then per piece:
- name; what it is; its states in order, each ONE line of what is SEEN; what moves; the inputs with their meaning;
  example inputs of one video. Nothing else: not the script, not the whole design. (M2)
- At most three pieces a call, of one kind. A bigger call makes a retry and a failure dearer. (G)
- A state line must be checkable in a still ("the window shows it half full of coins"), and states must differ in a
  small picture. (M: the drawer)

## 4. The fixed form (plain JavaScript, no imports, no clock, no random)
```
KINDS["id"] = (function(){ return { draw(c, p, kit){}, box(p){}, report(p){} }; })();
```
- `p.x, p.y` middle of the slot; `p.w, p.h` its size; compute everything from them. Frame 1080 x 1920.
- `p.s` = state number, any value between = on the way. `p.t` = seconds for idle movement only.
- `p.col` = {ground, ink, paper, accent, second, third}. The inputs are props too.
- Every in-between of `p.s` is a sensible picture: things move, grow, slide, fade. Same object in every state.
- `box(p)` = the outline of what is painted now. `report(p)` = {state: name of nearest state, anchors: {...}}: the
  points others need (a figure's feet, a map's places by name).
- All writing through `c.fillText`, so code can measure it. Never letters drawn as shapes. (M: the stage)
- The same file is a KIND on the floor (`design to film/floor`): no conversion. (M2: cold video)

## 5. The four rules (paste into every order; `form.py` LEARNED)
1. `ink` is near black and the ground may be too. What stands straight on the ground (words, lines, smoke, rope) is
   `paper` or `accent`. `ink` only on a light fill the piece painted. (M2: the commonest first fault)
2. Words from the inputs are written whole: wrap between words, stagger, or smaller (never under 40 px). Never
   fillText's maxWidth, never "...", never a cut inside a word; think of names three times longer and twice as many
   items. (M2)
3. `box(p)` comes from the same numbers as `draw`. (M: words D; M2)
4. Never set `globalAlpha` to a value of its own: multiply it, inside save/restore. (M2: 1 figure did; breaks fades)
- Least sizes: text 40 px; a part that matters 24 px; a settled state at least 55% of the slot's width or height. (M2;
  the numbers are (G))
- Depth: two tones per solid, a contact shadow, one edge detail. (G: words D against yesterday's paper)

## 6. The example: the one thing that changed the result
- One complete piece of ANOTHER kind, in this form, with contact shadow, two tones, a label that shrinks to its room,
  honest `box` and `report` (`form.py` EXAMPLE, a thermometer). First try: 29 of 100 without, 79 with. (M2)
- Its habits are copied (colours of text, shadow, report), its shapes are not. So the example must be faultless: what
  it does wrong will be done in every piece. (M2 for copying; the rest (G))
- A checklist to answer before the code (states, moves, box, anchors, long inputs, sizes, depth, edges) gave 50 of 100
  for a quarter more money. Do not use it instead of the example. (M2)

## 7. Code checks every new piece before anybody sees it (`the drawer 2/piececheck.py`)
Run it on a short timeline: each state held 0.7 s, glided 0.7 s; TWICE, with the example inputs and with inputs the
drawer never saw (longer names, other counts, other sizes of number, a smaller slot, another ground). (M2)
| fault | code's measure |
|---|---|
| does not load, crashes, box not 4 numbers, random or clock | run it |
| paints outside the slot; box not what is painted | pixels against box(p) |
| too small; almost empty | share of the slot |
| two states alike; a jump between states | pixel difference; one step holds most of the change |
| text under 40 px, outside, on text, squeezed, cut inside a word, unreadable on its ground | the recorded fillText |
| an input never written; report's state or anchors wrong | the inputs against the texts |
Code passing is not good. It misses a thin dark shape that is not writing, a pose that reads wrong, a dull state. (M2)

## 8. One retry, inside the same making (`the drawer 2/retry.py`)
- Only a failed piece goes back: the same order for that piece alone, its old code, the named faults with the inputs
  they happened on. "Mend these, keep the rest. Answer with the whole piece." (M2: 96 of 100 after it)
- About 7 cents and 35 s for one piece (M2). A second try with more fault kinds than the first is thrown away. (G)
- Still failing: no third try. Show the user the still and say in plain words what is wrong, or leave the piece out. (G)

## 9. The cheap look
- One strip of stills (every state, one with other inputs) and the state lines to Haiku: "is each line true in its
  tile? can all writing be read? why?" $0.0007 a piece, right 24 of 26; Sonnet 26 of 26 for $0.008. (M2)
- Haiku looks at every new piece once. A "no" goes to the retry with its why ONLY if code found nothing to send, and
  its why is shown to whoever decides; it is strict about small things. (M2 for the strictness; the rule (G))
- The bad cases tested were plain ones. Whether a drawing is GOOD stays with the user. (M2)

## 10. Keeping a piece
- Card: name, what, states with lines, inputs, file, one still a state, both sets of test inputs, made for, cost,
  version, the user's yes or no. (M: the drawer named what a card lacks)
- Model-written code runs only in the page, with no network. In the app it is a file that runs what an agent wrote
  (`RUNS_CODE`). (M: the drawer)

## 11. A redraw by the user's note
- First ask whether code can do it: size, colour, place, time are rows, not drawing (skill `fix-note`, about $0.0004,
  3 s). (M: the fix)
- Only a new look or a new state calls the drawer: the order for that piece, the OLD file, the note word for word,
  "every other state stays", then checks and one retry. About $0.03 to $0.07 and 25 to 60 s. (M: the drawer $0.034,
  23 s; M2: a retry $0.067, 35 s - a note itself was not run here)
- Never overwrite: the new one is version n+1, the old stays for "put it back". (M: the fix 0 of 6 without)
- The new version waits for the user's approval; what reads it adjusts without redoing. (W)
- If the note does not say WHAT is wrong, ask one question with two choices. (M: the drawer - "not this" gave little)

## 12. What a piece costs
- One piece of 4 or 5 states that takes inputs: $0.048 drawn, $0.066 passing (with the retries). (M2)
- A new kind of 6 pieces: about $0.40 and 3 minutes of models, plus checks on the PC. (M2: cold test $0.37)

## 13. Never
- Never scheduling, captions or seconds in a piece. Never names or numbers of the example typed into the code.
- Never all pieces of a design in one file or one call. Never a whole-file repair for one bad piece. (M)
- Never "done" on code's word alone: stills, then the user. (M)
