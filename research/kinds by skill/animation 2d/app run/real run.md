# The first explainer made inside the app (24 December 2026, 00:05 to 00:52)

**It ran to the end from one line, "Why do we get goosebumps?"** All agents Sonnet 5.6. `why do we get goosebumps.mp4`: 45.0 s, 24 pictures, with the narrator's voice; `sheet.jpg` shows it. **16,580 credits** and one voice take. No shot was corrected by hand. A test copy of the app, no gates.

| Agent | Kind | Did | Credits | Working time |
|---|---|---|---|---|
| Writer | Sonnet | 13 sentences | 31 | 0:18 |
| Speaks the words | code | one take, 44.6 s, the second of every word | 0 (voice 12) | 2:13, mostly waiting |
| Director | Sonnet | cast, colours, 24 shots tied to words | 330 | 2:08 |
| Plan judge | Sonnet | read it, sent nothing back | 201 | 1:04 |
| Cast builder | Sonnet | 7 drawings as code, corrected twice | 944 | 7:26 |
| Draws the cast | code | a sheet for each | 0 | 0:12 |
| Cast judge | crew of 7 | sent back twice | 458 | 0:51 |
| Shot artist | crew of 24 | one function a shot; asked again after four send-backs | 13,308 | 11:36 |
| Draws the stills | code | six stills a shot | 0 | 13:40, mostly waiting for the PC |
| Shot judge | crew of 24 | sent back twice | 968 | 1:47 |
| Draws the video | code | three times | 0 | 3:19 |
| Film judge | crew of 2 | sent back twice | 341 | 0:56 |

(The last times are what the engine counted; they do not add up to the 47 minutes, because steps wait for each other.)

## What broke, and the repair
1. **The voice tool stopped at once** (it asked for the first resource by number; the engine gives a list by name). My free rehearsal was still waiting for the PC when I started the paid run. Repaired; `go_on` went on without paying the writer again.
2. **Two of 24 artists named their function `shot_07`**, the number in my example. The judge sent them back. Repaired afterwards in the tool (the part's number counts) and in the text (`shot_NN`). The repair was tried only on three lines, not in a run.
3. **A mood with two values** (`["angry", .55]`) stopped two shots. The kit now understands it.

## What it cost too much
**The artists took 80 of 100 credits, because all 24 were asked again** after the first two send-backs, not only those with a fault: one careless word in a remark ("rest", "other", "each") makes the engine speak to everybody. The Minecraft run found the same. It needs a field that says which piece is meant. My guess: 6,000 to 8,000 credits would do.

## Other gaps of the engine
- An agent cannot run code or look at its own drawing before it answers; so every fault costs a round of two agents. A Sonnet that can (the skill test) made a whole video alone in 6 minutes.
- Only a crew gets pictures. Haiku cannot be chosen.
- The PC's one lock for heavy work has no queue: whoever asks in the right moment gets it.

## Judged from the sheet
Better than the skill's own videos in ideas and in fullness: the arm on puppet strings, the muscle in the gym, the ancestors on the hill, the bear behind the boy. Weak, and named by the last judge: the muscle hardly touches the hair; the boy's shoes change colour; the hair in "still there" looks like a spear. I add: a see-through cross over the chicken, and bare ground in shots 2 and 19. The facts were checked by no source. **Nobody has watched it move.**

## Again
`python "research/kinds by skill/animation 2d/app run/run_in_app.py"` (another idea: set `EX_IDEA`). `flow.json` is the workflow as data (with the repaired text of the artist). `cast by the agents.js` and `shots by the agents.js` are what the agents wrote.
