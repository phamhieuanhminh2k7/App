# How a workflow gets cheaper from video to video (lead 2, 25 December 2026)

State 16:05. The whole road runs in the engine with real models: store, shadow, switch, way back. For lead 1's real agents read `FOR THE USER RUN.md`.

## The answer
1. **The saving that is proven is the store, not the cheaper model.** The user's notes fall from 5 or 6 a video to mostly 0 or 1, because rules, numbers and approved works are there before the work begins. In two of three roads the price fell with them to about half (`learn` 181 to about 100 credits, `real2` 152 to about 85) and the time from 2 minutes to under 1. In the third (`real`) notes fell to 1 to 3 and the price did not. Without a store nothing fell in ten videos.
2. **The cheap way is there, but it seldom earns its place.** One Haiku, code that counts, a Sonnet above that reads only a table. The shot plan was accepted as often as Sonnet's (9 of 10) for 8 credits instead of 28 in the bench; on the road it went over once, and the first note brought it back.
3. **Each job gets there at its own time:** plan first, script nearly, subtitles not.
4. More Haiku workers, or a Sonnet above that reads everything, cost more and were not clearly better.

## The road
**A video is finished** (`Grower`, a thread of its own; the next video never waits).
**-> The shadow.** From the second video on, an agent that is one Sonnet and writes texts has its job done once more the cheap way, from the same inputs, knowing only the earlier videos. A Haiku makes it; code puts right what is a number; a Haiku fixer mends what else code finds; the Sonnet above reads a table. Nothing of it is used; its price is counted apart as learning.
**-> The comparison.** Code measures how far it is from the approved work, and in the first three shadows how far a second Sonnet is. One who knows only the store writes the notes the owner would write, on the cheap work and on Sonnet's own first version of that video.
**-> The store**, per agent, in the project's own file: the last 3 approved works, what the notes changed (change log), the notes as short rules with a number and a check where one is possible, what comes back word for word, and *habits*: numbers in which three approved videos are alike. It lets go too: same rules are joined, at most 10 stay, a rule that approved work breaks twice goes.
**-> The switch.** Two shadows in a row with no more notes than Sonnet, together at most 1.75 times as far off as a second Sonnet, AND the approved videos alike (0.85).
**-> The way back.** The owner's note on cheap work, at once, and Sonnet does the note; or it leaves the usual feel; or it does not get through twice. It says why, and the next switch needs one good video more. After six shadows without a switch only every third video has one.

*Consistent* is not *approved*: the first is a number between videos, the second is the notes. For a film it is the camera's speed and the length of the shots, from the Animator's code: videos 1 and 2 of lead 1 were 0.86 alike.

## The switch and the way back, with real models (`runs/real.json`)
| Video | Shot plan made by | First version, credits | With notes |
|---|---|---|---|
| 4 | Sonnet; after it the second good shadow in a row: it goes over | 42 | 110 |
| 5 | the cheap way; the user missed the one fast camera move at the turn: back to Sonnet at once, which did his note | 17 | 37 |
| 6 | Sonnet; the next switch needs 3 good shadows | 44 | 44 |
It did not go over again by video 10. That road still had the first rule (the judge alone). **With the rule as it stands now (`real2`, from video 9) nothing went over in 8 videos:** Sonnet's first versions had become so good with the store that the judge wrote nothing on them, and wrote at least one note on 6 of the 8 cheap plans, or code still found a fault. So today the app errs on the dear side.

## The curve (script, shot plan, subtitles: credits, notes, minutes; without the stand-in user, who cost 23 to 125 a video)
| Video | No store (`off`) | Store, never a switch (`learn`) | Store and switch (`real`) | Second road (`real2`) |
|---|---|---|---|---|
| 1 | 212, 6, 2.4 | 181, 5, 2.2 | 151, 6, 1.9 | 152, 6, 1.9 |
| 2 | 172, 4, 1.8 | 299, 5, 2.3 | 160, 4, 1.9 | 186, 4, 2.2 |
| 3 | 182, 4, 2.0 | 233, 2, 1.9 | 103, 1, 1.3 | 135, 2, 1.3 |
| 4 | 236, 6, 2.4 | 250, 3, 1.8 | 251, 3, 2.5 | 77, 0, 0.8 |
| 5 | 216, 6, 2.0 | 100, 0, 0.8 | 107, 1, 1.9 | 118, 1, 1.2 |
| 6 | 180, 5, 1.9 | 103, 0, 0.9 | 131, 1, 1.6 | 87, 0, 0.9 |
| 7 | 205, 6, 2.1 | 131, 1, 1.4 | 166, 3, 1.8 | 228, 1, 1.7 |
| 8 | 216, 6, 2.1 | 101, 0, 1.0 | 181, 2, 1.8 | 87, 0, 0.9 |
| 9 | 211, 6, 2.7 | 96, 0, 0.8 | 162, 2, 1.8 | 89, 0, 0.9 |
| 10 | 215, 5, 2.5 | 114, 0, 1.1 | 149, 1, 1.5 | 86, 0, 0.8 |
| 11 | - | - | - | 79, 0, 0.8 |
| 12 | - | - | - | 159, 1, 1.5 |
| 13 | - | - | - | 83, 0, 0.8 |
| 14 | - | - | - | 186, 1, 1.5 |
| 15 | - | - | - | 80, 0, 0.7 |
| 16 | - | - | - | 86, 0, 0.8 |
Learning is beside these: 1,228 credits in `learn`, 860 in `real`, 1,436 in `real2` (16 videos); a judge's look costs about 12, a second Sonnet 22, a cheap shadow 3 to 20. **So far learning cost more than the switch saved; only the store paid for itself.** `off` and `learn` ran while Sonnet's calls paid double for kept text, `real` and `real2` after that was changed. Rules without numbers (`words`) did less: notes 6, 4, 1, 2, 3, 3.

## Two and 0.75 were guesses; now checked (`switch rule.py`, `feel cut.py`, free)
- **0.75 let in 21 of 21 works of a stranger. 0.85** keeps 30 of 30 of the series and lets in 2 of 21.
- **N = 2 stays, with a second condition.** The judge found nothing in 9 of 10 cheap subtitles of which the user had refused 9; the distance sees them (3.4 times a second Sonnet's; plan 1.6, script 1.4). Chance to have gone over after six shadows, drawn from the measured works:

| Rule | Plan (should) | Subtitles (should not) | Script (nearly) |
|---|---|---|---|
| judge alone, N = 2 | 81% | 100% | 16% |
| 1.75 times, N = 1 | 83% | 33% | 73% |
| **1.75 times, N = 2** | **57%** | **9%** | **15%** |
| 1.75 times, N = 3 | 31% | 3% | 2% |
| 2.5 times, N = 2 | 79% | 43% | 17% |
Ten works a job; the road was stricter with the plan than this drawing.

## The cheap way: what was tried (`runs/variants learn.jsonl`, 469 works; the stand-in user did not know who made them)
| 10 works a box: accepted, credits | Script | Shot plan | Subtitles |
|---|---|---|---|
| Sonnet, as the agent works now | 10, 21 | 9, 28 | 10, 28 |
| one Haiku and code | 5, 2 | 6, 6 | 3, 4 |
| the same, Sonnet above reads a table | 8, 7 | 9, 8 | 1, 7 |
| the same, Sonnet above reads the work | 6, 14 | 9, 18 | 4, 19 |
Ten a box: 5 against 8 may be chance. Two and four makers, a thinker first, a checker, a Sonnet who briefs or writes the change himself: 3 to 6 works a box, none stood out. **The Sonnet above** took 69 to 82% of the cheap way's credits when it read the work, 43 to 58% with the table; it named 1.2 to 2.2 and 0 to 0.9 faults a work. Single columns of a table handed over did not pay (subtitles 32 credits before, 38 to 45 after): off.
**One agent for everything:** without a store 123 to 224 credits and no fall; with one notes 5, 4, 2, 2, 1, 3 (`onelearn`, 6 videos). Memory helps both; only the split lets one job go over alone.

## Lead 1's real agents (`runs/mc shadow.txt`, `mc shadow animator.txt`, `mc video 3.jsonl`)
Shadow of video 2 against Sonnet's whole price there: Music 3 / 22 (nothing found), Set builder 4 / 215, Voice 6 / 8 (half the script missing), Planner 20 / 201, Effects 31 / 298, Animator 98 / 2,448 (at least 6 shots break his checks). After the mending the cheap Planner passes his code checks in video 3 (20, 36 and 40 credits against 184), but shows labels instead of things; the Set builder passes too (8 to 23 against 187).

**Then the places were built and looked at** (`pictures/places 2.png`, `3.png`, `4.png`; my own game, the same three cameras; prices of the cheap ones 6 to 29 credits). Flat places are as good as Sonnet's or nearly. Rock is smooth slabs, planks or a pyramid. In video 4 both cheap versions miss the point: the hillside that must be sliced open is a closed wall with a small hole, the machine a plate or a box on legs. **So the Set builder stays on Sonnet, against what the code checks and the judge who only reads had said: what is a picture has to be seen.** The function for that is built (`stills_of`). It also filmed three shots of the cheap Animator (`shots 2, cheap animator.png`): two close to Sonnet's, one broken. The cheap Effects (`effects 3.png`, `effects 4.png`; 23 and 36 credits, 288 by Sonnet in video 3) are readable, but drop jokes and once cover the picture; they had been made without the stills, a fault of mine that is repaired. The line to switch it on, and what is missing for eyes: `FOR THE USER RUN.md`.

## What broke, and the repair
- The first stand-in user wrote 6 notes whatever he got: the roads were begun again (`runs/picky user/`).
- "Make it shorter" became a rule without a number: code counts now. Haiku's scripts were always too short: habits.
- After three videos the judge had no Sonnet to compare with: now Sonnet's own first version, already paid.
- The Sonnet above that reads only a table complained that it saw no work, and the fixer followed: it is told now. This stood in all roads and boxes with "table" above, so those numbers are a little too bad.
- Two notes on two things of one agent could shut a video for ever: repaired in `engine/flow.py`.
- My line in `flow_work.py` broke agents with several checks for some minutes; the check found it, repaired.

## Not proven
- The user is a stand-in: Opus with twelve hidden likes. The owner has judged nothing.
- That the switch pays: it happened once and lasted one video.
- No moving film and no sound of a shadow. The Haiku watcher that judges from a shadow's stills has run only with played workers.
