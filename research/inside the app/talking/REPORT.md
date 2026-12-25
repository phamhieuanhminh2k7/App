# How the small workers inside one agent talk to each other (lead 3, 25 December 2026)
Everything ran inside a test copy of the app: one agent (the Animator, then Subtitles), inside it a block of small workers. Every number comes from
`flow/ledger.jsonl` (money, seconds), `flow/talk.jsonl` (who said what to whom, word for word) or the finished film itself. 1000 credits = 1 dollar.
## The answer in short
1. **Do not let workers retell each other the plan. Let each own one table, with names agreed on beforehand, one after the other, and let code put the tables together** (way "line").
   The same 14 shots: 26.3 of 27 facts of the plan right for 29 credits, all Haiku. One Sonnet alone: 26.8 for 425.
2. **While a kind is new, only the FIRST table is made by Sonnet** (way "line_lead"): 27 of 27 in 3 of 3 runs, 190 credits. When it is steady, Haiku makes that one too.
3. **Numbers survive a hand-over. Their meaning does not.** That is where workers lose things (below).
4. **Code writes the change log.** It is worked out from the film itself, so it is never a guess and costs nothing.
5. **By eye Sonnet alone is still the liveliest** (shot 11: he leans, looks up, the block is seen flying). My 27 facts did not see that; the stills did.
## The road of the job
the shot plan (14 shots, 660 pictures, the real plan of 23 December) -> the Animator -> inside it the workers -> the code of the shots -> code runs them and writes the change log
(what is where on the picture, from when to when) -> effects and subtitles read that log -> the film.
### One road for each way
- **chain**: plan -> *scene* writes a note in words (6,700 letters) -> *camera* sees only that, writes his own (6,300) -> *writer* sees only that, writes code -> *checker* holds it against the plan. (chain_form: rows instead of words; chain_plan: everybody also reads the plan.)
- **sheet**: code lays a sheet, one row a shot -> scene, camera, checker write their cells -> the writer sees only the sheet.
- **manager**: Sonnet writes each worker his order (13,100 letters together) -> they hear only that -> Sonnet collects, sends faults back once. **review**: everybody reads the plan; Sonnet names faults and whose they are, two looks.
- **the contract**: *things* (what stands where, how big), *acts* (what happens on which picture), *cameras* (what is seen) each fill their own table; code joins. **side**: all at once, unseen. **line**: one after the other.
  **round**: side, then once more seeing each other. **line_lead**: first table by Sonnet. **line_tries**: first table three times, code keeps the best. **line_check / line_review**: a Haiku / Sonnet reviewer behind.
## The ways side by side: the Animator
Facts = 27 things of the plan read out of the running film (sizes, counts, seconds, sides, labels). Share = the part of the money that went to Sonnet. "Contract 1 to 4" = the forms the contract went through this morning.
**Not quite fair:** the contract was improved three times, the other ways never. The fair pair is contract 1 against them: there "line" (24.6) stands only a little above the chains and the sheet (23 to 24), at half the price.

| way | runs | facts of 27 | credits | share of Sonnet | seconds |
|---|---|---|---|---|---|
| **contract 4, line_lead** (first table by Sonnet) | 3 | **27.0** | 190 | 93% | 282 |
| one Sonnet alone | 4 | 26.8 | 425 | 100% | 250 |
| **contract 4, line** | 3 | **26.3** | **29** | 0 | 338 |
| contract 4, line_review (Sonnet reviewer) | 3 | 26.3 | 161 | 76% | 425 |
| contract 4, line_check (Haiku reviewer) | 3 | 26.0 | 40 | 0 | 422 |
| contract 3, line_tries (first table 3 times) | 6 | 26.0 | 50 | 0 | 336 |
| free code, review (Sonnet reviewer) | 4 | 25.8 | 399 | 76% | 957 |
| contract 3, side by side | 6 | 25.0 | 25 | 0 | 270 |
| contract 1, line | 5 | 24.6 | 25 | 0 | 239 |
| shared sheet | 4 | 23.8 | 44 | 0 | 353 |
| chain_plan | 4 | 23.5 | 59 | 0 | 469 |
| one Haiku alone | 4 | 23.2 | 20 | 0 | 165 |
| chain of notes | 5 | 23.0 | 51 | 0 | 421 |
| Sonnet manager | 4 | 23.0 | 301 | 76% | 698 |
| contract 1, side by side | 4 | 20.8 (once 10) | 19 | 0 | 144 |

Seconds were taken with up to 12 calls at once on a full PC. The remaining rows: `cache/talking/table_all.txt`.
What made the contract better, form by form: 2 = only metres; 3 = one sentence taken back that said the opposite of another; 4 = he stands beside the thing, never before it (seen on the stills).
## What crossed, and what was bent on the way
Three facts were followed through every hand-over (`follow.py`): the giant button 1.65 m, the third milk block on picture 468, the figure LEFT of the big cake.
The numbers were still there in nearly every note, sheet and table. What bent was what they MEAN:
- **What happens on the number.** Plan: "blocks slam down at 460, 464, 468; the count ends at 3,000 L". After two notes the writer of chain run 1 had only "a 3 m stack, labels from 468".
  He wrote a label "3 m", and nothing falls. The scene worker had written what the NEXT worker (camera) needs, not what the one after him needs.
- **What the number measures.** The scene worker gives a block's middle (0.5, 1.5, 2.5); the writer reads it as its underside. In 17 of 29 films made with free code by cheap workers the milk does not stand on the ground (mostly it hangs half a metre above it).
- **The unit.** My own first contract asked the size in "times", the plan also says 1.80 m: in all of the first six contract films the cake came out 1.57 m. Contract 2: only metres. The fault was gone.
- **Two sentences that disagree.** Contract 2 said "a row is the start" and "a row is the end": the falling cake lay on the ground from the start. Contract 3 says one thing, and code checks it.
- **Collisions** (one worker writes over another's cell): 0 in the contract ways, because each owns his table; about 18 to 30 rewritten cells a film in "round"; 10 to 14 rewritten shots in the chains, by the checker.
## A note from a user: "The camera in shot 3 is too fast"
Who got it was found every time. Whether it ARRIVED was measured on the film (the camera's own speed before and after, first try):

| way | really slower | credits | other shots touched |
|---|---|---|---|
| *before the repair of the hand-on:* | | | |
| one worker, cheap / strong | 3 of 3 / 3 of 3 | 2 to 5 / 48 to 53 | no |
| Sonnet manager | 3 of 3 | 46 to 52 | 1 of 3 |
| chain with notes / notes and plan | 1 of 3 / 1 of 3 | 4 to 13 | yes |
| shared sheet | 0 of 3 | 4 to 11 | no |
| free code with a Sonnet reviewer | 0 of 3 | 8 to 32 | twice all 14 were rewritten |
| *after the repair:* shared sheet, asked again | 3 of 3 | 7 to 10 | no |
| chains, asked again | 1 of 4 | 18 to 21 | nearly all |
| contract, line / side by side | 4 of 4 / 2 of 3 | 3 to 7 | only shots in which code still had a fault |

The app said "Done with your note" each time. Three causes, all repaired in the engine: the one who passes the note on retold it and added "keep the same start and end" (now it hands on the user's own words); a worker who changed nothing was believed (now told so once); the answer now names the cells that changed ("cameras, row shot_03, side_to: was -10, is now -6").
**The second note, "In shot 10 the cake should fall later", with the repaired engine:** later in 20 of 20 films outside the chains: contract 8 of 8 (5 to 14 credits), one Haiku 3 of 3 (2 to 6), sheet 3 of 3 (8 to 11),
manager 3 of 3 (48 to 49), one Sonnet 3 of 3 (51). In the chains 1 of 3 (22 to 27), and 9 to 14 shots were rewritten: in running text a change has no place of its own.
One fault more was found and repaired after it: contract films also corrected old known faults in other shots for that note. A note now mends only what it broke itself.
## The second kind: subtitles that read the change log
Five runs each way. Faults by code: words missing or not on their picture, a number parted from its noun, a label or a face covered.

| way | runs without a fault | faults | credits | share of Sonnet | seconds |
|---|---|---|---|---|---|
| **contract, line_lead** (Sonnet cuts the words) | **5 of 5** | 0 | 34 | 88% | 58 |
| contract, round | 3 of 5 | 0.6 | 11 | 0 | 69 |
| **contract, side by side** | 3 of 5 | 1.0 | **7** | 0 | **40** |
| contract, line_review / side_review | 2 of 5 / 2 of 5 | 1.2 / 2.2 | 36 / 38 | 67% / 69% | 125 / 95 |
| contract, line / line_check | 1 of 5 / 1 of 5 | 2.4 / 2.6 | 6 / 15 | 0 | 57 / 141 |
| chain of notes | 0 of 5 | 3.0 | 19 | 0 | 155 |
| review / one Sonnet / sheet / one Haiku | 0 of 5 each | 3.2 / 3.4 / 3.8 / 4.2 | 100 / 108 / 12 / 11 | 81% / 100% / 0 / 0 | 190 / 63 / 91 / 88 |
| Sonnet manager | 1 of 5 | 7.8 | 116 | 87% | 161 |
| chain_plan / chain_form | 0 of 5 | 8.8 / 21.8 | 20 / 16 | 0 | 154 / 128 |

Here the parts share neither space nor time, so side by side is as good as one after the other and quicker.
## Which way for which job
The engine makes the choice by itself: a job says what it is like (`about`), the first row that fits names the way (`CHOICE` in `engine/block_design.py`, a new finding is a new row, no code).

| the job is like this | way | stands on |
|---|---|---|
| code cannot join tables yet, still being built / steady | one Sonnet / one Haiku alone | measured |
| something new is drawn | Sonnet makes the first table | guess |
| still being built, only eyes can check it | the line with a Sonnet reviewer | guess: it alone named faults without a check |
| still being built | the line, first table by Sonnet | measured on both jobs |
| steady, the parts share nothing (words, cuts, colours) | side by side | measured on subtitles |
| steady, one thing depends on another (camera on things) | the line, all Haiku | measured on shots |
**For lead 1's Animator, one line in its step:** `"block": block_design.block_for(block_jobs.JOBS["minecraft shots"], "building")`. It gives `shots` and `anim_log` in his form. No worker redoes the whole job any more (that had cost 443 and 534 credits).
## Video 3 of "Minecraft Short": things of many pieces (afternoon)
Lead 1's own try with this block fell ("the car is a red slab, the elephant a grey plate, no water anywhere"). Three holes were mine: the tables had no word for a thing of many pieces, none for water in the ground or "through his eyes", and the worker who places things never read the places.
**The road now:** plan -> *list* (Haiku) names the things of many pieces the plan needs -> code looks on the project's shelf (`engine/shot_shelf.py`) -> *build* (Sonnet) makes only what is missing, one piece each, 14 to 41 credits -> code measures it and puts it on the shelf
-> *things*, *acts*, *cameras* place, time and move it by its name and never see how it is made -> code joins. Filmed on video 3's real plan, 25 shots, 11 runs (2,455 credits), beside lead 1's finished stills:

| way | credits, new things to build | credits, things on the shelf | shots right / weak / wrong (one film each, my eyes) |
|---|---|---|---|
| Sonnet writes all the code (lead 1, first write) | 507 | not measured | his Stills checker named 8 shots; the stills beside mine are the later, corrected ones |
| the line, first table by Sonnet | 434 to 529 | 329 to 373 (worked out: the run without its building) | 15 / 9 / 1 |
| the line, all Haiku | 186 and 203 | **48** (the only one that finished; two broken off by the usage limit at 52 and 61) | 11 / 6 / 8 |
| all Haiku, first table three times | 126 to 277 | 82 to 95 (worked out) | not filmed |

- **Both** now show the car, three cars on one hand, the elephant, the bucket and its water, the tower of ten blocks, water in the hole.
- **All Haiku, wrong:** 3 (no block on the stone), 12 (the hand cannot be read), 14 (he is out of the picture), 16 (water not seen), 19 (water stands above the ground), 20 (the spider stays small), 21 (the camera is inside the water), 23 (drinking cannot be read).
- **First table by Sonnet, wrong:** 7 (the car comes down over him). Weak: 8, 11 (the elephant hardly glows), 12, 13 (no cloth), 16 (the corner does not refill), 18, 20, 21, 24.
- **Can the Animator go to the line now?** Not yet on Haiku alone. With the first table by Sonnet: yes as a trial, on ONE condition: the project's shelf already holds its things. Then it should save about a third (329 to 373 against 507; worked out, no such run was made with a filled shelf). For a video full of new things it saves nothing.
- Joined a last time by code after repairs, before filming: the credits are of the runs, the pictures of the same tables with the repaired join. The last repairs (shelf lock, things check) were not run with models.
- Found on the way and repaired: two videos of one project at work at once lost each other's things on the shelf. For lead 1: `flow_tools_mc.py` needs nothing; the things built here carry `states` on the shelf, his own do not.
- Pictures: `pictures/video 3, all Haiku (48 credits) beside lead 1.jpg`, `pictures/video 3, first table by Sonnet beside lead 1.jpg`.
## What the pictures show
`pictures/shot 11 from every way.png`, `shot 14 from every way.png` (eight ways, contract 3), `shot 11, fourth contract.png`, `shot 8, fourth contract.png`. One run a way, stills only.
- **Shot 14 (the cake):** the contract films show the plan as well as Sonnet alone. With one Haiku, sheet and chain the held cake hides his face.
- **Shot 11 (the milk), contract 3:** he stands in front of the stack and hides it in all three. Code found no fault. Now it is a check, and in contract 4 he stands beside it in 5 of 5.
  Still weaker than Sonnet alone: one bucket instead of three (only the film with the Sonnet reviewer has three), he does not look up, his hug is two stretched arms.
- **Shot 8 (the giant button):** good in no way. Labels lie on each other or on the subtitles' row; in the cheap films the giant hangs there from the start.
- Labels cut by the edge came from the join (letters are wider than it thought): repaired, filmed again, whole.
## Not proven
- Nobody has watched any of it move. The facts are what I chose to measure; near 25 of 27 most ways look alike, and 3 to 6 runs a way cannot rank neighbours.
- The contract needs a small kit by code (the join, 160 lines) that a strong model wrote once: that price is not in the table. It can only show what its words can say (22 poses, 9 verbs).
- "Something new is drawn" was not tried. The ladder up to Sonnet (rescue) was switched off in all runs of the tables, on purpose.
- One plan, one kind of video. The subtitles were never laid on a film. Whether a warmer pose or a better picture came from a way or from chance: one film a way cannot say.
## Where things are
`engine/flow_block.py` (the block: beside, hears, into, sends, patch, follow; the talk written down) | `engine/block_design.py` (`WAYS`, `way()`, `CHOICE`, `block_for()`) | `engine/block_jobs.py` (the jobs as data) |
`engine/flow_block_mc.py`, `flow_block_subs.py` (joins and checks by code) | `python tools/test_block.py` (64, free) | beside this: `run.py`, `measure.py`, `measure_subs.py`, `follow.py`, `notes.py`, `sheet.py` |
every film, its ledger and its talk: `cache/talking/videos/`. 197 films, 1,605 calls, 15,220 credits with the notes; the two tries for lead 1: 977 more; video 3: 2,455 more.
