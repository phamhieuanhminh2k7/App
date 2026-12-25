# Inside the app: one kind of video, made again and again (25 December 2026)

Binding for the three leads. Read `CLAUDE.md` first, then this. Do not read `USER.md` (it is not for helpers).

## Why (the owner's words)
- Last night's work he called "very bad": tests outside the app, on invented jobs, answering questions he never asked.
- "for everything that you make from now on. Please do it inside the app. How do you know how the app will change the way you make it?"
- His three questions, the only ones that count:
  1. "Run a complete new turn inside app as a user to test it out the function." and: "how much does it takes in time and money for it to turn something new to a consistent workflow".
  2. "How should a workflow becomes cheaper overtime? And how can experience can be accumulated overtime? How can I shift from using sonnet for the original workflow as agents to using multiple haiku models and sonnet as the reviewer, the manager for it? What is the mechanism behind it as one type of video is created overtime? Initially, when the video is bad and does not match with the user expectation, you have to use sonnet."
  3. "How the worker can work together? Inside one agent's name as animation with multiple subagents, how they transfer information? How they talk to each other? And what are the optimal options for it?"
- "Beside what I asked, of course I would want to see how agents communicate with each other, pass the work to each other. How much time/money does it takes, and how does it reduce overtime."

## What his words mean (do not bend these)
- **Consistent is NOT approved.** "Consistency is about the feelings it bring, the same camera movement speed, the same feeling of pace." Measure it between videos of the same kind. Approved = the video matches what the user expected. Two numbers, never one.
- **Agents are split.** One for animation, one for subtitles, and so on, never one agent that does everything: "It has to be splited in order to achieve the flexbility when just started out." The split follows what relies on what.
- **Change logs are how agents talk.** His example: subtitles must not cover animation, memes or effects, so the subtitle agent reads the change logs of the animator and of the effects agent. "This is one of the most important part of the workflow. How well each agents communicate with each other, how the check the final work and pass it down to the next one."
- **Matching the expectation needs eyes.** Opus, or watchers it sends, look at the final result frame by frame, only at the moments it names ("it would be a waste the fps agents watch too much"). Not code alone.
- **The voice is a part of the workflow**: "The voice will a model inside app, not outside. Treat it like a real parts of the workflow, not something you do it yourself." So an agent of the workflow makes the voice with the app's voice tool. Nobody else makes anything that is heard. Nobody opens, prints or copies the voice key file.
- **Price while building**: while the result is still wrong, the dearer model and the retries are accepted. Cheaper starts only when the result is consistent.
- **A found fault is fixed or built over**, not listed.

## The kind
Minecraft shorts (upright, about 30 to 45 s), in the style of two channels made with Claude: youtube.com/@halfslabs and youtube.com/@joaquinshortsfr.
3 or 4 reference videos in all. Nobody plays: the film mod films (`.claude/skills/minecraft-film/SKILL.md`, `C:\Users\Quan\mc-film\mod`,
`tools/mc_film.py`). What ran before and what broke: `research/minecraft film/app run/real run.md` (that workflow split by SHOT with a crew of 33; the owner's rule since then: split by ROLE, not by shot).

## The three leads
| Lead | Its question | It owns (only it edits these) |
|---|---|---|
| 1. The user | Question 1. Builds the workflow in the app as a user would, makes video 1, 2, 3... on new topics, gives notes | the skill of the kind, `engine/flow_tools_mc.py`, `research/inside the app/user/` |
| 2. Cheaper | Question 2. The mechanism in the engine: what each agent keeps from every video, a shadow of Haiku workers with Sonnet above beside each Sonnet agent, the switch over and back, the price before and after | a new `engine/flow_grow.py`, its hooks, `tools/test_grow.py`, `research/inside the app/cheaper/` |
| 3. Talking | Question 3. Inside the animator: the same real shots made in five ways of passing information (chain with hand-over notes; one shared sheet; a Sonnet manager; side by side with a fixed contract joined by code; a reviewer sending faults back) | `engine/flow_block.py`, `engine/block_design.py`, their tests, `research/inside the app/talking/` |

A shared engine file (`flow.py`, `flow_work.py`, `flow_app.py`, `flow_skill.py`): small edits with the Edit tool only, never a rewrite, never undo lines you did not write; run `python tools/test_flow.py` after. Say in your report which lines.

## Rules for all three
1. **Inside the app.** Every model call that makes or judges something goes through the app's engine in a test copy (`APP_NOTE`, `engine/places.py`), as an agent, a crew, a block or a tool of a workflow, and is counted in that video's ledger. No `tools/role_run.py` side calls for the work itself.
2. **No helpers.** You do not start agents of your own. Cheap work is done by the app's agents or by a script.
3. **Every number comes from a file** (a ledger, a log). For each video: minutes and credits per agent, notes, what each agent handed to whom.
4. **Look before you say anything about looks**: stills, read by you. Nobody has heard the sound: measure it, read the transcript.
5. This is the owner's brother's PC. Before a heavy job: `python engine/safe.py`. Memory and graphics memory stay under 80%. ffmpeg `-threads 6` at most. A second game is a copy of `mod` (lead 3 uses `mod3`, lead 2 `mod2` if it needs one); close what you opened, by process id only. Never stop a program you did not start.
6. Paths relative to the app's folder. Never `cd` to a full path (the folder name has accents stored two ways). No commit, no push: the caller commits.
7. Other people's videos, stills and words never go into the app's folder except `cache/` (git-ignored). No download of a video. `node tools/watch.mjs <id>` pictures a public page as a visitor and stops at a wall: do not go around a wall; tell the caller, who can take the stills in a visible browser.
8. `D:\Claude\Among us (2)` is read only. Nothing on a page explains itself: no tips or notes by you on a page.
9. If something in the app stops you: repair it in the engine with a free check, and write it down. That is part of the answer.

## What you leave
One `REPORT.md` in your folder, at most 100 lines, plain words, written as ONE road from input to result (not a list of jobs): what went in, who handed what to whom, where it broke and how it was repaired, time and money, what is not proven. Keep it current from the first hour on, because the usage may run out. Pictures beside it.

## The reference videos (ids found on the two channels' public pages, 25 December)
- Half Slab: `ugpGJN275Co` (What If Silk Touch Worked On Everything?), `me0PKXwhVyA` (Life-Sized Minecraft Mobs Are Terrifying); also `A0NmUgs1npQ`, `FxSxT1sskjc`.
- Joaquin: `OTKtMK5jhbI` (How to get insane wealth in Minecraft!), `mhkmM5fjHRQ` (How to make the most Expensive block in Minecraft!); also `wsTKwa1vdRc`, `xOiYTwGdQPM`.
Use 3 or 4 in all. Sheets go to `cache/watch/<id>/`. Older sheets and a breakdown of Half Slab: `research/half slab test/`, `cache/watch/`.
