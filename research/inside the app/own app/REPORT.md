# "Minecraft Short" in the owner's own app (25 December, finished 16:45)

**It stands there.** 16 boxes, 26 resources, one stop for the owner (the script). Picture: `workflow.png`. Videos 1 to 6 are listed under it, all finished.

**The way in.** Exported from the test copy and imported as one file, the app's own way. Trust was given through the app's call on the owner's word of 15:20 ("Dont need to ask me to run inside the app"), for this project only. The app's question had said that its agents write program code and this PC runs it.
The project file carries neither the shelf of built things nor videos: both were copied by hand (`skills/Minecraft Short shelf.json`; videos 1 to 4 into `projects/`, the places inside their files rewritten). An older video of 23 December also shows under the project, because its workflow had the same name.

**Two videos, side by side, sharing the game "mod"** (topics: `topics/`; numbers: `python "research/inside the app/own app/tally.py"`; those of videos 1 to 4: `../user/VIDEOS.md`)

| | Video 5: He Survives Any Fall | Video 6: 16 Kilos Of Steak | Video 4, before |
|---|---|---|---|
| Length, shots | 33.6 s, 25 | 35.1 s, 25 | 33.7 s, 23 |
| Credits | 3,709 | 2,520 | 2,114 |
| Tokens | 1.16 million | 0.89 million | 0.59 million |
| Dollars for a minute of video | 6.62 | 4.31 | 3.76 |
| From the topic to the end | 85 minutes | 81 minutes | 44 minutes |
| Notes of the user | 4 | 3 | 1 |
| Stills checker sent back | 0 (it only told, see below) | 2 | 2 |
| Cuts | 1 | 3 | 1 |
| Same numbers as videos 1 to 4 | 100% | 100% | 80% (of 1 to 3) |
| Reviewer (Opus) | partly, 7 of 10 | partly, 6, then 8 of 10 | partly, 7 |

It did NOT get cheaper: both cost more than video 4. The Animator is 68% of video 5 and 45% of video 6. Video 6 stood at 1,676 credits before its first cut; the rest is my notes and the second and third cut.
"100%" says less than it sounds: subtitle row and size are fixed by code, and how far a number may differ is Claude's own guess.

**What broke**
1. *Empty shots at a height (video 5).* The film kit puts each made thing 2 blocks above the ground and lifts it only in its drawing; the game leaves out a thing whose own spot is out of view, so a level look from high up is empty. My first three notes went for the look, not the cause; the fourth went round it (a low ledge) and he was there. Most of video 5's extra price. NOT repaired: `Shot` in `engine/flow_tools_mc.py` (`self.o`, G + 2) should start near the height the camera aims at.
2. *A film without subtitles (video 6, cut 1).* Haiku wrote "76%", the tool wanted "76", and the cut was made without them. The reading is repaired by the caller; the running app still has the old code until it is started again. NOT built: the Cut tool refusing a film with no subtitle.
3. *My yes switched the checker off.* After a note the shots wait for a yes before new stills exist; once given, the Stills checker only tells and sends nothing back. NOT repaired.
4. *The bite counter* runs 18 pictures past its shot though the agent says it ends there; asked for twice. Code seems to lengthen it (not checked).
5. *Import* named single letters as missing code: repaired (`engine/desk.py`, one line in `bring`); the same file taken in again in a separate folder lacks nothing. `test_desk`: 84 passed, 1 failed (a trash case, "byte for byte"); it failed the same way before my line, the cause is not looked for. `test_flow` after it: 267 passed, 0 failed.

**Left in the videos.** 5: the puddle from above is far too big, the ice at the end reads as water. 6: the counter; he is small in the last shot.

**Not proven.** Nobody has watched them move or heard them; I saw stills at two a second. The owner has judged none.
