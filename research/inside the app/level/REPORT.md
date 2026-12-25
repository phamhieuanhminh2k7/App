# Step 1: one Opus agent makes the whole picture, inside the app (25 December, state 16:30, still at work)

**The project** "Level Test (Opus alone)" (`workflow.png`): three given things (the reference film, its sound, its words with their seconds) -> ONE agent, "Maker of the picture" (Opus 5.6) -> one tool, "Film and sound" (code). No reviewer, no other model.
Everything that holds pictures or words of the reference lies in `cache/level test/` (never in git).

## What the app lacked for one agent to work as a maker, and what was built
| It lacked | Now |
|---|---|
| An agent got its texts and pictures once and gave one answer | **A workbench**: the agent calls tools as often as it wants, in one long talk, until it says itself that it is done (`engine/bench.py`, `bench_work.py`) |
| It could not look at a film by itself | `reference`: any second, any part enlarged, or consecutive pictures; `words`: every word with its second |
| It could not write a page and see it | `write`, `change`, `read`, `files`; `look`: its own picture under the reference's of the same second, about one second of waiting |
| Lit things in three dimensions were too heavy for a page that is filmed picture by picture | `draw`: such a thing is drawn once, with the real graphics card, as a see-through picture, and only shown in the film |
| It could not check movement | `film`: every picture, and what code saw in them (standstills, single wrong pictures, letters cut by the edge) |
| What it did was not kept | every call, every picture it saw, every version of every file, the tokens of every message, and its own production record (`log`) |
| Work broken off began anew | files and record are on the disk; the next try is told to go on from there |
Loaded into the running app without closing it. Free check: `python tools/test_bench.py` (20 ok).

## The record: one thing is missing, on purpose
The first order also asked the agent to write down what it rejected and why, and what each decision was based on. The service refused it as a request for the model's internal reasoning (a safeguard; 44 credits). I did not look for other words for the same wish: the record now holds what was made, for which seconds, which seconds of the reference it answers to, what was compared, what was changed. Step 2 has to be built from that and from the app's own count, not from "how Opus thinks".
