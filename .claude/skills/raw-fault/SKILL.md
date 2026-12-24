---
name: raw-fault
description: How to turn one person's raw footage of FINDING A FAULT (one hand holds the phone, the other points; long waits while something boots; failures in order, the answer last) into a short of 45 to 60 seconds that keeps the suspense and the rawness - rules read from their earlier videos, waits protected, the small thing enlarged beside the whole, attempts counted. Use when footage of a repair, a test or a search for what is broken has to become a short, or such a short has to be repaired.
---
# Finding a fault: raw footage into a short

The short asks one question, "what is wrong, and will it work?", and keeps it open until late. The picture stays the person's own. We add only what a viewer cannot see: usually one to three things in a minute.
`K` = `research/raw to short/kit` (its `CARD.md` holds every word of `plan.json` and `edit.json`); `F` = `research/raw to short/fault/tool`.

## 1. Before anything
- Work from the app's folder with RELATIVE paths, in the Bash tool; quote them. Films, cuts and stills of people go to `C:/Users/Quan/raw-work/<your folder>/`, never into the app's folder.
- Every heavy program through `python "F/slow.py" <program> ...` (the PC's one place for heavy work; it waits its turn). Several steps in one turn: a text file, one step a line, words parted by ` | `: `python "F/slow.py" "F/batch.py" steps.txt`. Long: in the background.
- Look at a picture before you say anything about it.

## 2. The person first
`python "F/earlier.py" C:/Users/Quan/raw-work/look/<person> <out> <id of the raw film>`: numbers, and 24 stills of each earlier video. Write `PERSON.md`: **always** A1.., **never** N1.., **prefers** P1.., each something an editor DOES or leaves, with video and second. Two rules matter most here:
- **How do they show something small themselves?** (go closer, hold it up, a second picture)
- **Which letters are theirs?** Laid over the film, or standing on their own things: labels, a card, a typewriter. The captions and names take that hand, not ours.
Then the look: a copy of the nearer of `research/raw to short/fault/looks/keri.json` (adds nothing; labels and typed paper on their machines) and `socket.json` (bold bare letters with a glow). Change only what THEIR videos show; colours from their footage. Somebody without letters of his own still gets captions (many watch without sound): plain, small, white, `"ground": "none"`, no colour of ours. `python "F/film.py" looks my.json whole.json`; `edit.json` names the whole one. Examples: `PERSON keri.md`, `PERSON socket.md` in `research/raw to short/fault/`.

## 3. See, and tell the silences apart
`slow.py "K/see.py" raw.mp4 SEEN`, then `slow.py "F/quiet.py" SEEN`. Read the SENTENCES in `SEEN/seen.txt`, look at `SEEN/stills/`, read `SEEN/quiet.txt`:
- **WAIT**: the machine was asked and has not answered. This is the suspense: keep at least its last 3.5 seconds, uncut, at its own speed, and go on into the answer.
- **WORK**: hands are busy (screws, solder, cables): shorten or leave out. **DEAD**: leave out.
It cannot know a long LOOK (they hold something up and say nothing: it is written as WORK): the stills show it; keep it with `at`. A word that lasts over 2 seconds in the list hides a silence. It is wrong now and then: hold each WAIT you want to use against the stills.

## 4. Which story is it?
| | Then |
|---|---|
| They try several things, each with an answer | keep EVERY attempt, in order, with its wait and its answer; a `tries` row counts them |
| They go one way to the fault: open, find, replace, test | fault, inside, found, what it looks like, the new part, the wait, it works. NO count: nothing failed |
| The fault is only found, or still open at the end | what is wrong, where they looked, each proof they hold up; end on their verdict. No tick, no "solved" |
In all: the fault first, in their words, at most 8 seconds, no greeting. The answer after 70 % of the film. End on their own dry line or lesson.

## 5. Cut
```json
{"pace": "breaths", "frame": "follow", "keep": [
  {"from": "first words", "to": "last words", "near": NN, "middle": 0.NN, "why": "the fault"},
  {"at": [NN.N, NN.N], "middle": 0.NN, "why": "the wait and the first words of the answer"}]}
```
- `at` (raw seconds) keeps a stretch whole, silence and all; begin and end it in a pause. With words, pauses over a second are shortened.
- **A film that is upright already**: `"frame": "auto"`, no `middle`.
- **A wide film** fills the phone too: that is nearest to a phone video. But nothing here follows a hand or a machine by itself, so give each stretch its `middle` (0 left, 1 right; the upright picture is 0.32 wide): `slow.py "F/cutting.py" rows SEEN plan.json rows` draws three stills of each stretch with a scale; open them and read it off. Take the place where the thing is when it matters. Only when the whole wide picture is needed all the time: `"frame": "window", "window": 810`; then a ground lies below, and it is empty whenever no lens stands on it.
- `python "F/cutting.py" check SEEN plan.json` until TOGETHER says 45 to 60; `python "F/quiet.py" plan SEEN plan.json` (is a wait cut into?); then `slow.py "F/cutting.py" SEEN plan.json base.mp4`. A join "in or near a voice" in its log: move that end into a pause.

## 6. What is laid in
`slow.py "F/film.py" grid base.mp4 grid`: stills with a grid. Open them ALL. For each sentence of the cut film: chat, or the thing is seen well? Nothing. There, but too small to notice? A lens. Inside, or never in the picture? One small drawing at most (`K/card things.md`, `draw`), and none for somebody who never draws.
```json
{"look": "C:/.../whole.json", "turns": "auto", "captions": {"place": 0.74, "fix": {"heard": "right"}}, "moves": [], "things": [
  {"thing": "lens", "from": "first words", "to": "last words", "at": [0.NN, 0.NN, 0.NN, 0.NN], "seen": NN.N, "say": "their word for it", "say on": "word"},
  {"thing": "tries", "where": "top left", "points": [
    {"t": "what was changed", "on": "words", "mark": "tick", "mark on": "words of the answer"},
    {"t": "what was changed", "on": "words", "mark": "cross", "mark on": "words of the answer"}]}]}
```
- **lens**: `at` = left, top, right, bottom of the small piece with a little air, 0.2 to 0.35 wide, read off the grid at the second `seen`; no hand covers it there. It follows the thing. Sharp only once: `"still": true`. Lies still on the bench: `"follow": false`. `where`: top, bottom. **Best use: during a WAIT, on the very spot where the answer will appear** (the light that is still dark). Put it there from before the light until the answer.
- **tries**: only for attempts, never for steps. A cross only when THEY say it did not work; one that worked gets its tick, also when they had hoped it would fail. `where` must not lie on a screen one reads.
- Words said twice: `"near": second of the cut film`. Where nobody speaks: `"secs": [from, to]`.
- Nothing in the first two seconds; nothing over a display, a light or the pointing finger.

## 7. Look, film, check
1. `python "F/film.py" check base.mp4 edit.json`
2. `slow.py "F/film.py" look base.mp4 edit.json look.jpg 2 8 15 ...`: the middle of every lens and attempt, and one second in each scene. Open it. Does the lens hold the thing it is for, whole? Repair; again.
3. `slow.py "F/film.py" film base.mp4 edit.json short.mp4` until `DONE`; it also makes the sound as loud as phones play. A small copy: `film.py phone short.mp4 copy.mp4`.
4. `slow.py "K/check.py" short.mp4 --listen`; read `short.check.txt`; no FAULT without a reason. Then `slow.py "K/compare.py" sheet beside.jpg short.mp4` and `python "K/compare.py" count short.mp4` against their limits.
5. Their rules one by one: kept, broken (second), cannot be seen. What would they take out?

## Traps
- A count of attempts where nothing failed: invented drama.
- The answer told by our own label or tick before the person says it.
- A lens on bare skin or an empty place: "at" was guessed, not read off the grid, or the thing had moved since "seen".
- Two lights of one colour: say which one is the answer, and put the lens on that one.

## Not proven
Nobody has watched one of these move or listened to it: stills, numbers and machine-heard words only.
