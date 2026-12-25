# The video app (`D:\Claude\App`)

Read this instead of reading the app. Keep it current: when you change something it describes, change the line here in the
same piece of work, and move the date. Last brought up to date: 2026-12-24.

The owner is not a programmer: plain words, short, results as pictures. He designs the app; discuss before big building.
**If you are Claude talking with the owner, read `USER.md` beside this file before you answer him or design anything**:
how he thinks, how to take apart what he says, the words he uses in his own sense, what he assumes you already see.
It is for you, not for the agents of the app: never put it into a skill, a workflow or an agent's instructions.

## What it is
**It is a product for other people (a SaaS), not the owner's private tool** (his words, 2026-12-23): accounts and billing
come later; today it runs on his own Claude subscription. Design every screen as a stranger's app. A phone app is
planned: the PC stays the workplace, the phone uploads, previews, answers and teaches the agents.
The owner's app for making videos with agents, on this PC (a Python server and pages in a window). The idea in his words:
"for power user"; a PROJECT is a skill: one workflow of agents that makes one kind of video; each VIDEO runs that workflow.
- **Resources** are what agents read and give (the footage, the script, the voice...). An agent links to resources only, never
  to another agent. A resource is *variable* (the owner gives it per video) or *made*; an agent's own *fixed* resources
  (approved scripts, effects, music) live inside the agent.
- **An agent** has a name, what it reads, its works in order, what it gives. Kinds: one model (Opus 5.6 or Sonnet 5.6), a
  crew of subagents for simple repeated work, or a tool (code, no model).
- **Only when named** (24 December): an agent whose skill says `named_in` (a resource it reads, the leader's plan) works only when
  that plan names it, in a table `| moment | agent | lines |` (the form: `engine\flow.py`, `plan_rows`): once for each moment, side by
  side, with only that moment's lines. Not named: not called, free, its things say "not needed", it and whoever only reads them show as
  "not used". A note calls again only the moments it names, a changed plan only the moments whose lines changed. In the builder: the
  agent's row "Works". A call per moment costs MORE than one call holding all moments when a moment is one line
  (`research\night of roles\engine functions\REPORT.md`).
- **A gate** on a resource: the agent's work stops there for the owner's approval; what reads it comes after.
- **A note** of the owner goes to the agent that made the thing; it keeps its work and changes only what the note touches;
  the new version waits for approval; the agents after it adjust without redoing. A reviewer may send work back by itself.
- Nothing asks before it spends credits. Money on screen is credits (1000 = 1 dollar).

## Where it stands (2026-12-22)
- Built for real today: the engine of such workflows and the pages (the home page = the projects, each opening to its
  videos; the skill page = the builder; the video page = materials, preview, chat, the timeline under the preview, the
  running workflow with a row of the agents and their states).
- Proven with real models: one whole video from the recording to the final review ("I Guarded a Dead Button",
  `projects\test_1_the_crewmate_game`, 7,780 credits, about 35 minutes of work without the wait for the voice limit):
  the script (Opus 5.6), notes on it, the gates, the voice with the narrator's character (217 words a minute, the owner's
  own video 05 has 210), the stop at Google's daily voice limit and the going on, a restart in the middle of a run, the
  cut, effects, animation, side things, the reviewer sending work back by itself, the one-to-one chat with an agent.
- NOT proven yet: the owner has not judged that video (the final reviewer gave it 7.5 of 10 with eight proposals); notes
  on a finished video; giving a recording through the file window or by dropping it; nobody has listened to any sound.
- A stress test ran seven large workflows through the engine with stand-in agents (`research\STRESS TEST.md`); the
  thirteen faults it found are repaired except one left on purpose (a script changed by a reviewer after approval does
  not come back to its gate). `python tools\stress_faults.py` shows each case in ten seconds.
- **`research\breakdown\` is the newest and the one to read (2026-12-22):** six kinds of video (complex animation,
  documentary, generated product ad, marketing campaign, Minecraft shorts, talking video), each from ONE real finished
  video taken apart the owner's way (`BRIEF.md` there is the method, in his words). Start with `GAPS SIDE BY SIDE.md`:
  seventeen things the app's logic cannot do, by how many kinds needed them (rows that live alone, asking back, one
  fact followed through, a question with choices, a shelf above the video came back in all six), and the seven
  assumptions of today's logic they come from. Each kind's folder has `BREAKDOWN.md`, `boxes.png` (drawn in the
  builder), `boxes.json`, `WALK.md` (a cheap agent's questions). On paper only: nothing was run. The owner has not
  judged it yet. `python tools\boxes_show.py --serve 8795` + `node tools\boxes_shots.mjs` draw the boxes again in a
  separate copy of the app (its own skills folder `cache\breakdown\skills`, never the owner's).
- `research\breakdown\THE LEARNER.md` (the owner's idea, made exact on paper, not judged by him yet): a workflow that
  gets better by itself. A learner (an agent of the project that reads what happened in each finished video and
  proposes rules, branches, stops, cheaper models), a branch that switches itself off when it was not needed five
  videos in a row, and expected credits per step with a warning above them. His Minecraft film mod, written by Claude
  in another chat, is in `D:\Claude\Minecraft\film-mod` (a scene file in, a clip out).
- `research\ASTRA.md`: what GPT-6.3 Astra (sees and hears) could do in the app, its limits and prices; read, not tested.
- `research\simulation\` holds seven workflows designed on paper by the skill `workflow-builder` (take the video apart
  into components, attach them): one `WORKFLOW.md` per kind, `SIDE BY SIDE.md`, and `FOUNDATION.md` (a first, too
  coarse reading of their overlap: the owner wants it at the level of the smallest boxes, each with its reads, works,
  gates and who gets what).
- `research\` holds six domain studies (how other kinds of video are made and what the app lacks for them): start with
  `SYNTHESIS.md` (one page across all six: every study's first need is a list whose rows live alone), then a domain's
  `REPORT.md`. They are designs on paper; none of their workflows has been run in the engine.
- It is a test. The owner's real videos are still made in their own folders (`D:\Claude\Among us (2)` and the others on
  the map in `D:\Claude\CLAUDE.md`). The only skill is "Among Us Short".

## The night of 23 December 2026 (second PC): eight kinds, and the first real runs of build 2
- `research\three kinds\` holds EIGHT kinds of video (the folder kept its first name): 2D animation, long talk cut,
  screen tutorial, gameplay highlights, faceless stock short, cooking short, product review, data story. Each has a
  `BREAKDOWN.md`, a `WORKFLOW.md` made by the skill `workflow-builder` (its data in `work\flow.py`, checked by the
  builder), and `boxes.png`. Three were researched without pictures: read their `SEEN AFTERWARDS.md` first.
- Start with `GAPS OF EIGHT KINDS.md` (gaps and missing tools by how many kinds need them), `THE BUILDER.md` (the
  agent the owner wants inside the app, on paper), `SKILL NOTES.md` (how the skill held up), `ENGINE REPAIRS.md`.
- **Build 2 ran with real models for the first time**, in test copies of the app with no gates: an animation twice
  (four Opus agents; 2,695 then 1,510 credits) and a cut from a 71-minute podcast three times (427 to 777 credits).
  All finished at the first try. What each run showed and cost: `work\real run.md` in those two kinds.
  The scripts: `work\run_in_app.py`, `run_in_app_2.py`. The tools of the talk cut: `engine\flow_tools_talk.py`.
- Seven faults those runs showed are repaired with checks; what is still wrong is listed at the end of each
  `real run.md` (the yes is asked before a reviewer has read the new version; the yes locks the whole list; closing
  words cut at 400 letters; a new video is 1 second long; `fresh` and `shape` have no switch on the page).
- First videos by hand in each kind's `result\`: data story (v2 is the corrected one), animation, talk cut, tutorial.
- NOT proven: nobody has watched any of these videos move or listened to them; the owner has judged none.
- YouTube refuses automated access from this PC (a bot wall): it was not gone around. `tools\watch.mjs` saves picture
  sheets of a playing video and stops at that wall. The sheets used tonight were taken by Claude in the visible
  browser and lie in `cache\watch\<id>\`.
- OneDrive has TWO folders that both look like "TÃ i liá»‡u" (accents stored differently). Tools given a full path can
  write into the wrong one: use paths relative to the app's folder.

## Minecraft filming on the second PC (2026-12-23: the film mod works, one test scene filmed)
- The owner's rule: nobody plays and he is not needed. No Launcher, no account, no player's view: a mod does it all.
- **The film mod** lies OUTSIDE the app, in `C:\Users\Quan\mc-film\mod` (Fabric's example mod for 26.4.1 with one
  file changed; a copy of that file is `tools\mc_film_mod\ExampleModClient.java`). Its Java build kit is the folder
  `C:\Users\Quan\mc-film\jdk\jdk-25.0.5.1+2` (no install). Start the game: set `JAVA_HOME` to that folder, then
  `.\gradlew.bat runClient` in the mod's folder (in the background; ready when `run\film\status.txt` says `ready`).
  It opens the flat world `film` by itself and hides the bars.
- **A job** is a list of frames: each frame may run commands, set the camera (`[x, y, z, yaw, pitch]`), set the
  field of view, and save a picture. `tools\mc_film.py` puts jobs in a game's line (`run\film\jobs`), waits and
  joins the pictures. About 4 pictures a second. The copies `mod2` to `mod5` (games of their own for work side by side) and the
  filmed pictures of the old remakes were deleted on 2026-12-24 to free the disk; a copy of `mod` makes a new one.
- **The skill is `.claude\skills\minecraft-film\SKILL.md`**: the way of working, the proven recipes, the traps.
  It was written from `research\minecraft film\`: three pages read online, five tests in the game (figure, items,
  camera, clock, sets), and five remakes of the picture of Half Slab's "Minecraft Recipes Are Broken" from his
  script (`remake\<helper>\remake.mp4`, on this disk only; judged best: `camera`, then `clock`).
- The owner watched the five remakes: "The animation are all good. The problem I see in every video is the skin
  itself." A skinned figure was then made (`research\minecraft film\tests\skin\`: the real player body, our own
  skin, a half-slab head with eyes); he has not judged it yet and no whole video uses it.
- `research\kinds by skill\BRIEF.md`: the brief for taking any other kind the same way (tests, a model video,
  remakes, the skill tested on a fresh cheap agent, a run in the app, and a list of wrong turns as types). Four
  kinds were started with it and stopped after minutes because the PC had to be handed back. The second PC is his
  brother's: he wants tokens spent fast and wide, never time.
- NOT proven: nobody has watched any clip move (all judged by stills and numbers); shaders (only read about); the
  remakes are silent and their word times are estimated, because the video file is not on this PC.
- A local server from the first try lies in `C:\Users\Quan\mc-film\server` (the owner agreed to Mojang's EULA in
  chat); it is not used any more.
- **Filmed inside the app by cheap agents (23 December):** the workflow "Minecraft Short" (seven agents, all Sonnet, and four
  code tools in `engine\flow_tools_mc.py`) ran in a test copy; only the first 22 seconds were filmed. What ran, what it cost,
  what broke, how to go on: `research\minecraft film\app run\real run.md`. The owner has not judged it.
- Still missing: the test video "Minecraft Recipes Are Broken" as an mp4 in the app's folder (the owner brings it).

## The assistant (2026-12-23)
- ONE agent of the whole app, "Lead" until the owner names it (Settings, Assistant; also its model: Sonnet 5.6 or Opus 5.6). `engine\lead.py`:
  its instructions, its nine tools, its lines. A chat like the others (`chat.py`); its tools are in `tools.py`, only for `EDITOR_WHO=Lead`.
- On the PC a panel beside the projects (`preview\lead.ts`), on the phone the second button: one talk, kept in `cache\lead\chat.json`.
- Lines about what happened (started, waits, asks, stopped, ready) are read from the runs, no model. A note leaves "Told the ...: his words".
- **What it may not do stands in the code, not only in its instructions:** a yes needs his latest message, a word of yes in it and the name of
  the thing; a note goes on word for word and reaches this video unless his own words say more; nothing starts without his words.
- Other code calls `app.lead.state()` and `app.lead.say(text, file, video)`; the phone door does. Routes: `GET /lead`, `POST /lead`, event `lead`.
- Checks: `python tools\test_lead.py` (66, free). One real talk of 13 messages: 77 credits (`research\phone\the assistant, first real talk.md`).
  The owner has not judged it.
- It never shows a program's own error: `human()` in `lead.py` makes one plain sentence of it, the raw words go to the log and stay in Activity's Details.

## The desktop's left bar (2026-12-23)
- Top to bottom: search (Ctrl+K), Lead (the assistant), Notifications (what waits for the owner, with its count), Projects (pictures or rows; import,
  export, trash), Activity (what ran, what stopped and why), Usage (credits), then recent videos, Settings and the profile.
- Notifications are the phone's own inbox: an answer on one is an answer on both. "Not yet" (one thing) asks what should change, or puts it off without a note; "Rest this video" (all of it).
- How a video stands (its state, what waits for him, whether Stop is offered) is worked out ONLY in `engine\standing.py`; its words too: change them there, in `list.ts` and in `phone\h\app.js`.
- A file from the phone names its missing thing from the start; what cannot be given stays there as "Arrived, not used yet" with one tap (`phone\BACKEND.md`).
- A stranger sees a first run: a sign-in front without real accounts, then "New project" or "Import a project". An import asks first.
- The product's name stands in ONE place: the `<title>` of `preview\index.html` (now "Video app"). The first run, the window, Windows' messages
  and the phone's manifest read it there. The Android project has a name of its own (`phone\android\capacitor.config.json`).
- Settings, Models: the model of a new agent (`agent_model`). Settings, Phone: a new key for the relay.
- The plan and the owner's words: `design\DESKTOP ROUND.md`; pictures in `design\desktop round\`, and there `leftovers.md` (what checks left behind, for him to decide).
- Proven: by the checks, with stand-in agents. NOT proven: the owner has not judged it; accounts, plan and payment are empty fronts for his friend to build.

## The phone app (2026-12-23)
- Design H (`phone\h`): Profile, the assistant, Notifications, Projects. The door on the PC (`engine\phone_app.py`) is off until Settings, Phone.
- From outside only through a relay (`relay\`), off until an address is set. An Android project exists, no app was built from it.
- Proven: by the checks, in a headless Chrome on this PC. NOT proven: a real phone, a real relay host, a real notification.

## Minecraft shorts as a split workflow (25 December 2026, made inside the app)
- Start with `research/inside the app/user/REPORT.md`; every video in `VIDEOS.md`. Four videos through one project, 11 -> 3.76 dollars a minute. The owner has judged none; one note of his (one fixed subtitle row) is in.
- `engine/build_split.py` builds it from a reference (route `skill/build`), the agents' orders are `engine/kinds/minecraft/*.md`, tools, change logs and checks `engine/flow_tools_short.py`, the kit `flow_tools_mc.py`, the shelf of built things `engine/shot_shelf.py`.
- New in a skill: an agent's `sees` (resources it gets as pictures) and `mender` (a cheaper model for small corrections). Tools: `research/inside the app/user/run.py` (a user's hands on a test copy), `cost.py` (what one change saves), `minute.py`. Check: `python tools/test_short.py` (42, free).
- The film game `mod` needs the pack `half_slab_pack` and the film mod of `tools/mc_film_mod/`.

## Cheap workers inside one job (2026-12-24, tests outside the engine)
- The owner wants the work mainly on Haiku 5.5 with Sonnet 5.6 above it, Opus 5.6 at most as last judge; the app runs on these three only.
- Start with `research\workers by role\RESULTS 24 December.md` (ten lines and where everything is). About 300 runs, 8 kinds, a
  laboratory of 6,860 Haiku calls. Nothing of it runs in the engine yet; `ENGINE PLAN.md` there is the plan on paper, waiting for him.
- What held: Haiku chooses, places, times, checks and FIXES nearly for free; it draws weakly from nothing and drops the point of a
  video while passing every check; a Sonnet manager was 50 to 87% of a group's money for little; "zero faults by code" never meant
  good (stills decide); code must work out every number; workers split by thing collide when they share space or time.
- `tools\role_run.py` calls a model with no tools and a short system text and writes tokens, dollars and seconds to a ledger
  (`research\workers by role\THE TOOL.md`). The skill `.claude\skills\role-workflow\SKILL.md` (version 12) says how to give one job to cheap workers.
- The owner's example of the level he wants: `..\premium-intro.mp4` (other people's video: never into this folder); taken apart in `example\ANALYSIS.md`.
- NOT proven: the owner has judged none of it; looks were judged by helpers on stills; only Opus (on stills) reviewed the one rendered video.

## "Studio Explainer" (25 December 2026): REJECTED by the owner
- A project in the real app that copies the surface of `..\premium-intro.mp4` (clay things on light pages, the speaker's place left green or black), mostly on Haiku. He called the video "not even close": topic and feeling come first
  there, and the level of animation is far higher. Do not build on its design. What it cost, why it failed, which engine pieces can be reused: `research\inside the app\style\REPORT.md`. Check: `python tools\test_studio.py` (30).

## Where things are
| Place | What |
|---|---|
| `Open the app.cmd` | starts the app (its address and key are then in `cache\app.json`) |
| `engine\flow.py` | the rules of a run: steps, gates, notes, adjusting, sending back, breaking, going on |
| `engine\flow_skill.py` | a skill in format 2 (`skills\<Name>.flow`, signed; branches hold only what differs; history) |
| `engine\programs.py`, `safe.py` | the ONE way a tool starts a program (`programs.run`: Stop ends it with all it started); `safe.heavy`, the lock for one heavy job: held while its owner lives, in the order of asking (`python engine\safe.py` says who works and who waits) |
| `engine\flow_work.py` | what an agent is told and how its answer is read; one model, a crew; the free stand-ins. A crew's shared texts stand in the system part. A one-answer call without tools may be the STRIPPED one (no thinking and effort low on Haiku, nothing cached unless three or more of a crew share a long system part, then one goes first): a crew member on Haiku by itself, else `answers_once` in the skill |
| `engine\flow_tools.py`, `voice.py`, `voice_pace.py` | the code tools: the analysis, the voice maker (character line, pace step), the cut, captions, music, the fit check |
| `engine\flow_app.py`, `app.py` | the server: the routes `/flow/...`, the events, the chats |
| `engine\places.py` | where the videos, skills, logs and the app's state lie; a test copy (`APP_NOTE` set) gets its own beside its note. Nobody builds these paths by hand |
| `engine\desk.py` | the places of the desktop's left bar: notifications (the phone's inbox, same code), activity with errors in human words (`WHY`), usage, search, the trash (`trash\`, things are only renamed into it), a problem reported (one zip in `logs\`), a project as one file, the profile (`account()` is the seam for real accounts). Its routes: `engine\DESK ROUTES.md` |
| `engine\phone_app.py` | the phone door: a second server, off until Settings turns it on; serves the chosen page of `phone\` (design H by default, `phone\h`, joined to the real runs) and the routes `/phone/...` (`phone\BACKEND.md`). After a change of the page: `python tools\phone_single.py` |
| `relay\`, `engine\phone_link.py` | the way to the phone page from outside, with notifications: off until Settings, Phone, Relay holds an address. Works in the checks on this PC; no real host, no real phone, no real notification yet (`relay\README.md`) |
| `engine\crew.py`, `crew_slots.py`, `workflow.py`, `skills.py` | the older engine, still used by the tools above; the old skill file `.skill` |
| `preview\` | the pages (TypeScript, compiled by the server): `app.ts` the frame and the addresses, `bar.ts` the left bar (marks, count, narrow), `list.ts` Projects, `lead.ts` the assistant (one element: its own place, or the panel at the right), `skill.ts`, `video.ts`, `graph.ts` the drawing, `settings.ts`; the player, the timeline strip and the chat are `player.ts`, `strip.ts`, `chat.ts` |
| `preview\place_*.ts` | the places of the bar, one file each: `place_lead`, `place_notifications`, `place_activity`, `place_usage`, `place_profile` (each exports `title()`, `open(given)` and, if it wants the engine's messages, `news(message)`; the types are in `place.ts`); `place_search.ts` is the search field. `place_start.ts` is the first run; `name.ts` the product's name |
| `skills\among us short (first draft)\` | the agents' texts the skill is built from (`python tools\flow_build.py`) |
| `projects\<video>\` | a video: `project.json`, `flow.json` (its run), `flow\` (every resource, version by version) |
| `design\` | the clickable mock the owner approved (`index.html`) and its pictures |
| `cache\short-log\REAL BUILD.md` | the brief of the build: the owner's words, the model, the messages between pages and engine |
| `REPORT.md`, `WORKFLOW LOG.md`, `MODEL NOTES.md` | long history; read only the part you need |

## The free checks (no model, nothing paid)
**`python tools\check_all.py`** runs all of them one after the other (about half an hour), one line each: passed, failed, skipped with the reason. A new `tools\test_*` is taken in by itself. The last line is ALL GREEN or NOT GREEN. It also says whether anything in the real
`projects\`, `skills\`, `logs\`, `trash\` or `cache\` changed. With a part of a name it runs only those: `python tools\check_all.py desk lead`.
Every check works in a folder of its own (Windows' temp folder) and deletes nothing outside it, so checks may run side by side. On 2026-12-23:
`test_flow.py` 290 (engine), `test_runs.py` 61 (which pieces of a crew a remark is for; a run broken off: Stop ends the programs, half-done edits are told and never laid twice, what was used is counted, finished crew pieces are kept; the lock for heavy work; one app for one folder of videos), `test_lead.py` 70 (assistant), `test_phone.py` 106 (phone door), `test_one_truth.py` 37 (one run through every state, all places agree), `test_words.py` 13 (one word for one thing on screen), `test_desk.py` 85 (the bar's routes, trash, report),
`test_relay.py` 60, `test_security.py` 65 (hostile requests; what is closed and what not: `BACKEND HANDOVER.md` 4.1), `test_money.py` 20 (dollars in his material stay, the app's costs are credits), `test_tools.py` 15 (three code tools really at work; what is left: `research\code read\TOOLS WITHOUT A CHECK.md`), `test_check_all.py` 19, `test_sound.py` 124, `crew_check.py`, `test_skills.py` 66, `test_flowpages.mjs` 340 (pages on a stand-in), `test_flowpages.mjs 8799 --count` 100
(build 2's pages on the real engine; its ceiling part depends on timing and has failed with nothing wrong: "nothing to click: Go without", run it again), `test_phone_page.mjs` 61, `test_away_page.mjs` 37 (through the relay), `test_settings_page.mjs` 30,
`test_place_activity.mjs` 32, `test_place_notifications.mjs` 37, `test_place_profile.mjs` 33, `test_place_projects.mjs` 50, `test_place_saving.mjs` 22 (the builder while the app does not answer), `test_place_first_video.mjs` 19 (a new PC, first screen to finished run).
- A project from a file does not run until the owner presses Trust. A new file of tools that runs what an agent wrote says `RUNS_CODE = True`, so the question tells him.
- Skipped on the second PC: `test_flowpages.mjs 8798 --engine` and parts of `test_flow` and `test_skills` (they need real voice takes and `example\i_solved_it`).
- A new check: set `APP_NOTE` to a file in its own folder BEFORE anything of `engine\` is imported; the rest follows from it. The app refuses to start otherwise.
- `run_in_app*.py` in `research\` are no checks but paid runs: they name the real `projects\` on purpose (`PROJECTS_HOME`).

**The seconds of the words are repaired (24 December, `engine\measure.py`)**: numbers are heard as words and matched, a word after a pause begins where the sound begins, and a word whose second was shared out carries `estimated` (not heard at all: also `guessed`). Check: `python tools\test_measure.py` (what the listener heard is kept in `tools\test_measure_heard.json`). Takes timed before keep their old `<take>.words.json` in `cache\voices` until that file is deleted.

**Which pieces of a crew work again (24 December)**: a reviewer's remark on a crew's work carries the field `pieces` (names like "Shot 3", or "all"); its words decide nothing. A wrong or missing field is asked for once; still missing, nobody works again and the video's talk says so. The owner's note takes the same field (`pieces`, route `video/note`, the assistant's tool `note`); without it his words are read as before, else all get it.

## Build 2 (branch `build-2`, 2026-12-23)
An agent working at two moments, asking back (an agent, or the owner), a question with choices and a guess, not now,
expected credits with a warning and a ceiling, what switches itself off, the learner with its proposals, a note with its
reach. Engine: 263 checks (30 of them prove the repairs after the first real runs: `research\three kinds\ENGINE REPAIRS.md`). Pages on the stand-in: 340. Pages joined to the real engine: 100 (`--count`). Not proven: any
of it with a real model. `--engine` (the Among Us walk on the real engine) needs real voice takes in `cache\voices`
and `example\i_solved_it`, which lie only on the first PC (`D:\Claude\App`); on the second PC the app lies in
`Documents\Claude\App` and those two checks skip.

## Rules here
- Do only what the owner asked. No explanations, tips or notes by Claude on a page.
- Nobody makes anything that is heard (no synthesized sound, voice or music, not even for a test). Voices come only from
  the voice service, through the app's code. Nobody opens, prints or copies the voice key file.
- `D:\Claude\Among us (2)` is read only.
- One heavy job at a time on this PC (renders, stills, speech-to-text).
- Git: commit and push to GitHub (`origin`); the owner removed the old "never push" line on 2026-12-23. Stop only programs you started.
- Never say the sound is good: measure it, and listen by transcript.
