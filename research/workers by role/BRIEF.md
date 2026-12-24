# Workers by role: the brief (24 December 2026, afternoon)

Read this whole page before you do anything. You know nothing else of the conversation.

## What the owner wants, in his words
- "I dont think we should keep using flagship or good model for our work, but sonnet or haiku only."
- "sonnet will be the manager, the orchestration and haiku will be the main worker."
- "it is not divided by short, it is divided by roles." "one worker can pay attention to one single thing with a
  specific file for it. For example, an agent can focus on where the crew allowed to go for the Among Us simulation.
  Another can focus only on the crew movement, and they will do it throughout the whole video."
- "The reason why Haiku performance are bad, it is that they are handling a lot of work."
- "Each one can be a part of a brain, and after combining what each part see, you got a full view."
- The manager: "They should only check the final result ... the manager itself will not check every single work."
- "agents are not supposed to get the final render before judging it. They gotta pass the code only, or the summary of
  code." Only the best result is rendered at the end.
- "2 things I would care about: the price and time ... not making the video, but fixing the video." A fix goes to the
  one who made the thing; what depends on it compares and changes only what the change touches.
- The goal: one minute of video for under 3 dollars, he hopes about 1 dollar.
- The app runs on three models only: Opus, Sonnet, Haiku. Opus at most as the last judge.

## What we are finding out
How a group of cheap agents must be organised inside ONE job so the result is good: which roles, what file each role
keeps, what each role reads of the others, how the files are joined, how code finds where two roles disagree, how a
fix travels. Cutting a video into time slices and giving one slice to each worker is NOT the idea (the owner calls it
wrong). Short pieces are allowed only to keep one worker's load small.

## How a run is organised (the starting form; change it when a test shows better, and say what you changed)
1. The manager (Sonnet) reads the order and writes: the list of roles, and ONE short sheet of shared facts all roles
   read (sizes, colours, seconds, names). It does not do the roles' work.
2. Each role (Haiku) keeps ONE file about ONE thing for the whole video. It reads the shared sheet and only the role
   files it truly needs. Roles that do not need each other run side by side.
3. Code joins the files and checks them against each other (a figure walks where the map role says it may not; a
   caption sits on a second no word is spoken). What code finds goes back to the ONE role it belongs to.
4. The manager reads the joined result once (the code or its summary, never a render) and says yes or names the role
   that must change.
5. A fix: the role named changes its file; code says which other files depend on what changed; only those roles look
   again, and only at the change.

## What every run writes down (file `ledger.jsonl` in the run's folder, by the measuring tool) and `RUN.md`
For each call of a model: role, model, tokens in, tokens out, cache written, cache read, dollars, seconds.
For the run: dollars and minutes for making; dollars and minutes for one fix; how many tries each role needed; what
went wrong, as a TYPE (a kind of fault that can come back), not as a story; what you changed in the organisation.
Count the price per minute of finished video.

## Rules (the owner's; breaking one is worse than not finishing)
- Nobody makes anything that is heard: no synthesized sound, voice or music, not even for a test. No sound at all in
  these tests unless your order says the voice service through the app's code.
- Never open, print or copy the voice key file.
- This PC is his brother's: never the CPU at full load. NO renders, no stills, no ffmpeg, no browser filming in the
  tests. Judging is by code and by reading. A render happens only when your order says so, and then only through
  `engine/programs.py` and the lock `engine/safe.py` (`heavy`), ffmpeg with `-threads 6`.
- Model calls of the tests go ONLY through the measuring tool `tools/role_run.py` (it counts them). Haiku for roles,
  Sonnet for the manager. Never Opus, never Fable.
- Work only inside your own folder under `research/workers by role/`. Scratch files there too, never in a shared temp
  folder. Use paths relative to the app's folder (OneDrive has a twin folder; full paths can land in the wrong one).
- Do not change anything in `engine/`, `preview/`, `phone/`, `skills/`, `projects/`. Do not commit, do not push.
- `D:\Claude\Among us (2)` is read only. Other people's videos are never copied into this folder.
- Plain words in what you write. Say what is measured, what is read and what is a guess.
- Your last message is short: the numbers, the three most important findings, what you could not do.
