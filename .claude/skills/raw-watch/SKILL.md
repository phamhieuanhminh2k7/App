---
name: raw-watch
description: How to turn raw phone footage in which nobody, or hardly anybody, SPEAKS into an upright short of 30 to 45 seconds that still feels like THAT person - an animal, water, a road, a machine that one just watches, or a move shown with the whole body or the hands. Finds the moments by eye and by code instead of by words. Use when such footage has to become a short, or such a short has to be repaired.
---

# Raw footage without words -> a short

Two kinds, one way of working. **Watch**: one looks at something (an animal, water, a road). **Body**: somebody shows a move ("do as my body does"). If the person talks most of the time, this is the wrong skill.

Tools: `research/raw to short/watch/tool/`. Run everything from the app's folder. Heavy steps (`look`, `hear`, `film`) go through the line (`said`, `close`, `check` and `look --quick` do not), one at a time:
`python "research/raw to short/watch/tool/slow.py" "research/raw to short/watch/tool/eyes.py" look RAW.mp4 OUT`
`OUT` and films lie outside the app's folder. **Every second you write is a second of the RAW film.**

## The steps
1. **See.** `eyes.py look RAW.mp4 OUT` (add `--body` for a move, `--place` for a film without any figure: water, a forest, a road). Measures movement, stillness and sound, picks 16 to 72 stills where something changes: `OUT/stills/sheet N.jpg`, and the form `ASK.md`. Then `eyes.py hear OUT`: the few spoken words, if any.
2. **Name.** Look at the sheets, write one line for each still as `ASK.md` says into `OUT/said.txt` (put your subject where `{subject}` stands). Then `eyes.py said OUT OUT/said.txt` -> `OUT/watch.txt`: stretches with their seconds. READ THIS.
3. **Choose** 3 to 5 stretches (below).
4. **Look closer** at each, two seconds longer on both sides: `eyes.py close OUT from to 0.5` -> `OUT/close from-to.jpg` (at most 48 stills). Only now fix the seconds in and out, and every moment you want to count or write about. `watch.txt` is right about WHAT, but its edges are off by one to two seconds, and small far subjects are often named wrongly (front for back).
5. **The person.** Rules, written voice, limits, skin from 5 or more of their EARLIER videos (form: `research/raw to short/watch/person/`). No earlier videos: say so, take no written lines, use the plain skin (leave `skin` out).
   What the person wrote under this very film counts as material (dates, names, what they heard): use its facts, say where from. Where their numbers and this skill differ, the PERSON wins.
6. **Write `edit.json`**, then `quiet.py check edit.json` (WRONG lines name what cannot be) and `quiet.py look edit.json out.jpg --quick` (stills, no waiting). LOOK at them, repair, look again.
7. **Film:** `slow.py quiet.py film edit.json out.mp4` -> the short, `.places.txt`, `.sheet.jpg` (a still a second), `.check.txt`. Open the sheet.

## edit.json
```json
{"raw": "C:/.../raw.mp4", "seen": "C:/.../OUT", "skin": "research/raw to short/watch/skins/NAME.json", "long": [30, 45],
 "cuts": [{"at": [NN, NN], "why": "going", "join": "cut"}, {"at": [NN, NN], "why": "resting", "join": "slow", "closer": 1.3}],
 "lines": [{"at": NN, "to": NN, "say": "...", "place": "auto"}]}
```
All other keys (`frame`, `title`, `stamp`, `tag`, `count`, `timer`, `trace`, `words`, `fix`, `sound`) stand in the first lines of `quiet.py`: read them. What is laid on the picture stands inside one cut, never over a join.

## Watch: how to choose
- **Few and long:** 3 to 5 pieces, 5 to 15 seconds. The watching is the point; cutting it up kills it.
- **An order without words:** going, there, resting. In the order of the film, so that nothing untrue is told.
- A piece ends while the subject is still in the picture. Too short then? Another piece, never a longer empty one.
- Take what changes: she turns round, sits down, comes, finds. Leave out empty track and a wild camera.
- An upright film fills the phone. A wide one of a place stays whole (`"frame": "whole"`); a wide one of an animal may be cropped and follow it (`"frame": "full"`, needs `seen`).
- **The place's own sound stays.** No music. Quiet place (`watch.txt` says the middle, in dB): below -35 `"sound": {"lift": 6}`, below -45 `"lift": 12`; it stops before it would crack.
- Words burnt into the footage: keep whole or stay clear of them.

## Watch: words nobody says
They put words in a person's mouth. So: **few** (0 to 5), in the form of the person's own written lines (length, capitals, whose thought it is), never a copied one. The line says what it means to them, not what everybody sees. A line only for a turn in what happens, never on the quiet middle; where nothing turns (a forest, the sea) at most a name or a date at the start. Teasing people get a tease, calm people get a date or a place and nothing else. Name them in your report as THE EDITOR'S WORDS, to be approved (`.places.txt` lists them).
A **count** only if it is the person's own game, by their own definition, and only what you SAW on the close sheet; what you cannot tell is not counted. No date, time or place that is not in the material.

## Body: how to choose
- **One move, unbroken**, from the starting place until it is left again (12 to 28 s). No cut, no speed, no zoom inside it.
- **The whole wide picture** (`"frame": "whole"`). A crop loses hands and feet.
- Its name as `title`, as the person calls it. Then the **easier way**, also whole. Or both at once: `"frame": "two"`, `"say": "from the floor"`, `"below": {"at": [NN, NN], "say": "on blocks"}`. Shift the lower one until both bodies do the same at the same time.
- Honest words ("I cannot do it yet") are the best ending.
- **timer:** a thin ring, only on a position really held for 3 s or more. `eyes.py holds OUT` lists stillness by code.
- **trace:** a fine upright line over the wrist and a mark on the shoulder. Name each joint at 5 or more seconds spread over the move, from the close sheet (0 to 1 across and down); between them the code follows it. Read `FOLLOWED` in `.places.txt`: over 3% of the width it says NOT STEADY; then name more seconds, or leave it out. Leave it out too when the person's rules forbid lines on the body.
- Spoken teaching gets small captions: `"words": "OUT/words.json"`; correct wrong ones in `fix`.

## Before you say done
- The sheet of the finished film is opened, not only the check. The check does not see whether a line is true, funny or the person's.
- Without the lines, is the order still clear? If not, the choice is wrong, not the lines.
- Would the same edit fit another person? Then it is nobody's.
- Say: nobody has watched it move or listened.

## Traps
- A sitting body and a leaning one look alike on a small still: trust the close sheet.
- One still every 5 seconds misses whatever is shorter. Search near peaks of the sound and jumps in the list.
- The biggest stretch is not the best one: far and tiny subjects fill long stretches.
- A title stands 2 to 4 seconds; `"side": "left"` moves it. A box that stays all film long is not possible.
- Never open other people's footage inside the app's folder; nothing of it goes into git.
