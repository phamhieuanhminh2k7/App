> **30 December 2026: what this report says about the structure of a workflow was wrong and is repaired.** The build of this night had lost his structure (REPORT 8). It stands now once in `engine/kinds/structure.md`, and the app refuses a workflow that breaks it.

# Report 7: the simple version (29 December 2026, night)

His words: "I want a first version of the app that is simple, makes a video and runs smoothly. Where something here would make the app more complicated, choose the simpler way."

## What it is now
- A project begins as a blank page with a chat at its side. Several files at once, with words about what to learn from which. The chat builds the workflow; the drawing appears by itself.
- Every agent is a whole Claude Code with all its tools, a folder for each video, a workshop it keeps for all videos, and a talk that goes on after a break or a note.
- Nobody draws. `search_online` and `download`; the agent that needs something looks for it itself, so the Finder is gone.
- The final reviewer's seat rests until GPT Astra is there. Nobody takes its place.
- The voice key was moved unopened from `D:\` into the app's memory; one line was spoken with it through the app's code.
- "Among us": nine agents of this kind; their knowledge stayed, the drawn kit is out.

## Learning from a video: what was found out
- The camera can be measured from picture to picture. On made movements (known way): a pan of 20 % came out as 19.5, a zoom of 1.33 as 1.32, a roll of 6 degrees as 5.99, a softly begun and ended pan of 23.4 as 23.2.
- Small steps are measured too small: the measurement goes over more pictures until the way is long enough.
- Where near and far layers move differently the one number is wrong. The chat noticed that by itself on `intro.mp4`, measured the layers one by one, wrote the curve into the agent's skill and told it to trust the curve, not the tool.
- What the chat wrote into the skill was exact (shares of the way at shares of the time). Whether an agent then moves its camera like that shows only in the comparison of its try with the example (`compare_videos`).

- Proof on one shot: the agent of the test project made the camera of the first 2.9 s again before it began its own work; beside the example, still by still, the way back is the same (quick at first, then it creeps).
- From the same video another chat learned the words: how they rise, what they look like while they come, when they start against the voice, how they leave. It said by itself what it could not learn: the sound.

## Problems met while trying it as a user (in the copy)
1. The chat researched for a quarter of an hour before anything stood on the page. Its text now says: look, put up the agents, then learn more closely. Tried again with a new project ("Kitchen tips"): five agents on the page after less than two minutes, all of it finished after five.
2. The tools of an agent worked one after the other, and a voice waited behind a slow search until everything stood still. Now each call is a process of its own, side by side, with a time limit.
3. Every trial take of a voice was listened to word by word, a minute and more each: eleven minutes for one script. Now a take is there after two or three seconds; the seconds of the words come when the agent asks for them (`words: true`).
4. A project that got another name lost its talk. Repaired.
5. The first agent wrote nothing down for the next video, though its text says so. Code now asks for it once, after the work is taken.
6. A project's file (export) would have taken along 400 MB of a program an agent had set up, and would have been refused when it comes in. Now notes and small programs go along, what sets itself up again does not.
7. YouTube refuses downloads from this PC. He gives such videos as files.

8. Helpers that Claude Code starts by itself to read a web page ran on Haiku. They run on Sonnet now (seen in a real call).

## Open
- `test_measure.py` reads the takes that lie in the memory it runs with: in one of the new takes the word "prison" begins 0.17 s before its sound. Not looked for.
- `test_workspace.py`: the old rare fault (a recording renamed while a video is open) comes when several checks run at once, also in the app as it was before.
- `test_tools.py`, `test_engine.py`, `test_changes.py` need real takes and an example project that lie only on the first PC.
