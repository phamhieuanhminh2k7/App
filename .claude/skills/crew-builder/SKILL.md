---
name: crew-builder
description: How to design, add, change and test the crew of the owner's video app - cheap agents (Haiku, Sonnet) that work together in a flow, with checkers and one final Opus reviewer. Use when the owner asks for a new agent or subagent, a new crew, flow or workflow, to change who does what (models, checks, order), or why the crew costs what it costs.
---

# Building the crew

**Two ways to use the crew.** The fixed flows below are ready-made plans for the owner's Among Us Shorts (one kind of video among others).
For ANY other video (an explainer, text animation, a footage edit, a mix) the main Claude writes a plan on the fly with the skill
**crew-director** (`crew(plan: ...)`): code turns it into jobs with their needs, picks the cheapest model that reaches the plateau
(`crew\capability.json`), adds the fixed instructions (`crew\library\`) and runs it. A new kind of job for those plans is added in
`crew\kinds.json` + a card in `crew\library\`, and measured with `python tools/crew_calibrate.py`.

The crew lives in `D:\Claude\App\crew\`: one file per agent (`agents\<id>.md`), one file per flow (`flows\<id>.json`). The app runs a flow itself
(`engine\crew.py`): no model is paid to hand work around. Each agent is a small Claude of its own that gets only what its step gives it. The owner
sees agents and flows on the **Crew page** of the app and can switch steps off or change a model there.

## Never write the files yourself
The tool `crew` of the app writes them, into the crew of the app that is running, and checks them first:
- `crew(make_agent: {id, title, about, model, effort, tools, prompt})`: a new agent, or a change to one the owner made. `tools`: "edit", "look", both, or "" (most agents need none).
- `crew(make_flow: {id, name, about, needs_from_you, steps: [...]})`: a flow. It is refused with the reasons when something does not fit; the answer draws it.
- `crew(show: "<flow id>")`: a flow as it is now, to change it: send it back whole with `make_flow`.
- `crew(agent: "<id>", task: "...")`: one agent alone on the open video. Always do this with a new agent before it goes into a flow, on something small, and tell the owner what it found and cost.
The app's own agents and flows are changed by the owner on the Crew page (model, instructions, leaving a step out), not by you; to change one, make a copy under a new id.
The formats below are what `make_agent` and `make_flow` take; the files in `crew\agents` and `crew\flows` are only for reading.

## The owner's workflow for a Short: `make_short` (2026-12-20)
The owner designed this one himself; it replaces `build_video` for new Shorts (the old flow stays). Code for it: `engine\crew_slots.py`.

| Step | Who | What it does |
|---|---|---|
| `setup` | code `setup_short` | recording, voice (every word timed), side footage from `<folder>\side footage\`, the music to choose from. Lays no music |
| `allocate` | **allocator** (Opus), agent 1 | one slot after the other for the whole voice: footage (cut to fit), chat, screen, animation (left blank), rewind. It alone owns the timing |
| `place` | code | lays the slots: footage as clips, chat and screens as `raw_<name>` (the whole frame, with the line found on screen by code), animations as blank `todo_<name>` |
| `effects` | **slot_effects** (Haiku), agent 2, one per part | camera, cut-outs in place of `raw_...`, zooms, stickers, ways in. Never the timing |
| `animate` | **slot_animator** (Sonnet), agent 3, only parts with a blank slot (`"only": "animation"`) | fills `todo_...` |
| `captions` | code | the spoken words under the picture, two or three at a time |
| `finish` | **finisher** (Haiku), agent 4 | music and sounds |
| `fit` | code | the workflow check: blank slots, a cut of the allocator that is gone, a moved voice line, one thing touched by two agents, things on top of each other. Each problem goes back ONCE to the agent that last touched the item (the run's log, `<run>.log.jsonl`); the rest is in the report |
| `review` | **final_rater** (Opus) | a rating out of 10, problems with a proposal each. Changes nothing: the owner decides |

The script before it: flow `write_short_script` (agent **short_writer**: the script plus `## Cuts`, `## Side footage` and `Never shown:`; **side_checker** checks them). The allocator works only from those cuts.
New things a step can be given: `words` (every word with its second), `cuts` (the script's cuts, the notes of only those seconds, the side footage), `slots` (the slots of a part with each start as it must be written), `audio` (music and sounds that are there), `log` (who changed what).
Measured on its first two runs (a Short of 164 s, 85 slots): about $1.10 and 10 to 16 minutes: allocator $0.53, nine effects agents $0.18, three animators $0.22, finisher $0.01, rater $0.16.
Start it: `crew(flow: "make_short", folder: <the video's work folder>, recording: <the analyzed recording>, plan: "new", title: ...)` on an empty video.

## Design it backwards
1. **Start from the result.** What does the owner get at the end (a built video, a script to approve)? What must be true of it?
2. **Find what each piece depends on.** Script only? The notes of the game? The finished pictures? The sound? Write exactly that as `needs`. Two steps
   that need nothing of each other work at the same time.
3. **What needs no thinking is code, not an agent** (copying, laying out, measuring, saving a file). Code costs nothing.
4. **One job per agent, with a clear form of answer** (a line per item, or JSON). Its instruction says what to do in as few steps as possible and what
   to answer. Nothing else.
5. **Give each agent only what its job needs** (`gives`). Every extra thing is paid again in every step of that agent.
6. **Split by parts** (`each: "parts"`) only when the parts do not need each other.
7. **Models:** Haiku for looking, checking, listing and anything with a fixed form; Sonnet for building; Opus only for planning, hard judgement and
   the final review. Effort `low` unless the job really needs more.
8. **Checkers** answer with JSON issues and send the work back (`back_to`) at most 1 or 2 rounds. **One final reviewer** at the end, who also writes
   the feedback for the owner.

## What it costs (measured 2026-12-18, a Short of 164 s)
Fable alone: about $7.50 of tokens. Opus alone: $3.56 in 17 min. The crew with Sonnet builders: $1.44 in 4 min. With Haiku builders: $0.49 in 8 min, as complete as Sonnet's in that test. All Haiku checkers together: 1 cent. The Opus final reviewer: about 22 cents. A whole script by the script crew: $0.75.
So checking is nearly free, building is where the money goes, Opus belongs at the two ends.

## An agent: `crew\agents\<id>.md`
```
---
title: Hook critic
about: Judges only the first two sentences of a script
model: haiku
effort: low
tools:
---
You judge only the hook ... (the job, the steps, then exactly what to answer)
Answer with JSON only: {"issues":[{"at":"1","problem":"one sentence","fix":"the better words"}]} ; good enough: {"issues":[]}.
```
- `model`: haiku, sonnet, opus (fable only if the owner asks). `effort`: low, medium, high.
- `tools`: empty (it only reads and answers), `look` (sees moments of the video or the recording), `edit` (changes the video). Give `edit` only to builders.
- A checker's answer is `{"issues":[{"shot" or "at", "problem", "fix"}]}`; a final reviewer adds `"verdict": "ready"|"fix"` and `"feedback"` for the owner.

## A flow: `crew\flows\<id>.json`
```
{"name": "Write the script", "about": "...", "needs_from_you": "an analyzed recording",
 "steps": [
  {"id": "read", "title": "Read the game", "about": "No Claude needed", "code": "read_game", "needs": []},
  {"id": "write", "title": "Write", "agent": "script_writer", "needs": ["read"], "gives": ["state", "notes", "example"], "task": "Write the script."},
  {"id": "hook", "title": "Hook", "agent": "hook_critic", "needs": ["write"], "gives": ["draft"], "back_to": "write", "rounds": 1, "task": "Judge the hook."}]}
```
A step has `id`, `title`, `about`, and either `agent` or `code`; `needs` (steps it waits for); `gives` (below); `task` (the last thing the agent reads:
what to do now); `each: "parts"` (one agent per part of the story, after the code step `setup`); `back_to` + `rounds` (send issues back to that step);
`skip_if` (skip when the run already has that, e.g. `"plan"`); `hears: true` (also gets what the steps it needs said).

**What a step can give** (the list `Gives.ALL` in `engine\crew.py`):
- `look`: the owner's look and how to write shots (`crew\look.md`), for builders.
- `files`: the names of the pictures and the regions of the recording.
- `lines`: the spoken lines with times, and the director's plan for them.
- `notes`: the game second by second (around the plan's seconds for a part, else all, shortened).
- `state`: the summary at the top of the game's notes (players, roles, meetings).
- `script`: the approved script.
- `shots`: the list of shots with their times and words.
- `sheet`: one picture of every shot (pictures cost most: only for those who must see).
- `measure`: what the code step `measure` found (black, too long, too fast).
- `draft`, `example` (the latest answer of the writer; the last approved script as a model): wanted by `write_script`, not in the app yet.
A new kind of `gives` or `code` must be added in `engine\crew.py` first: ask the main session for it, do not write it yourself.

## Test before you trust it
1. `make_flow` checks it and says every mistake in plain words (unknown model, step nobody waits for, `back_to` without rounds...). `python tools/crew_check.py` does the same for all files at once.
2. Test a new agent **alone** on something small: tool `crew` with `agent` and a short `task`. Look at its answer and its cost on the Crew page.
3. Only then put it in a flow and run the flow once on a short video.

## Tell the owner
Before you build: who does what, with which model, and what it should cost, in a few plain sentences. Show the flow as a picture in the chat:
the drawing that `make_flow` or `show` answers with. Then say: "You can see it on the Crew page."
