# Repairs of the engine after the first two real runs (23 December 2026, 01:50 to 02:15 at night)

The two runs with real models (`animation 2d/work/real run.md`, `long talk cut/work/real run.md`) showed seven faults.
**All seven are repaired, each with a free check that failed before the repair and passes now.** No model was called for this: that the agents
*use* the new things well is not proven. The checks are in `tools/test_flow.py`, section "what the first runs with real models showed".

## 1. A reviewer undid what the owner had approved after his own note
**The real case:** the note said "take out the example of adding two numbers (273, 274)". It was taken out and approved. Then the Stranger asked for
lines 273 to 275 back, the editor put them in, and the video was finished without a word to the owner.
**Why:** the engine closed a note at the yes and kept nothing of it. So the reviewer's fault went back like any other, and neither of the two agents was told of the note.
It was even written into an old check that a note gives a reviewer two *new* rounds.
**Now** (`engine/flow.py`: `approve`, `routes`, `not_his`, `found`, `finish`, `again`; `engine/flow_work.py`: `standing`):
- (Changed on 25 December 2026: a reviewer may send it back after his yes too, and what changes waits for his yes again; `research/inside the app/repairs/REPORT.md`.) His yes after his note marks the thing. A reviewer's fault about it is not sent back; the reviewer tells him: "You approved The passages after your note, so it stands and I send nothing back. I would still change: ..."
- Over a detour too: when a reviewer sends *earlier* work back and the marked thing changes because of that, it waits for a new yes.
- The maker and the reviewers are told his approved notes.
- Another thing of the same agent still goes back by itself, when the reviewer names it. If he names none, he tells the owner.
- "Run again from here" takes the mark away. Videos from before are read the same way: a copy of the real video (`long_talk_cut_2`) was loaded, and the same fault now goes to the owner and not to the editor.

**Changed on purpose:** the old check "his note on that thing gives it two new rounds" now says the opposite, "after his note and his yes it is not sent back at all: he is told".
**Not touched:** a thing approved at a stop *without* a note can still be changed by a reviewer, with a line that says so, as before. And when another *agent* (not a reviewer)
asks for something else in a marked thing that has no stop, it does not wait for a new yes.
**Checks:** "a reviewer cannot undo what he approved after his own note" and the eight after it.

## 2. A reviewer with fresh eyes was fresh only once
**The real case:** in round two the Stranger got "WHAT CHANGED" with the lines that had been taken out, and asked for "lines 273 to 275" by number.
**Now:** an agent can carry `fresh: true` (`engine/flow_skill.py`). Then every round is told like the first: no "what changed", no earlier review, no "came back unchanged", no old
conversation, and not the owner's notes either (a note says what was there before). A note on its own work is still done like any agent's (`flow_work.anew`, `message`, `the_form`, `one`, `crew`).
**To use it:** `{"op": "agent.set", "id": "stranger", "set": {"fresh": true}}`, or say it in the chat of the whole skill. There is **no switch on the page yet**, and the test skill's Stranger does not have it yet.
**Check:** "an agent with fresh eyes gets the second round word for word as if it were the first" and the three after it.

## 3. More than 15 things became one line in the log
**The real case:** "274 things of the kind text, s1_road to s7_words". The Reviewer wrote "exact id not known".
**Now** (`flow_work.by_name_and_time`): every thing is named with its seconds; running numbers are drawn together ("s2_h1 to s2_h6"), and when they come one after the other their seconds follow.
The real animation's log (277 things) is now about 3,300 letters. After a correction only the lines that changed look changed.
**Check:** "a log of many things names every one of them, with its seconds, and stays short".

## 4. The tool "edit" sent agents to a file they cannot open
**Now** (`engine/tools.py`: `how`, `edited`): `{"do": "how"}` gives the rules for every call and the list; `{"do": "how", "what": "add"}` one call; `"what": "text"` everything a text can have.
It is read on the spot, changes nothing, and works without the app. Agents of a run are told only this; the chat beside the video is told where the file really lies on this PC.
**Check:** "the tool edit does not send an agent of a run to a file it cannot open, it reads it for it" and the two after it.

## 5. A project could not say the shape of its videos
**Now:** a skill carries `shape`: `short` (as before: the band with the blurred copy; also when nothing is said), `upright` or `wide` (the picture fills it). `flow_app.new_video` uses it.
It is one for all branches. Videos that exist keep theirs. **To set it:** the op `{"op": "shape", "to": "wide"}`, or the chat of the whole skill. **No switch on the page yet.**
**Check:** "a skill carries the shape of its videos, and a new video has it" (made with the app's own code, sizes read from the file) and the two after it.

## 6. A plate could not touch or leave the edge of the picture
**Now:** `"over_edge": true` on a text or on its style (`engine/draw.py` `text`, `preview/player.ts` `text`, `format/project.schema.json`, `format/FUNCTIONS.md`). Without it nothing changes.
Checked on drawn pictures: a plate at the edge, one nearly outside, and the old behaviour. In the preview's code only the same word was put in: the two were not compared by eye.
**Check:** "a plate stays inside the picture, as ever" and the three after it.
Still missing for animation: real shapes, groups, carrying a scene on. The kit's 277 things for seven scenes stay dear.

## 7. An agent's closing words and refused edits were lost
**Now** (`flow_work.edit`, `closing`; `flow.finish`; `flow_learn.told`): each step keeps its last words (400 letters) and its last 12 refused edits, each with the reason, and how many there were.
The owner reads them under the change the agent made (`/flow/video/resource`); the learner gets them with the finished video. Lost for the runs of tonight: they were never written down.
**Not kept:** how many pictures an agent looked at.
**Check:** "an agent's closing words are kept with its step" and the four after it.

## Seen in the two reports and not repaired (nobody asked for it tonight)
- What code finds in an answer is checked once; a correction that is still wrong goes on (`flow_work.understood`).
- A video made by a tool is not shown on the page, only its text.
- The whole talk is read and paid again for every correction, because an agent with one step has its conversation closed.
- The warning about credits counts a note's round together with the first one.

## The last numbers
All run on the final code:
| Check | Result |
|---|---|
| `python tools/test_flow.py` | 263 passed, 0 failed (233 before; 30 new) |
| `python tools/test_skills.py` | 66 passed, 0 failed |
| `python tools/crew_check.py` | "Everything fits." |
| `node tools/test_flowpages.mjs` | 262 passed, 0 failed |
| `node tools/test_flowpages.mjs 8799 --count` | 100 passed, 0 failed |

On this PC two parts are skipped, as before: `test_flow.py`'s walk through the running app with real voice takes, and `test_skills.py`'s run in a project (the takes lie on the first PC).
`test_check.py` cannot run here either (its example video is on the first PC), so the older checks of the project's format were not run against the new word `over_edge`.
