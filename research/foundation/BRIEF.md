# The foundation night (25 December 2026, 01:15 to 04:30) — shared brief for every lead

You are one lead of seven. Read this whole file, then `CLAUDE.md` (the app), then only what your own order names.
Hard clock end: **04:15 local time**. At 04:15 your folder must hold a finished `REPORT.md` whatever state you are in.
Write `REPORT.md` early and keep it current (every 30 minutes): a lead that is cut off must leave a readable state.

## What the owner wants (his words)
- "Agent workflow" = the outer drawing of agents joined by resources. "Subagent workflow" = what happens INSIDE one agent's block.
- "Inside out is about the subagents workflow, about how you structure the subagents (you have to try out different haiku design
  and for each tasks like animation or effects or different type of animation), the design have to be different. Which design will
  be the most optimal? reliable, running through check and so on. It is also about how fast, and cheap you can turn a few references
  video into a workflow, and how much would it be enough to turn it into subagents workflow? How do you define enough? How will you
  turn it?"
- "Outside in, you have to do the work like the actual user. They would go inside the app, they will type where, send it where, how
  the agents respond. How the agents structure the workflow from the reference video only, and more importantly, how do they add
  new agent into the workflow if needed? when will they do so."
- "You have to figure out the question before trying to find the answer."
- Tonight is about FUNCTIONS and SUBAGENT DESIGNS and the ENGINE, not about writing skill texts. "The engine is the foundation as well."
- "Decide it yourself where you can check it." Where a decision truly needs him, write it into your REPORT under
  "Needs the owner", with why. His preference when you must choose: lower price over time and quality over time; a higher
  price is accepted while a workflow is still new, it gets cheaper only once the result is consistent.
- No change to any page of the app (`preview\`, `phone\`, `design\index.html`). Functions are built WITHOUT UI.
- Later he will edit videos for other people cheaply to collect footage and train the app. This night lays what that stands on.

## What is already known (do not find again; read `research\workers by role\RESULTS 24 December.md` and
`research\night of roles\OVERALL DESIGN.md` if your order touches it)
- Prices per million tokens: Haiku 5.5 $0.10 in / $0.50 out; Sonnet 5.6 $2 / $10; Opus 5.6 $4 / $20. Haiku above 100,000 tokens
  in one call pays 5 times. The app runs on these three models only.
- Haiku chooses, places, times, checks and fixes nearly for free; draws weakly from nothing; drops the point of a video while
  passing every check. Code must work out every number. Workers split by THING collide when they share space or time; split by
  ROLE (layer), never by shot. "Zero faults by code" never meant good: stills decide. One filled example from another kind
  raised first-try-right from 29% to 79% for a drawer.
- `tools\role_run.py` = one stripped model call (no tools, short system text) with a ledger of tokens, dollars, seconds;
  `call_many` in parallel. Use it for every cheap worker call. Read `research\workers by role\THE TOOL.md`.

## The working proposals of tonight (test them, change them if a result says so, and say what changed)
1. A job's design follows from FOUR PROPERTIES of the job, not from the kind of video: is something new drawn or chosen from
   what exists; do its pieces share space or time; can code check the whole result or only eyes; is what it reads long or short.
2. A design is FIVE CHOICES: what one worker gets (a layer, a step of thinking, a try); what is carried between workers; where
   the check sits; who repairs; where the stronger model sits.
3. A design COUNTS only if, on the same input run 20 times, 19 pass the code checks after at most one repair, and its stills
   judged blind are not worse than one Sonnet's. Among those that count, the cheapest FIX after a note wins.
4. A block keeps three things from each approved work: drawn pieces into its own LIBRARY, the owner's notes as RULES and checks,
   the approved result as an EXAMPLE.
5. "Enough" is two measures, not a count: COVERAGE (share of the last video made from the library without a new drawing) and
   REPLAY (one approved video held back, made the cheap way from the others, compared with the approved one).
6. A block turns piece by piece (timing first, then placing, choosing; drawing last or never), by itself, shown with the price
   before and after; a later note on that part moves it back; when coverage falls only the new pieces go back to Sonnet.
7. The first workflow from a reference is the fewest agents it forces, each one strong model. An agent is ADDED when a need has no
   owner (a note no agent owns, a fault no maker makes, an agent asked for what it cannot make, a layer in a new reference nobody
   gives, one block whose notes are two judgements): first time the nearest agent handles it and it is recorded, second time the
   agent is added as one Sonnet with an empty library; at once if the user asks outright.
8. A reference is watched by code first, then cheap watchers with fixed questions; the strong model reads tables only and orders
   closer looks. The same watchers watch OUR result: matching tables = alike.
An Opus judge on stills may stand in for the owner's approval tonight; mark every such approval as STAND-IN.

## Rules that are never broken
- **Nothing that is heard is made**: no synthesized sound, voice or music, not even for a test. Never open, print, copy or log
  `..\google_voice_key.txt`. Videos tonight are silent or use sound files already in `resources\`.
- `D:\Claude\Among us (2)` is read only. `..\premium-intro.mp4` and every other people's video NEVER enters the app's folder,
  never is committed. Downloaded material lives in `C:\Users\Quan\raw-work\bench\` only.
- Downloads: only from sources that state a free licence (public domain, CC0, CC BY, the site's own free licence). Write the
  source address and licence beside every file. Never go around a bot wall, never sign in, never use a third-party downloader site.
- Models for your own helpers: Opus, Sonnet, Haiku only (pass `model`). Never the model named Fable.
- **Do not commit, do not push, do not switch branch.** The session above you commits.
- **Your folder is yours; nobody else's is.** Write only inside the folder your order names (and, for the engine leads, the
  engine files your order names). Never edit `CLAUDE.md`, `USER.md`, `NEXT MORNING.md`, `.claude\skills\`.
- Paths: the app's folder has accents and OneDrive keeps a twin of it. ALWAYS use paths relative to the app's folder; never
  `cd` to a full path; never hand a tool a full path into the app's folder.
- The PC is the owner's brother's. Several renders may run side by side, but before each heavy start measure free RAM and free
  graphics memory and start only if both stay under 80% used after your job. ffmpeg `-threads 6` at most. A hidden browser,
  Blender and Minecraft each take graphics memory in bursts: close what you opened. Stop only programs you started.
- Every test of the engine works in a test copy (`APP_NOTE` set before anything of `engine\` is imported). Never touch the real
  `projects\`, `skills\`, `logs\`, `trash\`, `cache\`.
- Judge looks on stills (a sheet of frames), never on a fault count alone. Nobody may say a video is good because checks pass.
- Money: write what every run cost (dollars from the ledger; in the app, credits: 1000 = 1 dollar).
- Plain words in every report: the owner is not a programmer. Short sentences, tables where things are compared, what is NOT
  proven said as such. End `REPORT.md` with: "Decided by me" (each decision and its reason), "Needs the owner" (and why),
  "What is not proven", "Where things are".
- Spend tokens widely and fast, never time: run cheap calls in parallel in the hundreds; use helpers side by side.
