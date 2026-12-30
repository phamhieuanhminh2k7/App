# Report 10: one skill builds every workflow, agents build their own (30 December 2026)

His words of the day: "a skill has to come from the work the agent has done"; "an agent runs one time"; "From then on you write no workflow and no skill of an agent by hand."

## What the app does now
- **One skill builds every workflow**: `engine/kinds/hands/building a workflow.md`. The chat of every project builds with it; "How it builds" above the chat shows it. Sonnet for every agent, Opus only with his own words for that agent.
- **A skill has two parts.** His: what the work is, what he wants. The agent's own: how it does the work, at most 10,000 letters, written whole after every video. His part is closed to the agent.
- **The box Update** stands at the end of every workflow, connected to nothing. After the end of a video each agent that worked is asked in a new talk; code hands it its steps, seconds and credits.
- **What was the same in two videos becomes one program** (`work.py`). Code runs it first; the agent is called only when it says what does not fit.
- **Every agent runs one time.** The workflow reviewer only tells. His own notes still reach the agent, and it learns from them.
- On an agent's card: both parts, what changed after each video, and the way back.

## Decided while building (he may want it otherwise)
- The workflow reviewer stayed, but sends nothing back.
- An update is a fresh talk, not the long old one: cheaper, and the record comes from code.
- An old skill in one piece is parted once by its agent. Code compares his sentences word for word; version 0 is the skill as it was.
- An update has a measure of about 20 steps. The rehearsal had none and took 23 minutes and 1,189 credits for the voice alone.
- An update that breaks off leaves no half program behind.

## Found on the way, repaired
- The first "Update now" in his project took the wrong video (the one written to last, not the one made last). Stopped after a minute, 1,618 credits lost.
- Code refused three finished updates: their programs sort things out and then hand over to the agent (they end with 1), and only programs that do everything were accepted. The three were taken from the record, nothing was paid twice.
- A refused update was shown as "done", and its workshop had already lost its notes. Now it says why, and the workshop is put back as it was.
- A voice that an agent's own program asked for could not be booked when the agent ran the program itself.

## Minecraft: what the agents wrote (all of it their own)
| Agent | Model | Its own part | Its program |
|---|---|---|---|
| Idea and script | Sonnet (was Opus) | 5,150 letters | gathers used ideas, checks the text |
| Voice | Sonnet | 3,755 | makes the whole voice; the agent settles what is in doubt |
| Allocator | Sonnet (was Opus) | 5,179 | word list, proposed cuts, checks the cuts |
| Animator | Opus | 7,577 | sets up all shots, starts the game, films at the end, writes the log |
| Words on the picture | Sonnet | 3,755 | sets all words in 25 seconds |
| Music and sound effects | Sonnet (was Opus) | 5,310 | stills, mix, checks, lists |
| Workflow reviewer | Sonnet | 3,020 | lines the logs up |
Building the skills once cost 4,815 credits, beside the 1,189 of the rehearsal and the 1,618 lost.

## Among us
- Built from scratch by the project's chat with the one skill, from his words and the three reference videos. Ten agents, all Sonnet; music and sounds have an agent of their own.
- Why he heard nothing: music and 22 sounds were in the film, but the quietest moments between the words lay 22 to 25 dB under the loud ones; in his references it is 12 to 16. The voice lay near 99 Hz; his references lie near 155.
- Six voices with one sentence were sent; he chose Puck.
- **The video "The Engineer's Masterpiece"**: 174.1 s, made inside the app on the same recording, 17:55 to 21:49, 23,353 credits. The quietest moments between the words lie 12.6 dB under the loud ones (his references: 12 to 16), the whole at -14.0 LUFS.

| Agent (all Sonnet) | Credits | Minutes |
|---|---|---|
| Footage analysis | 1,652 | 6 |
| Script | 312 | 2 |
| Voice | 1,571 | 50 |
| Allocator | 644 | 4 |
| Gameplay | 4,384 | 49 |
| Animated scenes | 5,016 | 37 |
| Effects | 3,207 | 29 |
| Faces and headline | 2,226 | 66 (51 of them waiting for hanging downloads) |
| Music and sounds | 4,050 | 51 |
| Workflow reviewer | 291 | 1 |

- Seen on stills: "Dead Body Reported" comes twice (36.3 and 38.0); the "4" on the voting results is readable for about a third of a second (128.4). Told by the workflow reviewer from the logs only: no sound at the knife of 96.1, hits over the voice at 102.2, four heavy sounds within a second at 148.
- "The Descent" by Kevin MacLeod needs a credit in the description; the rights to the Light Yagami clips and some sounds and pictures are not confirmed.
- **Update after it**: all ten agents, 5,617 credits, 39 minutes. Seven wrote a program already after this one video; analysis, gameplay and script wrote none yet. None of it has met a second video. The faces agent now takes its faces from the 14 clips of this video: watch that the next one does not look the same.
- The voice agent's trial of its program used up Google's voices for the day.

## Minecraft: the new video beside the pig video
"Your Minecraft Inventory Is REALLY On Your Back" (`new_minecraft_video_4`, 58.6 s).

| Agent | New video | Pig video |
|---|---|---|
| Idea and script | 1,826 | 1,698 |
| Voice | 365 | 612 |
| Allocator | 618 | 1,721 |
| Animator (Opus) | 14,093 (52 min) | 18,328 (66 min) |
| Words on the picture | 563 | 894 |
| Music and sound effects | 868 | 5,981 |
| Workflow reviewer | 254 | 393 |
| **Together** | **18,587** | **29,627** |

The Update after it cost 3,114 more. The three agents that went from Opus to Sonnet are part of the saving; what the skills alone saved was not measured apart.

## Repaired while the videos ran
- A line of an agent's stream whose message is only words broke its work (`hangs.py`, `memory.py`, `own_skill.py`, `record.py`).
- A YouTube download that hung was waited for 10 minutes, and the agent's other downloads waited behind it. Now 40 seconds without anything new, 60 in all (music 180), with everything it started ended; a list in one call loads side by side. Tried with a stand-in, not with YouTube.

## Not proven
- Claude hears nothing and looks at stills: he judges both films. He has judged neither yet.
- Whether the second "Among us" video is cheaper and faster.
- A program that does the whole of an agent's work in a real video, with no model called.
- After the two last repairs the checks that touch them ran (hands, hangs, own_skill, runs, sound, workspace, flow, seats, pack, stickers, skills, security, structure, one_truth), not all of them.

## For him to decide
- Voices in the project's chat are shown as file paths and cannot be played there.
- The animator is three quarters of a Minecraft video's cost; most of it is reading its own long talk again.
