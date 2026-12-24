# The kit: raw phone footage in, a finished short out (24 December 2026)
Four programs, one after another. Work from this folder; big files go to `C:/Users/Quan/raw-work/kit/`. You never give a frame, you name **words that are said** (`"from"`, `"to"`; `"near": second` when they are said twice; `"word#2"` = the second time). `"at": [a, b]` = seconds, for stretches without words.

| Step | Call | Gives |
|---|---|---|
| 0 several clips | `python see.py join raw.mp4 a.mp4 b.mp4` | one raw film |
| 1 see | `python see.py raw.mp4 SEEN` (about as long as the film; `--fast` = small speech model) | `SEEN/seen.txt`: **read this instead of the video**. `SEEN/stills/`: numbered sheets and `ASK.md` for an agent with eyes |
| 1b eyes | a cheap agent answers `ASK.md` into a text; `python see.py said SEEN eyes.txt` | what is SEEN, in the list of seconds. 24 stills on 3 or 4 sheets; tried with Haiku: 24 good lines in 24 s; about 10 credits (reckoned from picture sizes, not billed) |
| 2 plan the cut | write `plan.json`; `python cut.py check SEEN plan.json` | length, pieces, what goes (seconds) |
| 2b cut | `python cut.py SEEN plan.json base.mp4` | upright film, `base.cut.txt` (log, words with their new seconds), `base.json` |
| 2c listen | `python cut.py again base.mp4` | is every word at a join still heard? |
| 3 edit | write `edit.json`; `python make.py check base.mp4 edit.json` | WRONG lines, the log of places |
| 3b look | `python make.py look base.mp4 edit.json out.jpg [word or second ...]` | stills of every move, thing, turn. LOOK, repair, look again |
| 4 film | `python make.py film base.mp4 edit.json out.mp4 [from to]` | the short, `.places.txt/.json`, `.sheet.jpg` (one picture a second) |
| 5 check | `python check.py out.mp4 [--listen]` | FAULT / LOOK AT lines and their stills |

## plan.json (all keys may be left out: then only dead air, um and repeats go)
```json
{"pace": "breaths | natural | tight", "frame": "auto | window | follow | still | whole | 0.35",
 "keep": [{"from": "I don't know", "to": "do this today", "why": "the hook"}, {"at": [61, 66.6], "why": "his map"}],
 "drop": [{"from": "...", "to": "...", "why": "..."}], "hold": ["word whose pause before it stays"], "leave": ["um#2"],
 "speed": [{"at": [61, 65.6], "by": 4}, {"from": "...", "to": "...", "by": 2}], "fillers": true, "repeats": true}
```
`keep` is in the order you want; end a piece where the person pauses, never in the middle of a run of words. `natural` = the person's own usual pause is the measure. A cut that would be heard inside the voice is not made ("LEFT IN" in the log).
`window` (what `auto` takes for a wide take with a large face): the picture above, a ground of the look below it, room for words and things. `whole` = the full wide picture with a blurred surround (screen recordings).

## edit.json
```json
{"look": "raw | clean | playful | calm", "adjust": {"captions": {"size": 70}, "turns": {"every": 14}, "colours": {"accent": "#FF5A36"}},
 "moves": [{"do": "punch", "from": "really don't", "to": "do this today"}], "things": [{"thing": "number", "from": "10 seconds", "value": "10 s", "start": "0", "on": "10"}],
 "turns": "auto", "captions": {"fix": {"heard wrongly": "right"}, "avoid": [[0, 0.1, 1, 0.3]]}}
```
**Look** = one file in `looks/` that every piece reads (letters, line, motion, surface, camera, turns, captions, limits). A person's profile = a look and its `adjust`; missing keys come from `_base.json`. raw: torn paper, marker, hard cuts. clean: exact dark cards, thin lines, soft. playful: stickers, bounce, huge words. calm: serif, long fades.

**Moves** (`moves.py`): `punch` closer on the word until `to` (`by` 1.05-1.6, `on` "face" or [x, y] 0-1) | `push` slowly closer | `pull` slowly out | `jolt` a knock | `by hand` gives a tripod shot a hand's drift | `steady` takes trembling out | `freeze` picture stands, voice goes on (`mark` circle, arrow, underline, cross, "cut out"; `at` "face", "hands" or [x0,y0,x1,y1] 0-1; `say`) | `split` (`with` {"raw": second} or {"file": ...}, `side` top/bottom) | `dim` all but one thing (`at`). Speed belongs to the plan.
**Things**: number, sum, chart, list, label (stays on a moving spot), box, draw, sticker, clip, map, screen, words: `card things.md`, with a tested row each.
**Turns** come by themselves; `card turns.md` for others. **Captions and the check**: `card captions and check.md`.

## How to choose
1. `seen.txt`: find the hook (the strangest true sentence), 3 to 6 beats, the end. Cut to 35-60 s.
2. For each beat ask what the footage does NOT show and the words claim: a number, a sum, a cut-open view, a place. Only that gets a thing. What the footage shows gets a move (punch, push, freeze, split) or nothing.
3. Stay inside the look's `moves_a_minute` (moves + things + turns): raw 4-12, calm 2-8, clean 8-20, playful 14-32. Too much? Raise `turns.every` first.
4. A thing must not only repeat the caption: give the result (cross, tick, sum), not the sentence.
5. Words already burnt into the footage: look at the stills, give them to `avoid`.
6. Numbers and names only as said or seen. Nothing is invented.

In the app: `engine/flow_tools_raw.py` (raw_see, raw_said, raw_cut, raw_look, raw_film, raw_check; checks raw_plan, raw_edit).

Two looks side by side at the same words: `python pairs.py a.mp4 base_a.mp4 b.mp4 base_b.mp4 out.jpg`. The engine tools walked through once: `python test_engine.py clip.mp4`.
