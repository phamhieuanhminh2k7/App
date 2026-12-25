# How a workflow gets cheaper from video to video (lead 2, 25 December 2026)

State 09:20: the mechanism stands in the engine; ten videos of one kind have run through it with real models, on Sonnet, with shadows. The usage limit stopped
the work at 09:09 (free again at 11:00). **The switch itself has not yet happened with real models**; it has only been checked with played workers.

## The answer in four lines
1. The first saving is not a cheaper model. It is the notes that do not have to be written again: with a store the user's notes fell from 5 a video to 0 or 1, and with them the price from 181-299 to 96-131 credits and the time from 2.2 to about 1 minute. Without a store, on the same ten topics, nothing fell (172-236 credits, 4 to 6 notes in every video).
2. The second saving is the cheap way: one Haiku, code that counts, and a Sonnet above that reads only a table. For the shot plan it was accepted as often as Sonnet (9 of 10) for 8 credits instead of 28.
3. Each job gets there at its own time: the plan yes, the script nearly (8 of 10 against 10 of 10), the subtitles not (1 to 4 of 10 against 10 of 10). They stay on Sonnet, and the app must see that by itself.
4. More Haiku workers, or a Sonnet above that reads everything, cost more and were not better.

## The road
**A video is finished** (`Grower`, a thread of its own; the next video never waits).
**-> The shadow.** From the second video on, each agent that is one Sonnet and writes texts has its job done once more the cheap way, from the same inputs, knowing only the earlier videos. One Haiku makes it; code holds it against the rules and habits; a Haiku fixer mends what code found; a Sonnet above reads a table (rules, numbers, faults), not the work. Nothing of it is used. For the first three shadows a second Sonnet does the job too.
**-> The comparison.** Code compares field by field with the approved work. Then someone who knows only the store writes the notes the owner would write, on each of the two alone. The shadow held when it gets no more notes than the second Sonnet. Where there are pictures, code makes stills and a Haiku watcher looks (built, checked with played workers only: no agent has handed in its stills yet).
**-> The store.** Kept per agent, in the project's own file: the last 3 approved works, what the notes changed in them (the change log), the notes as short general rules, what comes back word for word. Code counts the work before and after the note, so the rule says a number ("The first sentence has at most 6 words") and mostly carries a check. *Habits* need no note: numbers in which three approved videos are alike are told and held. It also lets go: rules that say the same are joined, at most 10 stay, and a rule that approved work breaks twice goes.
**-> The switch.** Two shadows in a row held (**2 is a guess**) AND the approved videos are alike (at least 0.75, **a guess**): from the next video on the cheap way does it. If only some columns of a table hold, only those go over: Sonnet leaves them open, a small worker fills them.
**-> The way back.** Your note on cheap work: at once, and Sonnet does the note. Or the work leaves the usual feel, or the small workers do not get through two videos in a row. It says why, and the next switch needs one good video more. An agent that does not go over in six videos gets a shadow only every third video, so learning does not cost for ever.

*Consistent* and *approved* are two numbers: `consistent` compares pace, length and proportions with the three videos before; the notes say whether it was approved.

## The curve (`runs/learn.json`, `runs/off.json`; script, shot plan, subtitles; credits without the stand-in user)
| Video | With store: credits | notes | minutes | consistent: script / plan / subtitles | learning | Without store: credits | notes |
|---|---|---|---|---|---|---|---|
| 1 | 181 | 5 | 2.2 | - | 3 | 212 | 6 |
| 2 | 299 | 5 | 2.3 | .89 / .89 / .96 | 148 | 172 | 4 |
| 3 | 233 | 2 | 1.9 | .77 / .87 / .91 | 183 | 182 | 4 |
| 4 | 250 | 3 | 1.8 | .87 / .92 / .94 | 195 | 236 | 6 |
| 5 | 100 | 0 | 0.8 | .87 / .92 / .91 | 203 | 216 | 6 |
| 6 | 103 | 0 | 0.9 | .93 / .96 / .94 | 208 | 180 | 5 |
| 7 | 131 | 1 | 1.4 | .85 / .91 / .92 | 180 | 205 | 6 |
| 8 | 101 | 0 | 1.0 | .94 / .92 / .91 | 0 | 216 | 6 |
| 9 | 96 | 0 | 0.8 | .93 / .95 / .95 | 0 | 211 | 6 |
| 10 | 114 | 0 | 1.1 | .92 / .91 / .95 | 107 | 215 | 5 |
The first version itself gets dearer with a store (52 to about 100 credits: more to read). Learning cost about 1,230 credits over ten videos, mostly the second Sonnet and a judge; the settings since then buy fewer of both.
The same store without numbers in its rules (`runs/words.json`): notes 6, 4, 1, 2, 3, 3. One road each, so this is a direction, not a proof.

## One agent for everything, or split?
One agent without a store (`runs/one.json`): 123-224 credits, 4-6 notes, no fall; about the price of the split one. One agent WITH the store (`runs/onelearn.json`, 6 videos, then the limit): notes 5, 4, 2, 2, 1, 3; 94-177 credits. So memory brings the price down in both. What the split adds: the plan can go over to Haiku alone, while the subtitles stay on Sonnet.

## The cheap way: what was tried (`runs/variants learn.jsonl`, 469 works, each judged by the stand-in user without being told who made it)
| 10 works a box: accepted, credits | Script | Shot plan | Subtitles |
|---|---|---|---|
| Sonnet, as the agent works now | 10 of 10, 21 | 9 of 10, 28 | 10 of 10, 28 |
| one Haiku and code | 5 of 10, 2 | 6 of 10, 6 | 3 of 10, 4 |
| the same, Sonnet above reads a table | 8 of 10, 7 | 9 of 10, 8 | 1 of 10, 7 |
| the same, Sonnet above reads the work | 6 of 10, 14 | 9 of 10, 18 | 4 of 10, 19 |
With 10 works a box, 5 against 8 may still be chance. An earlier round (3 works a box) tried two and four makers, a thinker first, a checker, a Sonnet who briefs before or writes the change himself: none stood out.
**The Sonnet above:** reading the work it took 69 to 82% of the cheap way's credits; reading only a table 43 to 58%. It named 0 to 0.9 faults a work from the table, 1.2 to 2.2 from the work.
**Who can tell without knowing his taste?** A Sonnet that knows only the store let through 0 of 12 works he had refused, but found something in 10 of 23 he had accepted. That is why the second Sonnet's work is held to the same eyes. (The subtitles are missing in this test: the limit.)

## What broke, and the repair
- The stand-in user first wrote 6 notes whatever he got; the roads were begun again with one who writes only what would spoil the video (`runs/picky user/`).
- "Make it shorter" became a rule without a number and did not help: code counts now.
- Haiku's scripts were too short every time: habits, built for that, brought the likes code can see from 0.80 to 1.00.
- A right rule was thrown out because Sonnet's own slips stood in approved work: one slip in a table no longer counts against a rule.
- Two notes on two things of one agent could shut a video for ever: repaired in `engine/flow.py`, with a check in `test_flow.py`.

## Not proven
- The switch and the way back with real models. N = 2 and 0.75.
- The user is a stand-in: Opus with twelve hidden likes. The owner has judged nothing.
- Only texts and tables: no film, no game, no sound. An animator's work has not been through a shadow.
- Prices were measured while Sonnet's calls still paid double for a text being kept; lead 1 changed that at 08:43, so Sonnet's side will be cheaper from now on. Minutes were measured on a PC at its limit.
