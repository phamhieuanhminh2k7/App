# A reference video is looked at once and not kept (29 December 2026)

## What changed for you
- **The video you give stays where you have it.** The app never moves it, deletes it or puts it into a recycle bin.
- **No copy stays.** The window hands the app a copy, without saying where the file lies, so one copy is there while the app looks at it. It lies in the app's memory, never in the project, and is removed when the looking is done. Press Stop, and it goes too, unless less than the first part (cuts, words, writing) was read: then it waits for "Go on", for a day at most.
- **The project holds only the video's name**, beside the workflow and what the workflow needs.
- **What was found is kept in the app's memory**, about 11 MB for a video of three minutes (it was 131 MB with the film). It is known by the film's content: give the same film again, in any project and under any name, and nothing is analysed or paid a second time.
- **Clear it**: Settings, General, "Found in finished videos", Clear. The workflows stay. To make one anew after that you give the video again, and it is analysed again.
- **The page Files** shows no reference videos. Under Workflow it says "Made from: ..." by name, also for each earlier workflow.
- **The page of the video** (the timeline of what was found) is still there. The film can be played while it is looked at; afterwards the kept picture of each moment stands in its place and follows the line. It does not play any more, and there is no sound.

## Your project "Intro"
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
