# Words D: one thing carried through the whole video (24 December 2026, night)

1. Watch `video v3.mp4`: your paper script, your voice take. `side by side.png`: yesterday on top, this below.
2. One sheet of paper now lives from the first word to the last: folds, becomes a block, a column, with a finger, a hand,
   the Burj Khalifa and the Moon beside it, then falls back to a line and comes back. The plan chose all of it itself.
3. Cold test `video cold.mp4` (silent): a new script, a seed that becomes a tree. Nothing in the code changed.
4. One making: $0.070 paper (47 s), $0.041 seed (28 s): about $0.09 a video minute.
5. Drawing a new thing, once: about $0.21 (Sonnet wrote it, then corrected it once).
6. A note from you: under a tenth of a cent, 2 to 4 seconds (plus a render). All three test notes worked first try.
7. Yesterday is still better in stills: words printed large ON the paper, a thing that fills the screen, a big Moon,
   a giant EVERY THING, a cleaner look (pale paper on blue), folds that read more clearly.
8. My paper drawing is red with stripes because the plan chose red. "Make it white" is one note.
9. Judged by stills and by code over every frame. Nobody watched it move or listened.
10. Start 20:35, v3 at 21:07 (much of it waiting for this PC's lock). Models about 2 minutes, render 2.5 to 3.

## Which files
Script `kinds by skill/words on screen/remake/script.txt`, seconds `remake/times.json` (copied to `times yesterday.json`),
voice `words on screen/voice/order1/voice.wav`, unchanged: the one under yesterday's `remake/hero/remake voice.mp4`.
`flow.py` workflow, `stage.py` the carrier's stage, `drawings/`, `kin.py` (copy of the words tool, 4 small changes), `runs/`.
`python "research/night of roles/words D carried/flow.py" make NAME TIMES.json | build NAME | look NAME out.png | video NAME out.mp4 | fix NAME NEW "note"`

## How the carried thing is ordered
- Opus, one call, in lines: THING (name, every form it takes, colour, unit of size), BESIDE (name = true size),
  then per phrase: key word, ground, place (low, high, left, right, small, full, off), what the thing IS and on which word,
  what stands beside, one act (press, spring, hit, shake, strike...). Named states, no numbers for pixels or seconds.
- Sonnet, once per thing: a drawing in a fixed form: 2 to 5 continuous numbers ("knobs"), size(), draw(), neighbours.
  Solids, sides, lit tops, shadow and a slight turn are ready pieces it must use.
- Haiku, ONE worker for the whole video: the knob values on spoken words. One Haiku reviewer against Opus's lines.
- Code sweeps every knob before the drawing is used (breaks, empty pictures, wrong size, jumps).

## How it is held and joined
One function draws it over all screens. Code gives every number a spring (knobs, its box, neighbours, squash), so place,
size and speed carry over each join by construction: no hand-made handover. Neighbours are drawn at true scale, so the
camera "follows": the column keeps its size, the hand and the building shrink. A neighbour comes in only as the thing
grows toward its size (without this the thing vanished to a dot: 16 blank frames). Words get the room the place leaves.
A word belongs to one owner: printed on the thing or falling on it, it is not also set as text.

## Price (API prices, `runs/*/ledger.jsonl`; my own work as lead not in it)
| seat | model | paper | seed |
|---|---|---|---|
| orchestrator | Opus, 1 call | $0.062, 25 s | $0.037, 16 s |
| carrier worker + reviewer | Haiku | $0.0070, 56 s | $0.0039, 32 s |
| layout | Haiku | $0.0009, 7 s | $0.0002, 3 s |
| one making | | $0.070 ($0.089/min) | $0.041 ($0.090/min) |
| drawing, once | Sonnet, 2 calls | $0.213, 124 s | $0.206, 106 s |
Fixes: blue $0.0003 2 s, slower middle $0.0005 4 s, drop after phrase 3 $0.0004 2 s. One Haiku call, code applies it.
My lead work: about 40 minutes, about 500 lines of code (an estimate, many times a video's price).

## What the every-frame checks found (1423 frames; final paper video)
Blank frames 0 (was 40). Screen opening on one small word 0. Same word twice 0 (was 37: repeated "nothing", now the
earlier one fades; that leaves a gap in the lines). Words on words 0 (was 7). Words on the thing 7 frames (the folding
flap). Sudden changes of the thing: 8 frames (the burst on "everything", which is meant; the Burj Khalifa and space
coming in fast). Seed video: 4 frames words on words, 4 words on the thing, 0 jumps, 0 blanks.
What the checks did NOT see and stills did: lines running out of their room onto the thing; a slam entrance
throwing a huge ghost word over the screen; a "lift" act pushing a word into the line above. All repaired in code.

## Weak, and not proven
- Readable words are small in some screens; "full" puts words over the tree in the seed video.
- "It grows too fast": Haiku picked which phrases to slow; whether the pace now feels right is not judged.
- The catalogue of places and acts was written by me knowing yesterday's video (HANDS presses, throws).
- The check for jumps lets act frames pass. One run per video.

## For the skill `orchestrator` (orders, ready to paste)
- Before the moments, decide: is there ONE thing the whole story can live on? Name it, every form it takes, and the true
  size of the few real things beside it. If there is none, say none.
- For every phrase say what the thing IS, as a visible state changing on a named word. It changes form; it never becomes
  an unrelated object. A callback gives it an earlier form again.
- Put the story's picture in the thing, the words beside it. Say where it stands (below, above, at a side, small, filling).
- Word acts that touch it (press, spring, hit) are yours to order; the word then belongs to the thing alone.
- Never give pixels, sizes on screen or seconds for it: one worker gives its numbers, code springs and places it.

## For the skill `words-on-screen` (orders)
- One carried thing per film when the script allows. One function draws it over the whole film; screens enter by cut.
- Draw it from a few continuous numbers; let code spring them. Never draw it again per screen.
- Give it depth: lit top, darker side, a contact shadow, a floor, a slight turn.
- A column never thinner than a quarter of its height; true scale belongs to the neighbours, not to the width.
- Print on it what yesterday printed large (number, word) and keep that face big.
- The room for words is what the thing leaves free; lines shrink to it. No screen opens on one lone small word.
- Look at every screen: a check of every frame does not see ugliness.
