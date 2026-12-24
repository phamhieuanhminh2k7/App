# Job H5 (the water of a town, 60 s) by the skill role-workflow v6 - 24 December 2026

Folder: `jobH5 v6/`. Same checker (`check.js`) for all three; all three made `frame(t)` item lists: (a), (c) as free
drawing code, (b) as a layout file read by a kit of ready drawings (`kit.js`, written by the designer).
"Code found none of what it looks for" is not "good".

| way | calls | $ making | min (model) | faults first try | tries to zero | $ fix | s fix | $ per video min |
|---|---|---|---|---|---|---|---|---|
| (a) one Haiku | 2 | 0.025 | 3.3 | 4 (13 with later checks) | not reached: 4 to 1 (13 to 10) | 0.0051 | 33 | 0.025 |
| (b) the skill | 3 (Haiku, Sonnet look, Haiku) | 0.038 | 1.8 | 0 (4 with later checks) | 1 call; final 0 after code edits | 0.0015 | 13 | 0.038 |
| (c) one Sonnet | 2 | 0.160 | 1.5 | 1 (5 with later checks) | 2 calls; final 4 left | not asked | - | 0.160 |

"Later checks" = three added after stills: words cut by the edge, the last line's numbers at least 46 px, a number
standing by another thing than its own. (a) and (c) got no further repair for them.

## What the stills showed that code did not (6 of (b), 6 of (a); (c) not drawn)
- (a): rain is two grey bars and a circle with a few faint drops; numbers are bare, no unit or name; thin pipes; the
  leak is an orange stick; three identical houses; the last screen shows half the town with reservoir and hills cut off
  and the numbers tiny.
- (b): every place is recognisable and each number says what it counts. But: the last screen is a small town in a
  mostly empty frame; the leak screen was a label alone in empty sky with the leaking pipe cut at the left edge;
  the leak first looked like any pipe (a puddle was added); "100,000 lost" had a number cut beside it ("300,000" half
  off screen); after labels were enlarged, "300,000 factory" stood beside the water tower, not the factory.
- The last repair (number beside its own thing) was made after the 6 stills were used: NOT SEEN.
- Stills show no movement. Nothing has been watched.

**Did (b) look better than one Haiku alone? Yes, clearly, in the places and the words. Not in the framing: both end
badly.** The gain comes mostly from the kit that the designer drew, not from Haiku or the Sonnet look.

The fix ("water tower up, top as high as the reservoir's; only the tower"): both did it in one call, wish check 1 to 0.
(b): only the tower row was taken from the answer; still 0 faults. (a): whole file rewritten; still its 10, none new.

## Smooth?
The model side: yes (no failed call, no unreadable file, job's own demands met by code in (b): pipes, gauges, numbers,
no number early). The designer side: no. I guessed `call()`'s arguments wrong once, and after the stills I edited the
kit about eight times (two of the edits crashed). The kit is where the faults and the time were.
The Sonnet look was 73% of (b)'s money; its three changes brought 4 word-size faults (removed by code). Whether it
made the picture better is not known: the version before it was not drawn.
Designer's own cost: about 55,000 characters of files and commands, about 14,000 tokens written for code and checks,
perhaps 30,000 with reasoning; at $10 a million about $0.30, many times all the workers. Not in the ledger.

## Places where I had to decide something the skill did not say
1. Which row of section 0 H5 is: "carrying one finding", "things moving that must agree" (one Haiku) and "new
   drawing" (a kit) all fit. I took one Haiku placing a kit.
2. No kit was at hand (only this skill and the tool page were to be read), so I wrote one.
3. What (a) is told. "Every limit is checked by code" goes in the order, but (a) is to have nothing of the skill. I
   gave (a) and (c) the checked limits as a plain list, which helps them.
4. One output form so that the same checks can read free code and a kit's data.
5. With a kit the "faulty piece" of a code repair is the kit, shared by every file: I changed it and re-ran all.
6. Whether checks added after stills bind the other ways, and whether those get another repair. I counted, no repair.
7. No stills are left to see a stills-driven repair ("4 to 6" in one sheet). I drew 4, repaired, drew 2.
8. Sizes: "large enough" (180 px), words (32 px), the point's numbers (46 px).
9. The narrator's lines, which pipes flow in each line, and what a gauge does, so that code could judge.

## Where the skill was wrong or unclear
- "one Haiku; quality OPEN" (moving things) beside "give ready large parts (a kit)" (new drawing): no tie-break.
- "A kit or card for this look exists (`research/kinds by skill/`): use it." Which one, for which look, is not said.
- "the word that carries the line is not a footnote": no number. My 32 px passed words that were tiny.
- "Present, inside the frame, clear of subtitles": nothing on words half off screen, a number drifting from its
  thing, or a screen that is mostly empty. All three were seen only in stills.
- "Fill and colours of later parts" is checked for later parts only; emptiness of any screen needs its own check.
- "then ONE code repair round; keep the better file": no rule for "better" when both are green.
- "A fault seen becomes a check, then a repair": no budget for drawing again.
- "`from role_run import call, call_many`": `call`'s order is `(run, role, model, prompt, out)`, not said.
- "move what code can compute out of the worker's job": followed to the end, the worker only places 11 points and
  picks lists, and all quality is the designer's code. The skill does not say what that costs.

## Wrong assumptions of a Haiku
- A named thing is enough in its smallest form (rain as bars, leak as a stick, houses all alike).
- A number alone says what it is ("500,000" without litres or houses), though the order said "litres per day".
- A label may stay up while the camera moves away and cuts it.
- A repair of the camera may trade faults (rain and river brought in, sewage then 164 px).
- It may move what nobody named (factory x, in the look's change; it did say so in `note`).
- A `note` is kept: in the user's fix it repeated the old factory change as if new (the file had not changed there).
- Sonnet too: showed 300,000 one and a half seconds before the voice.

## Not checked
Movement, sound, whether the flows read as water, (c)'s picture, (b)'s final frame after the last repair, a second run
of any way (one run each).
