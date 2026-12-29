# A reference video is looked at once and not kept (29 December 2026)

## What changed for you
- **The video you give stays where you have it.** The app never moves it, deletes it or puts it into a recycle bin.
- **No copy stays.** The window hands the app a copy, without saying where the file lies, so one copy is there while the app looks at it. It lies in the app's memory, never in the project, and is removed when the looking is done. Press Stop, and it goes too, unless less than the first part (cuts, words, writing) was read: then it waits for "Go on", for a day at most.
- **The project holds only the video's name**, beside the workflow and what the workflow needs.
- **What was found is kept in the app's memory**, about 11 MB for a video of three minutes (it was 131 MB with the film). It is known by the film's content: give the same film again, in any project and under any name, and nothing is analysed or paid a second time.
- **Clear it**: Settings, General, "Found in finished videos", Clear. The workflows stay. To make one anew after that you give the video again, and it is analysed again.
- **The page Files** shows no reference videos. Under Workflow it says "Made from: ..." by name, also for each earlier workflow.
- **The page of the video** (the timeline of what was found) is still there. The film can be played while it is looked at; afterwards the kept picture of each moment stands in its place and follows the line. It does not play any more, and there is no sound.

## Your project "Intro" (called "Among us" since about 10:00)
Its copy and `D:\App data\References\kudoREAL\20261206 The 500 IQ Checkmate...` are the same film: compared by content, not by name.
While this was built your app was open and was drawing the pieces of "Intro", for which it needs the pictures of the video. So nothing was taken away under it. **The copy goes by itself at the next start of the app**, which compares the two films once more before it does. Tried on a copy of "Intro": the project went from 134 MB to 3 MB, the workflow and its 12 agents are there, the film in References was not touched.

## Where every video lies now
| Video | Where |
|---|---|
| intro | `D:\App data\References\intro.mp4` |
| 17 November, The 500 IQ Illusion | `D:\App data\References\kudoREAL\` (put back this morning, before this work; same content as the one in the trash) |
| 6 December, The 500 IQ Checkmate | `D:\App data\References\kudoREAL\`; a copy in "Intro" until the next start |
| 24 December, The Most Disrespectful | `D:\App data\References\kudoREAL\` |
| copies of intro and of 17 November | in the app's trash, inside the thrown-away projects "Nice animation" and "Among us", and in the Windows recycle bin |

## Decided on the way
- Projects from before are brought to the new way at a start, and when one comes back out of the trash. A copy is only removed when the very same film lies in `References`. If it lies nowhere there, it is laid there first: no film can be lost.
- What was found is not given on with an exported project, nor is the name.
- The line "Draws the pieces" stood on the page for ever after a piece was mended; it goes away now.

## What was checked
A new free check, `tools/test_reference.py` (31), and the page from giving the video to clearing in Settings (`test_apart_page.mjs`, 35), with stand-in models. All other free checks that can run on this PC are green. Nothing was paid.
The kept pictures were laid beside the old ones on real data: just as readable.

## What was not checked
- No real model has made a workflow from the smaller pictures yet.
- `test_workspace.py` fails now and then, **also without this change**: rarely, a recording you rename in Windows is not found again by one of its videos ("missing"). "Show where it is..." should bring it back. The cause is not found yet; nothing was changed there.

# Added the same day: what counts, and a limit for the materials

## What changed for you
- **A reference video counts nowhere in a project's size**, not on the page Files and not in the list of projects. Also not one that still lies in a project from before.
- **A limit for the materials of a project.** Page Files, the button beside "Materials" ("12 MB of 200 MB"): No limit, 100 MB to 5 GB, or an amount of your own. It counts your own files and what the Finder brings, together. Recordings and videos do not count.
- **The default for other projects**: the last line of the same menu, or Settings, General, "Materials of a project, at most". It holds for every project that has no limit of its own, new ones too.
- **Nothing goes over the limit.** A file that would is not taken, and the app says the numbers. Several files at once: all or none. The Finder asks whether it may raise the limit. Nothing that is already there is ever removed; if you set a limit below it, the button turns red.
- **The Finder asks before the first download** of a project, also when a limit is set. Beside the limit: "From the internet: Ask me first", or "Without asking".

## Decided on the way
- Without a word from you there is no limit.
- A limit and the permission to download were one thing before. They are two now: else a default for all projects would have let the Finder download everywhere without asking.
- "Only for this video" does not go over the limit either.
- A project you import comes in whole, also when its materials are over your default.

## Checked
All free checks that run on this PC, with stand-in models; nothing was paid. New ones in `test_workspace.py` (61), `test_seats.py` (85) and `test_apart_page.mjs` (42): the limit, the default, a file over it (also a big one that is dropped), the Finder at the limit. The pages were looked at as pictures.
Three checks were red once and green when run again: `test_phone.py` and `test_security.py` (a connection of the PC itself broke off), and `test_workspace.py` (the renamed recording that is now and then not found again, see above; its cause is still open).
Found on the way and repaired: when the app refused a file dropped on a page, the page got a broken connection instead of the reason.

## Not checked
No real model has met the limit in a real run.
