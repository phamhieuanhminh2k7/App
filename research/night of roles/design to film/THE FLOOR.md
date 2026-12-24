# The floor: the same tools for any design that is a page with a timeline
Code: `floor/` (floor.py 384 lines, page.js 159, shot.mjs 34). Outside the engine. No word of any kind of video is in it.
Run: `python "research/night of roles/design to film/floor/floor.py" JOB <tool>`; JOB = `data` or `map`.

| Tool | Goes in | Comes out | Model |
|---|---|---|---|
| `cut` | video/script.txt | out/words.json: number, word, start, end (2.6 words a second, silent) | none |
| `lead` | CATALOGUE, SHEET, the head lines and rules of design.json, facts, numbered words | out/plan.txt | Opus (design.json `leader`) |
| `plan` | plan.txt, the catalogue | faults: unknown or undrawn name, a word in no line or two, states that do not join; one repair by the leader | only the repair |
| `call` | plan lines, design.json `crew` and `reviewer`, facts | out/tables.json: `settings` and `rows` by line number | Haiku, 6 side by side |
| `draw` | LOOK, PIECES, catalogue lines of the called names, the piece form, an example of this video's data | pieces.js, once per kind; `draw note.txt` = one repair with measured faults | Sonnet, one call |
| `build` | tables + plan + words + facts + colours + assets + pieces.js | out/page.html (places and seconds worked out, everything scheduled) | none |
| `check` | the page, ten pictures a second | out/faults.json: page errors, jumps, and the types of `the stage/stage_checks.py` | none |
| `stills`, `film OUT.mp4` | the page | sheet of stills; one mp4 (engine's lock, ffmpeg -threads 6) | none |
| `fix "note"` | the note, the lines, their table fields | one change of a table; then `build`, `film` | Haiku |
`sum` prints the ledger. `beside.py JOB <reference sheet folder> out.png` lays 8 reference stills above 8 of ours.

## The forms a design must be written in
**design.json** (the one file the trials did not leave; written by hand tonight, 2 files of about 60 lines of data)
`frame` [w,h] · `font` · `colours` {name: #hex} · `leader` · `plan_head` [one line each, as the leader must write it] · `lead_rules` ·
`assets` {name: path of a JSON} and `assets_note` (its form, in one line) · `draw_note` · `captions` ("whole line" when lines show words before they are said) · `least_letter` (share of height) ·
`crew` [ {name, model, each: "line", common: text, jobs: {Ability or "*": {text, give}}} | {name, model, each: "video", text, give} ] · `reviewer` {model, text}
`give` is the worker's table: field -> one of `text`, `word` (a word number inside the line), `id`, `ids`, `words_by_name` (id -> word number), `list`, or a closed list `["a","b"]`.
Code refuses a wrong field, names it, asks twice more, then sets the plain value.

**facts.txt**: one row a line, `id | column | column ...`. Ids are what plan targets and tables use.

**CATALOGUE.txt**: `Name - what it can do | takes over: s, s | leaves: s | settings: ...` ; `not drawn` in the line hides it; a line with `on:` or under `TOPS` owns no words. A state is a short fixed name, or `any` / `same`. Never a sentence.

**The plan** (one form for every kind)
`key: value` head lines (a key may repeat) · `fact: a | b | c` · one line a call: `Name first last | target | settings | idea` · `+ ` before a line laid on top · `missing: ...`

**A piece** (`floor/PIECE FORM.md` is what Sonnet reads)
`PIECES.always.push(kit => ...)` and `PIECES["Name"] = (call, kit) => ...`. A piece only schedules: `kit.add/to/remove` on THINGS (rect, circle, line, poly, text with counting `num`, or its own `KINDS.x = {draw, box, project}`), on `kit.t(word)`.
`call` = {n, name, first, last, t0, t1, target, idea, settings, row, top}. What stays on screen is the same thing id, moved; so handovers need no extra form. A letter can be `pin`ned to a point of another thing (a town on a map).

**The sheet of the look** = `LOOK.md` (read by Sonnet) plus `colours`, `font`, `frame` in design.json (read by code).

## What a piece or an agent must provide so the floor needs no change for a new kind
- A piece: every ability the plan may call; everything that changes is a prop; no word, number or name of one video in the file; `kit.fault()` for what it cannot do.
- A worker: a flat JSON of the fields its `give` names, nothing computed.
- A new sort of picture: its own `KINDS` entry (the map is one, written by Sonnet: a globe with colour per country).
- A new sort of data: a JSON asset (the map read `world.json`, Natural Earth, public domain, already in the app).

## Not in the floor
Fetching from a shelf by name; the voice (words.json would come from the voice maker); checking that every number said is in the facts; a design's own checks (only general ones run); sound; footage.
