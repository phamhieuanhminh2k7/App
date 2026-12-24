# Plan: several cheap agents for one job, inside the app (24 December 2026)

## For you (15 lines)
1. Today one box on your drawing is one agent, or many copies of one agent. It cannot yet be a small team with different jobs.
2. The change: inside one box you list the workers, what each keeps, and what the computer checks. To the rest of the video the box stays one box.
3. The computer joins their files, finds a fault, says whose it is, and that worker tries again, at most twice.
4. You click a wrong thing: only the worker who made it gets your note, with its old file. The others stay as they are.
5. A team is not always better. In today's tests one cheap worker with checks often made no more faults than a team.
6. A team paid off for looks (words on screen), for separate things that last the whole video, and for cheaper fixes. So a box starts with one worker.
7. Cheap workers draw poorly. New drawings should be made once by a stronger model (a kit), then cheap workers place them.
8. Money: the writing of one minute cost $0.02 to $0.15 in tests outside the app. In the app today, whole videos cost about $1 to $2 a minute, one kind about $22.
9. Those two are not the same job. My guess for the app after the change: $0.10 to $0.40 a minute without the voice, with drawings ready.
10. One real waste today: a team gets the same long text again for every member, and pays it every time. It is a small repair.
11. About two weeks of helper days, in twelve small steps, each with a check that costs nothing. The first eight need no big decision from you.
12. The preview you can click piece by piece needs the other choice (one drawing program). That one waits for your word.
13. Nobody has watched any of these test videos move or heard them. Still pictures showed faults the computer's checks did not.
14. "No faults found" never means "good". A look at still pictures stays part of the work.
15. Questions for you are at the end (six). Without answers I go on with the guess written beside each.

---
Marks: (M) measured in a test or run, (R) read in the code, (G) guess. Nothing was run or rendered for this page.

## 1. An agent today, and what the findings ask of it
An agent is one of three (R: `engine/flow_work.py`, `flow_skill.py`):
- **One model** (`Maker.one`): one conversation. It gets its instructions and what it reads, answers under `=== name ===` lines. A wrong form is asked again, code checks the answer once (`understood`).
- **A crew** (`Maker.crew`): the same job cut by "one helper per file, part, line or row". `crew.jobs` can already name several jobs, but all jobs read the same things and write the same resources. Finished pieces are kept (`run.d["crews"]`) and unchanged ones are not paid again. Code only glues the answers under `## ` headings.
- **A tool**: code, no model.
Defaults (R): model Opus, effort **high** (`A_KEYS`), up to 12 turns (one), 8 (crew), 60 when it edits the video.

| Finding (M, reports here) | What the engine does today | What is missing | Size |
|---|---|---|---|
| Workers split by thing, one file each | crew splits by piece of a text; jobs share the output | each worker: own file, own form, own reads, own model | medium |
| Some workers read another's file; most read none | all helpers start at once | order in stages | small |
| Haiku writes names and seconds, code works out numbers | code steps sit before the agent or after all of it | a code "joiner" per kind between workers | large (per kind, 1 day each) |
| Code names the fault and its owner, two retries: 56% > 95% > 100% | one correction for one agent; a crew's result is only **told** to you, nobody repairs (`T.check`, `tell`) | fault carries an owner; new call for that worker; up to 2 | medium |
| A repair can make things worse (7 faults became 9) | last answer wins | keep the version with the fewest faults | small |
| Fix = old file + note to one owner | note goes to the agent that made the resource; a crew takes `pieces` | pieces = worker names; only its rows are taken from the answer | medium |
| Code decides who else must look | any change of the shared text redoes all pieces (`same`) | each worker hashes only what it reads | small |
| One sheet of facts, in the fixed part of the question | shared text is in the message | see section 3 | small |
| A strong model draws once (a kit) | an agent has fixed resources | a kit slot, made once, shown to you as stills, reused | medium |
| No manager reads everything; one look at most | no rule; a reviewer agent can be drawn | "who looks at the end": none, files, stills | small / medium (stills) |
| Stills before "good" | pictures go to agents that look (`tools_of`) | a standard stills step with 4 to 6 pictures | medium |
| Price of each worker and retry | credits per step only (`S[k]["credits"]`) | per worker, per try, hidden thinking | small |
| Click a thing, reach its file | note goes to the box you have selected (`preview/video.ts noted`); who made what (`touched`) is not sent | rows know their worker; page gets it | small (worker names) / large (click on picture) |

## 2. The new shape of one agent
**What you see in the builder.** The box keeps its name, what it reads and gives. A third kind beside "one model" and "crew": **team** (my word; in the file it can be `crew` with a list of workers, so old workflows stay as they are).
- **Workers**: a short list. Each: a name ("Map", "Moves", "Words"), one sentence of what it holds, which file it keeps, which other files it may read, model (Haiku unless you say).
- **Sheet of facts**: a page the team shares (sizes, colours, names, seconds, the one thing the video is about). Written by code from what is already known, or by Sonnet once. You can read and change it.
- **Checks**: plain sentences with a tick ("every number said is in the table", "nothing under the subtitles", "the last line of the chart reaches the finding"). Each is code. A new one is written for you.
- **Kit** (only for new drawing): drawings by Sonnet, made once per look; you say yes on still pictures.
- **Who looks at the end**: nobody / Sonnet reads the files / Sonnet sees 4 to 6 stills.
- **Retries**: 0, 1 or 2 (2 unless you say).

**What you never set:** effort, turns, tools of a worker, the order of sending, cache, size limits, how files are joined, who must look after a change, which rows a fix may touch.

**Video page while it runs.** The box shows "Animation: 3 of 5 workers". Opened: each worker with writing / checking / fixing (1 of 2) / done, and its credits. A fault code could not cure is one plain line with the worker's name.

**When a fix travels.**
1. You click a thing and write. The page shows chips for the files that made it: "its look (Cast)", "where it walks (Moves)", "when (Timing)". You write nothing else; if you just write without a click, one Sonnet call picks the worker.
2. Before the fix, code notes what must be true afterwards where it can (the wish check).
3. That worker gets order, sheet, its old file, your note. It returns the whole file; code takes only the rows the note may touch.
4. Code sees which other workers read a changed row; only those look, only there.
5. The new version is kept only if checks find no more than before. It waits for your yes, as today.

**With and without the foundation choice** (`FOUNDATION.md`):
- Needs nothing from it: workers, files, checks, retries, per-worker price, a note sent to a worker by name, playing a finished mp4 in the PC page, sending `touched` to the page.
- Needs option A (one drawing program, a data file per role): clicking a thing on the live picture and getting file and row. Its chips come from "every drawn thing carries its rows".
- Today's preview (the editing language) can give the same for Among Us only: `touched` says which agent made an item; it would have to say which worker too (G: small).
- What the tests add to `FOUNDATION.md`: the file shapes are now known (JSON rows with ids; places by name, never shared coordinates; rows tied to the fact or sentence, not to "shot 4"). Option A's format should follow these.

**One rule to change:** today an agent that gives a "change" edits the video itself with the tool, over many turns. Team workers never do. They write their file; code lays it into the video.

## 3. Money and time
**Count, per call:** worker, model, try (1, 2, 3), what for (make, repair, fix, look), tokens new / written to store / read from store / out, letters of the visible answer (out minus letters/4 = hidden thinking, roughly), seconds, credits. Where: `Maker.talk` (`diary.note`) and `Job.spend`; the run keeps a list per step; Usage and the box show it. Prices are already in `engine/diary.py` (Haiku's 5x over 100,000 included) (R).

**Limits the engine holds by itself** (not settings):
- A worker's question under 30,000 tokens in the normal case, refused above 60,000 (count letters/3). Above 100,000 Haiku costs 5 times (M).
- A worker: one turn, no tools, effort low (M: on a map task low billed 10 to 40% fewer tokens than medium or high, same results; one full run saved nothing).
- A retry is a new short call (order, sheet, its file, the fault lines), not the old talk sent again.
- At most 6 calls at once on this PC (today 4, `ROOM`); a time limit of 400 s or more per call.
- A retry only while faults fall. The ceiling in credits (`Job.room`) is asked before every worker and retry.

**The same text paid again: where, exactly** (R: `Maker.crew`, inner `do`): the system text is only the agent's instructions; `own_things(a)`, the shared texts, the decisions and the standing notes are glued **in front of each helper's message** (`body`). Text in the message is never read back from the store (M, `PRICES.md`). And all helpers are started at once, so even a stored start would be written by each. In the explainer 79 of 81 questions began with the same 50,437 letters (M, `research/directions/models/THE WORK.md`): about 8,500 of 16,581 credits.
**Fix:** put everything identical into the system text, byte for byte, no names or dates in it; hand it over as a file (`--system-prompt-file`; the program's help names it; long command lines break on Windows, which `Maker.one` works around today and `crew` does not); start one helper, start the rest when its answer begins. For the explainer the sum says about 9,000 credits instead of 16,581 (worked out, not tried). With Haiku and a short sheet it saves only about 15% (M), so do it, but do not count on it.
Also: `Maker.one` asks a wrong answer again inside the same conversation, which sends the whole talk again (R).

**What one minute of video costs** (dollars; not like for like, read the last column)
| | per minute | what is in it |
|---|---|---|
| In the app as it is, explainer, all Sonnet | about 22 (M) | voice, stills, judges, 47 minutes |
| In the app as it is, data story / words / map | about 1 / 1.14 / 1.97 (M) | voice and judges; 5 Sonnet agents or so |
| Explainer with only the same-text repair | about 12 (worked out) | as above |
| Test outside the app: words on screen, one Haiku + code | 0.02 (M) | writing only; no voice, no look, no render |
| same, 4 Haiku roles + Sonnet manager (looked best) | 0.09 to 0.13 (M) | writing only |
| Test: 60 s explainer, Haiku roles / Sonnet alone | 0.07 to 0.15 / 0.51 (M) | writing; Haiku's pictures were clearly weaker |
| Test: comic, Sonnet draws parts, Haiku places | 0.59 (M, 20 s x 3) | drawing every time; a kept kit would not repeat it |
| **App after the change, kit ready** | **0.10 to 0.40 (G)** | writing, retries, one look, one stills look; no voice |
| App after the change, a new look, first video | 0.50 to 1.50 (G) | adds the kit drawn by Sonnet |
- A fix: $0.001 to 0.01 with a worker, $0.02 to 0.14 with Sonnet alone (M). Time: a small worker 10 to 40 s; one Haiku holding a full minute 110 to 180 s (M). The join and checks add seconds; stills need the PC's one lock for heavy work.
- Not counted anywhere: the designer's own work on checks and kits (seen $0.10 to 0.30 and 20 minutes a job, G for the dollars). In the app this is paid once per kind if checks and kits are kept.

## 4. Order of building
Each step: a helper, a day or less (G). Each check is free: stand-in answers (`FLOW_STAND_IN`) or a caught command line, its own folder (`APP_NOTE`), in a new `tools/test_team.py` taken in by `check_all.py`.
| # | Step | Free check | Needs |
|---|---|---|---|
| 1 | Same text once: identical part to the system file, first helper alone; one turn, effort low for helpers without tools | catch what `host.worker` is given: system equal for all, message has only the piece, start order | nothing |
| 2 | Count per worker and try, hidden thinking; show in the step | stand-in run with 3 helpers and 1 retry: 4 rows that add up to the step's credits | nothing |
| 3 | Size limits and refusal in plain words | a 70,000-token text is refused or cut, never sent | nothing |
| 4 | Workers with own file, form, reads, model; stages (`flow_skill.py` keys, `Maker.crew`) | a team of 3 stand-ins, one reading another; old crews pass unchanged (`test_flow`, `test_runs`) | 1 |
| 5 | Checks that name an owner; up to 2 retries; keep the fewest faults | stand-in wrong then right; wrong three times; a repair that adds faults is thrown away | 4 |
| 6 | Fix to one worker: note carries the worker; only allowed rows taken; readers look only if their rows changed; code edits of the sheet with no model (a colour) | change one row: exactly the named calls; a colour: none | 4, 5 |
| 7 | Sheet of facts as its own thing (read, changed by a note) | a changed fact calls only who reads it | 4 |
| 8 | Video page: workers and states, note to a worker by name, `touched` sent, finished mp4 plays with notes by second | `test_flowpages.mjs` on a stand-in | 4, 6 |
| 9 | Builder page: set up a team | page check on a stand-in; the file saves and opens signed | 4 |
| 10 | One real kind moved: words on screen (files and checks exist in `words on screen/`; team looked best) | its check and repair code on kept answers; `RUNS_CODE` set if it runs what a worker wrote | 5; **your yes for the paid run** |
| 11 | Stills step and the one look | stills from a kept result, through `safe.heavy`; look mocked | 10 |
| 12 | Kit: made once, your yes on stills, kept with the project | stand-in kit: second video makes no drawing call | 10, 11 |

**Can be built without deciding the foundation:** 1 to 7, 9 to 12, and most of 8.
**Must wait for you:** the one drawing program and click-on-picture (`FOUNDATION.md` A, 10 to 15 days, G); moving Among Us onto team workers (its workers edit the video today); any paid run; how much a video may cost.

## 5. What the tests did not settle (do not build on these)
- **Looks against one Sonnet alone for the money.** Data story: one Sonnet looked best. 60 s explainer: Sonnet far best. Words on screen: team best. Kit plus Haiku against Sonnet alone: never drawn.
- **A second example video.** Almost every way ran once or twice on one order. Code repairs were written after seeing the faults they repair (words on screen: not held out).
- **Motion and sound.** Stills only; no clip was watched, nothing was heard, no voice in the tests, word seconds were often estimated.
- **Real users' notes.** Each fix test used one note written by the testers. Vague notes ("make it better"), two notes at once, and notes on a picture were never tried.
- **Kit and worker meeting.** A fridge moved and an arm kept reaching the old way, with checks green.
- **Who writes checks for a new kind.** In the tests Claude wrote them; how good a Haiku team is depends mostly on them. A wrong check was obeyed.
- **The app itself.** None of the team ways ran in the engine; the `claude` program's storing of long system texts was measured once, small.
- **A manager.** Haiku managers, no managers and no final look all gave mixed results; the plan has no manager, only an optional look.
- **Not read for this plan:** `among us wave 2/`, `explainer wave 2/` and `example/` (your Opus video) have no `REPORT.md` yet; their results may change sections 2 and 5.

## 6. Questions only you can answer
1. **Start with one worker, or a team?** I assume: a new box starts with one Haiku and checks; a team is chosen for design work, lasting separate things, or cheap fixes, and the builder proposes it.
2. **May Sonnet draw the kits (and be the whole worker where looks are the point)?** You asked for Haiku and Sonnet; I assume yes: Sonnet draws once, Opus only if you ask for a last judge.
3. **What may one minute cost, and what may one fix cost, before the app stops and asks?** I assume $1 a minute (warn) and $3 (stop), a fix 5 cents.
4. **May the app take still pictures on its own for the look?** It uses the PC's heavy lock and some minutes. I assume yes, 6 pictures, once per new video and after a fix.
5. **Do you want to click things on the live picture (one drawing program)?** I assume: not yet. Notes go to a worker by name first; decide after you have used it on one kind.
6. **Which kind first?** I assume words on screen (the team looked best there, checks exist). Among Us, which you named in your own example, would be second and is larger.
