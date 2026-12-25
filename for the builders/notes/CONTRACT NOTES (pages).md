# What the pages need beyond section 4 (the PAGES builder, 2026-12-22)

The contract is kept as written. These are the smallest additions the pages use; `tools/flow_standin.py` answers all of them. Where the engine does not
have one yet, the page still opens: only that button or sign is missing.

## Fields the contract does not name
| Field | On | Why |
|---|---|---|
| `waits: [resource ids]` | agent | which of its `reads` carry the sign "waits for another agent" (Side things: `["fx", "an"]`). Set with `agent.set`. Missing = plain lines |
| `asked_by: resource id or null` | resource | the line "waits for you to give": Side footage has `asked_by: "side_ask"`. A variable resource WITHOUT it is needed before Run can be pressed. Missing on Side footage = the page would ask for it at the start |
| `back: [agent ids]` inside `agent.set` | op | there is no op for the lines "sent back": the page sends `{op: "agent.set", id: reviewer, set: {back: [ids], finds}}`, and the engine writes the skill's `back` list from it |

## Routes
| Route | Why |
|---|---|
| `GET /flow/skill/chat?name=&branch=&agent=` -> `{lines: [{who, text}]}` | the chat with an agent after a reload (`agent` empty = the whole workflow). Without it only new lines show |
| `POST /flow/skill/pick {name, branch, id, to: "fixed" or "examples"}` -> `{ok, skill}` | "+ add files" of an agent: a page cannot know a path, so the system's window must open in the app, as for `/flow/video/pick` |
| `POST /flow/skill/test {name, branch, agent, video}` -> `{ok}` | "Test this agent" on a finished video. The result comes as `flow_chat` lines. It must never change that video |
| `from` in `POST /flow/branch {do: "new"}` | the branch the new one is copied from (the one on the page). Missing = main |
| `material` in `POST /flow/video/give` | also a LIST of ids (two side clips given at once), and `{text}` for a variable resource of kind `text` |

## How the pages read what is there
- `x` is the left edge of a box, `y` the MIDDLE of its height (as in the mock).
- The steps of a run are counted from 0: `writer.0`, `writer.1`.
- An agent's `reads` are all drawn as crew lines when its `kind` is `crew`.
- Removing a fixed resource sends the list that is left as `{name, count}`: the engine must find its paths by the name.
- `rename` is sent alone. The videos of the skill must follow the new name.
- `says`: `**bold**` is shown as bold. The owner's own note must be there too, with `who: "you"`. `done: true` makes its buttons quiet.
- The page itself sends `/flow/video/run` after a give, when the run is `new` and nothing else is missing.
- `/flow/video` answers with an error for a video without a skill: then the page shows preview, timeline and chat only.
- Opening a video sends the old `POST /open {name}` first (preview and chat follow it), with the name from `/flow/skills`. It must be the name `/videos` uses.
- `making`, `state`, `chat`, `/videos`, `/rename`, `/bin`, `/settings`, `/days` are used as before. No page uses `/skills`, `/skill`, `skill/run`, `skill/chat`, `skill/agent`, `skill/branch` or `/project/workflow` any more (`skill {do: "voice_key"}` is still used by the settings).
- There is no way to delete a skill: neither the mock nor the contract has one (the old page had).
