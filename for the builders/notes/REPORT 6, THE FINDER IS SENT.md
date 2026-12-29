# The Finder is sent (29 December 2026, night)

The user's word: the Finder makes nothing in the video. It searches for what an agent needs and the project does not have, and sends it to that agent. So it has nothing to log, and the reviewer has nothing to read from it.

## How it was, how it is
| Before | Now |
|---|---|
| It stood in the row behind an agent | It stands beside the agent that may send it |
| It read that agent's log | The agent sends it in the middle of its own work |
| It gave a change and a change log | It gives the file to that agent, nothing else |
| Code laid what it found | The agent gets the file, sees it in its place and lays it |
| The reviewer and the words waited for it | Nobody waits for it but the one who sent it |
| Nothing found: a hole | The agent hears it and does something else |

## What he sees
- One green line, there and back, between the agent and the Finder. The legend says: sends it, gets the file back.
- The Finder's box: its state ("when it is sent", "working", "done", "was not needed") and its own credits.
- The question before the first download comes from the agent that lacks the picture.
- Materials, "What was missing": for which agent each thing is. His own file, another one, or none: that agent lays it anew. His own file costs no model.

## How it is built
- `flow_skill.py`: a workflow says `helps` at such an agent: who may call it. It reads nothing and gives nothing; a file that says otherwise is refused.
- `flow.py`: `called` lends the asker the helper. State and credits stand at the helper, Stop ends both, one at a time. `look_again`: the asker goes over what changed. The run itself never begins a helper.
- `seats.py`: `lay` sends it (`finds.fetch`), tells the agent what came (`kinds/seats/sent.md`), twice at most. A log names what was laid, by the file's name.
- `flow_maker.py`: the Finder stands on the inner side of its agent. A workflow with the Finder in the row comes over by itself at a start, one from a file when he trusts it.

## Checked
- `test_seats.py`: also through the real engine, with his question, his yes, the Finder at work and the others adjusting after it. `test_flow.py`: the helper alone (Stop, the app closed in the middle, never called).
- Both drawings, from "Among us" and from the talking person's file.

## Not checked
- With real models and a real download. The search itself is the same as before; new is that the agent looks at what came. That costs one more look of Sonnet for each time something was found.
