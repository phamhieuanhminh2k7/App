# Where things lie: one app, one data folder (28 December 2026, night)
For another Claude chat to read. His orders in his own words stand at the end. **[mine]** = decided by Claude, not by him. (Until that evening there were two copies of the app, one to build and one with versions. He worked in the wrong one all afternoon and had it taken out.)

## In short
- **There is ONE app, `D:\App`.** He opens it with `D:\App\Open the app.cmd` and uses it.
- **All data lies in ONE folder, `D:\App data`.** The app writes nothing into its own folder. One day a database on a server takes the place of the data folder.
- **A chat never works in `D:\App`.** It makes a temporary copy, works and checks there, brings the finished change in, and the copy is gone.

## What lies where
```
D:\App                     the app (git, branch main)
D:\App data\
   Workspace\              Projects\  Trash\
   Memory\                 settings, his talks with Claude in the app, logs, caches, the key
   References\             finished videos that belong to no project yet
   Old things\             the archive of 28 December 2026, the first trial film, a test
   Trying out\             the temporary copies of chats, each with data of its own
```
The workspace inside:
```
Projects\<Project>\   workflow.flow   Earlier workflows\   Code\   Materials\   Shelf\   What is here.md
                      Reference videos\<title>\   the video, and what was found in it
                      Footage\Raw\   Footage\Analysis\<name>\card.json, <what>\
                      Videos\<video>\   Given\   Made\   Finished\
```

## How a chat changes the app
```
python tools/change_app.py new <name>       a copy in D:\App data\Trying out\<name>, with data of its own
   (work, run the checks, commit: all in the copy)
python tools/change_app.py finish <name>    brings it in and removes the copy
```
- `finish` lays the change on the newest state, starts the copy once to see that it answers, and refuses what is not committed or does not start.
- **Is the app closed, the change is in at once. Is it open, nothing in `D:\App` moves**: the change waits as the git branch `ready` and comes in when he opens the app the next time (`engine/start.py`, which the starter calls). Whole or not at all; what happened stands in `Memory\logs\changes of the app.txt`.
- Nothing is pushed to GitHub unless he says so.
- Two chats at once: the second change is laid on the first.
- Notes that the app does not read (`CLAUDE.md`, `for the builders\`, reports) may be written in `D:\App` directly; commit them at once.

## The data folder in Settings
Settings, General, "Your data": where it lies, **Open**, **Move...** (`engine/move_data.py`). While it moves the app stays open and does nothing else. Every file is copied and read back (on the same disk it gets a second name instead), then the app opens again from the new place, in the same window, puts its paths right and removes the old folder: only what is there in the new one. If something goes wrong before that, everything stays where it was.
**A new PC:** close the app, copy `D:\App` and `D:\App data` (any disk, side by side), open the app. It puts its paths right and asks for no trust, because the key came along. Not part of it: Python, ffmpeg, Node, Claude Code (`NEW PC SETUP 28 December.md`), the sign-in, the voice key file.

## What was decided and why [mine]
- **The name stays "App data"**, his own proposal: it stands right beside "App".
- **The data folder lies beside the app without any setting.** Only when he moved it, one small file in his user folder (`.video-app.json`) says where: inside the app it would break the rule, inside the data nobody could find it.
- **Is the moved folder not there** (a disk not connected), the app says so and does not begin an empty one.
- **The workspace can no longer be chosen by itself**, it is a part of the data folder. (Test copies still are told one.)
- **The versions, `give_version.py` and "(building)" are out.** What stayed of them: the one start before a change comes in. A chat's copy says "(a chat's copy)" in its window, so nobody takes it for the app.
- The data cannot be moved while a chat's copy lies in it.
- **The memory** remembers where it lay (`memory.json`); lies it elsewhere at a start, every path in it is written anew, once (`workspace.moved`). The key lies in the memory; the copies of chats use the same key and the same line for heavy work.
- **A talk with Claude goes on after a move.** Claude Code keeps its own record of a talk in the user folder, by folder: the app lays it where it is looked for (`memory.bring`; tried with two real Haiku calls). On a new PC that record is missing: the talk starts anew and is told what was said (not tried with a real model).
- **The folder's name is the project's name.** He can see in Windows what is what. A rename moves the folder; it is refused while something in it works.
- **A recording is known by its size and parts of its content, not its name.** Given twice it lies in its project once (since 29 December each project has its own). On the same disk no second copy is made. Files that are no footage go to the video's `Given`.
- **Analysed once** holds for each footage and each set of instructions: other instructions look at it again and lie beside the old result. An agent's step says it with `"once": true`; a code tool with `analysis=True` (set so far: the ears of the talk cut).
- **An agent finds things by the list** (the give `workspace_list`), writes names, and code fetches exactly those (`workspace_take`). It never reads the whole workspace.
- **A project may carry its own code** in `Code\`. It runs only while the project is trusted, and the question names it.
- **A finished film goes to the video's `Finished`.** The setting "Finished videos" is gone; one export can still go elsewhere.
- **The Projects page is rows only**, that open in place. The picture cards and the switch between the two are out. Nothing else on the project pages was touched: he wants to see before anything large is built there.
- The checks have a small workflow of their own: `tools\things for the checks\`.

## How the old places were brought together (28 December, night) [mine]
| From | To (in `D:\App data`) |
|---|---|
| `App memory` (the app he worked in) | `Memory` |
| `Video app\Memory` (only opened once) | its key and its 5 lines of the log: into `Memory`; the rest the app makes by itself |
| `App test workspace\Projects\Nice animation`, with its video | `Workspace\Projects\Nice animation` |
| the trash of both workspaces | `Workspace\Trash` |
| `App test workspace\Trial of 28 December` | `Old things\Trial film, 28 December 2026` |
| a test of Claude's (one footage, one project from the trash) | `Old things\Test of the places, 28 December 2026` |
| `Video app\References`, `Good videos\intro.mp4` | `References` |
| `App old, 28 December 2026`, and `cache`, `logs` that were left in `D:\App` | `Old things\28 December 2026` |

Everything was moved by a rename on the same disk and compared after (name and size, for all but the archive of 27,630 files also the content). Then the paths inside were put right (5 files) and the app was opened once from there: the project, its talk, the video taken apart and Video 1 are there. The five versions in `Video app\App` were deleted: each is a commit on `main` (1b03a746, 9353d1ff, b4056254, f7724660, c7f0fdac). The old folders were removed when empty; `Among us games` had been empty all along.

## What was deleted
- From the app: the whole folder `skills\` (27 workflows and what belonged to them, 1,451 files). Saved first: commit `088952ac`, tag `before-the-workspace`, both on GitHub. One of them, "Among us", was made by the owner himself that morning at 08:31; it was empty.
- Not deleted but moved, because it was never in git: `D:\App data\Old things\28 December 2026` (3.7 GB): the 17 test videos, the films and records of the night of 28 December, the logs. `What this is.txt` in it says so. It can go when he says so.
- Nothing of the engine. The list he asked for: `CODE OF THE OLD WORKFLOWS.md` beside this file.

## What is not done
- Tools of older kinds of video still read their code out of `research\` (`APP STILL READS FROM RESEARCH.md`).
- Only one code tool is marked as "once for each footage". Whoever builds the next workflow marks its looking steps.
- The app has no button for `"once"`, for a card's text or for the materials: a chat sets them.
- `test-domain` and `minecraft-shorts-domain` (skills for chats) got the new places at their head; the rest of their text is from before.

## The checks
**For the one app and the one data folder:** `test_one_app.py` 25 (new, about a minute and a half): the app is opened as he opens it, a chat changes it meanwhile in a copy, the change waits and comes in at the next opening, a copy that does not start is refused, the data folder is moved while the app is open, the disk with the data is missing. The rest: `test_flowpages.mjs` 303 and `--count` 60, `test_flow.py` 311, runs 81, phone 106, desk 86, block 64, block_design 79, resources 70, lead 70, grow 69, skills 66, security 66, relay 60, phone page 61, projects 43, away 37, one truth 37, notifications 37, workspace 34, supplier 34, profile 33, activity 32, layered 31, settings 30, build_from_reference 24, apart 23, first video 20, bench 20, money 20, check_all 19, bench_split 14, words 13, measure 10, sound 113. Not run: `test_short.py`, `test_tools.py` and the others in the table below that cannot run on this PC.

**From the morning:**
**Green:** 34 cases of the new `test_workspace.py`, and every older check that can run on this PC. The large ones: flow 311, pages on the stand-in 380, pages joined to the engine 100, phone 106, phone page 61, assistant 70, places of the bar 86, security 65, projects 43.
`test_away_page.mjs` was red in one case then; repaired the same day (37).
**No longer run, or never did on this PC:**
| Check | Why |
|---|---|
| `test_short.py` | needs the game's letters |
| `test_tools.py`, `test_flowpages.mjs --engine` | need real voice takes of the first PC |
| `test_check.py`, `test_changes.py`, `test_engine.py`, `test_cutouts.py` | need the example video of the first PC |
| `test_preview.mjs` | needs an open app with a video in it |
| `tools\stress_*.py` | built on the old folder `skills\` |

`check_all.py` was not run as one piece; its checks were run one by one, side by side.

Two faults were found on the way and repaired: tools broke when the app and the workspace lie on two different drives; and the app's own folder could be taken as a workspace when none was chosen yet.

## What could not be checked
- **A real second PC.** The move was played on this one: the whole folder in another place, and a workspace alone with another key.
- Real sign-in, the voice service, a real phone.
- A real workflow with footage, voice and a film. The real run was three steps long: Haiku chose a footage from the list, code fetched it, Haiku wrote a line; two videos at once.
- Two copies working hard at the same time. They were open side by side, and they share the line for heavy work.

## For the owner to know
**The repository on GitHub (`phamhieuanhminh2k7/App`) is public**, with the notes about him in it.

## His orders (28 December 2026)
Night: "There is one app, D:\App. I open it and use it. All I ever wanted is to keep using the app while a chat changes it ... Nothing half done may reach the app I have open." "ALL data in ONE folder ... I want exactly two things on D: for this: the app, and one data folder ... Keep the data folder cleanly apart from the app, because one day it will be replaced by a database on a server."
Evening: "everything that belongs to my video app to lie in ONE folder, so it is easy to manage ... They stay apart from each other inside it, as they are now ... Only the place changes. Moving to a new PC should then be: copy this one folder."
Morning: Three places apart (app, memory, workspace); the workspace holds Projects, Materials, Footage (one folder for all, named, with a card and analysis files, never analysed twice) and "something small to find things by, so a cheap model reads one list and opens only what it needs"; one project, many videos, a test is another video; the list "the plain view in rows, like folders"; delete every old workflow after saving; a copy "that I use and that does not change under me". Not now: versions and branches of a workflow, the marketplace, plans, accounts. "I want something that works first."
