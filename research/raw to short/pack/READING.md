# The reading of the script: its form (24 December 2026)
One small file that says, for every piece of what a person says: does it want a picture, or nothing? Made by `reading.py` (code) and one cheap agent. Any workflow of this line may use it.

## Get it
| Step | Call | Gives |
|---|---|---|
| 1 | `python "research/raw to short/pack/reading.py" stills SEEN` | `SEEN/reading/sheet 1.jpg ...`: a still for the pieces of the talk, eight on a sheet (light work, but it runs ffmpeg: inside the lock) |
| 2 | an agent with eyes answers `SEEN/reading/ASK.md`, sheet by sheet, into a text | `7 | a man holds a grey box up to the lens` |
| 3 | `python ... reading.py script SEEN [eyes.txt]` | `SEEN/reading/script.txt`: the talk in numbered pieces, with what is in the picture. **The reader agent gets this text and `reader.md`** |
| 4 | `python ... reading.py take SEEN answer.txt` | `SEEN/reading/reading.json`, `reading.txt`; WRONG lines when the answer has not the form |

`SEEN` = the folder of the kit's `see.py`. In the app: the tools `pack_see`, `pack_script`, `pack_reading` and the check `pack_reading` (`engine/flow_tools_pack.py`).

## reading.json
```json
{"form": 1, "source": "C:/.../raw.mp4", "seen": "C:/.../SEEN", "by": "haiku",
 "fix": {"bossy": "bothy"},
 "pieces": [
  {"n": 12, "sentence": 9, "a": 140, "b": 155, "s": 61.2, "e": 64.8, "text": "I paid eight thousand for this thing.",
   "mark": "picture", "kind": "number", "what": "8,000", "on": "eight thousand", "on_at": 61.7,
   "stress": "eight", "stress_at": 61.7, "leave": "", "seen": "a man in a car speaks to the lens"}]}
```
- A **piece** is a sentence; a sentence of more than about 22 words is parted at a pause, a comma or a new thought. `n` counts pieces; `sentence` is the number in `seen.txt`; `a`, `b` = first and last word (index in `seen.json` `words`); `s`, `e` = raw seconds.
- `mark`, one of:
  | mark | means | then |
  |---|---|---|
  | `talk` | chat, opinion, joke, feeling | nothing but subtitles |
  | `shown` | the thing spoken of is in the picture now | nothing, or a small push-in |
  | `picture` | it claims or names something the picture does not show and a viewer would want to see | the fitting part is laid in |
  | `aside` | not for the viewer: a false start, a word to somebody beside the camera, fumbling | first to be cut |
- `kind`, only with `picture`: `number` (a figure that matters), `comparison` (this against that), `place` (where; a way between), `how` (how something works, a hidden inside), `source` (research, a book, a post, a page named), `thing` (an object, person or event spoken of and not shown).
- `what`: at most 8 words, what would have to be seen. A number is written as said. `on`: the words on which it comes (said in this piece), `on_at` their second.
- `stress`: the ONE word of the piece that carries it, `stress_at` its second. Empty when none does.
- `leave`: why nobody may touch this moment, else empty: `start` (the first 3 seconds of the raw talk; the maker of a short must set it again for the first 3 seconds of HIS cut), `feeling` (grief, fear, being moved, a silence that means something), `joke` (a punch line lands by itself).
- `fix`: words the machine heard wrongly -> right, only when the sense or the picture proves it.

## What it is not
`picture` is a wish, not an order: the person's own file and the limit of things a minute decide how many get anything. Nothing here says that a piece is good; the cut decides that.

## Which model, and how good (24 December 2026)
Twelve long films of twelve people, 1,298 pieces, read by Haiku 5.5 and by Sonnet 5.6. Judged by Claude piece by piece on five of them, from the words and the notes on the stills; nobody watched the films. "Right" = the mark I would give or one I would also accept.

| Film | How I judged | Haiku right | Sonnet right |
|---|---|---|---|
| johnny, old radios | my marks written BEFORE I saw an answer, first form of `reader.md` | 96 of 115 (83%) | 113 of 115 (98%) |
| emily, garden | also before, form of `reader.md` nearly as now | 105 of 114 (92%) | 113 of 114 (99%) |
| johnny again, `reader.md` repaired by what it showed | no longer blind | 110 of 115 | 114 of 115 |
| swann, picot, socket | after I had seen answers, and kind: these flatter | 281 of 289 | 274 of 289 (socket with the older form) |

- "Wants a picture", the mark that matters when something is laid in: Haiku gave 9 in the five films, 6 of them right; Sonnet 12, all right. Haiku also missed some.
- Cost of a film of 5 to 15 minutes: Haiku 3 to 14 credits, Sonnet 32 to 85. The eyes (Haiku) 4 to 9.
- **So: Haiku for the pack; Sonnet where the marks decide what is drawn**, best on the cut film only (15 to 25 pieces: about 8 credits measured once).

## Added after real scripts
- `aside` (a fourth mark): talk to a live chat, a helper, the light, a false start. Code cuts none of it by itself: a question from behind the camera with an answer for the film looks like one.
- `leave: feeling` is given to the whole passage, not to the one saddest sentence.
- Pointing words ("look", "you see", "this one here") mean `shown`, also when no still names the thing.
