---
name: raw-steps
description: How to turn one person's raw footage of MAKING something step by step (hands over a board or bench, long, waiting in the middle, the result at the end - cooking, engraving, repairing, assembling) into an upright short of 45 to 60 seconds that still feels like THAT person - rules read from their earlier videos, the steps under the picture that tick, the real numbers large at their word, waits as an honest clock or sign. Use when such footage has to become a short, or such a short has to be repaired.
---
# Making something, into a short

The viewer must be able to do it afterwards, and it must still be this person's film. `K` = `research/raw to short/kit`. `K/CARD.md` holds every word of `plan.json` and `edit.json`; the first lines of `K/steps.py` every word of the steps.

## 1. Before anything
- Work from the app's folder with RELATIVE paths, in the Bash tool (accents in the name; write files with a heredoc). Films, cuts and stills go to `C:/Users/Quan/raw-work/<your folder>/`, never into the app's folder.
- **Every heavy program through** `python "research/raw to short/day in pieces/tool/slow.py" <program.py> ...`: it waits for the PC's one place for heavy work. Over two minutes: in the background. Several steps in a row: one bash script, `slow.py "C:/Program Files/Git/bin/bash.exe" script.sh`, so you queue once.

- First of all: `ffprobe` the raw film. Is there a picture, how large, how long, which licence?
- Commands run from the APP's folder (the kit's card writes them as if you stood in the kit's folder).

## 2. The person first
`python "research/raw to short/day in pieces/tool/earlier.py" C:/Users/Quan/raw-work/look/<person> OUT <id of the raw film>` gives numbers and a sheet of stills for each EARLIER video. Write `PERSON.md`: always (A1..), never (N1..), prefers (P1..), at most 5 each, each something an editor DOES or leaves, with video and second. Then three decisions, from their videos and not from the topic:

| | list | counter | none |
|---|---|---|---|
| Who | teaches whole moves, long shots, says "how long" | writes little, cuts every 2 to 4 s, close pictures | rawness is the point |
| Under the picture | all steps; the one at work is open | a bar that fills, only the step at work | nothing: captions, at most 3 additions |
| `window` | 810 | 1080 | `"frame": "follow"` |

If the signs disagree: their words and letters decide. Long shots but nothing ever written on them = `none`; teaching aloud with numbers = `list`. And: does he open with the finished thing or with the job in one sentence? Then the look: `{"base": "calm", "change": {...}}`, made whole by `python "K/compare.py" look look.json`. `edge` = the ground under the picture: a colour of his clothes, table or screen, dark enough for white letters. `accent` = the colour he writes numbers in. With a list or counter `limits.moves_a_minute` begins at 0. `type.loud` = the letters nearest to his; `type.swell` 0 to 0.04 makes them fatter. Examples: `research/raw to short/steps/PERSON funk.md`, `PERSON laser.md`, `looks/`.

## 3. See, and find the steps
1. `slow.py "K/see.py" raw.mp4 SEEN`, then `slow.py "K/steps_find.py" SEEN raw.mp4`.
2. Read the SENTENCES of `SEEN/seen.txt`, look at the sheets, read `SEEN/steps.txt`. The proposals are only that: about half are right. Look at the stills there.
3. Choose 4 to 7 steps a viewer must copy. For each: its name (what the hands do, at most 16 letters), where it opens, where the hands are DONE, its number as said or readable, its wait.
4. Leave out: shopping talk, advertising, the machine running, the second batch, "like and subscribe". Leave IN: what to do without the machine, a mistake, a joke, if his rules want them.

## 4. Cut
`"pace": "natural", "frame": "window", "window": 810`. `python "K/cut.py" check SEEN plan.json` until TOGETHER says 45 to 60.
- A piece ends where a step is finished. One move, the most important, is shown whole.
- Begin a piece where the person begins to speak ("Okay, ..."), end it at a pause written in `seen.txt`; `near` when said twice. Else the join lies in the voice.
- **A wait that was filmed:** `"at": [from, to]` of seconds WITHOUT words, the same seconds in `speed`, so that 1.2 to 2.5 s remain. Words inside a fast stretch become noise and wrong captions.
- **A wait that was not filmed:** the sentence that says how long, then the sentence that says it is over ("it has doubled").
- Read-aloud numbers: take the seconds (`at`), the machine often misses a word of "91... 97... 100".
- His own burnt-in words ("shown at 8x speed", "10 minutes"): never speed that part up, never write the same beside it.
- The finished thing at the end: 5 seconds or more. If he opens with it: 2 to 5 s there too.

## 5. The steps
```json
{"look": "C:/.../look.json", "moves": [], "things": [], "turns": "auto", "captions": {"place": 0.468, "fix": {"heard": "right"}},
 "lasting": {"show": "steps", "form": "list", "at": 0, "end": "look at all", "steps": [
  {"say": "Knead", "at": 4.6, "done": "Look at that", "wait": {"value": "7 min", "at": 4.65, "until at": 6.4, "way": "clock"}},
  {"say": "Let it rise", "on": "about an hour", "done": "doubled", "wait": {"value": "1 h 30 min", "on": "an hour", "until": "it has doubled", "way": "sign"}},
  {"say": "Weigh", "on": "we want to divide", "done": "perfect", "numbers": [{"value": "97 g", "on": "97"}, {"value": "100 g", "on": "100", "start": "97"}]}]}}
```
- `on`, `done`, `until`: words of the CUT film (`base.cut.txt`), with `near` when said twice. `at`: its seconds.
- The tick comes when the HANDS finish, on "perfect", "there you go", or the next step's first word.
- `clock` only where the cut runs the picture faster (the code refuses it elsewhere); everything else is a `sign`.
- `end`: the first words over the finished thing. The whole list then stands there with its numbers: that is the part people photograph.
- LOOK AT "not heard in the cut film": find the second in the raw film where it is said, or take the number out.
- `captions.place`: 0.468 under 810; 0.60 under 1080.

## 6. Anything more?
Usually nothing. The list carries steps, numbers and waits. A drawing only for a reason hidden inside (the tension in a dough), and only for a person who would bear it. For "none": the number at its word, one slow push, one pen line under a word (`"captions": {"stress": "underline", "only": ["easy"]}`), nothing in the first seconds.

## 7. Look, film, check
1. `python "K/make.py" check base.mp4 edit.json`
2. `slow.py "K/make.py" look base.mp4 edit.json look.jpg 2 6 9 ...`: one second in the middle of each step, one just after each tick, one ON a stressed word, one at the end. Open it. Is the open step what the hands do? Repair, again.
3. `slow.py "K/make.py" film ...` until `DONE`; `slow.py "K/check.py" short.mp4 --listen`: no FAULT without a reason.
4. `python "K/compare.py" count short.mp4`; `slow.py "K/compare.py" sheet beside.jpg short.mp4`: open it.
5. Go through the person's rules one by one. Then: could somebody make it now? Say what is missing.

## Traps
- A step list made from the recipe and not from the film: every row must be seen.
- A name in the list that is only a noun ("Dough"): write what the hands do.
- Seven steps in 50 seconds: two of them last 2 seconds and nobody sees the hands.
- A number from your own knowledge (an oven's heat he never says).

## Not proven
Nobody has watched one of these shorts move or listened to it: only stills, numbers and machine-heard words.
