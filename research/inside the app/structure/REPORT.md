# Step 3: the talk shorts by Haiku workers under Sonnet managers, Opus at the top (25 to 26 December 2026)

**Where each part of the owner's structure is** (project "Talk Short (form 3)" in his app, `workflow.png`):
1. **Opus assigns**: the agent *Editor* chooses the passages, plans every moment and names in a table which agent works at which moment. A yes waits behind its plan.
2. **One work, several agents**: *Scene* (room, standing things, hanging things, space, map), *Words* (beside the head, at the collar, on a page), *Thing maker* (built, grown, paper), and one *Eye*. Not assigned = not called.
3. **Inside each box a Sonnet manager** assigns only the Haiku workers this part needs and writes each his order.
4. **Haiku workers**: 2 to 10 in a box, one single work each (places, weight, swing, camera, big word ...). Who does what: `blocks.md`.
5. **A Sonnet reviewer** where eyes are needed: Scene, Thing maker, Eye. Words has none: code measures every line.
6. **Handed down**: Opus's lessons as each worker's skill, its drawn things and ready arrangements, in the project's store (`types.md` says which film showed which type).

## The road
talk -> Listener (code) -> **Editor (Opus)**: cut, plan, who works -> yes -> Footage (code) -> Thing makers, only for new things -> Scene agents side by side -> Words agents -> Stills (code) -> **Eye** sends faults back to the agent of that moment, twice at most -> Film and sound (code) -> yes.
Inside Scene: manager -> the worker who places -> all others side by side -> code joins, draws, measures -> reviewer sends back once.

## The films (`cache/talk short/<video>/maker/films/`, only on this PC)
| Talk | Film | Credits | Steps 1 and 2 | In one line |
|---|---|---|---|---|
| A | `two_astronauts_step_3`, v3 | 2,330 | 11,713 / 2,143 | holds beside Opus's film |
| B | `one_person_step_3`, v2 | 3,370 | 10,229 / 2,808 | weaker than step 2 |
| C | `black_holes_step_3`, v3 | 3,141 | 11,771 / not made | weakest idea, two pages still empty |
| D | `the_writer_step_3`, v2 | 3,436 | 10,306 / not made | the story holds; books cut off or over her in three places. A third version was stopped before filming |
Licences: A and C NASA, public domain (C's music left out); B Wikitongues, CC BY-SA 4.0; D English PEN, CC BY 3.0: name the author, link the licence, say it was changed.

**The plain result:** Haiku can do the work. It is not cheaper than step 2 yet: 90% of the price is the Opus at the top and the Sonnet above the workers. All numbers, designs, notes and what was not measured: `ANSWERS.md`.

## What would let Sonnet take the top seat later
A sheet of rules for this kind of short (which moment gets which agent), several plans the user accepted, and Sonnet's plan laid beside Opus's on the same talks. Step 2's Sonnet plans were judged clearly weaker in their idea (6.7 and 7.1 against 9 and 8.8). Not tried here.

## What was shortened, and what to know
- I pressed yes to the plans, to what the notes changed and to film A; the owner did not.
- The films have the draft edge of the cut-out, not the fine one. No half-size first films were built.
- "Only when named" of `CLAUDE.md` is NOT in this branch's engine (it lies on `main` under "NOT FOR MERGING YET"): the naming is written anew in `engine/bench_form3_work.py`. That paragraph of `CLAUDE.md` is wrong here.
- The app was repaired while the films were made, so the films were not all made by the same version of it.
- The pages can show the inside of a box and lay agents of one work on top of each other. The open app must be started anew for it; then `go.py stack` once. Seen only with stand-in data.
- Two test branches are left in the project ("from scratch", "handed down").

## Where things are
`engine/bench_form3_work.py`, `flow_block_form3.py`, `flow_tools_talkform3.py`, `engine/kinds/talk/form3/` (the teams as data and their skills); small additions in `flow_block.py` (before, after, sees, issues, title, role; no part of a note is dropped), `bench_split_work.py` (2 places), `flow_tools_studio.py` (last line), `flow_skill.py`, `flow_app.py`, `preview/`. Check: `tools/test_bench_form3.py`. Here: `go.py` (the user's hands), `scratch.py`, `four_talks.py`, `prices.py`, `side.py`, `blocks_md.py`.
