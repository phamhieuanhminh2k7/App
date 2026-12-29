# The video app (`D:\App`)

Read this instead of reading the app. Keep it current: when you change something it describes, change the line here in the
same piece of work, and move the date. Last brought up to date: 2026-12-29, night (the Finder is sent by the agent that lacks something and makes nothing in the video; every line in a workflow is a real dependence: one box "Assignments", a change and a change log from each agent, two reviewers, the video is seen while it is made; a project's materials have a limit he sets; a reference video is not kept any more; a workflow is split by kind of work and fills his seats; every project is complete by itself; ONE app, `D:\App`, and ONE data folder, `D:\App data`; chats change the app in a temporary copy; the old workflows are out). Lines about days before that tell of the app as it was then: a path in them that begins with `skills\`, `projects\` or `cache\` is an OLD one (see "Where things lie").

The owner is not a programmer: plain words, short, results as pictures. He designs the app; discuss before big building.
**If you are Claude talking with the owner, read `USER.md` beside this file (a short index) and the three files it names under `for the builders/the owner/` before you answer him or design anything**:
how he thinks, how to take apart what he says, the words he uses in his own sense, what he assumes you already see.
It is for you, not for the agents of the app: never put it into a skill, a workflow or an agent's instructions.

## Where things lie (28 December 2026, on the owner's word; `for the builders/notes/WHERE THINGS LIE.md`)
**There is ONE app, `D:\App`, and he uses it. ALL data lies in ONE folder, `D:\App data`.** Never a second copy of the app for him, never another folder beside these two.
| In `D:\App data` | What |
|---|---|
| `Workspace\` | his projects, materials, footage |
| `Memory\` | the app's memory: settings, his talks in the app, logs, caches, the key |
| `References\` | his finished videos to make workflows from; the app does not use this folder. **Take nothing away from here, also when the same film lies in a project** (his word, 29 December 2026) |
| `Old things\` | the archive of 28 December 2026 (test videos, films of that night), the first trial film |
| `Trying out\` | what chats need for a while: their copies of the app, their tests |

**NEVER CHANGE THE APP IN `D:\App`: he may have it open.** `engine/`, `preview/`, `phone/`, `tools/`, `resources/`, `crew/`, `format/`, `.claude/` are changed only like this:
1. `python tools/change_app.py new <name>`: a copy in `D:\App data\Trying out\<name>`, with a workspace and memory of its own (an app started there says "(a chat's copy)"; start it with `python engine/app.py --no-open`).
2. Work, run the checks and commit in the copy.
3. `python tools/change_app.py finish <name>`: brought in whole, or refused with the reason; the copy and its data are removed. Is his app open, the change waits and comes in the next time he opens it (`engine/start.py`): tell him so. Do not push (see the rules).
- Notes the app does not read (this file, `for the builders/`, reports) may be written here directly; commit them at once.
- Never close his app, never test in his workspace. A real run for a test belongs into the workspace of a copy.
- Try a change of the start the way he starts it: by `Open the app.cmd`, without a black window (`pythonw`). From a console it can work and still be dead for him (28 December).
- **The app writes nothing into its own folder.** `test_workspace.py` and `test_one_app.py` watch it. Ask `engine/places.py` for every path, build none by hand.
- In Settings, General, he sees where his data lies, opens and moves it (`engine/move_data.py`). To a new PC: copy both folders.
- Older kinds of video still look for programs in the user folder (`raw-work`, `mc-film`, `kinds-work`).

**The workspace: EVERY PROJECT IS COMPLETE BY ITSELF, NOTHING IS SHARED BETWEEN PROJECTS** (his word, 29 December 2026; `for the builders/notes/REPORT 1, FILES BY PROJECT.md`). A project can be deleted or given away and nothing else breaks.
| In `Projects\<Project>\` | |
|---|---|
| `workflow.flow` | the agents and their texts, signed by this PC; the ones before it: `Earlier workflows\` |
| `made from.json` | which finished video was given, by its NAME only, and what making the workflow cost. **Nothing of a reference video lies in a project** (his word, 29 December 2026, evening; `for the builders/notes/REPORT 4, REFERENCE VIDEOS.md`) |
| `Footage\Raw\` | the recordings. He may rename and move them: a card knows its file by its content |
| `Footage\Analysis\<name>\` | `card.json` (which raw file, how long) and what was found in it. Given twice it is there once, analysed once (`engine/footage.py`) |
| `Materials\` | stickers, memes, music, fonts of this project |
| `Code\`, `Shelf\` | tools and checks of this workflow only (`engine/own_code.py`); what its videos built for the next ones |
| `Videos\<video>\` | `Given\` (from him), `Made\` (the agents' things, version by version), `Finished\` (the film), and the video's own files |
| `What is here.md` | one line for each recording and material. An agent gets it as the give `workspace_list`; the code tool `workspace_take` fetches what it names; `footage_describe` writes on a card |
- **The page Files** (`#files/<project>`; button on the project's page and in its row): the room it takes, which recording belongs to which video, a missing one and "Show where it is...", clearing, materials, earlier workflows, and the name of the video each workflow was made from (`made_from` in the workflow file, not exported). `preview/place_files.ts`, `engine/project_files.py`.
- **A reference video is no part of a project and counts nowhere in its size** (his word), also one that still lies there from before (`project_files.room`).
- **The limit for a project's materials** (his word, 29 December 2026): his own files and the Finder's finds together; recordings and videos do not count. Set on the page Files, beside "Materials"; "The default for other projects" there, or Settings, General: it holds for every project with no limit of its own (`materials_mb`). Nothing goes over it: a file is refused with the numbers, the Finder asks whether it may be raised. `project_files.limit`, `fits`: **whoever writes a new way into `Materials\` asks `fits` first** (a project that is imported comes in whole). **A limit is no permission to download**: that is `finder` in the project's `finds.json`, on the page "From the internet: Ask me first".
- **Export** carries workflow, skills, own code, materials and the shelf; never recordings or videos (`engine/desk.py`).
- `Trash\` beside the projects: what he threw away or cleared.
- What lay beside the projects before is brought in at a start (`engine/by_project.py`); what belongs to nobody stays and is told by `by_project.left()`.
- The folder's name IS the project's name, the folder a video lies in says whose it is. In the code a video is still called `projects/<its folder>` everywhere; `places.at()` finds it.
- **One project, many videos, several at once. A test is another VIDEO in the same project, never a new project.**
- A step that only looks at a recording: `"once": true` in the skill (an agent), `analysis=True` at the tool (code). Then it works once for each recording.
- A workspace from another PC: the app asks once whether its projects are trusted.

**In this folder**
| | Folders and files | What |
|---|---|---|
| **THE APP** | `engine/`, `preview/`, `phone/`, `relay/`, `crew/`, `resources/`, `format/`, `tools/` (its free checks and helpers), `Open the app.cmd` | what runs |
| **FOR THOSE WHO BUILD IT** | `CLAUDE.md` (this file), `USER.md` (the index of the owner's notes), `for the builders/the owner/` (his structure, how he thinks, the corrections), `for the builders/notes/` (reports, logs, hand-overs, `NEXT MORNING.md`), `research/` (every test and its report), `design/` (mocks and pictures), `.claude/skills/` (skills for Claude Code) | never shown to a user |
- New notes, reports and plans go under `for the builders/` or `research/`, never to the top of the folder and never into `engine/`.
- Not clean yet: tools of older kinds of video still take files out of `research/` (`for the builders/notes/APP STILL READS FROM RESEARCH.md`). Do not move `research/` before that list is empty.
- **The old workflows and projects are out** (he said: old tests, they do not matter). In git at the tag `before-the-workspace`, folder `skills/`; the test videos and the films of the night of 28 December in `D:\App data\Old things\28 December 2026`. The engine code that only served them still stands: `for the builders/notes/CODE OF THE OLD WORKFLOWS.md`; he decides what goes.

## What it is
**It is a product for other people (a SaaS), not the owner's private tool** (his words, 2026-12-23): accounts and billing
come later; today it runs on his own Claude subscription. Design every screen as a stranger's app. A phone app is
planned: the PC stays the workplace, the phone uploads, previews, answers and teaches the agents.
The owner's app for making videos with agents, on this PC (a Python server and pages in a window). The idea in his words:
"for power user"; a PROJECT is one workflow of agents that makes one kind of video, with its videos; each VIDEO runs that workflow.
- **Resources** are what agents read and give (the footage, the script, the voice...). An agent links to resources only, never
  to another agent. A resource is *variable* (the owner gives it per video) or *made*; an agent's own *fixed* resources
  (approved scripts, effects, music) live inside the agent.
- **An agent** has a name, what it reads, its works in order, what it gives. Kinds: one model (Opus 5.6 or Sonnet 5.6), a
  crew of subagents for simple repeated work, or a tool (code, no model).
- **Only when named** (24 December; brought into `build-2` on 27 December 2026 on the owner's word, from `main`; form 3 of the talk shorts keeps its own naming in `engine/flow_block_form3.py`): an agent whose skill says `named_in` (a resource it reads, the leader's plan) works only when
  that plan names it, in a table `| moment | agent | lines |` (the form: `engine\flow.py`, `plan_rows`): once for each moment, side by
  side, with only that moment's lines. Not named: not called, free, its things say "not needed", it and whoever only reads them show as
  "not used". A note calls again only the moments it names, a changed plan only the moments whose lines changed. (Since 28 December nobody sets this by hand on the page: the chat that makes the workflow does.) A call per moment costs MORE than one call holding all moments when a moment is one line
  (`research\night of roles\engine functions\REPORT.md`).
- **A gate** on a resource: the agent's work stops there for the owner's approval; what reads it comes after.
- **A note** of the owner goes to the agent that made the thing; it keeps its work and changes only what the note touches;
  the new version waits for approval; the agents after it adjust without redoing. A reviewer may send work back by itself,
  also after his yes (twice at most); what he had approved after a note and that changes then waits for his yes again.
- Nothing asks before it spends credits. Money on screen is credits (1000 = 1 dollar).

## 29 December 2026: a workflow is split by KIND OF WORK (`for the builders/notes/REPORT 5, THE WORKFLOW ON HIS REASONS.md`; before it: `REPORT 2, THE MAKER ON HIS STRUCTURE.md`)
He gives a finished video (a file), watches it being taken apart, and a workflow comes out by itself. **Nobody edits agents or resources by hand** (his word): the drawing is to look at; a click on an agent shows what it does, its skill and its finished pieces. **No Haiku anywhere for now, no stage where one Opus does the whole job.**
- **A finished video creates no agents, it fills SEATS**, and which seats stand follows from HIS REASONS (they stand at the top of `engine\seats.py` and in the maker's skill). Never add a seat, a line or a box that no reason asks for:
  1. The video is one thing that every agent changes. Each one gives its **change** (a film of the video as it stands now: for him, no agent reads it) and its **change log** (what, where, at which frames, measured by code: for the models after it).
  2. A line is a real dependence. Who works at other moments works at the same time and reads nothing of the other; what lies on top waits for the logs of what lies under it (`waits_of`). An output never links to an output.
  3. The **Allocator** (Opus) starts all the work with ONE box, **"Assignments"** (his yes): the cut, who does what and when, materials, music. Everybody reads only his own part (`own_parts`; `own_mark`: as long as his part is the same his work stands and is not paid again).
  4. The **voice** is made by a model: the script writer writes the voice instruction after his yes to the script, Google's voice model speaks it (the box names it, `voice.Google.TITLE`); it can be heard as soon as it is done; its timeline goes to the Allocator.
  5. **Two reviewers.** The workflow reviewer reads only the change logs; code counts for it what lies on each other and where too much comes at once (`fit`, `crowd`); it sends back. The final reviewer knows nothing of the workflow: it sees the whole video and the reference and changes nothing; its feedback comes into the chat. That seat is meant for GPT-6.3 Astra (`wants`); until then Sonnet from stills, and its page says so. Stills would leave this PC then: he has to decide that first.
- **The seats**: footage analysis (Sonnet) → script writer (Opus: script; after his yes voice instruction, "Footage for the story", and what he still films where the story needs it) → voice → Allocator → `effects` | `animation` → `side` (all that lies on top: headline, faces, memes, stickers) → `words` (only where words run through the whole video) → workflow reviewer; apart: the whole video → final reviewer. A recording that speaks itself: no script, no voice. The code that makes the whole film stands in the workflow as a hidden agent (`hidden`), not on the drawing.
- **What he sees while it is made**: `so_far` in `seats.py` films the video half as large after the Allocator and after each agent, only the parts of ten seconds that changed (`part_mark`); what is not done is blank. The page: the preview shows the newest of them by itself (`video.ts` `newest`), unless he picked something.
- **The drawing** (`flow_maker.laid` the places, `preview\graph.ts` the lines): from left to right. In the middle row what the next agent reads; the voice goes outward above; a change hangs on the outer side of its agent; a line that waits for a log is dashed blue with a ring; the final reviewer stands apart.
- **The Finder makes nothing in the video** (his word, 29 December 2026, night; `for the builders/notes/REPORT 6, THE FINDER IS SENT.md`): no change, no log, no reviewer hears of it, nobody waits for it. **The agent that lacks a picture sends it in the middle of its own work, gets the file, lays it itself and has it in its own log** (`seats.lay` calls `finds.fetch`). Who may send it: `lacks_pictures` (a piece of it has a slot for a picture). In the engine it is a **helper** (`helps` in the workflow: who may call it; `flow.py` `called`, `helped`): the run never begins it, it reads and gives nothing, its state and credits stand at itself, Stop ends both. On the drawing it stands straight beside its agent, one green line there and back. `engine\finds.py`, texts `finder.md`, `finder check.md`, `sent.md` (`REPORT 3, THE FINDER.md`): the agent writes `{"need": ..., "kind": ...}` into a slot instead of a name; the Finder (Sonnet) words the search, code asks Tenor, Giphy, Imgflip, Openverse, Commons (no key, nothing paid), it chooses from a sheet, a second Sonnet judges the file and says where a clip begins, code writes it anew (never the downloaded file, never a sound), puts it into that slot (`finds.found_here`, `seats.whole`), shows it to the agent, and notes page and wish in `Materials\sources.json`; the finds lie in `Materials\Found\`. Before the first download of a project the agent asks him whether the Finder may, and keeps to the limit for the project's materials (above). What each need came to: `finds.json` in the video's workbench; the page: tab Materials, "What was missing", with the agent it is for (`video.ts` `notThere`, routes `flow/video/needs`, `flow/video/need`; his own file or another one: that agent lays it anew, `look_again`, no model for his own file). Only libraries whose robots file lets a program search.
- **The kit** (`engine\kit.py`; `Code\kit\<date>\` in the project, so an earlier workflow keeps its own and an export carries it): what comes back in every video, built once. `kit.json` (the look, windows, camera, captions by rule, music by rule, each piece with its slots), `world.js` (figures, places, light: drawn first, all pieces are built with it), a `.js` and pictures for each piece. A Sonnet draws each piece, code runs it filled as a rule and as full as it goes. In a run nobody draws: a maker writes lines (which piece, when, its slots filled), code lays, films, measures and says what lies on what.
- **The maker**: `engine\flow_maker.py`, ONE Opus, the chat of the page. It answers FIVE QUESTIONS for the kind (what does he give and what is lacking; which kinds of work; can two collide; what will the project not have; what is always there), and the seats and lines follow from the answers. What it knows: `engine\kinds\maker\skill.md` and `form.md`. Its tools: `found`, `stills`, `closer`, `make_workflow` (the orders for the kit), `write_skill`, `kit` (looks at the pieces), `mend_piece`. Code refuses a skill that holds words of the one video. "Draw what is missing" on an agent draws only pieces that are not there.
- **Texts all such workflows share**: `engine\kinds\seats\` (the form of each seat's answer, the reviewer, how a piece and the world are drawn; `stage.js` = the page a film is played on). The tools: `flow_tools_seats.py` (`seat_...`).
- **The reference video is looked at once and not kept**: the page hands over a copy (a browser does not say where a file lies), it lies in the memory (`taken apart\<print of the film>\`) while it is looked at and goes when that is done; the film he gave is never touched. What was found stays there small (about 11 MB for three minutes: three pictures a second, 800 points), known again by the film's content in every project, never paid twice; he clears it in Settings, General, "Found in finished videos" (`flow/aparts`). Then the workflow and its name stay; to make it anew he gives the video again. What lay in projects before is brought there at a start or out of the trash (`take_apart.bring`): a copy goes only when the same film lies in `References\`, else it is laid there.
- **Taking apart**: `engine\take_apart.py`. Code measures (words, cuts, movement, sound), Sonnet watchers answer five questions on four stretches at once, Sonnet readers read one layer over the whole video. Everything goes to the page as it comes (event `apart`, routes `flow/apart`, `/apart/still`, `/apart/video`; the upload carries `X-Reference`). Sound is only measured and says so.
- It starts by itself when the project has no agents; else he presses "Make the workflow anew" (the old one: Files, Earlier workflows, "Bring back").
- For checks only: `FILM_SILENT=1` lets the voice step give the words their seconds without any sound.
- Pages: `preview\apart.ts` (the timeline of what was found), `skill.ts` (the page), `graph.ts` (the drawing). **The preview of a video shows what a workflow made as a file** (`video.ts` `paper`, route `/made`).
- The way before (28 December: one agent for each seen thing, each writes a layer as code): `layered.py`, `flow_tools_layered.py`, `kinds\layers\`. His project "Nice animation" and the earlier workflow of "Among us" still run on it.
- Off this page, still in the engine: the chat of each agent, the learner and its proposals, branches, numbers and rules by hand, "Test this agent". `build_from_reference.py` is not used by the page.
- **A correction is cheap**: a maker writes only the lines that change (`merged`), sees and shows stills only of those; the film is made in parts of ten seconds and only touched parts are filmed again (`part_mark`), broken off it goes on. A user's note goes before the plan, also for the reviewer.
- **An app with newer seats**: at a start `flow_maker.renew_all` lets every signed seat workflow follow the seats as they stand in code (skills, kit, models, gates, what was taught stay). So change a seat in `seats.py`, never in a project's file. A workflow with the seats of before (subtitles, stickers) comes over whole: the old one lies in `Earlier workflows\`, the skills of both go on in `side` (`flow_maker.two`).
- **Proven with real models**: in a copy, 29 December 2026, evening: one film with "Among us" on the new seats (186 s, silent, over the drawn round: 2,724 credits to the first film, 4,010 with the design before; a note 57), and a workflow from the talking person `intro.mp4` (13,838 credits, nearly all for drawing and mending 16 pieces; no video was made with it). Not proven: a real voice (no key on this PC), a real match, a film of the second kind, GPT Astra. The owner has judged nothing.

## 25 December 2026: inside the app
The owner's word of the day: everything is made and tried INSIDE the app, in his own app too (no asking for Trust on projects Claude built).
**His method now: first ONE Opus does the whole job and reaches the level; the split into single-work agents is made from how it worked, on Sonnet; then Haiku.**

**The projects of those days** (all taken out on 28 December; the reports stay in `research\inside the app\...`): Talk Short (Opus), two films, **he saw both first cuts: "both video looks good"** (`talk\REPORT.md`); its breakdown on Sonnet (`breakdown\PLAN.md`); Level Test (`level\REPORT.md`); Minecraft Short, six videos, none judged (`user\REPORT.md`); Studio Explainer, **REJECTED by him** ("not even close": topic and feeling lead, the level is far higher; `style\REPORT.md`): do not build on its design.

**What the engine can do since today**
- **A workbench for one maker** (`engine\bench.py`, `bench_work.py`, `flow_tools_bench.py`; for talks `bench_talk.py`, `bench_talk_work.py`, `flow_tools_talkshort.py`): the agent looks at footage, writes a page, films it and looks at itself until it is done.
- **Built from a reference** (`engine\build_split.py`, `build_from_reference.py`, route `skill/build`): one agent for each judgement. An agent's `sees` = resources it gets as pictures; `mender` = a cheaper model for small corrections.
- **Change logs** are how picture agents tell those after them what lies where; code measures the places (`engine\flow_tools_short.py`).
- **The store, the shadow, the switch** (`engine\flow_grow.py`; `cheaper\REPORT.md`): what each agent keeps from every video; a cheap way that works unseen beside Sonnet and takes over, or goes back at a note. Proven: the store. The switch happened once and lasted one video.
- **The block and its ways** (`engine\flow_block.py`, `block_design.py`; `talking\REPORT.md`): small workers inside one agent. Best: each owns one table with names agreed beforehand, one after the other, code joins them.
- **The shelf** (`engine\shot_shelf.py`: the project's `Shelf\things.json`; drawn things: `Shelf\drawn\`): what videos built, for the next ones. The export of a project carries it, never its videos.
- **GPT through Codex** (`engine\supplier.py`, `gpt_models.json`; `gpt\REPORT.md`): an agent may name a `gpt-...` model. Proven only with a stand-in program: Codex is not installed here.
- **The same films built once by one Opus** cost 1.6 to 2 times as much to a first film and were faster (`one time\REPORT.md`).
- Two new skills: `test-domain` (tests a whole field of video inside the app) and `minecraft-shorts-domain`. Tried on paper only (`test command\TESTS.md`).

**Repaired this evening** (`repairs\REPORT.md`): things seen from high up were empty; the Cut made a film without subtitles; a yes after a note silenced the reviewer; the export left the shelf behind. A running app has the repairs only after it is started again.

**Open faults**
- After a note the yes is still asked before new stills exist. It no longer silences the reviewer, but it can be asked again after each correction.
- The bite counter of video 6 runs past its shot (cause not looked for); a cheaper second correction by the Animator is the next saving there.
- Stills made before the repair of the height stay as they are until the code of their shot changes.

**Not proven**: nobody has heard any of these films, and Claude looks at stills, not at movement; the repair of the height was proven on the job file, not in the game; the breakdown to Sonnet and Haiku; a real GPT; `/test-domain` for real. Claude's marks for "consistent" use its own guess of how far a number may differ.

## Older state that still holds (22 and 23 December)
- The pages: home = the projects as rows, like folders, each opening in place to its videos (the picture cards are gone, 28 December, his word); the skill page = the page above; the video page = materials, preview, chat, the timeline
  under the preview, the running workflow with a row of the agents and their states.
- "Among Us Short" made one whole video with real models ("I Guarded a Dead Button", 7,780 credits): script, notes, gates, the stop at Google's daily
  voice limit and the going on, a restart in the middle, the reviewer sending back. The owner has not judged it. His real videos are still made in their
  own folders (the map: `D:\Claude\CLAUDE.md`).
- `research\STRESS TEST.md`: thirteen faults of large workflows, repaired but one left on purpose (`python tools\stress_faults.py`).
- Designs on paper, none judged by him: `research\breakdown\` (six kinds taken apart his way; start with `GAPS SIDE BY SIDE.md`; `THE LEARNER.md` = a
  workflow that gets better by itself), `research\three kinds\` (EIGHT kinds; start with `GAPS OF EIGHT KINDS.md`), `research\simulation\`,
  `research\SYNTHESIS.md` (six fields of video), `research\ASTRA.md`.
- Build 2 ran with real models for the first time in test copies: an animation twice, a cut from a 71-minute podcast three times
  (`research\three kinds\...\work\real run.md`; the faults still open stand at the end of each). Tools of the talk cut: `engine\flow_tools_talk.py`.
- YouTube refuses automated access from this PC (a bot wall): it is not gone around. `tools\watch.mjs` saves picture sheets of a playing video and
  stops at that wall; the sheets lie in `cache\watch\<id>\`.
- OneDrive has TWO folders that both look like "Tài liệu" (accents stored differently). Tools given a full path can write into the wrong one: use paths
  relative to the app's folder.

## Filming in Minecraft
- The owner's rule: nobody plays and he is not needed. No Launcher, no account: a mod does it all. **The skill is `.claude\skills\minecraft-film\SKILL.md`.**
- **The film mod** lies OUTSIDE the app, in `C:\Users\Quan\mc-film\mod` (its source: `tools\mc_film_mod\`; it needs the pack `half_slab_pack`). Start: set
  `JAVA_HOME` to `C:\Users\Quan\mc-film\jdk\jdk-25.0.5.1+2`, then `.\gradlew.bat runClient` in the mod's folder, in the background; ready when
  `run\film\status.txt` says `ready`. A second game is a copy of the folder (`mod3`, `mod4` exist); one game takes 3 to 4 GB of memory.
- **A job** is a list of frames: commands, the camera `[x, y, z, yaw, pitch]`, the field of view, a picture. `tools\mc_film.py` puts it in a game's line.
- **The kit** the agents write shots with is `engine\flow_tools_mc.py`. The game draws a thing only when the spot it was PUT on is in the picture, wherever
  its drawing reaches: the kit keeps that spot near what the camera aims at, and `unseen()` refuses a shot where it is not.
- Older tests, remakes and what he said of them ("The animation are all good. The problem I see in every video is the skin itself"): `research\minecraft film\`.
  How to take another kind the same way: `research\kinds by skill\BRIEF.md`. He agreed to Mojang's EULA in chat.

## The assistant (2026-12-23)
- ONE agent of the whole app, "Lead" until the owner names it (Settings, Assistant; also its model: Sonnet 5.6 or Opus 5.6). `engine\lead.py`:
  its instructions, its nine tools, its lines. A chat like the others (`chat.py`); its tools are in `tools.py`, only for `EDITOR_WHO=Lead`.
- On the PC a panel beside the projects (`preview\lead.ts`), on the phone the second button: one talk, kept in `lead\chat.json` in the app's memory.
- Lines about what happened (started, waits, asks, stopped, ready) are read from the runs, no model. A note leaves "Told the ...: his words".
- **What it may not do stands in the code, not only in its instructions:** a yes needs his latest message, a word of yes in it and the name of
  the thing; a note goes on word for word and reaches this video unless his own words say more; nothing starts without his words.
- Other code calls `app.lead.state()` and `app.lead.say(text, file, video)`; the phone door does. Routes: `GET /lead`, `POST /lead`, event `lead`.
- Checks: `python tools\test_lead.py` (66, free). One real talk of 13 messages: 77 credits (`research\phone\the assistant, first real talk.md`).
  The owner has not judged it.
- It never shows a program's own error: `human()` in `lead.py` makes one plain sentence of it, the raw words go to the log and stay in Activity's Details.

## The desktop's left bar (2026-12-23)
- Top to bottom: search (Ctrl+K), Lead (the assistant), Notifications (what waits for the owner, with its count), Projects (rows; import,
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

## Cheap workers inside one job (24 December, tests OUTSIDE the engine)
- The owner wants the work mainly on Haiku 5.5 with Sonnet 5.6 above it, Opus 5.6 at most as last judge; of Claude's models the app uses these three only (other suppliers may be added).
- Start with `research\workers by role\RESULTS 24 December.md` (ten lines and where everything is). About 300 runs, 8 kinds, a
  laboratory of 6,860 Haiku calls. What came of it inside the engine is the block and the shadow (above).
- What held: Haiku chooses, places, times, checks and FIXES nearly for free; it draws weakly from nothing and drops the point of a
  video while passing every check; a Sonnet manager was 50 to 87% of a group's money for little; "zero faults by code" never meant
  good (stills decide); code must work out every number; workers split by thing collide when they share space or time.
- `tools\role_run.py` calls a model with no tools and a short system text and writes tokens, dollars and seconds to a ledger
  (`research\workers by role\THE TOOL.md`). The skill `.claude\skills\role-workflow\SKILL.md` (version 12) says how to give one job to cheap workers.
- The owner's example of the level he wants: `..\premium-intro.mp4` (other people's video: never into this folder); taken apart in `example\ANALYSIS.md`.
- NOT proven: the owner has judged none of it; looks were judged by helpers on stills; only Opus (on stills) reviewed the one rendered video.

## Where things are
| Place | What |
|---|---|
| `Open the app.cmd` | starts the app (its address and key are then in `app.json` in its memory) |
| `engine\flow.py` | the rules of a run: steps, gates, notes, adjusting, sending back, breaking, going on |
| `engine\flow_skill.py` | a workflow in format 2 (`Projects\<Project>\workflow.flow`, signed; branches hold only what differs; history) |
| `engine\programs.py`, `safe.py` | the ONE way a tool starts a program (`programs.run`: Stop ends it with all it started); `safe.heavy`, the line for heavy jobs: at most three of different sorts side by side while memory stays under 80%, held while their owner lives, in the order of asking (`python engine\safe.py` says who works and who waits) |
| `engine\flow_work.py` | what an agent is told and how its answer is read; one model, a crew; the free stand-ins. A crew's shared texts stand in the system part. A one-answer call without tools may be the STRIPPED one (no thinking and effort low on Haiku, nothing cached unless three or more of a crew share a long system part, then one goes first): a crew member on Haiku by itself, else `answers_once` in the skill |
| `engine\flow_tools.py`, `voice.py`, `voice_pace.py` | the code tools: the analysis, the voice maker (character line, pace step), the cut, captions, music, the fit check |
| `engine\flow_app.py`, `app.py` | the server: the routes `/flow/...`, the events, the chats |
| `engine\places.py`, `workspace.py`, `footage.py`, `own_code.py` | the three places and every path; the workspace made ready, moved, renamed, trusted, its list; the footage, its cards and what was analysed; a project's own code |
| `engine\desk.py` | the places of the desktop's left bar: notifications (the phone's inbox, same code), activity with errors in human words (`WHY`), usage, search, the trash (the workspace's `Trash\`, things are only moved into it), a problem reported (one zip in the logs), a project as one file, the profile (`account()` is the seam for real accounts). Its routes: `engine\DESK ROUTES.md` |
| `engine\kinds\` | the orders of the agents of a kind (`minecraft\`, `talk\`) |
| `resources\` | the app's own store of music, sounds, pictures and kits, with their rights |
| `engine\phone_app.py` | the phone door: a second server, off until Settings turns it on; serves the chosen page of `phone\` (design H by default, `phone\h`, joined to the real runs) and the routes `/phone/...` (`phone\BACKEND.md`). After a change of the page: `python tools\phone_single.py` |
| `relay\`, `engine\phone_link.py` | the way to the phone page from outside, with notifications: off until Settings, Phone, Relay holds an address. Works in the checks on this PC; no real host, no real phone, no real notification yet (`relay\README.md`) |
| `engine\crew.py`, `crew_slots.py`, `workflow.py`, `skills.py` | the older engine, still used by the tools above; the old skill file `.skill` |
| `preview\` | the pages (TypeScript, compiled by the server): `app.ts` the frame and the addresses, `bar.ts` the left bar (marks, count, narrow), `list.ts` Projects, `lead.ts` the assistant (one element: its own place, or the panel at the right), `skill.ts`, `video.ts`, `graph.ts` the drawing, `settings.ts`; the player, the timeline strip and the chat are `player.ts`, `strip.ts`, `chat.ts` |
| `preview\place_*.ts` | the places of the bar, one file each: `place_lead`, `place_notifications`, `place_activity`, `place_usage`, `place_profile` (each exports `title()`, `open(given)` and, if it wants the engine's messages, `news(message)`; the types are in `place.ts`); `place_search.ts` is the search field. `place_start.ts` is the first run; `name.ts` the product's name |
| `tools\things for the checks\among us short\` | a small workflow of the checks' own (`tools\flow_build.py` builds it in a check's workspace only) |
| `engine\start.py`, `tools\change_app.py`, `engine\move_data.py` | what the starter calls (a finished change comes in first); how a chat changes the app; the data folder to another place |
| `design\` | the clickable mock the owner approved (`index.html`) and its pictures |
| `cache\short-log\REAL BUILD.md` | the brief of the build: the owner's words, the model, the messages between pages and engine |
| `for the builders/notes/` (`REPORT.md`, `WORKFLOW LOG.md`, `MODEL NOTES.md`, `NEXT MORNING.md`, `BACKEND HANDOVER.md`) | long history; read only the part you need |

## 28 December 2026: how Opus, Sonnet and Haiku talk to each other (`research\inside the app\who tells whom\REPORT.md`)
One piece of 25 seconds made again and again: by one Opus, by Opus over Sonnets, by Opus over Sonnet managers over Haikus. The owner has judged none of the films; nobody has seen them move or heard them.
- **The boxes**: `engine\flow_tools_piece.py` (the tools `piece_...`), `piece_team.py` (plan, questions, one Sonnet a layer, the checks, the reviewer, old against new), `piece_crew.py` (a manager writes jobs, Haikus build, code runs each; **no Sonnet ever writes a piece**, his word), `piece_work.py`, `bench_piece.py`; their texts: `engine\kinds\piece\`. The projects "Intro Piece ..." and "Load test" (out since midday, at the tag `before-the-workspace`). What such a project does differently stands in its resource "way" as lines (`way:`, `plan form:`, `managers:`, `takes:`, `same plan as:` ...).
- **The record** (`engine\record.py`): every call of any block goes to `record\<video>\` in the app's memory (the whole text it got, what it gave, credits, seconds), beside every check, review and the models' own reasons. `tools\logs.py` in the report's folder makes plain files of it.
- `engine\by_hand.py` lets a Claude chat answer the app's calls when Claude Code is not signed in; off while `by hand\OFF` exists in the app's memory.
- `flow_work.plain(..., cache=True)`: several workers share one long system text, paid once.
- `piece_load.py`: measures how much one Haiku can carry.

## The free checks (no model, nothing paid)
**`python tools\check_all.py`** runs all of them one after the other (about half an hour), one line each: passed, failed, skipped with the reason. A new `tools\test_*` is taken in by itself. The last line is ALL GREEN or NOT GREEN. It also says whether anything in the app's own folder
or in his workspace changed (also when he works in the app meanwhile). With a part of a name it runs only those: `python tools\check_all.py desk lead`.
Every check works in a folder of its own (Windows' temp folder) and deletes nothing outside it, so checks may run side by side. The older ones were counted on 23 December, those marked * on 25 December:
`test_flow.py` 320 (engine), `test_runs.py` 81* (which pieces of a crew a remark is for; a run broken off: Stop ends the programs, half-done edits are told and never laid twice, what was used is counted, finished crew pieces are kept; the lock for heavy work; one app for one folder of videos), `test_lead.py` 70 (assistant), `test_phone.py` 106 (phone door), `test_one_truth.py` 37 (one run through every state, all places agree), `test_words.py` 13 (one word for one thing on screen), `test_desk.py` 86* (the bar's routes, trash, report, a project as one file),
`test_relay.py` 60, `test_security.py` 66 (hostile requests; what is closed and what not: `for the builders/notes/BACKEND HANDOVER.md` 4.1), `test_money.py` 20 (dollars in his material stay, the app's costs are credits), `test_tools.py` 15 (three code tools really at work; what is left: `research\code read\TOOLS WITHOUT A CHECK.md`), `test_check_all.py` 19, `test_sound.py` 124, `crew_check.py`, `test_skills.py` 66, `test_flowpages.mjs` 303 (pages on a stand-in), `test_flowpages.mjs 8799 --count` 60
(build 2's pages on the real engine; its ceiling part depends on timing and has failed with nothing wrong: "nothing to click: Go without", run it again), `test_phone_page.mjs` 61, `test_away_page.mjs` 37 (through the relay), `test_settings_page.mjs` 30,
`test_place_activity.mjs` 32, `test_place_notifications.mjs` 37, `test_place_profile.mjs` 33, `test_place_projects.mjs` 43 (rows), `test_place_first_video.mjs` 19 (a new PC, first screen to finished run).
- **New on 28 December**: `test_workspace.py` 61 (the three places, a project complete by itself, the page Files: renamed, moved, missing, cleared; a recording analysed once, three videos at once, a rename, a move to another PC, a project's own code, nothing written into the app).
- **New for the one app**: `test_one_app.py` 25 (a chat changes the app while it is open; the data folder moves; a minute and a half).
- **New for the page that makes a workflow**: `test_reference.py` 31 (what becomes of a finished video: no copy stays, known again, broken off, cleared, brought over from before), `test_seats.py` 110 (seats, lines, drawing, voice instruction, Assignments, change and log, the growing preview, both reviewers, the kit, the film, the Finder; with stand-in models, really filmed; a minute and a half), `test_layered.py` 31 (the way before), `test_apart_page.mjs` 46 (the page from the drop to the opened agent, Files, clearing in Settings).
- **New on 25 December**, run one by one: `test_short.py` 51 (Minecraft shorts), `test_bench_talk.py` 18, `test_bench_split.py` 14, `test_grow.py` 69 (store, shadow, switch), `test_block.py` 64, `test_block_design.py` 79,
  `test_build_from_reference.py` 24, `test_build_add_agent.py` 36, `test_watch_reference.py` 18, `test_supplier.py` 34 (GPT), `test_studio.py` 30, `test_resources.py` 70, `test_bench.py` 20.
  At 20:20 two of them were red while other leads were changing the workbench: `test_bench.py` breaks off, `test_bench_split.py` 13 of 14. `test_sound.py` 123 of 124: `test_bench_talk.py` makes a sine tone for its test film, which the rules forbid. A whole `check_all.py` was NOT run on this day.
- A project from a file does not run until the owner presses Trust. A new file of tools that runs what an agent wrote says `RUNS_CODE = True`, so the question tells him.
- Skipped on the second PC: `test_flowpages.mjs 8798 --engine` and parts of `test_flow` and `test_skills` (they need real voice takes and `example\i_solved_it`).
- A new check: set `APP_NOTE` to a file in its own folder BEFORE anything of `engine\` is imported; the rest follows from it. The app refuses to start otherwise.
- `run_in_app*.py` in `research\` are no checks but paid runs from before 28 December: `PROJECTS_HOME` and `SKILLS_HOME` do not exist any more (one name now: `WORKSPACE`).

**The seconds of the words are repaired (24 December, `engine\measure.py`)**: numbers are heard as words and matched, a word after a pause begins where the sound begins, and a word whose second was shared out carries `estimated` (not heard at all: also `guessed`). Check: `python tools\test_measure.py` (what the listener heard is kept in `tools\test_measure_heard.json`). 

**Which pieces of a crew work again (24 December)**: a reviewer's remark on a crew's work carries the field `pieces` (names like "Shot 3", or "all"); its words decide nothing. A wrong or missing field is asked for once; still missing, nobody works again and the video's talk says so. The owner's note takes the same field (`pieces`, route `video/note`, the assistant's tool `note`); without it his words are read as before, else all get it.

## Build 2 (branch `build-2`, 2026-12-23)
An agent working at two moments, asking back (an agent, or the owner), a question with choices and a guess, not now,
expected credits with a warning and a ceiling, what switches itself off, the learner with its proposals, a note with its
reach. Repairs after the first real runs: `research\three kinds\ENGINE REPAIRS.md`. Pages on the stand-in and joined to the real engine: see the free checks above. `--engine` (the Among Us walk on the real engine) needs real voice takes in `cache\voices`
and `example\i_solved_it`, which lie only on the first PC (`D:\Claude\App`); on the second PC the app lies in
`Documents\Claude\App` and those two checks skip.

## Rules here
- Do only what the owner asked. No explanations, tips or notes by Claude on a page.
- Nobody makes anything that is heard (no synthesized sound, voice or music, not even for a test). Voices come only from
  the voice service, through the app's code. Nobody opens, prints or copies the voice key file.
- `D:\Claude\Among us (2)` is read only.
- Heavy jobs (renders, stills, speech-to-text) go through the engine's line (`python engine\safe.py` shows it). Memory and graphics memory stay under 80%,
  the processor too: ffmpeg `-threads 6`. The fine cut-out model takes 14 GB on the card: only on the processor, or alone.
- Other people's video, sound and stills lie only in `D:\App data\` (a project's `Materials\`, `References\`, `Memory\taken apart\`, `Old things\`), never in this folder, in git, in a skill or a report.
- **Git: commit, but NEVER push to GitHub unless he tells you to in that moment** (his word, 28 December 2026, night; the older line that allowed it is gone). Stop only programs you started. **The repository on GitHub is PUBLIC** (seen 28 December).
- Never say the sound is good: measure it, and listen by transcript.
