# The app, its memory, the workspace, the references (28 December 2026; in ONE folder since the evening)
For another Claude chat to read. The owner's order in his own words stands at the end. **[mine]** = decided by Claude, not by him.

## In short
- **Everything that belongs to his app lies in ONE folder, `D:\Video app`**, and inside it four that stay apart: the app, its memory, his workspace, the references. To a new PC he copies this one folder.
- The app writes nothing into its own folder.
- He uses a copy of the app that nobody changes. Chats build in `D:\App`, with a test workspace of their own.
- A project is one folder with its workflow and all its videos. Several videos of it run at once. A footage lies there once and is analysed once.
- All old workflows and projects are out of the app. They are in git at the tag `before-the-workspace`.
- One small real run with Haiku went through the new places. **No real workflow has been built or run in them yet, and he has not seen any of it.**

## What lies where
| | The copy he uses | Where chats build |
|---|---|---|
| The app | `D:\Video app\App\versions\<date n>\`, opened by `D:\Video app\Open the app.cmd` | `D:\App` (branch `main`) |
| Its memory | `D:\Video app\Memory\` | `D:\App memory\` |
| Workspace | `D:\Video app\Workspace\` | `D:\App test workspace` |
| References | `D:\Video app\References\` | the same |

Both share `D:\Video app\Memory\shared\`: the one line for heavy work and the key.

The workspace:
```
Projects\<Project>\   workflow.flow   Code\   Materials\   Shelf\
                      Videos\<video>\   Given\   Made\   Finished\
Materials\            his own things, for every project
Footage\<name>\       the file   card.json   Analysis\<what>\
What is here.md       one line for each footage, material and project
Trash\
```

**A new version for him:** commit, then `python tools/give_version.py`. It starts the copy once before it counts; `--back` brings the version before. The newest five stay.
**A new PC:** close the app, copy `D:\Video app` over (any disk, any place), open `Open the app.cmd` in it. It puts its paths right at the first start and asks for no trust, because the key came along. What does not travel, because it is no part of the app: Python, ffmpeg, Node and Claude Code (`NEW PC SETUP 28 December.md`), the sign-in, the voice key file.
A workspace copied alone still works: the app asks once whether its projects are trusted.

## The move into one folder (28 December, evening) [mine, but the order]
1. **The name is `Video app`, not "App data".** He opens the app there already, so the starter keeps its place; "App data" would stand beside `D:\App` and sound like Windows' hidden `AppData`.
2. **The workspace in it is taken without a question.** In the settings he may still choose another.
3. **The memory remembers where it lay** (`memory.json`). Lies it elsewhere at a start, every path in it is written anew, once (`workspace.moved`).
4. **The key travels with the whole folder**, not with a workspace alone.
5. **A talk with Claude goes on after a move.** Claude Code keeps its record of a talk by folder: the app lays it where it is looked for (`memory.bring`; tried with two real Haiku calls). On a new PC that record is missing: the talk starts anew and is told what was said (not tried with a real model).
6. **The building memory lies in `D:\App memory`**, beside `D:\App` and its test workspace.
7. **Versions from before this move are kept but not opened any more** (`--back` passes them over): they would look for the old places. They fall away by themselves as new ones come; all are in git.
8. Python's cache lies in each memory, no longer in a shared place.

## What was decided and why [mine]
1. **The memory lies in no hidden folder** (until the evening it was `<home>\.video-app`), and never in AppData: folders that a program started from the Claude app makes there are seen by that app only.
2. **The steady copy is a plain folder for each version**, made out of git. No installer, no second branch. Simplest thing that works, and going back is one line.
3. **The building place takes its test workspace without asking**, so a chat can never land in his.
4. **The folder's name is the project's name.** He can see in Windows what is what. A rename moves the folder; it is refused while something in it works.
5. **A footage is known by its size and parts of its content, not its name.** Given twice it lies there once. On the same disk no second copy is made. Files that are no footage go to the video's `Given`.
6. **Analysed once** holds for each footage and each set of instructions: other instructions look at it again and lie beside the old result. An agent's step says it with `"once": true`; a code tool with `analysis=True` (set so far: the ears of the talk cut).
7. **An agent finds things by the list** (the give `workspace_list`), writes names, and code fetches exactly those (`workspace_take`). It never reads the whole workspace.
8. **A project may carry its own code** in `Code\`. It runs only while the project is trusted, and the question names it.
9. **A finished film goes to the video's `Finished`.** The setting "Finished videos" is gone; one export can still go elsewhere.
10. **The Projects page is rows only**, that open in place. The picture cards and the switch between the two are out. Nothing else on the project pages was touched: he wants to see before anything large is built there.
11. **The window of the building place says "(building)"**, so the two are not mixed up.
12. The checks have a small workflow of their own: `tools\things for the checks\`.

## What was deleted
- From the app: the whole folder `skills\` (27 workflows and what belonged to them, 1,451 files). Saved first: commit `088952ac`, tag `before-the-workspace`, both on GitHub. One of them, "Among us", was made by the owner himself that morning at 08:31; it was empty.
- Not deleted but moved, because it was never in git: `D:\App old, 28 December 2026` (3.7 GB): the 17 test videos, the films and records of the night of 28 December, the logs. `What this is.txt` in it says so. It can go when he says so.
- Nothing of the engine. The list he asked for: `CODE OF THE OLD WORKFLOWS.md` beside this file.

## What is not done
- Tools of older kinds of video still read their code out of `research\`; the copy carries just those folders along.
- Only one code tool is marked as "once for each footage". Whoever builds the next workflow marks its looking steps.
- The app has no button for `"once"`, for a card's text or for the materials: a chat sets them.
- `test-domain` and `minecraft-shorts-domain` (skills for chats) got the new places at their head; the rest of their text is from before.
- `D:\App\cache` and `D:\App\logs` hold a few files of an old window (in git's ignore list). Nothing uses them; they were left for him to decide.

## The checks
**After the move into one folder:** `test_one_folder.py` 11 (new), `test_workspace.py` 34, flow 311, runs 81, desk 86, lead 70, phone 106, skills 66, security 66, sound 113, layered 31, one truth 37, resources 70, relay 60, check_all 19, words 13, money 20; pages: first video 20, profile 33, settings 30, apart 23, projects 43, activity 32. Not run again: the long walks `test_flowpages.mjs`, `test_phone_page.mjs`, `test_away_page.mjs`, `test_place_notifications.mjs`, and the checks of the older kinds.
**Really moved and compared file by file:** the versions (7,983 files), the references (3), the building memory (629; 4 of them then had their paths put right). Both copies were opened once from their new places without a window. The hidden folder was removed after that.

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
Evening: "everything that belongs to my video app to lie in ONE folder, so it is easy to manage ... They stay apart from each other inside it, as they are now ... Only the place changes. Moving to a new PC should then be: copy this one folder."
Morning: Three places apart (app, memory, workspace); the workspace holds Projects, Materials, Footage (one folder for all, named, with a card and analysis files, never analysed twice) and "something small to find things by, so a cheap model reads one list and opens only what it needs"; one project, many videos, a test is another video; the list "the plain view in rows, like folders"; delete every old workflow after saving; a copy "that I use and that does not change under me". Not now: versions and branches of a workflow, the marketplace, plans, accounts. "I want something that works first."
