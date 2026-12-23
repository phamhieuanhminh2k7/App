# The first Minecraft film made inside the app (23 December 2026, 11:14 to 11:43)

**It ran to the end, but on 22 of 45 seconds.** All models Sonnet 5.6. **7,660 credits.** No agent's work was corrected by hand.
Plan, places and shot code exist for all 45 seconds (33 shots). For lack of time only shots 1 to 14 (button and cake) were filmed; boat and tools not even as stills.

## The workflow (`flow.json`, `boxes.png`, `video page.png`)
| Agent | Model | Reads | Gives | Did in this run | Credits | Working time |
|---|---|---|---|---|---|---|
| Planner | Sonnet | script, word seconds | sizes with sums, places, 33 shots | corrected twice | 438 | 3:34 |
| Plan judge | Sonnet | plan, script | remarks, back to Planner | sent it back twice, 8 faults | 281 | 1:32 |
| Set builder | Sonnet | plan | code of 4 places | yard, bakery, shore, quarry | 220 | 1:21 |
| Builds the places | code | places | built sets, pictures | 4 places | 0 | 1:58 |
| Place judge | Sonnet, crew of 4 | pictures | remarks | 1 fault (point 5) | 90 | 0:13 |
| Shot writer | Sonnet, crew of 33 | plan, seconds, places | one function a shot | 3,286 first, 2,658 repairs | 5,944 | 6:59 |
| Films the stills | code | shot code | 6 stills a shot | 14 shots, then 10 again | 0 | 4:21 |
| Shot judge | Sonnet, crew of 14 | stills with the plan under them | remarks | faults in 10 of 14, then 6 told only | 552 | 1:02 |
| Films the video | code | shot code | 660 pictures | no repeated picture, no jump measured | 0 | 5:24 |
| Film judge | Sonnet, crew of 2 | one picture a second | remarks | 9 faults, told only | 136 | 0:20 |
| Joins the video | code | pictures | mp4 with subtitles | 1 minute of it waiting (point 8) | 0 | 1:26 |

The agents write small functions in the words of a "card"; the four tools (`engine/flow_tools_mc.py`) run them and send them to the game.

## What broke, and the repair
1. A free rehearsal without models showed that code between marks was not always read. Repaired.
2. **One word cost most of a round.** The shot judge wrote "both" in one remark. The engine then sends all remarks to the whole crew: 33 writers were asked again instead of 10 (about 2,650 credits). Its text forbids the word. Not repaired.
3. **The time.** I restarted the copy with a limit (`MC_LAST=660`) and a smaller picture (`MC_QUICK=1`); nothing paid was lost.
4. **The two last judges were switched from "send back" to "tell me"** during the run, for time. So the shots had one round of repairs, and later remarks were only written down.
5. The place judge sent the quarry back for being shown by day: my tool always shows places at noon. Not repaired.
6. A harmless line of the game was shown to the judges as a complaint. Repaired in the code, not run since.
7. The planner asked the owner whether the boat is really "a tiny bit" bigger, and went on with its guess. Still open; the judges keep repeating it.
8. Stopping my copy in point 3 left its lock (`cache/heavy.lock`) behind, and the last step waited a minute for it. I deleted it.

## Gaps of the engine this showed
- An agent cannot run code. Only a crew gets files as pictures, so every judge that looks is a crew.
- Code cannot check one crew member's answer before the whole crew is done.
- Who gets a remark is guessed from its words (point 2). It needs a field: which piece.
- A crew member with a picture cannot get only its part of the plan; I print it under the picture.
- Haiku cannot be chosen: the skill format takes only Opus and Sonnet.
- Only four models work at once; 33 writers took five minutes.
- The video page's preview stays empty; the film is a file in the resource "The video".

## Against the remake by hand (`remake/camera/`), from sheets, first 22 seconds
- **Better here:** a figure with a face; the first shot, the wall of buttons and the 3,000 litres fill the picture more.
- **Worse here:** the giant button, the key claim, is small, far off and brown on brown; the "1 BLOCK" label is cut; the first cake's measure is unreadable; a stray block stands under the falling cake; two shots have an empty floor below.
- The judges named most of these; the second round of repairs was switched off, so they stayed.
- By stills the hand remake is still the better film.

## What nobody checked
- Nobody has watched it move. There is no sound; the word times are estimated.
- The sizes agree with the hand remake, but the measures of the game's things given to the planner came from it.
- The figure is still made of boxes: the skin the owner complained of is not solved.
- One run only.

## Run it again
`python "research/minecraft film/app run/run_in_app.py"` with the game `mod` open. Shots 15 to 33 are written and paid for, but were never tried.
