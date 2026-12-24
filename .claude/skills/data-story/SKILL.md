---
name: data-story
description: How to make a data story by code - a vertical video of 45 to 60 seconds that tells ONE finding from real numbers with charts that move on the narrator's words, huge numbers, subtitles and a real voice. Use when such a video, or one chart of it, has to be made or repaired.
---
# Data story by code

A film is a folder with `script.txt`, `words.json`, `numbers.json`, `story.json` (and `voice.wav`). One program draws it. `DS` = `research/kinds by skill/data story`. **Read `DS/kit/CARD.md` before you write story.json: it holds every word the file may use.** A finished example: `DS/kit/example/`.

## 1. Paths, before anything
- Stay in the app's folder (where you start; do not `cd`) and use RELATIVE paths, in the Bash tool only: `python "research/kinds by skill/data story/kit/story.py" "research/kinds by skill/data story/<...>/<your folder>" check`. The full path has accents stored in an unusual way: the Write, Edit, Read and Glob tools, or a full path, fail or put files into a wrong twin folder. Write files with a heredoc in Bash.
- To look at a picture (allowed also when you may only write in your folder): `cp` it to `C:/Users/Quan/kinds-work/data story/look/<your name>/` and Read it there.
- Nothing that is heard is made, except the voice, once per script, through `DS/kit/make_voice.py`. No music, no sounds.

## 2. The way of working
1. **Numbers first.** Fill `numbers.json` from a source you opened (how: `DS/tests/online sources.md`), never from memory or a search summary. Read them twice. Write `unsure`: what the figures do NOT say (new cars sold is not cars on the road; a model is not a count).
2. **The finding** in one sentence. Test it: is it true at EVERY point you show, in the units of the table? Say sums out loud ("six years: 2013 to 2019") and write them into `how`.
3. **Script**: 110 to 135 words, 9 or 10 lines, one line = one or two short sentences = one picture. Line 1 carries the finding or a riddle, in at most 12 words: the cover stands as long as it is said. Then belief or before; the change, stop by stop; a riddle (not where the subject is grave); the turn; what it does not say; an end. At most 8 values besides the years, rounded for the ear ("ninety-seven of every hundred"), written as WORDS. A word like "only", "half", "never" must be true in the table.
4. **Seconds**: `python "DS/kit/make_voice.py" <folder>` (once; without a key it writes estimated seconds and says so).
5. **Plan** a table: line | what the viewer SEES | which number lands on which word | what is new. Ask of every row: with the voice off, is the claim still visible?
6. **story.json.** Then `python "DS/kit/story.py" <folder> check` until it works and every line it prints is repaired or explained in one sentence.
7. **`... stills`** makes sheets of the moments that matter (`out/stills 1.png` ...). LOOK at all of them. Repair. Look again. Two rounds at least.
8. **`... film`** (5 to 10 minutes: run it in the background and wait for it). Look at `out/sheet.png`, one picture a second.

## 3. What the code cannot see: ask it of every still
- **Is everything here true under THIS title?** The commonest fault of all: an old number under a new title, "real" over the guess, 2001 beside 2026 without the years.
- Does the title tell the result before the voice does?
- Is the thing that is spoken of the largest thing, and the coloured one? One hero, one colour, all film long.
- Is a third of the picture empty for more than a second?
- Does a little figure stand for what it is? People are people, dots are coins, cars or shares.
- Do the names under the bars stand there and fit?
- Is a small value visible? 0.3 beside 84 is a hair: give it its own poster (`part`).
- Could the first picture be the cover?

## 4. Recipes (all rendered and looked at)
**Cover**: a number that is there at once, a hundred things under it.
```
{"line":1,"paper":"night","title":"New cars in *Norway*","picture":{"kind":"number","value":"nor.2025","unit":"%","note":"of new cars have a plug","say":"ninety-seven"}}
```
**Belief, then truth**: the same bars twice; the old ones stay as dashed lines. Slate for the belief, black for the truth.
```
{"kind":"columns","was_word":"guess","bars":[{"name":"richest 20","value":"real.1","was":"guess.1","on":"eighty-four","hero":true}, ...]}
```
**A line that stops where the voice stops**, over three or four beats (`"same"`), each with its own title:
```
{"kind":"line","hero":"nor","unit":"%","top":100,"ticks":[50,100],"stops":[{"year":2011},{"year":2015,"on":"twenty-two","keep":true},{"year":2020,"on":"seventy-five"}]}
```
**The riddle before the turn**: `"marks":[{"kind":"guess","year":2025,"on":"Take a guess","until":"But"}]`: the next stop comes at least 1.5 s after it.
**A race**: only if places really change; stop it at the year of the change.
**How many times**: `times`, at most 14 copies.
**A span of years that is said**: `line` with `{"kind":"band","from":2013,"to":2019,"text":"6 years","on":"six years"}` (and `"allow":["6 years"]`), not a poster of words.
**The year as a poster**: `words` with "2001" when the time jumps.
**The end**: the finding again, larger than ever, or the two rivals side by side.

## 5. Traps
- `on` needs the exact words of the script, said while that picture stands; a word said twice needs `nth` or `line`.
- A line may only stop at years of the table. Between two far years it is dashed; no number stands there.
- The app's own word times (`engine/measure.py`) lose NUMBERS ("one hundred" is heard as "100") and guess the words behind them, seconds off. `make_voice.py` listens without digits: use its `words.json`.
- "not heard" words in its answer: their seconds are guesses; hang nothing on them.
- One call to the voice service = one of few a day. Finish the script BEFORE it.
- Two sources for the same fact differ: never mix them in one line.
- A rate of one year is not the fate of those born in it: "at the death rates of 2024", not "of children born today".
- Averages, models and estimates are called so ("about").
- Papers change with the story, not for decoration: at most five changes.
- Never repair the finished film: repair story.json.

## 6. When story.json is not enough
Three films drawn by hand code are in `DS/remake/poster`, `camera`, `coins` (each 220 to 260 lines on `DS/kit/kit.py`): a camera climbing a tower of coins, a hundred people who regroup, coins dealt anew. Judged best: `poster`; `DS/remake/JUDGED.md` says why. Such a film took an expensive agent about 40 minutes and two repairs. The parts: `kit/units.py` (people, coins), `kit/look.py` (going closer), `kit/lines.py`, `kit/bars.py`.

## 7. Not proven
Nobody has watched any film move, or judged the voice by ear: pictures were judged as stills, the voice by transcript. Maps, circles of different size, negative values and more than three lines are not in the kit. A real phone was not tried.
