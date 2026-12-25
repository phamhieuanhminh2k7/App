# skills/ - one workflow each

A SKILL is the way to make one kind of video: ONE workflow of agents. It is one file, `skills/<Name>.skill` (JSON text, data only,
signed by this PC). Code: `engine/skills.py` (the file), `engine/workflow.py` (a run), `engine/skill_chat.py` (the chats).

```json
{ "name": "Among Us Short", "kind": "workflow", "version": 3,
  "agents": [ { "id": "script_writer", "title": "Script writer", "model": "opus", "effort": "high",
                "skill": "<this agent's own skill: plain text, its whole instructions>", "x": 300, "y": 120 }, ... ],
  "links": [["analysis", "script_writer"], ["script_writer", "voice_writer"], ...],
  "branches": { "<branch>": { "made": "2026-12-20 21:00", "changes": { "<agent id>": { "skill": "...", "model": "haiku" } } } },
  "history": [ { "at": "...", "did": "branch try haiku up to main: effects (model)", "before": { ... } } ],
  "sig": "<this PC's signature>" }
```
- The top level IS the main workflow. A branch holds only what differs from main (an agent's skill text, model, effort). A run names
  its branch and uses that branch's texts and models. "Up to main" writes the branch's changes into main (one history line, with what
  main was before) and removes the branch. A branch can also be left as it is, or deleted.
- The order of a run is the order of the links. Each box is ONE agent for the whole video: no subagents, no copies per part, no critics.
  What each kind of box does (its code steps around the agent, what it is given, its tools) is fixed in `engine/workflow.py` (ROLES),
  by the agent's id: analysis, script_writer, voice_writer, allocator, effects, animator, finisher, workflow_reviewer, final_reviewer.
  A box with another id reads the approved script and writes a note into the video folder's `records`.
- A file changed outside the app is not trusted: it opens and shows, it does not run or change until it is opened again by the app.
- `models`: fable, opus, sonnet, haiku. What the tests showed about cheaper models per job: `for the builders/notes/MODEL NOTES.md`.
- The resources of a skill (stickers, the animation kit's art, fetched sounds) are in `skills/<slug> resources/` (slug: the name in small
  letters with `_`, e.g. `among_us_short resources`). Not in git.
- First drafts in git: `skills/<name> (first draft)/` (workflow.json and one `<agent id>.md` per agent). `python tools/skill_build.py
  "among us short (first draft)"` writes the .skill file once; it never writes over one. The .skill file is not in git: it is the truth.

The run leaves its work in the video's folder: `script/1 - script to approve.md` (and `approved.txt` when the owner approved it),
`script/2 - voice.md`, `voice/lineNN.wav`, `side footage/`, `records/` (the plain record of each run, and `workflow data.json`: what the
steps left, so that one box can be run alone later). What is in the folder already is used, not made again.
