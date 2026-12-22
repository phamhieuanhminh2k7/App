# What the engine does beyond section 4, or in its own way (the ENGINE builder, 2026-12-22)

The contract is kept, and everything in the PAGES builder's own notes is answered.

## Choices where the brief did not fit or left it open
- A skill of format 2 is its own file, `skills/<Name>.flow`, beside the old `.skill` (same signature, same lock). So the old code keeps working on the old
  file. It is built once: `python tools/flow_build.py`. This was NOT run in the owner's app: somebody has to do it there after the merge.
- `POST /flow/video/give` on a `new` run only stores the thing; `run` starts it (as the pages do). Later, a give, an approval or a note goes on with a stopped run.
- A resource that was asked for in the middle takes several clips: a second give adds to the first. The first recording cannot be exchanged once work has begun.
- An adjust costs nothing when nothing it reads has really changed (a note that changed nothing calls nobody).
- A gate that was never approved still waits after an adjust (the mock would let it through).
- "Run again from here" does the agent's first step anew (a gate stops again); its later steps and all that follows adjust.
- A reviewer sends work back at most twice by itself; then it tells the owner and goes on. Any act of the owner starts the count again.
- A note on what a REVIEWER gives (the Final video) goes to the agent it is about, as the owner's note, and waits there for approval.
- A note on the VOICE: code cannot read it, so a Sonnet call turns it into the acting, pace, loudness or pause of the lines it is about; only those lines are
  made again. A tool that cannot read notes says so and leaves its work as it is.
- When the lines of the voice become more or fewer, the video is laid anew: Effects and Animation then have to build again.
- The voice maker's settings are the lines of its instructions: `Voice: Orus`, `Pitch: 1.06`, `Pace: 1.04`, `Pauses: 0.09`.
- Videos made before this (they have a `skill.json`) are listed under the skill of the same name as `finished`; their old workflow cannot be run on.
- Commits carry the co-author line of the model that wrote them (Opus 5.6), not the one section 7 names.

## Extra, for the pages if they want it
- `GET /flow/tools` -> `{tools: [{id, about}]}`: the code a tool box can be (`agent.set {tool}`).
- `POST /flow/video/add {video, files: [ids of POST /upload]}` -> `{materials}`: recordings dropped on the page.
- a material also has `given` (the resource it was given to), a skill `branches` and `trusted`, a run `wrong` (why it cannot run).
- `GET /flow/video/resource` gives the script without the writer's own notes, and the assignments as a readable plan.
