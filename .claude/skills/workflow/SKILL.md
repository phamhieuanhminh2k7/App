---
name: workflow
description: How a skill of the owner's video app works now - ONE workflow of agents (one agent per step he named, each with its own skill text), its branches like git, a run with his stops, and the one-to-one chats where he builds each agent's skill. Use when the owner asks about a skill, its agents, a branch, a run, a model of a step, or making a whole video of a kind he has a skill for.
---

# A skill = one workflow

- A skill is one file `D:\Claude\App\skills\<Name>.skill` (JSON, signed by this PC; never write it by hand). It holds the agents (each: title, model, effort, its own **skill text** = its whole instructions, its place on the grid), the links between them (the order of a run), its branches and its history. `skills\README.md` has the shape.
- Each step the owner named is ONE agent for the whole video. No subagents, no copies per part, no critics hanging on another agent. Code does what needs no thinking, as the agents' tools (the code check of the script, the voice service and word times, laying the allocator's slots and cut-outs, captions, music and sounds by rule, the fit check).
- "Among Us Short": footage analysis (the existing checked flow, cheap agents) -> script writer -> voice instructions -> allocator -> effects -> animator -> finisher -> workflow reviewer -> final reviewer. All Opus to start. The owner lowers a model later, on a branch, only after a whole video holds the quality (`D:\Claude\App\MODEL NOTES.md` says what the tests showed per job).

# Branches (like git)
- main is the top of the file. A branch holds only what differs (an agent's skill text, model, effort). A run names its branch.
- New branch -> change something -> run it -> "Up to main" (its changes go into main, one history line, the branch is removed), or leave it, or delete it.

# A run
- Run asks only for the recording and the video's work folder. What is in the folder already is used, not made again (`script\1 *.md`, `script\approved.txt`, `script\2 - voice.md`, `voice\lineNN.wav`, the recording's `- state.md`).
- The owner's stops are asked in the workflow's chat: "Is this script approved?" (his own words go back to the script writer, until he approves), "Record this side footage" (only when the script asks for some: Done / Go without), "Make the voice?" (a paid service: his yes for each video).
- Each box shows its state, and afterwards its credits and seconds. The plain record of the run is in `<folder>\records\`.

# The chats beside the grid
- No box chosen: the workflow's chat (tool `workflow`: status, run, answer, stop). It never changes a skill text or a model.
- A box clicked: the chat with THAT agent only, on its own model, with its own skill text as its instructions. The owner builds its skill with it one-to-one: it may run only its own step (`run_my_step`, on a folder, with what the earlier steps left there), `look`, and change only its own skill text (`my_skill`) on the branch the page is on, saying in one line what it changed.
- The script writer's "Reasoning" section is a first draft by Claude: the owner builds it with that agent.
