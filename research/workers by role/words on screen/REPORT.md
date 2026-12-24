# Words on screen, roles against one worker: report (24 December 2026, 16:06 to 16:45)
The order: 21 s, 47 words with the second of each given (`wave1/order.md`). The result of a run is a score in the skill's own form (the same `kinetic.py` would film it). Nothing was rendered or looked at by anyone. All numbers are measured by code; prices are the program's API estimate. Model: claude-haiku-5-5 and claude-sonnet-5-6.

## In short
- For this kind, roles did not beat one Haiku. With the same code checks and repair, Haiku alone ended at 0 and 2 faults ($0.015-0.016); role sets with a Sonnet manager and its last look at 0 to 5 ($0.033-0.049; without the look 4 and 9); Sonnet alone at 0 and 0 ($0.068-0.093).
- What moved quality was code, not organisation: repairing the arithmetic faults in code (no model) took almost every run to 0. It is not safe on a clean score: it gave Sonnet's run A 2 new faults, so it must touch only the screens with a fault.
- A fix costs $0.001-0.004 with Haiku against $0.023-0.029 with Sonnet; the note was carried out 16 of 16 times.

| run | roles | calls | $ making | manager $ (share) | s making | faults: first, after model repair, + code | $ fix | s fix | $ per min |
|---|---|---|---|---|---|---|---|---|---|
| A | Sonnet alone | 3 | 0.093 | 0.000 (0%) | 57 | 1*, 0, 2 | 0.0233 | 12 | 0.248 |
| A2 | Sonnet alone | 2 | 0.067 | 0.000 (0%) | 45 | 3, 0, 0 | 0.0285 | 16 | 0.179 |
| B | Haiku alone | 2 | 0.016 | 0.000 (0%) | 144 | 8, 0, 0 | 0.0014 | 9 | 0.043 |
| B2 | Haiku alone | 3 | 0.015 | 0.000 (0%) | 128 | 1*, 2, 0 | 0.0026 | 22 | 0.039 |
| C1 | 3 roles by screen part | 10 | 0.041 | 0.024 (59%) | 111 | 12, 3, 1 | 0.0031 | 8 | 0.109 |
| C2 | 3 roles by screen part | 12 | 0.049 | 0.026 (53%) | 188 | 12, 5, 0 | 0.0037 | 24 | 0.130 |
| D1 | 6 roles, chain | 14 | 0.041 | 0.024 (60%) | 117 | 7, 1*, 0 | 0.0030 | 17 | 0.107 |
| D2 | 6 roles, chain | 13 | 0.042 | 0.024 (57%) | 158 | 10, 2, 0 | 0.0033 | 15 | 0.111 |
| E1 | 4 flat roles, code cuts | 11 | 0.042 | 0.025 (59%) | 126 | 12, 1*, 0 | 0.0027 | 16 | 0.110 |
| E2 | 4 flat roles, code cuts | 10 | 0.033 | 0.019 (57%) | 119 | 8, 0, 0 | 0.0027 | 16 | 0.087 |
| F1 | E, Haiku manager | 12 | 0.019 | 0.001 (8%) | 169 | 9, 7, 0 | 0.0012 | 23 | 0.051 |
| F2 | E, Haiku manager | 12 | 0.020 | 0.002 (10%) | 161 | 8, 5, 1 | 0.0014 | 24 | 0.052 |
| G1 | E, no last look | 8 | 0.023 | 0.013 (55%) | 88 | 5, 4, 0 | 0.0032 | 24 | 0.061 |
| G2 | E, no last look | 8 | 0.026 | 0.015 (55%) | 109 | 7, 9, 0 | 0.0032 | 24 | 0.070 |
| H1 | E, no manager | 8 | 0.013 | 0.000 (0%) | 96 | 9, 4, 0 | 0.0010 | 23 | 0.036 |
| H2 | E, no manager | 8 | 0.012 | 0.000 (0%) | 100 | 10, 3, 0 | 0.0012 | 20 | 0.033 |
| K | 1 Haiku, one call, code repairs (6 runs) | 1 | 0.0082 | 0 | 53-90 | 5.7, -, 0.2 | - | - | 0.022 |
| L | 4 flat roles, no manager, no model repair, code (6 runs) | 4 | 0.0060 | 0 | 28-36 | 10.0, -, 0.0 | - | - | 0.016 |

`*` = the film would not build at all; the count then hides every other fault. Faults include the old tool's own checks and the order's rules. Seconds making: 3 runs went side by side, so they are upper bounds. Fix faults are the ones already there (no fix added any).

## The sets, and which won
- **C** (3 big roles: words and layout; then movement, and colours+shapes, reading the layout): 3 and 5 faults. Worst.
- **D** (6 small roles by kind of knowledge, each reading the ones before): 1 (no film) and 2. Most calls, slowest chain, no gain.
- **E** (4 roles, none reads another; code cuts the screens, the sheet carries them): 1 (no film) and 0 with a Sonnet manager; 7, 5 with a Haiku manager; 4, 9 without the last look; 4, 3 with no manager. Best of the role sets, and with the code repairs 0 almost everywhere.
- E's files (the winner), exact headings:
  - typo: `screens[] n, poster, lines`
  - colour: `look(font, ground, text, colours); screens{n: ground, text, words}`
  - motion: `screens{n: enter, in, acts, marks, camera}`
  - shapes: `screens{n: shapes, rows(after)}`
- **Code cutting the screens** (sentence ends) removed a role and every cut fault. No role run had a screen-count fault.

## The manager
- Sonnet manager: 53-60% of the run's money (sheet about $0.016 for 1,200 words out; last look about $0.007). It read the order, then one line per screen. It never read worker files.
- The last look found two things code could not or did not: "four" was struck out although the count grows (D1), and the push entrance was why words came early (E2, the only run where a role set reached 0 on that fault). It did not say "ok" to a bad film in the runs read, except C1 (ok with 3 faults left).
- Haiku as manager: $0.0015-0.0019, but 7 and 5 faults. No manager at all: 4 and 3 at $0.012. So here the manager bought little; the last look is worth paying only for meaning, after code is green.
- Cache: the sheet in the system part was read back by the later roles (11,000-18,000 tokens a run). Largest Haiku call 5,200 tokens, far under 100,000.

## Haiku: what it does well
- Keeps the JSON form, keeps the words in order (one miss in all first answers read: B2 dropped "add", so "512" stood in its place), cuts 11 sensible screens alone, uses the named moves, carries out a note without touching other screens (0 other screens changed).

## Haiku: what it does wrong, as types
1. **A key that does not exist, and the whole film stops.** D1: `appear_at` on a screen; E1: `start`. Code can simply drop unknown keys.
2. **It cannot see size.** It stresses a word and another is still as tall, or it adds `stretch`/`grow` to a poster word: L3 `stretch` on "doubling." gave x -123..1163. These are most of all faults (of 217 in the first answers of wave 1: big word 78, early word 69, on each other 43, outside 18, contrast 4, no build 4).
3. **A name from one file that no file declares.** First try E1: `coral`. Cure: names live only on the sheet, code declares them.
4. **It cannot repair a fault whose cause is not in the message.** "'On' appears at frame 247, is spoken at 256" came back after two repair rounds; the cause is that `push` shows the first word early, which no worker was told.
5. **A repair trades faults.** G2: 7 faults before, 9 after.
6. **A move that says the opposite** (D1: strike on "four"). No code sees this.
7. **Sameness is avoided only between neighbours.** 11 screens used 5 to 10 different moves; most solo Haiku screens come in with plain "clear".

## What code could and could not check
- Could, with no picture: word on its second, frame, overlap every 0.1 s (the tool's own letter boxes), size of the big words, contrast, neighbouring moves, screen count and length, undeclared names, and a Node step through the timeline (`step.mjs`: names resolve, acts end in time, one screen at a time).
- Could repair (`autofix.py`, no model): push/turn to cut; a big word on its own line with weight 2.3; black, white or gold where a word cannot be read; a resizing act on an overflowing screen to punch, shake or underline; unknown keys dropped.
- Could not: whether the move acts the meaning, whether a shape helps (roles with a shape worker used dot rows for doubling more often: read in the files, not counted as quality), whether it looks good or dull.

## What the earlier one cost against this
- App run of this kind (Sonnet only, 46 s, with script writing, voice, stills judged): 874 credits = $0.874, about $1.14 a minute, 14.5 minutes. Its score-writing part alone (Composer, 465 credits) about $0.61 a minute; with judges about $1.02.
- Here: score only. Haiku alone + code $0.022 a minute; roles with Sonnet manager $0.09-0.13; Sonnet alone $0.18-0.25.
- Not a like-for-like win: theirs was looked at in pictures and had a picture judge; ours has passed code only. The script and word times were given.

## For a full minute of video
(guesses) 1. Code cuts screens, computes all sizes and places, keeps the colour names; the worker never writes a weight or a coordinate. 2. One Haiku per 20-25 s of screens, each told the last two screens' moves, or four flat roles if time matters (measured here: roles 28-37 s against 53-90 s for one). 3. One sheet for the story turns and hero, written once. 4. One Sonnet look at one line per screen, asked only about meaning. 5. Write into the tool's card that push and turn show the first word 9 frames early, or repair the tool.

## Measured, guessed, not done
- Measured: every number above, from `ledger.jsonl` and the check files. Two runs per organisation (six for K and L): too few to rank sets that differ by 1-2 faults.
- **Not held out:** the code repairs were written after seeing these faults and the last step was tuned on the K and L answers themselves. Before that step only 2 of the 11 finished K and L runs were at 0. Try them on a new order before trusting "0".
- **The code repairs flatten the design:** pushes become cuts, big-word screens all get the same shape (one tall word, small rest). Sameness may rise. Nobody has seen it.
- Not done: no render, no look, no sound; the owner has judged nothing; the note was not run on the K and L path; one changed organisation during the runs (colour names taken from the sheet; `wave1/E1_v1_first_try` is the run before it).
- All money of this kind's runs: $0.76.
- Run again: `python "research/workers by role/words on screen/run.py" <name>`, `wave2.py`, `autofix.py`, `check.py <score.json>`.
