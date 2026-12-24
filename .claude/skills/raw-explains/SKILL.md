---
name: raw-explains
description: How to turn raw phone footage of ONE PERSON EXPLAINING one thing (a face or voice, often one picture for minutes) into an upright short of 45 to 60 seconds in which what the picture lacks is SHOWN - a mechanism drawn, an amount taken apart, a source on screen, a folder of papers - in the place where THAT person would put it, read from their earlier videos. Use when somebody's talk has to become a short, or such a short has to be repaired.
---
# One person explains, and the short shows it

Two questions make this short: **which sentence claims something nobody can see**, and **where does this person put a picture when they show one**. Colours and letters come last. `K` = `research/raw to short/kit` (its `CARD.md` holds every word of plan.json and edit.json), `X` = `research/raw to short/explains`.

## 1. Before anything
- Work from the app's folder with RELATIVE paths, in the Bash tool (accents in the folder's name; write files with a heredoc). Films, cuts and stills of people go to `C:/Users/Quan/raw-work/<your folder>/`, never into the app's folder.
- Every program that draws, cuts, listens or opens Chrome goes through `python "research/raw to short/day in pieces/tool/slow.py" <program> ...`: it waits for the PC's one place for heavy work, often many minutes. Put several commands into one turn: `slow.py "X/tool/batch.py" jobs.txt` (one command a line; ` #go on` at the end of a line = go on if it fails). Run it in the background; write the next files meanwhile.
- Say what you SEE on a sheet, after opening it.

## 2. The person: where does the subject go?
`python "research/raw to short/day in pieces/tool/earlier.py" C:/Users/Quan/raw-work/look/<person> <out> <id of the raw film>` gives numbers and one sheet for each of 5 to 8 EARLIER videos (`<out>` = a folder beside your work). Look only for this: when they show something that is not in front of the camera, are they away meanwhile, in front of it, or beside it?

| They do | `stage` | Then |
|---|---|---|
| the thing alone, they are gone meanwhile; or nothing at all | `whole` | few shows, each 5 s or longer, in and out as THEY do it (`"turns": null` = hard; `"auto"` with the look's `turns` set to `soft` or `slow fade` = dissolves), long untouched stretches |
| they stand cut out in front of it | `cut out` | many, he changes size and side, his own room comes back between |
| two pictures together, all the time | `split` | the lower part is never empty: it needs a picture for EVERY sentence |

Never choose the stage because it looks modern. Then count: shows a minute, the shortest and the usual time one stays. Then write `PERSON.md`: always (A1..), never (N1..), prefers (P1..), each with the video and second that shows it. Two examples: `X/PERSON picot.md` (whole), `X/PERSON docpop.md` (cut out). Last the look: `{"base": "calm", "change": {...}}`, made whole by `python "K/compare.py" look look.json` (it overwrites the file, also when it then refuses: keep a copy). Set its `limits` from their numbers: for few long shows `"still_at_most": 20` to 30, `"inserts_share": 0.45`, `"moves_a_minute": [1, 5]`.

## 3. The script
1. `slow.py "K/see.py" raw.mp4 SEEN`. Read the SENTENCES in `SEEN/seen.txt`.
2. Mark every sentence: **talk** (chat, opinion, joke, verdict: nothing), **already shown** (it is in the picture or in their hand: nothing), **wants a picture**. `research/raw to short/pack/READING.md` is a ready reading; it is shy and misses claims of the kind HOW ("happening just off camera"). Look for those yourself.
3. Choose one claim, its example, the doubt, the verdict: 45 to 60 s. Leave out what is distressing (a hurt child, violence, death), also when it is only a plot. A picture of theirs already inside the raw film stays and is not covered. A stretch without words (`"at"`) may open the short.
4. Take the strongest "wants a picture" up to the person's limit.
5. plan.json: `"pace": "breaths"` for a slow talker, `"natural"` for a fast one (over about 170 words a minute). Wide footage: `"frame": "window"`, `"window": 860` for whole and cut out (what they hold beside the face stays in the picture), `760` for split. Upright footage: `"frame": "auto"`. End pieces at a pause; if the log says a join cuts into a word, try `"repeats": false` or begin the piece one word earlier. `python "K/cut.py" check SEEN plan.json` is free; then `slow.py "K/cut.py" SEEN plan.json base.mp4`.

## 4. What is shown, and with which part
| The sentence | Part |
|---|---|
| an amount, a split, how it works, what is hidden or outside the picture | drawn (below) |
| a study, book, article | thing `page`: only the quoted line stands in letters, the rest are grey strokes. Never invent a line or a title |
| many sources, one matters | thing `folder` (lies as folder, pile, row or stack, by the look) |
| one number; a sum; bars; a place | the kit's `number`, `sum`, `chart`, `map` (`K/card things.md`) |

```json
{"thing": "page", "from": "a study of", "to": "mental health", "title": "A study of over 33,000 people", "source": "Australia", "line": "the quoted words", "mark": "words of it", "on": "found", "wide": 0.8}
{"thing": "folder", "from": "the researchers said", "to": "social connections", "say": "the study", "line": "...", "mark": "...", "comes on": "just", "on": "creates"}
```
A folder needs about 4 seconds.

**Drawing.** `python "X/tool/explain.py" words base.mp4 WORK` writes the clock and prints the numbered sentences. Write `mine.js` (your drawings as functions) and `mine.video.js` (the scenes, without a hole from 0 to TIMES.length); examples: `X/drawings/picot.js`, `docpop.js`; words: `X/app run/card for drawings.md`. `python "X/tool/subject.py" WORK mine.js SHAPE dry` runs it without a picture in a second, free, no waiting: do it until it says "the drawings run". Then `slow.py "X/tool/subject.py" WORK mine.js SHAPE look 9 11 13` for stills, `... film` for the film. SHAPE: `page` (whole: draw in y 100 to 1380), `back` (behind the cut-out: y 330 to 960), `low` (split: y 840 to 1420). Paint the ground of all 1920 lines; captions stand outside these. The names GROUND, PAPER_, INK_, ACCENT, SECOND, TEXT_ take your look's colours when `look.json` lies in WORK.
- Draw the CLAIM, not the nouns. "Just off camera" is no camera: it is a calm kitchen inside a frame; the frame shrinks, and beside it lie the broken plate and the chair.
- Three states: before; the change ON its word; stillness.
- Drawn as THEY show things: a man who shows comic pages gets panels in ink on a page; one who scribbles gets fat lines, a ring, an arrow.
- Large; few letters; only numbers that are said.

## 5. edit.json
```json
{"look": "C:/.../look.json", "turns": null, "moves": [], "stage": {"show": "whole", "top": 470, "film": "WORK/page.mp4"},
 "things": [{"thing": "subject", "from": "It's only about 130", "to": "10 pages long"}], "captions": {"place": 0.752, "fix": {"heard": "right"}}}
```
(`top` only for wide footage in a window; upright footage fills the phone.) cut out: `"stage": {"show": "cut out", "film": "WORK/back.mp4", "person": [{"at": 0, "room": true}, {"on": "word", "size": 0.48, "x": 0.24, "foot": 1}, {"on": "word", "room": true}]}`, captions `"place": 0.145`. `room` = the real room is back. **x = size / 2 or 1 - size / 2**: the picture touches the edge of the phone. When the raw film cuts the face at its right edge, stand them at the right (and left at the left). No `subject` things: the film is behind them by itself.
split: `"stage": {"show": "split", "top": 70, "film": "WORK/low.mp4"}`, captions `"place": 0.77`.

First `slow.py "X/tool/explain.py" cutout base.mp4 out.jpg 5 20 40` when you want to cut out: look at hands, hair, and what they HOLD. A thing in the hand is lost with the room.

## 6. Look, film, check
`python "X/tool/explain.py" check base.mp4 edit.json`; `slow.py ... look base.mp4 edit.json look.jpg 1 9 13 ...`; open; repair; `... film base.mp4 edit.json short.mp4`; `slow.py "K/check.py" short.mp4 --listen`; `slow.py "K/compare.py" sheet beside.jpg short.mp4`; `python "K/compare.py" count short.mp4`. Open the sheet beside the original and go through the person's rules one by one.

## Traps
- Something is shown on every sentence. Then nothing is stressed, and the person is gone.
- The drawing begins with its result: nothing is left for the word.
- A picture over what they hold up: the real thing is always better.
- A drawn page of a real book or study with words you made up, a portrait of a real person: never.
- Captions over a drawing's edge: `"lines": 1, "max_chars": 36`.
- Two persons with one stage and other colours are the same short twice.

The film's sound level is raised to about -16 LUFS by `film`; its noise rises with it.

## Not proven
Nobody has watched one of these shorts move or listened to it: stills, numbers and machine-heard words only.
