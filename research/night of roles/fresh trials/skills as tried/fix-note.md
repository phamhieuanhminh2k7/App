---
name: fix-note
description: How a user's note on a finished video ("too big", "warmer", "I don't like this") is carried out cheaply and without breaking the rest, in ANY workflow of this app - one Haiku reads it into a form, code finds the owner and writes the value, code compares before and after and refuses, a stronger model only draws what is new. Use when a note has to be applied, or when a workflow is designed and must be fixable.
---

# A note on a finished video

Two things matter to the owner: price and time, "not in aspect that is making the video, but fixing the video" (owner's word).
Marks: M = measured (table in `research/night of roles/the fix/REPORT.md` unless another report is named), O = owner's word,
G = guess.

## Before there is any note: the video must be fixable (orders for whoever designs a workflow)
1. Keep the video as ROWS: every thing on screen with its words from-to, place, size, offset, colour, speed, label,
   states, and every screen with its words. A note changes rows; drawing code reads them. (M: 117 of 120 on rows)
2. Never type a colour, a place or a size inside a drawing. A note cannot reach it. (M: "pink flowers" invisible;
   `sonnet makes haiku fixes`: "warmer" failed where colours were typed)
3. What hangs on a thing is worked out from it, never placed by itself: label, neighbour, arrow, pipe.
   (M: `sonnet makes haiku fixes`: "move it" 0 of 9 with typed pipes; 6 of 6 here)
4. Every state has a name and the spoken word it starts on. No seconds. (M: earlier/later 12 of 12)
5. Keep the version before each note. "Put it back" needs it. (M: 0 of 6 without, 6 of 6 with)
6. The note arrives with the second the player stands at. "This" means that. (M: "don't like this" 0 of 6 without)

## The path
### a. Read (one Haiku call, about $0.0004, 3 s)
7. Give it the video as one line a screen (number, seconds, words said, things shown with colour, place, label,
   states), the second, the earlier note, and the note. Never the drawing code. (M)
8. It answers a form only, one entry a wish: kind, target, name, screens, direction, spoken word, text, and what it
   assumed. It changes nothing. (M: 85/3/32 with the file and the note, 117/0/3 with form and code)
9. Kinds: size, colour, move, time, speed, energy, simpler, remove, add, idea, text, longer, look, undo, nothing. (M)
10. No question back and no approval step: go on with the guess and say it in one sentence. (O)
11. "I don't like this" and nothing more = another idea for the thing at that second. (G; judged right 5 of 6, the
    drawings weak)
12. A thing the video does not have: change nothing, say so. (M: 6 of 6)

### b. Repair the reading (code, free)
13. Match names against the video's own; an unknown name is sent back once with the list. (G)
14. "The X part" is where X is SAID. (M)
15. A size, colour, move or speed of a picture holds for its whole time on screen, not one screen of it; a label keeps
    the screens named. (M)
16. "Later, on word W" goes by the screen where W is said; "the second time" picks the second W. (M)
17. A named tag or step of a thing is a state: move the state, not the text. (M)
18. Read the note a second time for words that cannot mean two things (too big, slower, earlier, get rid of, a colour).
    A form that says otherwise goes back once. Never refuse a colour that the note mentions as the present one. (M)

### c. Write down what may change (code, before anything changes)
19. From the form alone: which rows, which fields, which screens. Add what follows by nature: what hangs on the thing,
    and the words' room when a picture comes or goes. (M: without the words line 4 good fixes were refused)

### d. The value
20. Code turns every relative wish into a number at once ("bigger" = x1.3, "much" x1.6, "a little" x1.15) and writes
    it. The note is never read again. (M: `skill/trials/jobH4 v2`: 30 m instead of 10; `minecraft story`: 5 of 5 undone)
21. A mood ("warmer", "serious") is a table from name to name in code, with the text colour flipped on dark grounds. (M:
    6 of 6, $0.0004)
22. Calmer = slower, no acts, soft way in; never remove the picture for it. (M: `words A orchestrator` lost one)
23. Simpler = take away neighbours, label, act, extra states; keep the thing. (M: 4 to 6 of 6, the weakest type)
24. Longer = stretch the thing; what stood there starts after it. Say what was lost. (M; saying it: G)
25. A state moved past another removes the passed one, or it is overtaken at once. (M)
26. Only "add" and "another idea" call a maker (Sonnet, about $0.012, 12 s): a drawing in the app's fixed form, one
    retry with the fault if it does not run. Code finds it a free spot, or gives it the old thing's screens. (M: 12 of 12
    by rows; their look not judged good)
27. If a model must edit a file, it gets the old file and gives the WHOLE file back (M: `haiku lab` 100%, "only the
    changes" 50 to 60%), and code takes only the allowed fields from it. (G)

### e. Compare (code, free). Refuse rather than pass
28. Lay every moment of before beside after. Anything outside the list of rule 19 = refuse. (M)
29. Nothing changed = refuse. Never say "done". (M)
30. Then DRAW before and after at three seconds of the change and refuse if nothing is visible or something newly
    crosses the edge. Rows alone passed 12 wrong fixes of 76 drawn. (M)
31. Cap a size by the drawn box before writing it, words as well as pictures. (G: the main failure, cure not run)
32. A renderer that cannot show a change (words other than the voice's) must say so before anything is written. (M)
33. On a refusal read once more with the fault named; then tell the user nothing was changed, and why in plain words.
    (M: the retry; the sentence: G)

### f. Say it
34. One plain sentence by code: what changed, where, what was assumed, what was lost. Not the fields' names. (O: plain
    words; the sentence in `path.py` is still rough)

## Do not
- Do not hand the whole file and the note to a model and keep what comes back. (M: 32 of 120 wrong by rows, 47 on screen,
  $0.0033, 18 s)
- Do not send a note about size, colour, place or time to the agent that made the thing: it has nothing to judge. Send
  it only what must be newly made. (M for price and rightness; this changes the app's rule today: ask the owner)
- Do not trust "code found no fault". (M: rows said right, the picture said wrong 12 times)

## Numbers to expect (M, three videos, notes written by the builder of the path: a stranger will do worse)
$0.0005 and 4 s without a drawing; $0.013 and 13 s with one; about 9 of 10 right, the rest refused or wrong.
Movement (speed, calmer, livelier) has been checked as rows only; nobody has watched it (G).
