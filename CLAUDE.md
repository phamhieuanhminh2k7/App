# The video app (`D:\App`)

Read this instead of reading the app. Keep it current: when you change something it describes, change the line here in the
same piece of work, and move the date. Last brought up to date: 2027-01-02, evening (THE CHEAP WAR VIDEO: an agent's program does its whole work and asks a model one short question; the studio finds its cameras by itself; self updating is off. Before: several videos at once, agents begin from the plan; four war shorts of the studio. Before: THE FILM STUDIO: the app's own 3D program for war shorts, in place of the game. Before: the work in 81 parts, on paper; agents and chats can ask GPT-6.3 Astra; a second voice model; one skill builds every workflow; every agent writes its own part of its skill after each video; every agent runs one time. Before: THE SIMPLE VERSION: a project begins as a blank page with a chat; everything is built by talking to it; every agent has all its tools;
nobody draws, what a video needs is searched online and downloaded; the final reviewer's seat rests until GPT Astra is there; the voice key lies in the app's memory). Lines about days before that tell of the app as it was then: a path in them that begins with `skills\`, `projects\` or `cache\` is an OLD one (see "Where things lie").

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
| `Studio\` | what the film studio films with: `packs\minecraft` (block pictures out of his own game), `motion` (recorded movements), `wardrobe` (soldiers of 37 armies), `more`. Never in git, never in a report: most of it is other people's |
| `Trying out\` | what chats need for a while: their copies of the app, their tests |

**NEVER CHANGE THE APP IN `D:\App`: he may have it open.** `engine/`, `preview/`, `phone/`, `tools/`, `resources/`, `crew/`, `format/`, `.claude/` are changed only like this:
1. `python tools/change_app.py new <name>`: a copy in `D:\App data\Trying out\<name>`, with a workspace and memory of its own (an app started there says "(a chat's copy)"; start it with `python engine/app.py --no-open`).
2. Work, run the checks and commit in the copy.
3. `python tools/change_app.py finish <name>`: brought in whole, or refused with the reason; the copy and its data are removed. Is his app open, the change waits and comes in the next time he opens it (`engine/start.py`): tell him so. Do not push (see the rules).
- Notes the app does not read (this file, `for the builders/`, reports) may be written here directly; commit them at once.
- **One window**: a start while the app is open brings its window to the front (`front`, `show` in `engine/app.py`), a new one opens only when it was closed.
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
- **The limit for a project's materials** (his word, 29 December 2026): his own files and the Finder's finds together; recordings and videos do not count. Set on the page Files, beside "Materials"; "The default for other projects" there, or Settings, General: it holds for every project with no limit of its own (`materials_mb`). Nothing goes over it: a file is refused with the numbers, the Finder asks whether it may be raised. `project_files.limit`, `fits`: **whoever writes a new way into `Materials\` asks `fits` first** (a project that is imported comes in whole). Agents download without asking (29 December 2026, night).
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
  the new version waits for approval; the agents after it adjust without redoing. In workflows of before a reviewer may send work back by itself,
  also after his yes (twice at most); what he had approved after a note and that changes then waits for his yes again.
- Nothing asks before it spends credits. Money on screen is credits (1000 = 1 dollar).

## THE STRUCTURE OF EVERY WORKFLOW (his words; never reworded, shortened or "simplified" by anybody)
- Each agent with assigned work gives two things: its change of the video and its change log. The change is for the video and for me. The change log is for the other agents.
- Agents work together only through the Assignments and the change logs. An agent that depends on another reads its change log, never its change.
- The Allocator starts all the work. Its result is one box, "Assignments". Every agent links to it and reads its own part.
- The final reviewer is outside of the workflow.
- It stands ONCE in the app: `engine/kinds/structure.md`. The chat that builds workflows gets it from there word for word; `tools/test_structure.py` holds his words against it. Never write it anew in another text, never adapt that check. If something seems to collide with it, ask him before you build.
- **The app refuses a workflow that breaks it**, whoever built it (`engine/structure.py` `wrong`): when it is made or changed (`flow_skill.apply`, `new`) and when a video is started (`flow.py start`). It says which line is wrong.
- **Code puts the video together** (`engine/together.py`, a hidden step the app adds by itself), so no agent needs another agent's video. An agent gives its change as lines `piece: <file> | from | to | x | y | w` and `sound: <file> | from | db`; the Assignments may hold the same lines for what lies under everything (the cut recording). The voice is laid by itself. A given film that the Assignments lay under everything only in words is asked for once more as lines (`hands.bare`). Who reads another's log lies on top of it; of agents working side by side the see-through pieces lie over the whole pictures; what the Assignments lay is not laid again when an agent names it once more. After each agent he sees the video as it stands with its change. A recording under everything keeps its 24 or 25 pictures a second and, when it is the only sound, its own loudness.
- **EVERY AGENT RUNS ONE TIME for a video** (his word, 30 December 2026: "If it makes a mistake, the problem belongs to the prompt, the Allocator or something else"). No reviewer sends work back: the workflow reviewer only tells (`finds: "tell_me"`); `structure.whole` turns `send_back` of agents with all their tools into it. His own notes still reach the agent. What broke off technically goes on, and a missing `file:` line is asked for once.
- **The box "Update"** stands at the end, connected to nothing (`structure.UPDATE`; in a run the step `update.0`): see "Agents build their own skills".
- **What hangs is ended by the app** (`engine/hangs.py`): nothing an agent starts waits for input; a program that does nothing at all for 3 minutes while the agent waits for it is ended (number 124, `ended by the app.txt` in its folder); a model silent for 15 minutes is begun again and goes on in its talk. Checks: `test_hangs.py`, with programs that really hang.
- An agent's workshop belongs to one video at a time: the same agent of a second video waits (`hands.alone`). **Only an agent with `side_by_side` works on several videos at once** (1 January 2027, his word "Dont do them one by one"): its workshop holds programs and notes only, never a game that runs; it changes no file there while it works; while it brings its skill up to date it is alone.
- **An agent begins from the plan** (`later` on the agent: of what it reads, what it need not wait for; `flow.coming`, `has_come`): sounds and words begin with the Assignments beside the film, and fit their work to the film's log in the same talk when it is there. The chat sets both; the agent's card shows them.

## Agents build their own skills (his word, 30 December 2026; `for the builders/notes/REPORT 10, AGENTS BUILD THEIR OWN SKILLS.md`)
- **OFF FOR NOW** (his word, 2 January 2027: "Remove the self updating function temporarily"): nothing is updated after a video, the box Update and the page say "Off for now". `OFF` in `engine\own_skill.py`; the environment `SKILLS_UPDATE=on` turns it on (the checks do).
- **A program can be the whole agent** (2 January 2027; `for the builders/notes/REPORT 13, THE CHEAP WAR VIDEO.md`): `work.py` does everything with code and asks a model one short question without tools where something must be judged or written (`ask_model` in `engine\hand_tools.py`, `engine\small.py`: Haiku, Sonnet or Opus; the step pays). It ends with 3 when it broke: the step stops with its words and the expensive agent is NOT called in its place; "go on" tries again, answers it paid for are kept. 1 still calls the agent. The programs of the war shorts: `Code\onepass\` in the project. "Again" runs such a program too and lets it ask anew, when its text knows `ANEW` (the eight of the war shorts do). The first video on this way: Stamford Bridge 1066, stopped by his cap of one hour before the last step; its way costs 1.28 dollars, spent were 2.94. Not built in there: "voices later".
- **Nobody writes a workflow or an agent's skill by hand any more, no builder either.** The chat of the project builds, with ONE skill: `engine\kinds\hands\building a workflow.md` (button "How it builds" above the chat). To change how workflows are built, change that text; to change a workflow, tell its chat.
- It takes **Sonnet for every agent**; Opus only when his own words for that agent are given with it (`his_words`, checked against the talk by `project_chat.says`). `{"op": "anew"}` builds from scratch: the old workflow with its workshops goes among the earlier ones (`flow_maker.anew`, `bring_back`).
- **A skill has two parts** (`two_parts` on the agent): HIS (instructions and rules: what the work is, what he wants), closed to the agent; ITS OWN (`Code\<agent>\skill.json`, at most 10,000 letters, every version kept), which it writes whole after each video. `engine\own_skill.py`; texts: `kinds\hands\update.md`, `update first.md`.
- **After the end of a video** (and after a note of his) each agent that worked is asked by itself, in a NEW talk, with its steps, seconds and credits counted by code out of its old talk (`own_skill.did`). An older skill in one piece is parted once: his sentences stay word for word, code compares them; version 0 is the skill as it was.
- **What was the same in two videos becomes one program**, `Code\<agent>\work.py`: code runs it first (`own_skill.ran`); ends it with 0, no model is called; with 1, the agent is called with its words. It is taken only when it ran after its last change.
- On the page: the agent's card has both parts, "What changed" after each video, Read, Go back to this; the box Update lists all agents and has "Update now". Routes: `skill/own`, `skill/update`, `building`.
- Check: `python tools\test_own_skill.py` (43).

## 29 December 2026, night: THE SIMPLE VERSION (his words: "simple, makes a video and runs smoothly"; `for the builders/notes/REPORT 7, THE SIMPLE VERSION.md`)
- **The videos of 31 December and 1 January** (one finance short, two war shorts, a 12:48 remake in Minecraft; what is wrong in each): `for the builders/notes/REPORT 11, THE VIDEOS OF 31 DECEMBER.md`. Projects: `Finance shorts`, `War shorts`, `Minecraft remakes`.
- **The work in parts** (1 January 2027, written down only, nothing built, no test run): the way from the idea to the finished video in 81 parts, each with skill, agent and test: `for the builders/notes/REPORT 12, THE WORK IN PARTS.md`. Its tests need `D:\App data\Trying out\cheaper data`: do not clear that folder.

**Where something would make the app more complicated, choose the simpler way.** Haiku only for the short questions of the war shorts (his word, 2 January 2027), no stage where one Opus does the whole job, nobody edits agents or resources by hand: the drawing is to look at.
- **A project begins as a blank page, the chat at its side** (`preview\skill.ts`). He sends it several files and videos at once and says what to learn from which, and what to do first; the chat builds the workflow. Nothing of a video being analysed is shown any more.
- **The chat** is `engine\project_chat.py` (Opus, high), its text `engine\kinds\hands\chat.md`: a whole Claude Code with all its tools, in a folder of its own in the app's memory (`flow chats\<project>\main\_skill\desk`). What he sends lies beside it (`given\`): no part of the project, not in its size, not exported, kept. The agents may watch it too (`hands.told`). It builds with `skill_ops` (code lays the drawing out, `hands.laid`), and can make, start, read and correct videos (`video`). Nobody asks for permission in between: what is not allowed is refused by code.
- **An agent has all its tools** (`hands: true` in the workflow; every agent the chat makes). `engine\hands.py`, its frame `kinds\hands\agent.md`: a whole Claude Code that runs programs, writes files, searches, downloads.
  - Its folder for a video: `<video>\Work\<agent>\`. Its workshop for all videos of the project: `Code\<agent>\`, with its own part of its skill and its program (above; `what I learned.md` only until its skill has two parts). They go along with an export (`hands.packed`).
  - What it gives as a file stands in a line `file: <path>`; code checks it and copies it into `Made\`.
  - Its talk is kept (`run.d["talks"]`): broken off, corrected or asked again it goes on in the same talk. At the usage limit it goes on by itself when the plan is free again (`flow.limit_over`). The warnings and the ceiling of credits do not hold for it.
  - Stop ends it with everything it started (a Windows job object, `hands.tied`). It may not change this app and not open the key.
- **Helpers on another model** (30 December 2026, his word): an agent with all its tools may name `helpers` (`sonnet` or `opus`, never Haiku; the chat sets it): the agent stays ONE box, its helpers (the tool Agent) work on that model, it looks at every piece and makes what they cannot. Their skill: `skill for helpers.md` in its workshop, written by the agent; its record of who made what: `helpers.md` in its folder for the video (forgotten, code asks once). **The test: not cheaper** (one Minecraft pig: Opus alone 16,379 credits, with Sonnet helpers 23,302, Sonnet alone 17,827; half of the cost is an agent reading its own long talk again; `for the builders/notes/REPORT 9, A CHEAPER ANIMATOR.md`). The page shows the helpers' model and what each model cost (`hands.helping`, `env`, `kinds\hands\helpers*.md`).
- **The app's own tools for both** (`engine\hand_tools.py`): `search_online` (clip, sticker, meme, photo, map, icon, sound, music; numbered), `download` (into the project's `Materials\Found\`, written anew, noted in `sources.json`; a list in one call loads side by side, what hangs on YouTube is given up after a minute at the latest, music after three; no question before it, only his limit for the materials holds), `voice` (the only way to a voice; the seconds of the words only with `words: true`, listening takes a minute; `model`: Gemini 3.8 Flash or Flash Lite, each with a daily limit of its own), `watch_video`, `compare_videos`, `ask_astra`. Each call is a process of its own: in the process that waits for orders on its stdin, a second thread that loads numpy stands still for ever (Windows).
- **Astra** (his word, 31 December 2026; `engine\astra.py`): GPT-6.3 Astra through Codex, on his ChatGPT plan, really sees a video and hears its sound. An agent or a project's chat asks it (`ask_astra`: a question, files, a stretch) when it is not sure and it needs eyes or ears. **It decides nothing and has no place in a workflow.** What was asked and answered stands in the video's talk (or the project's chat) under "Astra", and in `asked Astra.jsonl` in the agent's folder.
- **NOBODY DRAWS**: no picture, figure, map, icon or sticker is made by an agent, not with code either; it is searched and downloaded each time, and nothing is deleted for now. Except where he gives an agent the making as its work (the Minecraft animator writes everything itself, also the mod).
- **Learning from a video** (`engine\eyes.py`): cuts, words, sound; stills up to every 0.1 s; the camera measured from picture to picture (sideways, up, zoom, roll, how it speeds up and slows down, whether it travels). On movements that are known it is right to about 2 percent. Layers that move differently confuse it: then stills decide. The way: measure each shot, make one again, compare, correct.
- **The final reviewer's seat rests** (`rests: true`, `wants: "GPT-6.3 Astra"`): it stands on the drawing, is never begun, and nobody takes its place.
- **"Among us"** has nine such agents since then: the knowledge of its skills stayed, the kit of drawn pieces and the Finder are out (the old workflow: Files, Earlier workflows). Assignments and script still wait for his yes. Side things lays headline, faces, music and sounds.
- **The voice key** lies in `D:\App data\Memory\google_voice_key.txt` (`voice.DEFAULT_KEY_FILE`).
- **YouTube** refuses downloads from this PC ("confirm you're not a bot"): not gone around. He gives such videos as files.
- **The night of 30 December** (`for the builders/notes/REPORT 8, THE NIGHT OF 30 DECEMBER.md`): five videos made in the app, now in his workspace (`Minecraft shorts`: four, with the animator's mod and notes in `Code\animator`; `Among us`: "The Engineer's Case"). He has judged none yet; what is open stands in the report.
- **He wants to run Minecraft himself, as a user**: nothing about it is prepared from outside, the old Minecraft tools are not used, what goes wrong is noted and repaired afterwards.
- Checks: `test_structure.py` (41), `test_hangs.py` (11), `test_hands.py` (66), `test_own_skill.py` (43), `test_chat_page.mjs` (28).

### The way before: seats and a kit of drawn pieces (only workflows brought back from "Earlier workflows" run on it)
`engine\seats.py`, `kit.py`, `flow_tools_seats.py`, `finds.py` (the Finder), `kinds\seats\`, `flow_maker.py`, `take_apart.py`, `kinds\maker\`: a finished video was taken apart by watchers, one Opus filled seats, Sonnets drew a kit once, makers chose pieces, code laid and filmed them. Told whole in `for the builders/notes/` REPORT 2 to 6. The page and the routes for taking apart are gone; `eyes.py` still uses the measuring of `take_apart.py`.
- The structure of every workflow: see right below.
- `flow_maker.renew_all` still lets signed seat workflows follow `seats.py` at a start; it leaves workflows of the new kind alone.
- What was found in finished videos before is still in the memory (`taken apart\`); Settings shows it only while there is any.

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

## The film studio (1 January 2027, his order; `for the builders/notes/THE FILM STUDIO.md` for him, `THE FILM STUDIO, TECHNICAL.md` for you)
- **Minecraft is no longer used to make war shorts.** `studio/` is a 3D program of our own (Node, a hidden Chrome, plain JavaScript and WebGL2): one text, `film.txt`, gives the grey draft and the finished film. Agents pick people, movements, pairs of blow and answer, places, cameras; they write no code. The language on one page: `studio/GUIDE.md`.
- The tool `studio` for every agent with all its tools and for the chat (`engine\studio.py`, `filmed` in `engine\hand_tools.py`): guide, look, draft, film, still, check, log, names, people.
- **The light is our own shader** (his word: the look of the game's shader, own code, nothing copied out of the shader pack, pictures of the game only to compare). Moving lamps for single scenes: not yet; the door is `LIGHT` in `page\glsl.js` and the table in `page\light.js`.
- **The camera is found by code** (2 January 2027): `cam auto close of ANNA from se 50mm`, then `studio aim`: about a hundred places are tried and measured (face free, lit and whole; how much army is seen), one sun for the scene (`page\aim.js`). `check --all` tells every wrong line at once. Costs nothing, about 90 seconds a minute of film.
- Only what the camera sees is made. The block pictures lie outside (`Studio\packs`), to be exchanged later.
- A project's own people lie in `Code\characters\cast`; the studio reads every `cast` folder of a project.
- A video can be made again with the script (and the voice) of an older one: the chat's tool `video`, `keep`.
- **Voices later**: says the script "voices later", Voices plans the seconds only (silent file, a room for each line) and the film is made to them; the real voices are laid into the rooms afterwards, the pictures stay.
- **Looks and stills stand in the line for heavy work too** (`ROOM` in `engine\studio.py`; sorts `studio`, `look` in `engine\safe.py`): each hidden browser takes 3 to 4 GB. Three films at once filled the PC to 97 % on 1 January 2027.
- **The four war shorts of that night** (project `War shorts`): Agincourt once more with new voices (91 scenes), Thermopylae (85), Vienna (81), all three finished with real voices, Osowiec (70) still without; he has judged none yet; who must be named when they are posted: `for the builders/notes/THE WAR SHORTS, TEXTS FOR THE DESCRIPTIONS.md`; what they cost and what is open: `THE FILM STUDIO, TECHNICAL.md`, "The night of four films".
- Check: `python tools\test_film_studio.py` (25, with made-up pictures and people). Trials of a builder: never in his workspace.
- The game stays for videos about Minecraft itself; what follows is for those.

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
- **New for the page that makes a workflow**: `test_hands.py` 57 (agents with all their tools, the chat, the resting seat, the camera measured), `test_reference.py` 31 (the way before: what becomes of a finished video: no copy stays, known again, broken off, cleared, brought over from before), `test_seats.py` 110 (seats, lines, drawing, voice instruction, Assignments, change and log, the growing preview, both reviewers, the kit, the film, the Finder; with stand-in models, really filmed; a minute and a half), `test_layered.py` 31 (the way before), `test_chat_page.mjs` 19 (the blank page, several files, the drawing that comes, Files).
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
