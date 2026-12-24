---
name: raw-day
description: How to turn one person's raw footage of a day (many clips or one long film, talking and views) into an upright short of 45 to 60 seconds that still feels like THAT person - rules read from their earlier videos, one thread, a lower part under the wide picture that grows (map, stills or a list). Use when raw footage of a day, a trip or a round of stops has to become a short, or such a short has to be repaired.
---
# A raw day into a short

The short answers ONE question the day asks early. The picture stays the person's own; what we add stands UNDER it and grows. `K` = `research/raw to short/kit`; its `CARD.md` holds every word of `plan.json` and `edit.json`, `K/lasting.py` (first lines) every word of the lower part.

## 1. Before anything
- Work from the app's folder with RELATIVE paths, in the Bash tool (the folder's name has accents; write files with a heredoc). Films, cuts and stills of people go to `C:/Users/Quan/raw-work/<your folder>/`, never into the app's folder.
- **Every heavy program through** `python "research/raw to short/day in pieces/tool/slow.py" <program> ...` : it takes the PC's one place for heavy work and leaves the PC usable. One at a time. Over two minutes: in the background, and wait.
- Light steps need no line: `cut.py check`, `make.py check`, `compare.py look` and `count`, `earlier.py` run with plain `python`.
- Quote every path. Look at a picture before you say anything about it.

## 2. The person first
Read numbers and one sheet of stills for 5 to 8 of their EARLIER videos:
`python "research/raw to short/day in pieces/tool/earlier.py" C:/Users/Quan/raw-work/look/<person> <out folder> <id of the raw film>`
Write `PERSON.md`: at most 5 lines each of **always** (A1..), **never** (N1..), **prefers** (P1..), each something an editor DOES or leaves, with the video and second that shows it. Look above all at the first 8 and last 8 seconds (title, stamp, frame, logo, their colours) and at every still with writing. What they add themselves when the picture lacks something is the best rule: do that before anything of ours. Something missing in ALL videos is a rule; missing in one is nothing.
Then the look, a file of its own: nearest of raw, clean, playful, calm, and only the changes a rule asks for:
`{"base": "raw", "change": {"colours": {"season 1": "#485D84", "season 2": "#4C653D", "accent": "#D9C88A"}, "limits": {"moves_a_minute": [2, 8], "still_at_most": 12}}}`
`python "K/compare.py" look look.json` checks it and writes the whole look into the same file (it says only "a look the kit can use"). `season 1` and `season 2` colour sea and land. Limits come from their own videos (events in a minute; longest stretch without one). Their rules against our kit: captions, the ground and the lower part stay (a phone is watched without sound), kept small and in their letters and colours; every other rule of theirs wins.
An existing example: `research/raw to short/day in pieces/PERSON.md` and `looks/jason.json`.

## 3. See, then choose the thread
1. `slow.py "K/see.py" raw.mp4 SEEN` (half the film's length). Read the SENTENCES in `SEEN/seen.txt` whole; look at the sheets in `SEEN/stills/`.
2. The thread is a question in the person's own words, asked early, answered late. Drop what does not move it, however nice.
3. 8 to 13 pieces: the question (hook), then the day in order, one trouble in their words, **one view of 4 seconds or more without a word**, the answer, their own goodbye.
4. Leave out other people's names and faces, number plates, deaths, whatever they might not want a stranger to see.

## 4. Cut
`"pace": "breaths", "frame": "window", "window": 608` keeps a wide picture whole (views count); `810` cuts the sides a little (the face counts). Never fill the phone with a crop of a wide day: the landscape is gone and every added thing lies on the face.
`python "K/cut.py" check SEEN plan.json` first, until TOGETHER says 45 to 60; then `slow.py "K/cut.py" SEEN plan.json base.mp4`.
- Views: `"at": [from, to]`. Words said twice: `"near": second`.
- Every piece BEGINS and ENDS where a pause is written: `(0.6)` in the sentences. Inside a run of words it is heard as a chop. After the check go through all pieces once and compare each first and last word with `seen.txt`; no pause there = other words.
- A view with `"at"` ends 0.2 s before the next shot change in `seen.txt`, else two pictures of the next shot flash.
- The film may already hold their own maps and signs: a map of theirs is a good wordless view.
- "it's gonna be, it's gonna be": if the log says a join cuts into a word there, `"repeats": false`.
- Beside sea, wind or a motor many joins are "not in silence": the place is loud. Only a FAULT line has to be repaired.

## 5. The lower part
| | When | Needs |
|---|---|---|
| `route` | they travel, and you are sure where the places are | longitude and latitude; `"turned": 90` for a way that runs north or south |
| `list` | they try things, and each has a result | a mark only for what they say themselves |
| `strip` | everything else | a still comes when its scene is OVER |

```json
{"look": "C:/.../look.json", "moves": [], "things": [], "turns": "auto", "captions": {"place": 0.355, "fix": {"heard": "right"}},
 "lasting": {"show": "route", "title": "Where do I sleep tonight?", "title at": 0.3, "turned": 90, "steps": [
  {"at": 0.3, "shot": false, "place": [-124.284, 42.06], "say": "Chetco River Camp"},
  {"on": "Welcome to Sisters", "place": [-124.404, 42.594], "via": [[-124.36, 42.13], [-124.41, 42.42]], "say": "Sisters Rock", "shot": {"word": "Sisters Rock"}},
  {"on": "about eight", "stamp": "about 8 PM", "place": [-124.437, 42.687], "say": "Humbug", "mark": "cross", "mark on": "day use"}]}}
```
- list: a row comes on the word of its RESULT, else it gives the result away; only a row whose result comes much later begins with `?`.
- It is there in the first second and grows 3 to 5 times. Never 15 seconds of one tag on an empty ground: then use `route`, or let the first step come earlier.
- `stamp`: only a time they say or that stands in the film ("about 8", not "8:00"). Coordinates you are not sure of: no map.
- A tick for the answer, on the word that gives it. `?` for what stays open.
- `captions.place`: 0.355 under a window of 608, 0.456 under 810. Read the captions once; names are often heard wrongly.

## 6. What is laid in
For each sentence: what does it claim that nobody can see? Only that gets a thing (`K/card things.md`). What the picture shows or the lower part tells gets nothing. For a quiet person the answer may be: none. Nothing lies on a view while nobody speaks. A louder person bears one or two drawings in their own kind of line.

`"turns": "auto"` takes the look's own turns (raw: scribble, ripped paper). Do they cut hard and plain? `"turns": []`.

## 7. Look, film, check
1. `python "K/make.py" check base.mp4 edit.json`
2. `slow.py "K/make.py" look base.mp4 edit.json look.jpg 2 8 15 ...` (seconds of the cut film): one second in each scene and one in the middle of each step. Open it. Repair. Again.
3. `slow.py "K/make.py" film base.mp4 edit.json short.mp4`; it is done when it prints `DONE`.
4. `slow.py "K/check.py" short.mp4 --listen`: no FAULT may stay without a reason.
5. `python "K/compare.py" count short.mp4` against the limits, and `slow.py "K/compare.py" sheet beside.jpg short.mp4`: the original above, the short below. Open it.
6. Go through the person's rules one by one: kept, broken (second), or cannot be seen on stills. Then: what would they take out?

## Traps
- A cross for something that did not fail. A place they never said they reached.
- Their stamp or caption already burnt into the film: leave it free; do not write the same again.
- The sentence that ends in the air: no cut repairs it. Take another, or let the caption end with "...".
- A look made from the topic ("travel: a map in green") instead of from their videos.

## Not proven
Nobody has watched one of these shorts move or listened to it: only stills, numbers and machine-heard words. Tried on two people; the second by a fresh Sonnet agent from this skill alone: a usable short at the first try, with five joins chopped in the middle of words. The map's coast is coarse: a bend every 10 to 20 km, no roads.
