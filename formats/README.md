# formats/ - one folder per kind of video (a FORMAT)

A format is one kind of video of one channel ("meme Shorts from my game", "POV meme Shorts"), made first by a flagship
model with the owner's notes, then by a cheaper workflow. Everything is plain JSON / Markdown / pictures. Code that reads
and writes these files: `engine/formats.py` (import it as `formats`; the folder is `formats.FORMATS`).

**Contract for pages and tools:** the files and fields below stay. New fields may be ADDED; nothing is renamed or moved.
Read any unknown field as optional. All times are local `YYYY-MM-DD HH:MM`; all paths are absolute Windows paths or paths
relative to the app folder (`D:\Claude\App`), with `/` or `\`.

## The files of `formats/<name>/`

| File | Shape | Meaning |
|---|---|---|
| `format.json` | `{name, channel, about, created, examples: ["1","2"], workflow: <version number or null>, reader_style?: {from, findings, sure, taken}}` | what the format is, its accepted examples, the workflow version in use |
| `style.md` | Markdown | what this kind of video is; lines marked sure / unsure |
| `reader/style.json`, `reader/style.md`, `reader/workflow.json` | as written by the video reader (`cache/reader/style/<channel>/`) | a style learnt from finished videos of a channel; `style.json.findings[]` = `{id?, finding, sure, why?, ...}` |
| `examples/<n>/` | `input.md`, `media.json`, `project.json`, `measured.json`, `cutlist.json`, `edl.json`, `session.jsonl`, `notes.json`, `cost.json`, `where.json` | one accepted video made by the flagship: what went in, the project, the video as a short list (code), the edit list (shots), the diary lines of the chat, the owner's words (`notes.json = {brief, notes[], accepted}`), what it cost (`cost.json = {flagship, first_build, notes, seconds}` in dollars / seconds), where the project lives |
| `jobs.json` | `{model, worth, jobs: [{id, what, fixed, needs, eyes, rule, sure, why}], open_questions: []}` | the take-apart: each kind of job, fixed (code) or variable (a model), whether it needs to see pictures |
| `workflow.json` | `{jobs: [{id, who, level, price, score, verdict, yardstick, runs, text, owns, eyes?}], version, why, saved, judge?: {...}, eyes?: [...]}` | the automation in use: who does each job (`code`, `haiku`, `sonnet`, `opus`), the instruction text, the measured numbers behind the choice |
| `versions/v<k>.json` | same as `workflow.json` | every earlier workflow; `formats.undo(name)` goes back one |
| `learned.json` | `{rules: [{id, rule, scope: "this video"\|"from now on", jobs: [], sure: "sure"\|"unsure", source: {note, video, how, ...}, added, active}]}` | every rule learnt after the start, with its source. A try-out or a queue answer that settles something lands here too (`source.queue` = the queue item id) |
| `replay/<job>.json` | `{rows: [{job, example, who, level, price, code, code_why, seconds, eye, eye_accepted, score}]}` + pictures `replay/<job>_<example>_<who>_<level>.jpg` | the replay tests of one job: each candidate's price (dollars) and score (0-10) |
| `runs/<id>/` | `run.json` `{id, title, workflow, worth, seconds, state, video, jobs[]}`, `edl.json`, `plan.json`, `cutlist.json`, `frames.jpg`, `judged.json`, `pair.json`? , `video.mp4`? | one video made by the workflow; `run.json.video` = its project folder; `video.mp4` when it was exported |
| `judge/<id>.json` | `{id, a: {label, path}, b: {label, path}, judges: [{who, order: "ab"\|"ba", winner: "a"\|"b"\|"tie", faults: {a: [{at, what}], b: [...]}, worth}], verdict: "a"\|"b"\|"tie"\|"split", agree: true\|false, worth, to_human: true\|false, why}` | one blind pair judgment (skill `video-judge`): two videos, each judge saw both orders |
| `curve.json` | `{input, flagship: {path, worth}, steps: [{step, who, worth, wins, ties, losses, judged: [<judge ids>], differs}]}` | the price-quality curve: each workflow step against the flagship |
| `tryouts.json` | `{tryouts: [{id, finding, from, variant, videos: [{label, path}], queue_id, state: "waiting"\|"sure"\|"removed", made, settled?}]}` | unsure findings being tried out in a video (two versions of one stretch, or a variant in the next video) |
| `tryouts/<id>/A.mp4`, `B.mp4` | video files | the two versions of one stretch of a try-out (`tools/format_tryout.py stretch`) |
| `examples/<n>/beats.json` (pov_meme) | `{bubble, total, beats: [{kind: game\|card\|react\|votes\|eject\|victory, ...}]}` | the edit list of a POV meme Short (`tools/format_pov.py`) |
| `material_missing` in `format.json` | `[{what, used_instead, who}]` | material the style needs that is not in the owner's folders |
| `confirmed` on a job of `workflow.json` | `{judge, holds, when}` | the whole-video check of a job handed to a cheaper model (`formats.confirm`); `formats.unconfirmed(name)` lists the jobs still without one |
| `queue.json` | see below | **the waiting-for-you list**: everything that needs the owner's eyes |

### `queue.json`

```json
{"items": [
  {"id": "q3",
   "kind": "compare",                       // "compare" | "tryout" | "taste"
   "question": "Which of the two is better? (look at 0:04 and 0:11)",
   "videos": [{"label": "A", "path": "D:/Claude/App/formats/pov_meme/runs/1218_1900/video.mp4"},
              {"label": "B", "path": "..."}],
   "moments": [4.0, 11.0],                  // seconds worth looking at (in every video of the item)
   "why": "the two judges disagree",        // why the agents could not settle it
   "made": "2026-12-18 19:02",
   "choices": ["A", "B", "same"],           // the buttons a page shows (added field; may be missing -> labels + "same")
   "scope_question": true,                  // added field: ask "only this video / from now on" with the note
   "format": "pov_meme", "ref": "judge/j7", // added fields: where it came from
   "crew": "B",                             // added field (compare): which label is the workflow's video (hidden from the owner)
   "tryout": "t2",                          // added field (tryout): the try-out id in tryouts.json
   "answer": null}                          // or {"choice": "A", "note": "...", "when": "2026-12-18 20:10", "scope": "from now on"}
]}
```
- `compare`: two (or more) videos of the same input; the choice is a label or `"same"`.
- `tryout`: an unsure finding shown both ways; the choice is the label of the version the owner prefers, or `"neither"`.
- `watch` (added): one video made by a skill in its trial (the first 3 videos of a new version); `choices` `["accept", "notes"]`, the note
  with "only this video / from now on"; the item carries `version` (the skill's version). Accepted ones count for the trial.
- `taste`: one video, a yes/no or short question (`choices` says which); used when a judge cannot settle a matter of taste.
- An item is waiting while `answer` is `null`. Items are never deleted; answered ones stay as the record.

## Functions a page or tool may call (`engine/formats.py`)

| Function | Returns / does |
|---|---|
| `formats.names()` | the list of format names |
| `formats.read(name, file, empty=None)` | the content of one file above (JSON parsed) |
| `formats.queue(name, waiting=False)` | the queue items (only the unanswered ones with `waiting=True`) |
| `formats.waiting()` | `[{format, item}]` every unanswered item of every format, oldest first |
| `formats.ask(name, kind, question, videos, moments=(), why="", choices=None, ref=None)` | adds an item, returns it |
| `formats.answer(name, id, choice, note="", scope=None)` | records the answer (`scope`: `"this video"` or `"from now on"`, default from the item) and does what follows: a try-out becomes sure (the chosen variant joins `learned.json` as a rule) or is removed; a compare that the crew lost or a note becomes a rule or a this-video note in `learned.json`; returns `{item, did: "<plain words>"}` |
| `formats.tryouts(name)` | the try-outs and their state |

Every call is safe to repeat; `answer` on an item already answered returns the existing answer unchanged
(answering again needs `formats.answer(..., again=True)`).
