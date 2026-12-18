---
name: workflow-builder
description: How to turn a few videos a flagship model made (Opus or Fable, with the owner's notes) into a cheap automated workflow for that exact kind of video - take the examples apart into jobs, replay-test each job with code, Haiku, Sonnet and Opus to find the cheapest that holds, run it on the crew runner, judge the result (agents first, then the owner), and update it after a note. Use when the owner says "automate this kind of video", "make the next ones cheaper", "from now on ..." about a format, or asks which part of a workflow can be cheaper and what that costs in quality.
---

# Building and updating a workflow for one kind of video (a FORMAT)

A format = one kind of video of one channel. The flagship makes the first 2-3 by hand in the app's chat (the diary keeps the
session). You then find the jobs, test who can do each one, and write the workflow. Different jobs get different models: the
creative core usually stays strong, the rest falls to Haiku or to code. Files: `formats/<name>/` (`engine/formats.py` explains
each file). Tools: `tools/format_build.py`, `format_replay.py`, `format_run.py`, `format_judge.py`, `format_update.py`.
Run them with `FORMAT_APP=<the test copy's cache/app.json>`: never test on the owner's open app. Every dollar goes to
`cache/formats-test/spend.jsonl`. Numbers of a real build: `WORKED.md` beside this file.

## 1. Examples (needs the owner)
- 2 accepted videos of the same format, made by the flagship through the app's chat, each in its own video folder, each with 1-2
  of the owner's notes. `format_build.py add <fmt> <n> <project folder> <logs folder> <input.md> <media...>` copies the project,
  the diary lines of that video, the owner's words and what each answer cost, and reads the video into `cutlist.json` by code.
- `input.md` = what went in (the idea, what happens second by second in the material). Without it no job can be replayed.
- Examples made another way (a crew plan run by Opus, no chat, no notes) work too: the brief and notes are then empty and the
  flagship's cost is the run's cost. Say so in format.json; there is less to learn about taste.
- A test copy of the app must run with `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`: the chat otherwise writes "rules" into the owner's
  own memory folder without asking (it happened once; undone).

## 2. Take apart (Opus, once, about $0.3)
`format_build.py apart <fmt>`. Opus reads all examples (input, notes, what the flagship said and did, the short list) and writes
`jobs.json` (each job: what it owns, fixed or variable, needs, eyes yes/no, its rule with numbers, sure/unsure), the "show" of
every shot (`examples/<n>/edl.json`), `style.md` with sure/unsure lines, and the open questions. How to find the jobs:
- One job owns one kind of thing in the project: the cut (source seconds, order, lengths), the aim (camera, cut-outs), the words,
  the effects and ways in, the sound. A new kind of video adds its own (a text animation: words, pictures and their moves, layout).
  `formats.cutlist`, `OWNS`, `strip_calls`, `score` and the take-apart prompt know only the footage ones: for another kind, add
  its owners to them first (the fact_explainer proof did it in `tools/format_fact.py` and new functions in formats.py), or write
  the take-apart by hand from the short list; do not force a text video into cut/aim.
- FIXED = the examples follow one rule up to numbers the edit list gives -> code. VARIABLE = depends on the material -> a model.
- The same owner (say "captions") is often split: the words are variable, their look and timing fixed. Split them.
- A job needs EYES when the right answer depends on what is on screen (where a chat line is). Give it pictures; a job without
  eyes copies the example (step 4).
- An intermediate list between the creative job and the rest (here the edit list: shots with source, length, what each shows,
  caption, hit, role) lets code do most of the work. Design it first; code must be able to read it out of an accepted video too.
- Animation and transitions are usually fixed per role ("results shot: zoom in 0.4 s, shake at +0.7"): make them code from the role.

## 3. Replay test (the heart)
For ONE job: each candidate gets exactly what the flagship had for it, rebuilds only that job on a copy of the accepted video
(the job's output taken out by `formats.strip_calls`), and is scored: by code against the accepted video (same things at the same
times, values within tolerance, nothing else changed; 0-5) and by a blind Sonnet judge who sees all versions and the accepted one
shuffled (0-5). `format_replay.py edl|aim|fixed <fmt> --examples 1,2 --cands code,haiku:L1,haiku:L2,sonnet:L2,opus:L2 --dry` first:
it prints runs x typical cost. Then without `--dry`.
- Levels: L1 = the take-apart's rules; L2 = + recipes from the accepted calls (or one accepted edit list); L3 = + the style.
- The yardstick is OPUS DOING THE SAME JOB AGAIN, not the accepted video: another good answer differs, and the blind judge often
  scores the accepted version below candidates (2.6-3.8 of 5). Compare candidates with the Opus replay.
- Stop testing a job when: the cheapest candidate is within 0.6 of Opus on 2 examples; or a model's score stops rising with more
  instruction (next level < +0.5); or the job's whole cost is under a cent (test code + Haiku only).
- The judge cannot hear: sound is scored by code only, and the owner's ears.
- Code winning a replay can be luck: both examples may share one template (the same sentence shapes). Before trusting a code
  job, try it on an input that differs (another script shape); if it breaks, the job is variable after all.
- A job that IS the whole flagship's work (the layout of a text video) has no cheaper yardstick: the accepted example is the
  yardstick, and Opus redoing it is the most expensive candidate. Test code and Haiku against it and say "only code tested".
- Replays leave copies `rp_*` in the test copy's projects: `format_replay.py clean x --projects <folder>` at the end.
- Code jobs that fail are usually a refused call (a property that does not belong) or a wrong reading of the example: check the
  app's answer of one code call before trusting a 0.
Verdicts (`formats.verdict`): "comes down a lot at the same quality" (within 0.6, at least 2.5x cheaper), "comes down a little",
"stays with the strong model"; and beside it "much cheaper loses quality: X is Nx cheaper and P points lower" so the owner can choose.
`format_build.py choose <fmt>` writes the workflow from the replays: a new numbered version, with the instruction texts themselves.

## 4. Run, and check the run itself (replays are not enough)
`format_run.py <fmt> <input.md> <media...> --title ...`: the variable job (a model, with a contact sheet of the clip) writes the edit
list; code writes the exact calls of the fixed jobs; `formats.crew_plan` makes a plan for the crew runner (engine/crew.py, unchanged):
parts of 3-4 shots, branch footage; the exact calls and long instructions go in the plan's notes (a brief is read by the runner's
promise check: quoted words in it become texts it looks for, and quotes stripped from JSON make recipes unreadable).
The first runs on a NEW input showed what replays hid: the edit list writer without eyes copied the example's ending and held the
reveal 9 s; Sonnet passed the replay (within noise of Opus) but not the new input. With the clip sheet, Opus was 1 point above
Sonnet: the creative core stayed with Opus ($0.06-0.10 a video, against $1.3-2 for the flagship's whole build).

## 5. Judge: agents first, then the owner
`format_judge.py <fmt> <run> <flagship version of the same input>`: code (against the flagship's video), a blind judge (both,
shuffled), a cold viewer (Haiku, the crew's video only: where confused, where dull). The rule (also in workflow.json):
- pass: crew >= flagship - 0.6 by eye, code >= 3, the viewer names no confusing moment.
- send back: crew more than 1.5 below, or code names something missing -> to the job that owns it, once.
- to the owner: code and eye disagree by > 1.5; a grey zone (0.6-1.5 below); the difference is on an "unsure" line; taste no
  example covers (a new kind of joke, a clip unlike the examples); and ALWAYS the first 3 videos of a new workflow version.
What the judge or the owner says becomes a note (step 6). Without a flagship version of the input, compare with the examples'
blind scores (pass = within 0.6 of their mean) and the viewer, and say that the yardstick was weaker.

## 6. Update after a note
`format_update.py note <fmt> "<words>" --source <video>`: Haiku ($0.001) sorts it: "this video" (only that video, crew
apply_notes) or "from now on"; which jobs; param / rule / new. It goes into `learned.json` (source, sure/unsure, removable).
- param (a value code reads: place, size, colour): `format_update.py param <fmt> <rule> '<patch>'` -> new version; check the
  examples by code. About $0.001 and seconds.
- rule for a model job: the rule joins that job's instructions (`formats.rules_for`); replay ONLY that job, current model plus the
  next stronger one, on the examples: $0.1-0.5.
- new (something no example has): the flagship shows it once on one example in its chat ($0.5-2), add that as a new example
  version, replay the touched jobs. Accept the cost; it is still a fraction of building anew (about $9 here).
- Every change is a new `versions/v<k>.json`; `format_update.py undo <fmt>` goes back. The first 3 runs of a version go to the owner.

## 6b. Try-outs: unsure findings become questions (round 2)
- `format_tryout.py list <fmt>`: the reader's unsure findings, the style's unsure lines, the open questions.
- `format_tryout.py stretch <fmt> <project> <from> <to> --finding ... --a ... --b ... --calls-b '{"remove_parts": [...]}'`: two
  versions of ONE stretch (a copy of the project changed by code), two short renders, no model: about 30 s and $0. It becomes a
  `tryout` item in `queue.json` with one plain question. `format_tryout.py next` rides the variant in the next video instead.
- The owner's answer (`formats.answer(fmt, id, choice, note, scope)`) makes the finding sure (a rule in learned.json with the
  queue id as its source, the reader's finding marked "sure (owner)") or removes it. A note is "this video" or "from now on".
- Everything the owner must see goes through `queue.json` (contract: `formats/README.md`).

## 6c. What round 2 taught (meme_short and pov_meme; numbers in REPORT.md section 14)
- Judge whole videos only in PAIRS against the flagship's version of the same input (skill video-judge). Absolute scores lie.
- A replay verdict is not enough: `formats.unconfirmed` lists jobs handed down on replay alone; the first whole video decides
  (`formats.confirm`). Round 1's "aim to Haiku" did not hold: every whole crew video lost.
- Adding eyes AFTER a weak build did not close the gap: a Haiku or Sonnet checker, Sonnet aiming, even an Opus review with one
  repair ($0.14 to $0.75 a video) all lost to the flagship (Opus judge, both orders). Even the flagship's OWN edit list built by
  code + Haiku aim lost. So the gap sits in the build (cut-out boxes, layout, dimming), which the flagship gets right by looking
  at each result in its chat. Next to try: the aim job looks at its own cut-out after it (a loop per card, not per part).
- Code that sends exact calls (plan field `calls`, `who: "code"`) costs nothing and halves the crew's cost; a refused call goes to
  the job's model to mend.
- For a frame with fixed slots (the meeting chat), code (the bottom slot) aimed as well as Sonnet in the replay and Haiku failed
  (boxes elsewhere); on a new input code put wrong lines on cards. A card's words must be known to aim at it: label the
  accepted cards first (Haiku reads a crop for $0.002).
- A flagship chat that goes on for several videos re-reads its whole context: the second POV example cost $6.5 against $2.1-2.3
  in a fresh chat. Start each example in a fresh chat (`drive.py fresh`) and open the video in the right SHAPE ("short" for a
  band layout): the flagship rebuilt every video once because the test driver opened an upright one.

## 6d. What round 3 taught: better hands before a stronger model (numbers in REPORT.md section 15)
- When a job does not come down, first give the cheap agent (or code) better HANDS before a stronger model: code finds the
  candidates (engine/find.py, tool `find`: every text on screen as numbered blocks with boxes, when each first appears), the
  agent only chooses a number. Models are poor at pixel boxes and good at choosing. On the 36 accepted cut-outs: code's fixed slot
  15 right, Haiku guessing boxes 3, Sonnet looking and correcting 33 ($0.015 a card), Opus looking and correcting 28 of 29 ($0.02),
  `find` + the format's card rule 36 with no model at all ($0); Haiku or Sonnet choosing among found blocks 34.
- When the words of the thing are known (the edit list names the line), no model is needed: `find` + a rule. A model chooses only
  when the words are unknown ("the funniest line").
- When taking a format apart, read the session record for what the flagship used its EYES for (looks between edits, corrections
  of a box, "the line is cut off"): those are the jobs that need hands (`find`) or a strong model. Here: the cut-outs and the
  camera; not the taste.
- A hold second written by a model is often off by a second (the chat slides in, scrolls): let `find` move it to when the line is
  readable and steady (`find.cut`).
- Pair the whole video before trusting it: with `find`, pov_meme no longer lost (Opus preferred the crew in both orders, Sonnet
  split); meme_short still lost until the camera too came from a rule, because its remaining faults were the aimer's crops.
- Check what the flagship's PROJECT does, not only its video: meme_short's flagship cut-outs lie above the shot, so the shot's dim
  does not darken them; parts of the shot are dimmed with it (engine/draw.py). Code that copies the look must copy the layering.

## 7. What it cost here (meme Shorts, 2 examples; details in WORKED.md)
Flagship: $2.7 and $4.0 per example (first build $1.3-2.0, the rest notes in a long chat), $1.3 for the third input. Building the
automation: take-apart $0.28, replays $1.6, runs and judges while fixing $0.45. A video by the workflow: about $0.09 (Opus edit list
$0.06, Haiku aimers and senders $0.03) and 1 minute, scored 1.0 of 5 below the flagship by the blind judge: the owner decides.
