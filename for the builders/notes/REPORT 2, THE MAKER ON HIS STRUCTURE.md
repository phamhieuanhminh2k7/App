# The maker builds on your structure (29 December 2026)

## What you can do now, and where you press
- **Make the workflow anew**: on a project's page, click the video at the left ("Made from"), then "Make the workflow anew". The workflow that stands there is kept: Files, Earlier workflows, "Bring back".
- **A click on an agent** in the drawing shows what it does, its skill, and **its finished pieces as pictures**.
- **Draw what is missing**: this button stands under an agent's pieces when one was not drawn (for example after Stop). Only that piece is drawn.
- **New video**: give the recording, press Run. It stops twice for your yes: at the script, and at the Allocator's plan (what is seen at every moment).

## The structure
| Seat | Model | What it does |
|---|---|---|
| Footage analysis | Sonnet | watches the recording, writes what happens at which second |
| Script writer | Opus | writes the story; you say yes |
| Voice maker | code | speaks it; every word gets its second |
| **Allocator** | **Opus** | the manager: what is seen at every moment; you say yes. Code then cuts the recording |
| Effects, Animation | Sonnet | at the same time |
| Subtitles, Stickers and memes | Sonnet | after both. They get only "what stands where", not the change logs |
| Workflow reviewer | Sonnet | reads the change logs of all, finds what lies on each other, sends it back to the one who made it |
| Film | code | lays, films, music under the voice |
| Final reviewer | Sonnet | sees only the finished film, knows nothing of the workflow, tells you |

This is the same for every kind of video. A finished video does not add agents. It fills the seats: their skills, their rules, and the kit. If the recording speaks for itself (a podcast), script and voice fall away. A seat that has nothing to do in a kind of video is left out.

**The kit** is what comes back in every video. It is built once, when the workflow is made: first one shared world (the figures, rooms, doors, signs), then the pieces made with it (the ship map, a trap, a chat, the votes, a countdown...). In a video the agents only choose a piece and fill it in. Code lays it, and measures whether something stands on something else.

## A change goes to one agent
Click the thing in the drawing or the moment, write your note. Only the agent that made it works; the others keep their work.
- Before your yes you now see **pictures of what changed** and a sentence for each, no code.
- The agent writes only the lines that change. Tested with "the end must show only MAX and CAL": 16 seconds, 166 credits. Subtitles and Stickers cost nothing, the reviewer 51.
- The reviewer knows your notes. In the first try it did not: it sent the work back because the plan said otherwise. Your note now goes before the plan.
- The film is made in parts of ten seconds. After a change only the parts it touches are filmed again. A film that is broken off goes on where it was.

## The test
In a copy, not in your workspace: the workflow of "Among us" made anew from the same reference, and one video with it. Both are kept: the new workflow is in your project now, the old one under Files, Earlier workflows. The film: `D:\App data\Old things\Test film of 29 December 2026\`.

**The workflow**: eleven seats and 16 finished pieces (ship map, room with figures, trap, hatch, what somebody sees, chat, votes, alarm, a figure floating off, countdown, light in the dark, rewind, titles, name mark, a face in a frame), all with the same figures and rooms.

**The video**: 184.7 seconds, 101 moments: 79 from the recording, 22 animations, all chosen from the kit. No agent drew anything.

| Credits | |
|---|---|
| Footage analysis | 169 (it ran twice, my fault) |
| Script writer (Opus) | 207 (twice, my fault) |
| Allocator (Opus) | 963 |
| Effects | 670 |
| Animation | 1,049 |
| Subtitles | 493 |
| Stickers | 76 |
| Workflow reviewer | 335 |
| Final reviewer | 48 |
| **To the first film** | **4,010** |
| Two notes on it afterwards, everything together | 918, of which about 420 only because the reviewer had argued with the note (repaired) |

More than half of what the four makers cost was corrections the reviewer asked for: before them they had cost 968. Those corrections were still made the expensive way (all lines anew). The next video should be clearly cheaper; I have not proven that with a second one.

**Making the workflow** cost 11,190 credits (Opus 4,075, Sonnet 7,115), most of an hour with my interruptions. A good part of it was my faults, repaired meanwhile: a kit broken off, a piece that lost its drawing, Opus asked again and again. Without them I expect 7,000 to 8,000; that is an estimate. It is paid once; the videos after it use the finished pieces.

**What the final reviewer said** (it saw only the film): mark 7. It could retell the story. Strong: the opening question, "Before the dark", the last strike. Weak: the end stood still over a wrong picture (that was my note), the votes stand unchanged too long, the red map comes too often and its names are small on a phone, one label was cut off.

## Checked
All free checks that can run on this PC, green. New: `test_seats.py` (62). On the way I found and repaired an old fault that could make a renamed recording be lost to a video: an old state was written over the new one.

## Not checked
- **Nobody has seen the film move, and it is silent.** There is no voice key on this PC. The words have their seconds, but nobody spoke them.
- **There was no real recording either.** The test used a drawn round of 60 seconds that lies in the app's own tests, so the script writer had little to tell from.
- On the card "body found" the victim stands instead of lying. Tell the chat, or have the piece drawn anew.
- A second kind of video (one that speaks for itself, one without a recording) is checked only with stand-ins, not with real models.

## What I decided
- The script writer is Opus, as in your Among Us Short. The reviewers are Sonnet.
- The two Sonnet reviewers send back at most twice for each agent; then it goes on and tells you.
- When the app gets better, the seats of your workflows follow by themselves at the next start. Skills, kit and what an agent was taught stay.
- In your old workflow the Allocator could make a pause in the voice. Here it cannot yet.
- The old way (one agent for each thing) still stands in the code, because "Nice animation" and your earlier workflows run on it.


The last sentence in the chat of "Among us" still describes the workflow before; the drawing beside it is the new one.
