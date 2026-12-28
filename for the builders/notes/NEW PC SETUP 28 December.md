# Setting up the new PC (28 December 2026)

## Set up
| Thing | State |
|---|---|
| Python 3.13.17 | was already there, in `C:\Users\PC\tools\python313`, with every package of the list. A second copy installed by mistake was removed; one dead PATH entry (`...\Programs\Python\Launcher\`) stays, harmless |
| Git, Node 26.15.1, FFmpeg 9.1 full, Chrome, Edge, Claude Code | there |
| Whisper `medium.en` | there (`C:\Users\PC\.cache\huggingface`) |
| Branch | switched from `main` to `build-2` (the same commit) |
| `tools\trust_skill.py` | had already been run on this PC: all 11 project files are trusted |
| Speaker tools `raw-work\kit`, `raw-work\tools-env` | there; OpenCV and MediaPipe load from `kit\py` |
| The app | opened a window "Video app" on the Projects page (every project shows 0 videos: `projects\` was not copied); its server was then stopped, the window is left to close by hand |

## Not on this PC (the owner's to copy)
`D:\google_voice_key.txt`, `D:\premium-intro.mp4`, `projects\`, `C:\Users\PC\raw-work\bench\`.
The Minecraft film game (`mc-film`) is not built. The memory notes (section 1 of the moving file) were not copied: sections 2 and 7 do not ask for it.

## `python tools\check_all.py`, run once, whole (about 20 minutes): NOT GREEN
46 checks ran, 2337 cases passed, 6 failed, 15 skipped. Nothing was repaired.

| Check | What failed | Reason shown |
|---|---|---|
| `test_tools.py` | nothing ran (3 skipped), counted as failed | "no real voice take with timed words lies in cache/voices on this PC" |
| `test_pack.py` | nothing ran, counted as failed | "the kit's libraries (raw-work/kit) are not on this PC" (see below) |
| `test_bench.py` | 15 passed, then broke off | `ValueError: path is on mount 'C:', start on mount 'D:'` |
| `test_bench_talk.py` | 15 passed, then broke off | the same error |
| `test_short.py` | broke off at once | "the game's letters are not on this PC (the film game was never started here)" |
| `test_phone_page.mjs` | 3 of 30 | "a real picture as the cover flow: once more filmer.0 6 of 6 subagents did not get through: The PC went to sleep in the middle of the work."; "its two videos, one with a real picture and one drawn"; "broke off after ... the new version waits for his yes Error: nothing to touch: button.pic" |
| `test_away_page.mjs` | 3 of 14 | "a relay is set: connected, and since when"; "the projects, with a real picture flow: ... The PC went to sleep in the middle of the work."; "broke off after his yes from outside moves the run on Error: nothing to touch: button.pic" |
| real folders | 1 changed | `cache\claude.json` ("by a check, or by the app if it is open"; the app was not open) |

Looked at only as far as this:
- `test_pack.py`: the libraries ARE here. `research\raw to short\kit\core.py` line 5 looks in `C:/Users/Quan/raw-work/kit`, the old PC's user name (`RAW_KIT` names another place).
- "The PC went to sleep": Windows' log showed no sleep during the run. Cause not looked for.

Skipped whole (the reason: `example\i_solved_it` lies only on the first PC): `test_check.py`, `test_changes.py`, `test_engine.py`, `test_flowpages.mjs 8798 --engine`. Not run by design: `test_cutouts.py`, `test_preview.mjs`.

The checks also rewrote committed pictures in `design\desktop round\` and `phone\h\shots-live\`, `shots-away\`, and left some deleted. They were put back from git.

## The 11 files git shows as changed
In each, only the `"sig"` line differs. A project file is signed with the key of the PC that wrote it (`skills\.machine`, never in git); `tools\trust_skill.py` signed them again with this PC's key. Nothing inside the projects changed. Do not commit them: the old PC's signatures would be replaced by this PC's.
