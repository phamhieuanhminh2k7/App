# Data story by roles (24 December 2026, 16:06 to 16:40)

One order (ORDER.md): about 21 s, one finding (Norway 1.4 -> 97 of 100 new cars with a plug), a huge number, a line chart and a
columns chart that move on spoken words. The result is the kit's `story.json` plus the narration with seconds. Nothing was rendered
or heard. Faults are counted by `check.py`, which steps the kit's own timeline with dry pictures (Python, not Node: the form allows
it). Fix = the same note (FIX.md: start Norway in 2015, not 2011). 33 runs, 278 model calls, $0.88 at API prices.

## Table (means over the repeats; faults are listed run by run)
| run | roles | n | calls | $ making | manager share | clock making | faults first join | faults at end | $ fix | s fix | faults after fix | $ per min of video |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | Sonnet alone | 3 | 1 | 0.033 | - | 13-27 s | 0, 2, 0 | 0,0,0 (one needed 1 more call) | 0.025 | 12 | 1, 0, 0 | 0.093 |
| B | Haiku alone | 4 | 1 | 0.0038 | - | 27-39 s | 2, 2, 3, 1 | 2,2,3,1 | 0.0023 | 18 | 0, 3, 0, 0 | 0.011 |
| B+ | Haiku alone + code faults back to it | 4 | 2-3 | 0.0070 | - | + 20 s | as B | 0, 0, 0, 0 | - | - | - | 0.020 |
| C | narrator, charts, titles; Sonnet manager | 4 | 5-10 | 0.034 | 69-87% | 48 s alone, to 157 | 0, 0, 2, 7 | 0, 0, 0, 1 | 0.006 | 31-86 | 0, 0, 0, 3 | 0.097 |
| D | narrator + number, linechart, columns, timing, titles | 2 | 10-13 | 0.039 | 72-84% | 61-85 s | 5, 3 | 5, 1 | 0.0072 | 48-77 | 0, 1 | 0.11 |
| E | chain: facts, narrator, charts, titles | 2 | 11-12 | 0.042 | 68-73% | 120-130 s | 12, 6 | 1, 4 | 0.0073 | 53-65 | 1, 2 | 0.12 |
| F | C + better fault routing + one rule written by code | 3 | 6-9 | 0.038 | 77-81% | 139-176 s | 2, 3, 4 | 2, 0, 1 | 0.0066 | 56-60 | 0, 0, 1 | 0.11 |
| F-h | F, Haiku manager, last look only on a fault | 2 | 10 | 0.014 | 21-27% | 191-197 s | 4, 1 | 3, 1 | 0.0059 | 73 | 1, - | 0.039 |
| H | C, Haiku manager, last look only on a fault | 2 | 8-9 | 0.011 | 26-29% | 125-148 s | 4, 1 | 1, 1 | 0.0046 | 48 | 2, 2 | 0.033 |
| G | C roles, NO manager (sheet written once by hand) | 4 | 6-7 | 0.0065 | 0% | 115-136 s | 1, 2, 2, 1 | 0, 2, 1, 2 | 0.0032 | 55 | 1, 1, 2 | 0.019 |
The fix of A and B was made on their repaired result. B+ is B's own run plus the extra calls.
Also one each: H3 (D with Haiku manager) 1 -> 3 faults, $0.011; N1 (C, Sonnet manager, look only on a fault) 8 -> 6, $0.040.
Clock: runs went side by side and shared 7 slots, so long times are partly queueing. Only C1's 48 s was measured alone.

## Which won
- **Among the role sets: C** (three roles by what is on screen). Fewest faults, fewest calls. Do not split timing from the charts.
- **Over everything, for this job: one Haiku with code faults sent back** (B+). 0 faults in 4 of 4, a fifth of C's price.
  But its films are thinner: all 4 line charts have only 2 stops (C: 3 or 4), and the titles copy the card's example. My checks
  accept that. So B+ is "nothing wrong", not "as good".
- Sonnet alone is as clean as C at the same price and 3 to 5 times faster to make; C is only cheaper to FIX (0.006 against 0.025).
- **The first two C runs gave 0 faults; the next two gave 2 and 7** (and N1 8). Two runs are not enough to call a set good.
  The skill `role-workflow` quotes "3 roles 0 and 0 faults": that was the lucky half.

## The winner's files (C)
- narrator: `{"lines":[{"text","s","e"}]}`
- charts (reads narrator): `{"pictures":{"1":{"kind":"number","value":"nor.2025","unit","note","say"},"2":{"kind":"line","hero","unit","top","ticks","stops":[{"year","on","keep"}]},"3":"same","4":{"kind":"columns","bars":[{"name","value","on","hero"}]}}}`
- titles (reads narrator): `{"beats":[{"line","title","paper"}]}`
- code joins them, adds source and hero colour, turns line seconds into word seconds, writes the subtitles.
- sheet (manager): lines with seconds and word budget, which picture on which line and what it shows, names. It goes in the system prompt.
Best result to render if wanted: `C2/joined/` (story.json, words.json, numbers.json; the second of each word is estimated).

## Haiku's behaviour, as types (one real example each)
Good:
- **Numbers by reference are never wrong.** No invented, wrong-country or wrong-year number in any run.
- **Takes a fix.** It drops 2011 and rewrites; in C the files changed were the narrator plus the ones code named.
Bad:
- **Takes the form of what it reads over the rule.** Digits in the narration where the facts file or sheet had digits
  (E1 "Norway, 2025: 97 percent of new cars have plugs.").
- **Moves on a word that is not the number** when no line has it: D1's bars rise on "Others" and "China", the pen on "nearly all".
- **Does not know the drawer's rules it was not shown.** A year is said and no title or label shows it (F1, F3: the most common fault left).
- **Writes a thing twice instead of "same"** (N1, H1: two line charts).
- **Copies the example.** B3's titles are the card's example word for word. The example is about Norway too, which flatters every
  run here: a fair test needs an example on another subject.
- Unreadable answer: 1 in 236 calls (B2's fix).

## The manager
- It needs to read little: sheet call 1,600 tokens in, check call 2,500. But each costs $0.008 to $0.018, mostly hidden thinking:
  69 to 87% of the job. A Haiku manager makes the job 3 times cheaper with no clear loss (2 runs: too few to be sure; once it
  wrote the whole narration into the sheet, once it sent a fix note to the wrong role).
- **The last look did more harm than good by the code count.** It was right about broken English titles and a production note
  left in the narration ("No new numbers.", D1), which code cannot see. But its change went to Haiku with no repair round
  afterwards: faults rose in C4, D1, E2, F1, F4 (1 -> 3 in F1), fell in E1 and F5.
- A sheet written once by hand (G) removes the manager: $0.0065 a video, faults a little higher than C's end count.

## What code can check without a picture, and what it cannot
Can: every said number is in the table, is the right country and year, and is on screen at its word; bars rise on their own
number; bar lengths; overlaps, text cut or under subtitles; empty or still stretches; titles that tell a number early; lines,
pace, length, digits, forbidden claims; that the note was carried out. Cost: under 1 s a run, no model.
Cannot: whether a title is English or dull, whether a note to the maker leaked into the narration, whether the story is good,
whether a chart with 2 stops is worth watching, whether it looks right.
False alarms found and removed (all counts above are after): "one point four" heard as a lone "four"; "twenty fifteen
twenty-two" read as one number.

## For a full minute of video
- Keep the 3 roles. Give charts one call per chart (same role file form), not one huge one.
- The sheet and the fixed rules come from the skill, written once; no manager call for making. A Haiku look only for language, and
  always followed by one code repair round.
- Show on each role's card the drawer's rules that bit it: "a year that is said stands in the title or a label", "one chart, then
  "same"", "no digits in lines". Example on the card from another subject.
- Code should compute `on` itself (find the number's words in the narration): the pictures role then cannot get it wrong, and a
  missing number is the narrator's fault at once. This removes the largest type of fault. (guess, not built)

## Against the earlier result (Opus/Sonnet)
The app runs of the same kind cost 855 and 953 credits ($0.86, $0.95) for a 53 s film with voice, five Sonnet agents, about $1 a
minute. Here: $0.10 (C) or $0.02 (G, B+) a minute. NOT like for like: theirs had a voice (12 credits), drawn stills, picture judges
(260 credits) and a final judge who SAW it, and several kinds of picture over a full minute. Mine is 21 s, data only, unseen.

## Measured and guessed
Measured: calls, tokens, dollars (API prices as the program reports them), seconds, code faults, what each file holds.
Guess: that 0 code faults means a watchable film (nobody drew it); everything under "for a full minute". Small samples: 2 to 4 runs.
