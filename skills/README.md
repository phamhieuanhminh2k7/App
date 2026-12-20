# skills/ - what the app has learnt about making one kind of video, one FILE each

A SKILL is everything the app knows about one kind of video ("POV meme Shorts in the YASB style", "text explainer"):
its style, what a new video needs from the owner, who does each job, the fixed look as reusable pieces, the rules
learnt, the measured prices. It is ONE file, `skills/<Name>.skill` (JSON text, UTF-8), that the owner chooses when he
edits a video. It holds no Python and no videos (examples are named by path with a small fingerprint; a skill still
works when they are gone). **The file is the only truth.** `formats/<name>/` is a cache (runs, the creation's state, copies of the
examples, judge notes) that may be deleted at any time: what a rebuild needs comes back from the file and the examples' own folders.
Every write is whole or nothing (written beside, then put in place) and holds the skill's lock (`skills/.locks/`), so two writers never
interleave or lose each other's change. Paths and the examples' own inputs sit in ONE part of the file, `private` (see below).
Exception: the three older formats adopted by `skills.adopt` keep their own data in `formats/<name>/` (their Python workflow): never delete those.

Code: `engine/skills.py` (import it as `skills`). Command lines: `tools/skill_create.py`, `tools/skill_run.py`.

**Contract for pages and tools:** the fields and functions below stay. New fields may be ADDED; nothing is renamed or
moved. Read any unknown field as optional. Times are local `YYYY-MM-DD HH:MM`; paths absolute Windows paths with `/`.

## The file `<Name>.skill`

```json
{
 "skill": 1,                                   // the file shape's version
 "id": "s-3f2a9c1e",                           // tells two different files with the same name apart
 "name": "pov_meme",                           // the working store formats/<name>/
 "title": "POV meme Shorts (YASB style)",      // plain words for a page
 "about": "what this kind of video is, two sentences",
 "state": "ready",                             // "ready" (a workflow of its own) | "learning" (temporary: the flagship
                                               //  follows it; make one or two videos, then build) | "rules" (words only:
                                               //  rules for the chat's Claude) | "creating" | "failed"
 "note": "plain words: where it stands, what to do next",
 "version": 4, "made": "...", "saved": "...",
 "style": {"summary": "...", "findings": [{"id": "f1", "finding": "...", "sure": "sure|unsure", "why": "...", "from": "..."}],
           "tryouts": [{"id": "t1", "finding": "...", "state": "waiting|sure|removed"}]},
 "needs": [{"id": "clip", "what": "the recording of one meeting", "kind": "video|audio|picture|text|folder", "required": true,
            "many": false}],                   // what a new video needs from the owner
 "writer": {"who": "opus", "text": "the edit-list writer's instruction", "sees": "sheet|frames|none"},
                                               // the job that writes the BEATS of a new video
 "beats": {"card": {"what": "one chat line alone on black, with a punch",
                    "slots": {"hold": {"type": "seconds", "what": "..."}, "text": {"type": "text"},
                              "big": {"type": "bool", "default": true}, "dur": {"type": "seconds", "default": 1.2}},
                    "find": {"words": "${who} ${text}", "at": "=hold", "cut": "card", "gives": {"region": "crop", "hold": "hold"}},
                    "pieces": ["card"]}},      // each beat kind: its slots, how it is found on screen, the pieces it expands into
 "pieces": {"card": {"what": "...", "calls": [ {"do": "add", "to": "picture", "id": "${i}", "start": "=t", "...": "..."} ]}},
                                               // reusable templates: lists of the app's edit calls with slots (see below)
 "frame": {"start": [calls before the beats], "end": [calls after the beats]},   // also templates
 "jobs": [{"id": "beats", "what": "...", "who": "code|haiku|sonnet|opus|find", "text": "instruction", "gets": "...",
           "gives": "...", "after": ["..."], "verdict": "...", "price": 0.09, "confirmed": {"judge": "...", "holds": true} }],
 "checks": [{"id": "length", "what": "...", "rule": "=25 <= total <= 45"}],     // checked by code on every new edit list
 "judge": {"by": ["sonnet", "opus"], "fps": 2, "to_human": "plain words: when the owner is asked"},
 "rules": [{"id": "r1", "rule": "...", "scope": "this video|from now on", "jobs": ["beats"], "sure": "sure|unsure",
            "source": {"note": "...", "how": "owner|judge|tryout|example"}, "added": "...", "active": true}],
 "measured": {"flagship": {"price": 2.2, "from": "..."}, "now": {"price": 0.08, "from": "..."},
              "jobs": {"beats": {"who": "opus", "price": 0.09, "verdict": "...", "confirmed": true}}, "pairs": [...]},
 "examples": [{"name": "1", "path": "D:/.../project folder", "seconds": 35.2, "calls": 61, "hash": "sha1 of project.json, 12 chars"}],
 "history": [{"version": 4, "when": "...", "what": "plain words", "cost": 0.12}]   // the last 30 only
}
```

### Templates (pieces, frame)
A template is a list of the app's edit calls (the same calls the tool `edit` takes). While a beat is expanded:
- a string `"=expr"` is replaced by the value of `expr` (any type); `"...${expr}..."` puts the value inside the text.
- a call with `"if": "expr"` is kept only when `expr` is true; `"each": "expr"` repeats the call for every element
  (`item`, `n` = its place from 0); `"stage": 0|1|2|3` orders the calls of the whole video (0 setup, 1 shots - default,
  2 over the shots, 3 sounds and the end; kept in beat order inside a stage).
- names an expression may use: the beat's slots; `t` (the beat's start), `d` (its length), `i` (`b01`...), `k` (its
  place from 0), `last`, `first`, `total`, `beats` (number), `input` (the new video's inputs: `input.clip`, ...),
  `have` (names of the media files), `skill`; functions `round min max abs int float str len`. Nothing else (no Python).

## Functions (`engine/skills.py`)

| Function | Returns / does |
|---|---|
| `skills.list()` | `[{name, title, file, state, version, price: {flagship, now}, waiting, saved, note}]` every skill of the working store |
| `skills.open(path)` | a `.skill` file from anywhere -> `{name, file, did: "loaded"\|"updated"\|"renamed"\|"kept", was?}`. The original is never written: the app works on its copy `skills/<name>.skill` (`from` = the original). Same id: `updated` when the file is newer, else `kept`; a different file whose name is taken loads as `<name>_2`, `did: "renamed"`. Paths in a file made on another PC are shown but never used until given again here |
| `skills.save(name, path=None, share=False)` | -> the path. Without arguments: the skill's own file `skills/<name>.skill` (always up to date). `path`: a copy there. `share=True`: the copy leaves out the part `private` (default `skills/<name>_share.skill`) |
| `skills.change(name, fn, why=None)` | the safe way to change a skill: under its lock, read the file again, `fn(skill)` changes it, write -> the skill |
| `skills.adopt(name)` | an older format (`formats/<name>/`, no file) -> `skills/<name>.skill` by code: what it is, style, rules, who does each job, examples -> `{name, file, did: "adopted"\|"exists", carried, not_carried}`. Its folder is not touched |
| `skills.go_on(name)` | a creation that stopped, failed, waits for the limit or went over its estimate is made ready to go on (also done by `create(..., go=True)`) |
| `skills.runs(name)` / `skills.busy()` | every run (run.json), newest first / the video being made now or None |
| `skills.show(name)` | the whole skill as in the file (a dict) |
| `skills.brief(name)` | under 120 words for the chat's context: what it is, what it needs, how it is made, the rules that hold |
| `skills.create(name, about, videos=[], examples=[], words="", go=False)` | `go=False`: nothing is paid -> `{name, plan: {steps: [{id, title, cost}], estimate: {low, high, why}}, command: [...]}`; `go=True`: starts the creator in the background -> `{job: name, pid, command}` |
| `skills.status(name)` | the content of `formats/<name>/create.json` (below) or `None`; a creator that was killed shows as `stopped` |
| `skills.stop(name, run=None)` | asks a running creation (or the run `run`) to stop after its current step -> `{stopped: true\|false}` |
| `skills.use(video_folder, path_or_None)` | the skill a video is made with (`None` = none) -> `{name, file}` or `None`; written to `belongs.json` in the video's folder (`{format: name, skill: file}`) |
| `skills.of(video_folder)` | `{name, file}` of the video's skill or `None` (reads `belongs.json`, also the old ones that name only a format) |
| `skills.run(name, input, go=False)` | `input = {files: [paths], text: "what happens", title: "..."}`; `go=False` -> `{plan: {steps, estimate}, command}`; `go=True` -> `{job, pid, command}`; the run lands in `formats/<name>/runs/<id>/run.json` |
| `skills.learn(name, note, scope)` | `scope` "this video" \| "from now on"; changes only the jobs and pieces the note touches, new version, re-check by code, file re-saved -> `{version, changed: [..], check: {ok, why}, cost, file}` |
| `skills.queue(name)` | the waiting-for-you items (`formats/<name>/queue.json`, shape in `formats/README.md`) |
| `skills.answer(name, id, choice, note="")` | as `formats.answer` -> `{item, did}` |

A page that runs work in its hidden helper app may run the command lines itself instead of `go=True` (env `FORMAT_APP`
= the helper's `cache/app.json`, `FORMAT_SPEND` = the spend file, as for the format tools).

## Command lines
```
python tools/skill_create.py <name> --about "..." [--video <file>]... [--example <video folder>]... [--words "..."] [--go] [--stop]
python tools/skill_run.py <name> --text "what happens" [--file <path>]... [--title "..."] [--go]
```
Without `--go` they print the plan and the expected cost and stop (nothing paid). With `--go` the creator goes on from
where it stopped (finished steps are kept). Every change prints ONE JSON line: the whole `create.json` (or `run.json`).

### `formats/<name>/create.json`
```json
{"name": "pov_meme", "state": "waiting|working|done|failed|stopped|limit|over",
 "steps": [{"id": "gather", "title": "Reading the examples and the style", "state": "waiting|working|done|failed|skipped", "cost": 0.0, "note": "plain words"}],
 "estimate": {"low": 0.4, "high": 1.6, "why": "plain words"},
 "file": "D:/Claude/App/skills/pov_meme.skill",   // or null until saved
 "cost": 0.0, "started": "...", "updated": "..."}
```
`waiting` = the plan is shown and waits for `go`. The steps: `gather`, `take_apart`, `test`, `who`, `save`. Also `pid` (the creator),
`until`/`until_at` (state `limit`), `asks` and `cap` (state `over`), `estimate.from` and, when done, `estimate.real`.

### The private part, signing, the cost table
- `private`: `{"note", "examples": [{name, path, seconds, items, hash, sig, beats, media, input, flagship_cost}], "material": {id: {path, sig}}}`.
  The top-level `examples` keep `{name, seconds, items, hash}` (no path); `show()` adds `path` and `trusted` back, and material items their `path`.
  Each path is signed with this PC's key (`skills/.machine`, never shared): a path whose signature fails (a file from elsewhere, or edited) is not used.
- At every save, words that came from the examples' own input (players' names and tags, chat lines, paths) are replaced in the skill's WORDS
  (instructions, samples, rules, notes, history) by made-up names and generic words; templates are never changed (the examples must rebuild),
  what is found there is reported in `privacy.left` (where, never the word).
- `skills/costs.json`: the real cost of every paid step per model (the last 20), updated by every call; every estimate comes from it
  (`skills.price(step, model)`). A job stops before a paid call once it has cost 1.5 x the upper end of its estimate.
- Files are at most 8 MB; their shape is checked when read (`skills.validate`); a skill's calls pass `skills.gate` (see LANGUAGE.md).

## Added: the path, inputs, material, proof per job, the trial, the money (see `SKILLS DESIGN.md`)
Fields of the file (also in `show(name)`; `list()` adds `stage`, `next`, `counts`, `missing`):
- `stage`: `"learn" | "first videos" | "build" | "trial" | "automated"` (`skills.STAGES`), recomputed on every read.
  `counts`: `{"examples": [n, 2], "trial": [passed, 3], "style": true|false, "videos_made": k}`.
  `next`: `{"words": "the ONE next step in plain words", "function": "the function that does it"}`. `skills.path(name)` returns `{stage, counts, next}`.
- `inputs`: what a new video needs, typed for a form: `[{"id", "type": "recording|file|files|seconds|text|folder", "what", "required", "pattern"?}]`
  (always one `text`: what happens / the idea or script; with a recording also `stretch`, type `seconds` = `[from, to]`).
- `material`: what the style needs: `[{"id": "m1", "what", "why", "have": true|false, "used_instead", "path": null|path, "given"?}]`.
  `skills.give(name, id, path)` -> the item (a file or a folder; new version, file re-saved). Missing material never stops a run: the nearest thing
  is used and the item stays on the list; given material is added to every run's files.
- each job: `"proven": "whole video" | "tested alone" | "not tested"` (only a whole video compared in pairs proves a job).
- queue kind `"watch"` (see `formats/README.md`): the first 3 videos of a new version, one video each, choices `["accept", "notes"]`, field
  `version`. No flagship copy is made for a new input; pairs only for examples that have a flagship video, and for try-outs.
  `skills.answer(name, id, choice, note="", scope=None)`: a note "from now on" is also learnt (`skills.learn`).
- `estimate` (create.json and `create(..., go=False)`): also `so_far` (dollars spent), `to_come`, `video: {"flagship", "skill"}` (one video each way),
  `pays_back_after` (videos; null while the skill is only learning), `note`.
- A temporary ("learning") skill's `writer.text` tells the flagship to make each first video in a fresh chat.

## For the pages (added by the hardening of 2026-12-18; nothing above is renamed)
- **The file is the only truth.** `formats/<name>/` is now a cache that may be deleted at any time; it is rebuilt from the file when the skill is
  opened. So list skills with `skills.list()` (it reads `skills/*.skill` and `skills/index.json`), never by the folders in `formats/`.
- **Read progress with `skills.status(name)`**, not by opening `create.json` yourself: `status()` sees a creator that was killed (app closed,
  PC off) and turns "working" into "stopped" (the step goes back to "waiting"), and writes that into `create.json`.
- New states of `create.json` and of `runs/<id>/run.json`: `"limit"` = waiting for the usage limit of the Claude plan (`until`: "HH:MM" or null,
  `until_at`: seconds since 1970 or null; the step in work has state `"limit"`), `"over"` = stopped because it cost more than half again the
  upper end of its estimate (`asks`: the plain question; going on is `create(name, ..., go=True)` / `run(..., go=True, resume=id)` again).
  Both offer "Go on". A run also has `"stopped"` and `"failed"` (with `note`).
- `skills.stop(name, run=None)`: with `run` (a run id) it stops that run after its step (the crew run in the app is stopped too).
- `skills.run(name, input, go=True)` answers `{"busy": {skill, run, since}}` when a video is being made already (one at a time).
  `skills.runs(name)` -> the run.json of every run, newest first.
- Money: `estimate.from` = "measured" or "first guess"; after the job `estimate.real` = what it really cost; show both side by side.
- `skills.save(name, path, share=True)`: "Save a copy to share": the copy leaves out the part `private` (paths of examples and material,
  the examples' own beats and inputs). Offer it as its own button.
- Each material item may carry `"trusted": false` (+ `note`): its path came from a file made on another PC; show "give it again".
- `show(name)["privacy"]` = `{"replaced": n, "left": ["where a private word is still inside a template"]}`: words from the examples' own
  inputs (names, chat lines, paths) were replaced in instructions, samples and rules when the file was saved.

## For the pages: sound, resources, the allowance, credits (added 2026-12-18 by the sound build)
Nothing heard is made by Claude or by code: voices come only from the voice service, music and sound effects only from real files
(given by the owner or fetched). Cutting, fading, volume, speed and mixing are editing.
- **Money on screen is credits.** `engine/credits.py`: `credits(dollars, by)` (1000 = $1 for now; a rate per model or service in
  `RATES`, overridable in `skills/credits.json`), `show(c)` -> "1,234 credits". Every cost the skills functions return keeps its dollar
  field and gets `<field>_credits` beside it (`skills.run(...)["plan"]`, `run.json`'s `worth_credits`). Show credits, never dollars.
- **The allowance, asked at "Create a skill" before anything is built**: `resources.set_allowance(name, storage_mb=1000, source=..., credits_per_video=...)`.
  `source` is one of `resources.SOURCES`: `given` ("only what I give"), `free_licence` ("non-copyrighted only": free-licence libraries),
  `public` ("free to download": anything publicly downloadable). Read it with `resources.allowance(name)`; it is also kept in the
  file (`allowance`). Show: storage used of the allowance (`resources.used(name)["storage_mb"]`), the source option in its words.
- **The resources of a skill** (`skills/<name> resources/`, index.json): `resources.summary(name)` -> allowance, used MB, every item
  (id, kind, tags, what for, source {site, url, page, title, author}, licence, size, length, loudness, attack, description,
  `listened`: false until the owner says so) and the ledger. A sound's description is "Not listened to: from its title and
  measurements only": show that mark, and a play button; `resources.mark_listened(...)` when he has. Remove: `resources.remove(...)`.
  Per-video resources live in `<video folder>/resources/` with the same index.
- **The ledger**: `resources.ledger(name)` -> lines {when, what, from, mb, credits, dollars, chars (voices), skill, video, refused}.
  A line with `refused` is something that was NOT fetched or paid (over the allowance, or a refusal of the voice service).
- **Waiting list** (`formats.queue(name)`) has two new kinds: `question` (plain question with choices yes/no, e.g. "Give it more room?")
  and `listen` (a stretch only ears can judge: `moments` [seconds], `videos` [{label, path}], choices fine/notes). A listen item
  shows the measurements (the run's `sound_check.json`) beside the player; nothing on the page says the sound "is good".
- **New run states** (`runs/<id>/run.json`): `"waiting"` with `note` "waiting for the voice service's daily limit: ..." (`until`
  "15:00", Google's limit resets at midnight Pacific) or "waiting for the network ..."; `"over"` = over the allowance (`note` says
  which). Both offer "Go on" (`run(..., go=True, resume=id)`): what was made is kept and never paid twice.
- **Voice settings of a skill** (the file's `sound.voice`): the service (`google`), the roles with their stock voice, acting and speed
  (`voice.service("google").voices()` lists the stock voices with one word each), which beat kinds each role says. Show them as a
  small table; a voice must be picked from the list (no other names).
- **The voice key**: the setting `voice_key_file` in the app's `cache/settings.json` (default
  `C:\Users\FPT\Documents\Claude\google_voice_key.txt`). A page may show and change the PATH only; never read, show or send the key.
- **Tools for the chat's Claude**: `fetch` (line, kind, n, skill | video) and `voice` (text, voice, style, speed, add_at) in
  engine/tools.py; both answer in plain words with credits.
- **Sound check of a run**: `runs/<id>/sound_check.json` = {measured, faults, repairs, after_repair, listen, lines}. Show `lines`.
- **The `sound` part of a skill file** (shape and meaning in the head of `engine/skill_sound.py`): `voice` (service, writer model, the
  beat field said, beat kind -> role or roles in turn, roles -> stock voice + acting + speed, timing `voice` = the beats move to the
  measured words, or `beats`), `music` (tag of the resources, loudness against the voice, `duck`, fades, where it is silent),
  `effects` (beat kind -> tag), `provides` (names the skill's own pieces use, filled from the resources by tag) and `wants` (what the
  finder fetches for those tags), `targets` of the sound check. The runner: fetch what is missing (within the allowance) -> the
  voice file (writer agent; the CODE checks every word once) -> the voices made and measured -> the beats re-timed -> voice, music
  under it (ducked), effects on their beats -> render -> sound check, one repair round where the fix is a number -> listen items.

## A workflow of agents in the skill (added 2026-12-20 by `skillflow`; nothing above is renamed)
A skill may hold its own **workflow**: the owner's design of several agents, his stops, and services, run by the app's ONE crew engine
(engine/crew.py loads it with `crew.skill_parts()` -> `skills.crew_parts()`). Such a skill has state `ready`, no pieces, and `needs` with
`given_as` (what each input is handed to the crew as: `folder`, `recording`, `state`, `script`, `example`, `idea`, `music`, `plan`, `title`).
```json
"workflow": {
 "about": "...", "from": ["write_short_script", ...], "adopted": "YYYY-MM-DD HH:MM",
 "agents": {"allocator": {"title", "about", "model": "haiku|sonnet|opus|fable", "effort": "low|medium|high", "tools": ["edit", "look"],
            "prompt": "its instructions", "from": "crew/agents/allocator.md", "hash": "12 chars of its instructions"}},
 "stages": [                                              // in order; each is ONE of:
  {"id": "script", "title": "...", "video": false, "from_flow": "write_short_script",
   "steps": [{"id", "title", "about", "agent" | "code", "needs", "each", "only", "gives", "back_to", "rounds", "task", "hears", "makes",
              "file", "what", "tell", "skip_if", "model_file", "uses": ["in:recording", "res:stickers", "service:voice"]}]},   // crew steps
  {"id": "approve_script", "title": "...", "stop": {"kind": "approve|record|look|other", "asks": "plain question", "gives": "..."}, "uses": [...]},
  {"id": "voice_record", "title": "...", "service": {"name": "voice", "file": "script/2 - voice.md", "into": "voice"}, "uses": ["service:voice"]}],
 "resources": [{"id": "stickers", "what", "why", "held": ["picture", ...] | "app": "a folder inside the app", "or_input": "folder"?}],
 "jobs": {"video/allocate": {"model": "opus", "proven": "not tested|tested alone|whole video", "proof": {...},
          "draft": {"model": "sonnet", "when", "note"},          // the owner's change on the canvas: NOT run until a whole video proves it
          "trying": ["sonnet"],                                 // a try-out in progress (the crew gets these agents too)
          "runs": [{"run", "when", "model", "dollars", "credits", "seconds", "state", "parts", "issues", "tryout"?}], "last": {...},
          "tryouts": [{"id", "model", "base", "run", "verdict": "working|alone|waiting|held|lost|failed", "whole", "score", "credits", "seconds", "by"}],
          "instructions_changed": "when", "gone": true}}
}
```
- **Data only, signed.** `wf_check` refuses: tools other than edit/look, models the app does not know, unknown step keys, a step done by both or
  neither an agent and code, needs that are not in the stage, and any value that names a path outside the app. The workflow (agents, stages,
  resources) is signed with this PC's key in the private part (`private.workflow.sig`) whenever the app's own code writes it
  (`adopt_workflow`, `set_job_model`, try-outs). A workflow from another PC or edited by hand shows `trusted: false`: drawn, never run
  (the crew does not load it, `run` refuses) until it is adopted again here. Jobs (models, proofs, costs) are not part of the signature.
- Each job is its own crew agent `sk__<skill>__<stage>__<step>__<model>`; each stage a crew flow `sk__<skill>__<stage>` (a try-out adds
  `...__try__<stage>_<step>__<model>`). The crew engine treats them like its own; they are not changed on the Crew page and not listed there
  (`crew.agents()` is the crew's own; `crew.agents(True)` and `crew.agent(id)` also find a skill's).
- **What the owner brings already (Part 3).** A stage or stop may say `done_when` (a file pattern inside the video's folder, never `..`):
  when it is there before the stage ran, the stage is *given*, not made again (`skills.wf_given_already`). Among Us: `script/1 *.md` (the
  script stage), `script/2*voice*.md` (the voice file), `voice/line*.wav` (the voice's yes and the paid voice step). The approval stop is
  never skipped: it asks its `given_asks` instead ("A script is in the folder already: is it the one you approved?").
- `when: {"issues_in": "<stage>"}`: the stage or stop is needed only when that stage of this run reported something to do (side footage).
  `must_be_clear: "<stop>"`: a check that still finds something sends the run back to that stop. A stop may have its own `choices` and
  `on: {"<choice>": {"write": "<file in the folder>", "text": "..."}}` (the answer "go without" writes `side footage/go without.txt`).
- A resource may say `tags` / `tags_not` beside `held`: Among Us stickers = pictures without the tag `animkit`, animation pieces = with it.
- Adopting again keeps a job's model only when a whole video proved it (`proof`); any other model follows the crew's agent of the day
  (the old one is noted under `was`); a step that became code loses its model.
- The runner (`tools/skill_run.py`) puts the crew's plain record (`<run> record.md`) on each job (`record`: per step what it changed and
  said), makes the video file before a `look` stop, gives the crew the story's title from the approved script, and keeps the run's title
  when the owner goes on.

| Function | Returns / does |
|---|---|
| `skills.adopt_workflow(name="among_us_short", spec=None)` | crew flows (`spec.stages[].flow`) or stages written in the spec (with `spec.agents`) -> the skill file. Again: new steps and instructions are taken, models chosen, drafts, proofs, runs, try-outs, rules and history are KEPT; a job whose agent's instructions changed gets `instructions_changed`; a job no longer in the flows gets `gone`. -> `{name, file, did: adopted\|updated, carried, not_carried, changed, gone}`. `skills.AMONG_US` is the owner's design as data |
| `skills.wf(d)` / `skills.job_keys(w)` / `skills.job_model(w, key)` | the workflow or None / every job `("stage/step", stage, step)` / the model a job runs with now (its proven choice, else its agent's) |
| `skills.crew_parts()` | the crew's flows and agents from every signed workflow (what engine/crew.py loads) |
| `skills.set_job_model(name, key, model)` | a DRAFT model for one job (the canvas); the same model as now takes the draft back |
| `skills.run(name, input, go, resume)` | for a workflow: the plan up to the next stop (`waits`), priced from each job's own runs (`wf_plan`); go = `tools/skill_run.py` runs the stages through the app's crew (`FORMAT_APP`), the voice service step, and at a stop writes a `question` in the waiting list (`stop`, `run` fields; choices by kind) and ends with state `"waiting for you"` (`waiting: {step, asks, queue}`). Answering with approved/done/yes/accept and Go on (`resume`) goes on from there; nothing finished is run twice |
| `skills.stop_answer(name, run, step)` | the owner's choice at a stop, or None |
| `skills.tryout_plan(name, key, models, base)` / `skills.tryout(name, key, models, base, go)` | try one job with other models: its stage again on the inputs of the run `base`, once per model; the plan and cost first. Scored by what its stage's checks found; when the stage makes a whole video, the two videos are judged blind (Sonnet and Opus, both orders, `format_pair.judge`) and a split goes to the owner as a `compare` (fields `tryout`, `job`) |
| `skills.tryout_result(name, key, t)` | a try-out's result on its job. `held` on a whole video makes the model the job's own (`proven: "whole video"`, the draft goes) |
| `skills.job_measured(name, key, rec)` | one run of one job into the skill (the last 10) |
Run records (`runs/<id>/run.json`) of a workflow: `workflow: true`, `given`, `steps: {<stage>: {done, state, crew_run, report, jobs: [{key, model, dollars, credits, seconds, state, parts, issues, did, report}]}, <stop>: {queue, asked, done, answer}}`, `live` while a stage works (its crew jobs). A try-out's run has `tryout: {job, model}` and is not a video made with the skill.
Command line: `python tools/skill_run.py <name> --file <recording> --file <folder> [--text "idea"] --go [--resume <id>]`; `python tools/skill_run.py <name> --tryout <stage/step> --models sonnet,haiku --base <run id> --go [--no-judge]`.
Pages (server `skill` actions): `wf_job` (one box's panel), `wf_model` (a draft), `wf_tryout_plan`, `wf_tryout_go` (plan shown first).
