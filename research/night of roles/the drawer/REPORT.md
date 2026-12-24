# The drawer: who draws the small pictures (night of 24 December 2026)

1. The missing seat is solved by one Sonnet call: it draws all of a video's pictures, new subject or not.
2. A new drawing costs about 2 cents and 13 seconds of model time. 13 of 13 showed their states in stills (one hill the wrong colour).
3. Three silent videos to watch: `bees.mp4`, `loan.mp4`, `forget.mp4` (about 32 s each).
4. Price per video minute: bees $0.27, loan $0.29, forget $0.22. Two thirds is drawing, one third Opus's plan.
5. Haiku also draws them well when Sonnet writes it an exact order, but the order costs as much as the drawing.
6. Haiku putting ready parts together costs a fifth of a cent and looks poor: 1 good of 13.
7. One drawing now lives through several screens: it keeps its place and changes state on the word (the spoon, the jar).
8. The library gave nothing across unlike subjects (the third video reused 0 of 4). On a second money script it gave 2 of 4.
9. A new drawing you dislike costs 3 cents; "rounder everywhere" costs almost nothing; "keep it on longer" too.
10. Still weak: much empty space, no camera movement, small words under big pictures, lone words.
11. Judged by stills, by me (a Sonnet). Nobody watched them move. Nothing is heard: they are silent.
12. Not in the prices: the rounds of tries (all model calls tonight $1.28) and my own work as lead (several times that).

## The ways side by side (the same 13 drawings; API prices, `runs/*/ledger.jsonl`, retries included)
| way | dollars a drawing | model seconds a drawing | wait for one video's drawings | stills |
|---|---|---|---|---|
| a. Sonnet, one call a drawing | $0.028 | 18 | 20 to 35 s | 13 of 13 good |
| b. Sonnet, one call a video | **$0.021** | **13** | 45 to 65 s | 13 of 13 good |
| c. Sonnet writes an exact order, Haiku draws | $0.021 (order $0.019, Haiku $0.002) | 29 | 65 to 115 s | 13 good; one small; code still faults 2 |
| d. Haiku puts ready parts together | $0.004 | 30 | 25 to 65 s | 1 good, 5 crude but readable, 7 wrong |
- a, b and c look alike: flat, bold, friendly, clear at phone size. Sheets: `stills/<way> <video>.png`.
- d fails on anything with a shape of its own (spoon, brain, book, plant, flowers, banknotes). Its bees are dots.
- c's Haiku is good number for number. It pays only if one order were reused many times; redraws do not do that.
- Code's checks passed d drawings that stills showed to be wrong. Stills (or your eye) stay needed.
- e (library first) is not a way of drawing: it is the lookup before b. Below.

## The videos (b drawings, C's words tool, one render each)
| video | length | Opus plan | drawings | typesetter | total | per minute | new / reused |
|---|---|---|---|---|---|---|---|
| bees | 31.3 s | $0.042, 19 s | $0.095, 61 s | $0.002 | $0.138 | $0.27 | 5 / 0 |
| loan | 32.1 s | $0.051, 26 s | $0.102, 65 s | $0.002 | $0.155 | $0.29 | 4 / 0 |
| forget | 31.7 s | $0.042, 21 s | $0.072, 46 s | $0.002 | $0.116 | $0.22 | 4 / 0 |
Render about 45 s each, plus waiting for the PC's one lock (23 to 104 s).

Seen wrong, in stills:
- bees: the jar fills on "picture a full jar" and empties on "fill it"; on its return it passes through "full"; one word leaves early.
- loan: the snowball stands still about 4 s; its green hill came out orange (no green in the colour set); "20%" is tiny.
- forget: the ice cube as "memory" reads as a box at first; it sits unchanged for 5 s at the start; three words leave early.
- all: the picture uses the upper half, words the lower third, much is empty; lone words ("THEN", "BUT") stand small.
Against yesterday's paper video: now there are real things (bees, jar, globe, snowball) for a new subject. There is still
no true-scale journey and no camera going into a thing.

## The library
- Found after planning (Haiku, $0.0004, 3 s): loan 0 of 4, forget 0 of 4 reusable. Unlike subjects share nothing.
- A second money script ("saving", planned with the library's cards shown to Opus, no video made): 2 of 4 reused
  (the coin plant, the snowball). Haiku's lookup on that plan found the same two.
- Showing the cards costs about the same plan ($0.044 to $0.052). On loan and forget, Opus reused nothing and invented anew.
- Cards of 13 drawings: `lib/cards.json`, files beside it.

A card must hold: what the thing is (plain words); every state with the line of what is SEEN; what moves; the label and
whether it can change; the colour ROLES it uses; its file; what it was made for and what it cost. Still missing from the
cards, and needed: a small picture of each state, the owner's yes or no, and words to search by.
Reuse is only real when the states match: "similar" is refused.

## Price from the first video of a kind to the tenth (32 s videos)
| video of one kind | reused | Opus | drawings | total | per minute | how sure |
|---|---|---|---|---|---|---|
| 1st | 0 of 4 | $0.045 | $0.090 | $0.14 | $0.26 | measured (three times) |
| 2nd | 2 of 4 | $0.045 | $0.045 | $0.09 | $0.17 | one plan, no video |
| 10th | 3 to 4 of 4 | $0.045 | $0.00 to $0.02 | $0.05 to $0.07 | $0.10 to $0.13 | guess |
| any new subject | 0 | $0.045 | $0.090 | $0.14 | $0.26 | measured |
From there Opus is the bill; the earlier report's cheaper planner from a sheet ($0.03) is the next step, not tried here.

## What the orchestrator must write so a drawing is one motion (`plan.py`; it did this at the first try)
- One name and ONE build of the thing, then its states in order, each a line of what is SEEN.
- What moves between the states.
- When it is on screen (word to word, more than once if it returns) and where (big, low, top).
- The word on which each state arrives.
Code does the rest: one function of time gives place and state, so it travels and changes without a cut. Code also
moves a picture's change to where the voice breathes, and pulls a state forward so it is seen for at least 1 s.
To tell it next time: never put the last state on the last word; change something at least every 3 s; name colours by
role (accent, second), not "green".

## Three notes (`fixes.py`; checked by stills, not rendered: a render adds about 45 s)
| note | who | dollars, seconds | what happened |
|---|---|---|---|
| "I don't like the snowball, draw it another way" | Haiku router, Sonnet redraws with the old file | $0.034, 23 s | new hill and ball; old file kept. Only somewhat different: say WHAT is wrong |
| "rounder and friendlier everywhere" | Haiku router, one style sheet in code | $0.0002, 2 s | every drawing, none redrawn. Rounder boxes and shapes; "friendlier" (faces) it cannot do |
| "the flowers stay through the next two phrases" | Haiku router, code | $0.0005, 4 s | done. The jar lost its second showing and the user should be told. Haiku's word number was wrong (31, code counted 70) |
Sheets: `stills/fix redraw.png`, `stills/fix round.png`, `stills/film bees fix stay.png`.

## What is not proven
- One run of each way; 13 drawings; judged by one reader in stills; the owner has judged nothing.
- The scripts are mine and concrete. An abstract script ("trust", "freedom") was not tried.
- Model-written drawing code runs inside a fence I wrote (no imports, no files); it was not attacked.
- In the app this is a new tool of files that run what an agent wrote (`RUNS_CODE`).

## Files
`drawer.py` (the fixed form, checks, style sheet), `compose.py` (the parts for d), `plan.py`, `ways.py`, `stage.py`,
`video.py` (`build|still|render <video>`), `library.py`, `fixes.py`, `sheet.py`, `look.py`, `lib/`, `plans/`, `runs/`,
`videos/`, `stills/`, `DRAWER SKILL (draft).md`. No engine, preview or skills file was changed. No commit.
