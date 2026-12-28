# The app, its memory, the workspace (28 December 2026)
For another Claude chat to read. The owner's order in his own words stands at the end. **[mine]** = decided by Claude, not by him.

## In short
- The app writes nothing into its own folder any more. Everything of his lies in one folder, the workspace. Settings, logs and caches lie in a third place.
- He uses a copy of the app that nobody changes. Chats build in `D:\App`, with a test workspace of their own.
- A project is one folder with its workflow and all its videos. Several videos of it run at once. A footage lies there once and is analysed once.
- All old workflows and projects are out of the app. They are in git at the tag `before-the-workspace`.
- One small real run with Haiku went through the new places. **No real workflow has been built or run in them yet, and he has not seen any of it.**

## What lies where
| | The copy he uses | Where chats build |
|---|---|---|
| The app | `D:\Video app\versions\<date n>\`, opened by `D:\Video app\Open the app.cmd` | `D:\App` (branch `main`) |
| Its memory | `C:\Users\<name>\.video-app\app\` | `C:\Users\<name>\.video-app\building\` |
| Workspace | he chooses it at the first start; proposed is `D:\Video workspace` | `D:\App test workspace` |

Both share `C:\Users\<name>\.video-app\shared\`: the one line for heavy work and this PC's key.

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
**A new PC:** install the app, sign in, copy the workspace over, choose it. The app asks once whether its projects are trusted, and puts every path right.

## What was decided and why [mine]
1. **The memory lies in `<home>\.video-app`, not in AppData.** Folders that a program started from the Claude app makes in AppData are seen by that app only.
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
- `D:\App\cache` and `D:\App\logs` hold a few files of the old window that is still open. After it is closed both can be deleted.

## The checks
**Green:** 34 cases of the new `test_workspace.py`, and every older check that can run on this PC. The large ones: flow 311, pages on the stand-in 380, pages joined to the engine 100, phone 106, phone page 61, assistant 70, places of the bar 86, security 65, projects 43.
**Red, and red before for the same reason:** `test_away_page.mjs`, one case of 37 (the words "Connected since" for the relay; the way through the relay works).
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
- **A real second PC.** The move was played on this one: another folder, another key, the paths put right, the one question.
- Real sign-in, the voice service, a real phone.
- A real workflow with footage, voice and a film. The real run was three steps long: Haiku chose a footage from the list, code fetched it, Haiku wrote a line; two videos at once.
- Two copies working hard at the same time. They were open side by side, and they share the line for heavy work.

## For the owner to know
**The repository on GitHub (`phamhieuanhminh2k7/App`) is public**, with the notes about him in it.

## His order (28 December 2026)
Three places apart (app, memory, workspace); the workspace holds Projects, Materials, Footage (one folder for all, named, with a card and analysis files, never analysed twice) and "something small to find things by, so a cheap model reads one list and opens only what it needs"; one project, many videos, a test is another video; the list "the plain view in rows, like folders"; delete every old workflow after saving; a copy "that I use and that does not change under me". Not now: versions and branches of a workflow, the marketplace, plans, accounts. "I want something that works first."
