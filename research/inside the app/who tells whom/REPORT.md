# Who tells whom: how Opus, Sonnet and Haiku talk inside a workflow
The night of 28 December 2026. Written while it happens; the state of each part stands at its head. For another Claude chat to read and sum up for the owner.
**[mine]** marks a judgement that was Claude's, not the owner's.
**Since midday of 28 December the films and records named here as `cache/...` lie in `D:\App old, 28 December 2026\cache\...`; the workflows are in git at the tag `before-the-workspace`.**

## The short version (written last, 05:35, about four hours after the start)
**What each step cost, one film, exact credits (1,000 = 1 dollar):**
| Step | best run | together | Opus | Sonnet | Haiku | against step 1 |
|---|---|---|---|---|---|---|
| 1. one Opus alone | 1 again | 3,864 | 3,864 | 0 | 0 | 100% |
| 2. Opus over Sonnets | 2f | 1,667 | 309 | 1,358 | 0 | 43% |
| 3. Opus over Sonnet managers over Haikus | 3h | 1,095 | 309 | 744 | 42 | 28% |

In 2f and 3h the plan is the one Opus wrote for 3c (309), counted here in full. Not in it: the skills, the kit and the style that Opus made once from step 1 (about 4,740, an estimate). Steps 2 and 3 stand on them. No Sonnet ever wrote a piece in a Haiku's place.
On stills all of them stand near step 1; step 1 is still the fullest picture (the ground behind the band, the drawn toothbrush, five photographs at once), 2f the tidiest of the cheaper ones, 3g and 3h a little rougher **[mine; stills only]**.

**What was found about talking:**
1. **Say what is meant and what must not happen; leave the numbers to the one who can see.** Opus, asked for a full table, works out numbers blind, the manager copies them, the Haiku copies them: paid three times. Asked for meaning, seconds and limits, Opus cost 309 in place of 517 to 1,076, and on stills the films stayed near the same level **[mine]**.
2. **What Haiku is given in full it builds in full; what it chooses itself is often a little wrong.** One Haiku carried 13 jobs with 53 things in one answer without losing one, when every number was given. Left to choose, it made many small faults (a cut-out too wide, a cold window although "no blue" was ordered). The stranger and dearer faults began above it: a wish without the word that does it ("one unbroken man"), a thing mentioned without "somebody else makes it", two orders that cannot both be. **(Corrected after the outside reading; I had written "Haiku was hardly ever the reason". By that count, of 38 visible faults in four runs of step 3, 13 began in Opus's plan, 10 in a Haiku's own choice, 5 in a Sonnet's order, 4 between two parties, 3 in the reviewer's wish, 3 undecided.)**
3. **The small one often knows, and needs a way to say it.** Haikus did the sum nobody above had done and were right each time that I checked. Before there was a way up, the code threw that sentence away.
4. **A check is an order.** A small worker obeys it more than the meaning. My false checks bent films, cost about 90 credits in one layer alone, and were believed by managers too. A check must say what it measured and which ways out there are.
5. **A fault caught beside the one who made it cost 1.3 credits; the same fault caught by the reviewer of the whole film cost 47.**
6. **The change log works between blocks:** a manager read there that the speaker's worker had already drawn two words, and did not order them again.
7. **The money now sits with the managers, not the workers.** In 3h Haiku is 5% of what is spent below Opus, the five first orders alone are 55%. Telling the managers to think less saved about a tenth.
8. **The reviewer finds real faults, but its word on where they began, and on how bad they are, is not to be trusted.** Allowed to say "finished" it did so in 2f and 3g.

**Three things that were my own mistakes and touched results:** checks that could not see letters (2a to 2d), checks that gave false alarms (2e to 3e), faults of another layer given to the wrong worker (3c, 3d, 3f). Each stands below where it happened.

**What somebody who did none of the work found** (`OUTSIDE READER.md`, 64 visible faults in seven runs, each traced to its beginning): 41 of the 64 were still in the finished films, 8 were named by no reviewer, and all five that began with a wish of the reviewer are still there. The three changes that reading supports best: every order in two lists, "you make" and "others make"; the neighbour's measured numbers (head, chin, depth) before an order is written; one door for remarks, and a last look at the whole film against the plan after the last correction. I checked six points where that reader contradicts this report against the record and the pictures: the reader is right in all six, and the places are corrected below.

## 0. What has to be known before any number is read
1. **Until 02:08 the app could not call a model.** (From then on it could: Claude Code was logged in again; see the table in 2. What follows holds only for the FIRST making of step 1 and its hand-down.) Claude Code on this new PC is not logged in ("Not logged in · Please run /login"); only the owner could do that. The app ran all the same (its workflow, order, gates, checks, filming, records), but each question to a model was laid out as files and answered by a helper of the Claude session that led the night (`engine/by_hand.py`, switched on by `BY_HAND=1`, otherwise unused). **[mine]** The other choice was to stop until morning.
   What this changes, against a normal run of the app:
   - A helper is told more than its order: this folder's CLAUDE.md, the list of skills, the list of tools (about 60,000 tokens). They were told to leave it aside. Whether all did cannot be proven.
   - The effort (how long a model thinks) could not be set per agent. Haiku in the app runs without thinking; tonight it may have thought.
   - **Credits are therefore estimates**: tokens counted in each helper's transcript, less that extra text, at the app's own price list; for one-answer calls the letters of order and answer, divided by 3.6, thinking not counted. What was really used is higher and stands in `cache/by hand/<number>/helper.json`.
   - Seconds include the time an order waited to be handed over.
2. Nobody has seen these films move or heard them. Everything below about looks was judged on stills.
3. The lips of the man do not fit the words (free footage). Known from the start, no fault of any step.

4. **The owner's word during the night (01:48): no Sonnet rescue.** In step 3 a Sonnet never writes a piece in a Haiku's place. A piece that fails three times goes back to its manager, who mends his ORDER; a fresh Haiku tries that; what still fails stays as it is and is written down. That the manager may write the order anew is Claude's reading of it **[mine]**. In force before step 3 ran for the first time.

## 1. The set-up
- The piece: 0:00 to 0:24.9 of `D:\intro.mp4` **[mine]**: it ends on a finished sentence and holds five moments with different effects. Film: 1280 x 720, 30 pictures a second **[mine]**, the reference's own sound untouched.
- Resources and licences: `RESOURCES.md`.
- The same piece in all three steps. Handed on from step 1: skill texts, the kit, the style. Not handed on: step 1's finished moments, so that later steps do not merely copy **[mine]**.
- Record of what happened: `cache/record/<video>/record.jsonl`, by code. Record of why: the decision log of each video, by the models.

## 2. When the app was changed
| Time | What | Results before it |
|---|---|---|
| 01:36 to 01:38 | `engine/record.py` (record of every call), `engine/bench_piece.py`, `piece_work.py`, `flow_tools_piece.py`, `kinds/piece/` (the boxes of tonight); one line each in `crew.py`, `flow_block.py`, `tools.py`, `flow_tools_studio.py` | none |
| 01:42 | `engine/by_hand.py` and two lines in `flow_app.py`: orders answered by helpers | none |
| 01:48 | the Sonnet rescue taken out of step 3 before it ever ran (the owner's word) | none |
| 02:08 | Claude Code logged in: every new call goes through the app itself, credits exact, effort as set. The bridge is off (`cache/by hand/OFF`) | step 1, first making |
| 02:30 | a bug of mine in `piece_team.py` stopped 2a before its first Sonnet; repaired, nothing spent | none |
| 02:32 | way 2d added | none |
| 04:21 | in the first 0.75 s of a scene the checks leave the leaving man out; "his head covers" names both ways out; every job carries its depth | 3c (its Words) |
| 04:32 | "his head covers" from 10 to 15% of a word | 3b, 3c, 3d |
| 04:38 | new check: a thing that is seen last long before its seconds end | everything up to 3e's Man |
| 04:41 | words that are just being wiped away with their scene no longer count as lying on new ones | everything up to 3e |
| 05:07 to 05:15 | "made by others" in the orders; a fault in another layer goes to the film's reviewer and no longer to the first worker at hand; a worker's words beside his code are read; a thing drawn by two layers is found; the check of the whole film leaves out the scene that is just going | everything up to 3g (3g's reviewer may have had parts of it) |
| 04:58 | a correction brings its new box; code writes the layer's name; the manager is told to name `through: true` where a thing outlives its scene | everything up to 3f |
| 04:48 | two texts of the same name in one layer are compared too | everything up to 3e; 3f: its Words began before |
| 04:13 | from 3c on: a reviewer that may say "finished" and keeps a list for the next film apart; whoever compares gets the plan's picture and the mender's doubts | none finished |
| 04:11 | two false alarms out of the checks (light has no names; a line whose letters are not there yet) | 2e and 3a had them; 3b from its light on without |
| 04:02 | a way up for the worker (`up: yes`), later try kept in place of the first; from 3c on (the second also in what was left of 3a) | none finished |
| 02:51 | checks see the letters; two new ones (words behind his head; closer measuring where a scene changes); kit version 2; clips shown at six seconds; old and new compared after a mend | everything of step 2 so far (2a to 2d) |
| 02:39 | an order may hold for "all" moments | plans of 2a to 2d |

## 3. Step 1: one Opus makes the piece
**First making** (video `phone_step_1`, 01:43 to 02:08, through the bridge): 25 minutes, 40 requests, about 80 tool calls. Credits: about 6,640 (estimate for the app), 7,580 really used with the extra text. All Opus.
- What it was given: `engine/kinds/piece/maker.md`, the list of material, the reference to look at. Nobody planned for it and nobody looked after it.
- What stands (seen on stills only, sheet `cache/night28/dry/step1.jpg`): all five moments, with the words behind the head, the door with the crowd, the orange band, the black and white cut-out, the stacked labels. **[mine]** Beside the reference it is close in light, letters and layers. It is also close to a COPY: nearly every picture is the reference's own idea at the same second, although the order said "not its pictures copied one by one". That is how it read the job, and it makes the yardstick a strong one.
- What it says itself is weakest: the crowd is nine cut-outs of one clip; no toothbrush (tap and bottles instead); a loop of white line in the hair at 13 to 17 s; he hardly moves from 17.7 s on.
- It reported by itself that it had done a few things outside the rules of the bridge (one test picture, listing the material folder); none touched the result.

**Second making** (video `phone_step_1_again`, begun 02:08, inside the app, nothing told of the first): so that the yardstick has exact credits like steps 2 and 3, and to see how much one Opus differs from itself **[mine]**.
Result of the second making: finished 02:37, 28 minutes, **3,864 credits, exact, all Opus**; two million tokens read, 79 thousand written. On stills (`cache/night28/dry/step1b.jpg`) the same level and again nearly every idea of the reference; differences: the man looks the other way with the words before him, a toothbrush drawn over the tap, PHONE stands free of the head. **This is the yardstick for cost.** The first making's 6,640 was an estimate of another way of calling and should not be compared.

**What it handed down** (02:09 to 02:25, about 4,740 credits, estimate; folder `handed down/`, a copy). Once for a kind of film, not for each film.
| Piece | What |
|---|---|
| `works.json` | five kinds of work: places and passages, the man, photographs and people, words, light and grain; which one begins after which |
| `kit.js`, `kit.md` | 17 functions made general out of its page (a doorway with a crowd, letters that burn in, rolling labels...). Every example of kit.md was run by code with the real material: no complaint |
| `style.md` | the look in numbers |
| `<work>.md` | a skill each: what must be known before beginning, steps, what went wrong and what cured it, how one sees that it is good |
- Asked for: "no word, no second and no place of this piece in the kit; examples may name things of this piece". What came of it: the kit is general, but **the examples in the skills are step 1's own numbers** ("DON'T LOOK AT" at x 58, y 162, second 0.04). So steps 2 and 3 are helped by the finished film itself. Their closeness to step 1 proves less than it seems; only another film would show what the skills carry alone. Left as it is, because the owner's rule is that skills are made from how the one Opus worked **[mine]**.
- Opus named by itself what a smaller model will get wrong first: the man's second in his clip; invented seconds; things begun before their passage; words over his face; too much at once. Checked further down.

## 4. Step 2: Opus over agents of one Sonnet each
How it runs: Opus gets the words with seconds, the five kinds of work, kit, style, material, two sheets of stills, and writes plan and orders. Each agent (one Sonnet) gets its order, its skill, kit, style, material, the words, and what those before it have put where (measured by code), and writes one layer. Code runs it, measures it, sends faults back (at most three times); it sees stills of its own layer once. All layers together; a Sonnet reviewer looks at stills beside the reference, names faults and whose they are; those agents mend; two rounds at most.
| Way | What Opus writes | Why it is tried |
|---|---|---|
| 2a prose | a brief in words, everybody reads the whole plan | the natural way; shows what is lost when nothing is asked for in a form |
| 2b table | one row for each thing: seconds, box, word it arrives on, over and under what, what is free; each agent reads only its rows and the boxes of its neighbours | numbers instead of words, less to read, no thing without an owner |
| 2c ask | the table, and before the work each agent says in one short call what it understood, assumes and asks; Opus answers all at once | what is assumed without being told comes out before it is built |

### What was seen while the four ways ran
2d was added at 02:32, after reading 2a's plan: **idea** = Opus gives meaning, seconds and limits, without having seen the kit; places, sizes and calls are Sonnet's. Why: 2a and 2b both turned out to be the same pole.

1. **Opus does the agents' work whenever it knows their tools.** Asked for "a brief in words", it wrote kit calls with keys, crops, sizes and seconds. The Sonnet of "places" copied them into code and added comments. Prose or table made little difference to that; the table was longer (25,800 against 15,700 letters) and no cheaper (593 against 517 credits).
2. **Opus's numbers are partly blind.** It sees one small still of each clip and none of its own plan. Wrong in 2a, each found by a Sonnet that looked at stills of its layer once: the crop of the empty wall (it showed the wrong piece of studio), the olive ground (light 0.5, nearly black, made 1.3), YOUR and PHONE at the left and right of the head (moved 20 and 30 points outward), the crowd that should close "until hardly any white is left" (the kit's crowd cannot; six more figures added), two crops of clips. In its decision log Opus had named two of these as assumed ("estimated from the still").
   So the fault begins in Opus's assignment, and the Sonnet mends it silently: nothing goes back up, and the plan keeps the wrong number.
3. **The look at its own stills is where a Sonnet judges.** 5 of 9 looks changed something that mattered, 4 answered KEEP. It costs as much as the writing, 55 to 109 credits, because the whole talk (kit, style, material: 17,000 to 24,000 tokens) is sent and paid again. Cure prepared: one shared text, word for word the same for all agents, kept and read again at a small part of the price.
4. **My form and my check contradicted each other** (the same fault as in the older `rescues.md`): the table had no way to say "for the whole film", so Opus wrote "A-E" for the grain, the check refused it, and Opus wrote the whole plan again in 2c and 2d (about 300 credits each time, estimate). Repaired at 02:39: a row may have the moment "all".

5. **Asking back works (2c).** Five short calls (43 to 63 credits each) and one answer of Opus (about 180): 433 credits in all, a third of what the agents' work costs. What came out before anything was built:
   - Opus: "My layer rule was wrong": its plan put the coloured light over the man in one place and under him in another. Two agents had noticed independently.
   - Two lines of words would have stood in the same place for 0.08 s; Words had worked it out from the seconds.
   - Man had assumed the clip's lips must fit the voice (his skill says so; a rule handed down that does not hold for free footage) and asked; Opus said no.
   - Things asked for the second in each clip at which the hand is at the face. Nobody could answer: **neither Opus nor the Sonnets had seen the clips except as one still**. That is a hole in the material, not in the wording.
   About a third of the questions repeated what the order said **[mine, by reading]**.
6. **The reviewer can make a film worse (2b).** Chain: the kit's crowd clumps into black lumps (also in both films of step 1) -> the reviewer wants "each figure with a head and two separate legs", which the kit cannot do -> the Sonnet draws its own figures -> a row of door signs stands in the finest scene. Began in: the kit, then the reviewer's "wanted". Nobody compared old and new. Options: let the reviewer know the kit (dearer, and it judges less freely); forbid own drawing (loses the good cases: the toothbrush got better that way); show both versions to somebody who made neither, and take back what became worse. Chosen: the last **[mine]** (`compared()` in `piece_team.py`), in use from 2e on.
7. **Opus without the kit (2d) orders what the kit does not have** (a camera that pushes past the man, a white wall that pushes the band away). Sonnet then writes its own code: "places" cost 325 credits against 160, "things" 264 against 170. Opus became only a little cheaper (541 credits, one refused plan in it).

8. **Nobody sees the last correction.** After its second round the reviewer sends notes, the agents mend, code checks that the page runs, and the film is made. In 2b and 2a the drawn cartoon crowds came in exactly there (2b: 02:44, 2a: 02:43 to 02:45). The mends are also made without a look: one call, no still.
9. **One fault followed from end to end: the mascara without a brush (2b).**
   - 02:33 Things starts the clip at second 4.0. It had one still of the clip and no way to know when the brush is there. Began in: the material handed down.
   - 02:39 The reviewer sees a bare eye at 10.4 and orders "a start second in the clip where the brush is there". Right, and no help: it does not know that second either.
   - 02:40 Things guesses again: 1.0. At 1.0 the brush is at the lashes, at 1.48 (what the still at 10.4 shows) the wand has just lifted above the crop. Nobody looked.
   - 02:42 The reviewer: "still only a bare eye".
   - 02:44 Things gives up on the clip ("I cannot see the clip, so I could not be sure that any second keeps its brush in frame") and draws a wand over the eye.
   Four calls, about 420 credits with everything else they carried, for one number that a strip of the clip would have shown. I first suspected the kit or the camera and checked: both show the right picture.
   Cure from 2e on: every agent gets the clips of its own orders at six seconds each, and Opus gets all clips so.
10. **The reviewer's own guess of where a fault began is unreliable.** The black crowd is "plan" in 2a and "agent" in 2b; it is the kit's `crowd` in both, which neither reviewer knows. Its eye for WHAT is wrong is good (I found every "big" fault again on the stills); its word for WHY should not steer the work.

11. **The code check was blind, all of step 2 (my fault, found 02:50).** The kit draws letters on a canvas, so the page's measuring found every word's place but never its TEXT, and all three letter checks (out of the picture, one on another, out of its box) look only at things with a text. "No Sonnet ever failed a check", which I had noted as a finding, meant nothing. With the repair the same check finds, in ALL four films, YOU WOULD NEVER LET on top of DON'T LOOK AT at 3.0 to 3.2 s; in 2d also words behind his head. The reviewers had named these; each cost a Sonnet call that code gives for nothing.
   Lesson for any workflow: a check that never fails must be shown a wrong thing once before it is believed.
12. **Three faults that everybody tried to talk away were in the handed-down tool.** The black lumps (kit: people at random places, black on black), the murky hall crowd (kit: no setting for its light), the black hook at his headphones (a patch that step 1's Opus had drawn for ITS seconds of the clip, 5.6 to 8.9, lying wrong for others). Reviewer and agents spent about ten calls on them and ended with hand-drawn dolls. Nobody below Opus could change the kit, and **no one had a way to say "the tool is at fault"**: the form offers only plan, agent, between.
    Repaired by me at the source, in a second copy (`handed down 2`; step 1's own stays as it was): people in three rows, each with a place and a thin light edge; `crowd_light`; the patch off; words tell their text to the measuring. The reviewer's form gets a fourth answer: "tool".

### What the four ways cost and what the reviewer found
Exact credits, all inside the app, same kit (version 1), same blind checks. Haiku: 0 everywhere in this step.

| Way | together | Opus | Sonnet | of it: reviewer | of it: mending | big faults seen, round 1 then 2 | "began in the plan" |
|---|---|---|---|---|---|---|---|
| step 1 again (Opus alone) | 3864 | 3864 | 0 | 0 | 0 | - | - |
| 2a prose | 2277 | 517 | 1760 | 179 | 780 | 5 then 4 | 5 of 8 then 3 of 8 |
| 2b table | 1938 | 593 | 1345 | 172 | 420 | 3 then 4 | 3 of 7 then 3 of 8 |
| 2c table, asks back | 2776 | 1076 | 1700 | 164 | 585 | 3 then 4 | 1 of 8 then 0 of 8 |
| 2d idea only | 2695 | 541 | 2154 | 154 | 833 | 5 then 4 | 1 of 8 then 1 of 8 |

- **All four are cheaper than one Opus alone** (3,864), by 28 to 50%. A good third to half of the Sonnet money is mending, and the big faults hardly became fewer: 5 to 4, 3 to 4, 3 to 4, 5 to 4. Mending as it was done here (one blind call each) bought almost nothing. Not in the price: writing the skills and the kit once (about 4,740, estimate), which later films would share.
- **Table against prose:** no difference in price for Opus; the Sonnets' part is a quarter cheaper with the table, mostly because less was mended in this one run. One run each: that is a hint, not a proof.
- **Asking back** costs about 1,080 for Opus in place of 520 to 590 (300 of it is the plan written twice because of my form). What it seems to buy: one fault "from the plan" in round 1 in place of five and three (in the reviewer's own word, which is unreliable, see 10); YOUR stood free of his hair at once.
- **Idea only** moves the money from Opus to Sonnet, and the Sonnets build with their own hands what the kit has.
- On the stills all four stand close to step 1 in layout, words and seconds. None is better than step 1's on the stills **[mine; stills only]**. The weakest spots everywhere: the people (black room, hall), the small photographs, the ground behind the band.

### 2e: the same with everything learned (table, questions first, kit 2, clips at six seconds, checks that see letters, old against new, one shared text)
Why tried **[mine]**: to see how far step 2 gets when the causes are repaired and not the pictures.
- The checks found two real faults in Words at its first try (YOUR 35 points behind his head; two lines on each other at 2.9 s); it mended both in the same talk for 55 credits. **(Corrected 04:50: the second was no fault. The old line was just being wiped away; it was a false alarm of my check, see 3d, point 4. So the 55 credits were half wasted.)** In 2a to 2d the reviewer had to find them and a new call to mend them (77 to 130 each).
- One text shared by all agents: second questions cost 37 to 65 credits in place of 54 to 109. The writing itself is as dear as before: what a Sonnet writes is most of its price.
- Things started the clips where the thing is really seen, except the mascara (kept its first choice; the reviewer again saw a bare eye).
- **The reviewer fills its form.** It may name up to 8 faults, and it named 7 or 8 in every round of all five films, whatever the film looked like. Its text even says "None is a good answer"; it never gave it, because the reference beside it always has something more. So the second round always finds "big" faults again and mending never ends by itself; only my limit of two rounds ends it.
- **It takes frozen movement for faults:** the "stray white dash under YOU DIDN'T DO" (three films) is the paper label opening, two pictures after it began. Code chose that second, and nobody told the reviewer.
- Old against new was asked at every mend. In 2e it kept the old one once (the places, 04:03:18; **corrected**, I had written "the new one each time"), so the see-through people stayed. Over all runs: 34 times the new one, 2 times the old.

## Step 3: a Sonnet manager and Haiku workers in every agent (no Sonnet ever writes a piece)

### 3a: orders in plain words (Opus's table, questions, kit 2 as in 2e)
1. **The order IS the code.** For "places" the manager wrote 7,802 tokens (117 credits), among them nine complete calls of the kit with every number; the Haiku wrote 720 tokens (1.3 credits), the same nine calls. For "man" the same. The Haiku is a typist here: nothing is left for it to decide, therefore nothing fails, and nothing is saved. Began in: my instruction to the manager ("whatever must be judged is judged by you") together with a kit whose calls are as short as a sentence about them.
2. **How much one Haiku carries:** nine calls over all 25 seconds with four passages, right at the first try, 3 seconds, 1.3 credits. With complete orders the size of a job is not the limit.
3. **All eight first tries in Things and Words failed for one reason:** each manager had given the layer a name of its own ("mind_labels"); the check only takes the agent's id. No one had told the managers. Began in: my manager text; the order and the check contradicted each other, as in `rescues.md`.
4. **A Haiku understood the fault and nobody heard it.** Words, the lines at the left (22.6 s). Opus's plan: line 2 "to 22.68", line 3 "at 22.70", same place. The check: "stand on each other". The Haiku tried three times. Its manager, asked for a new order, was shown only the old name fault (a bug of mine: the first of two equally bad tries was kept) and wrote the same numbers again. The next Haiku answered in words: "I can't change this one as asked. The order fixes every text, second and number ... you could give tell2 a `to` of 22.60". It was right, and the code threw the sentence away because it held no code block. Six Haiku calls and one manager call for nothing. And the check itself was too strict: at 22.6 the third line has no letter yet.
   So for one harmless spot: the plan (two numbers 0.02 s apart), the check (counts an empty line), the manager (repaired what he was shown), my bug. Only the worker had it right, and had no way up.
   Changed for 3c: a worker may begin with "ORDER: ..." and that goes straight to the one who wrote the order.
5. **The check in "light" was false** (mine): light and grain carry no name in the kit, the check wanted one. Three Haikus were sent back six times each and three managers wrote new orders for pieces that had nothing wrong, about 90 credits. Repaired 04:11 (before 3b's light).
6. **Correcting is where the split pays.** One mend: the manager 32 to 52 credits and the Haiku 1.2 to 1.8, against 107 to 137 when a Sonnet mends its own layer (2e).
7. **The reviewer contradicts itself.** Round 1: YOUR is covered by his hair, "set at size 72 instead of 85". Round 2: YOUR is "much smaller than in the reference ... about 105 instead of 85". Both were carried out.
8. **A meaning bent, step by step, with everybody doing his part (the studio became a bedroom).**
   - The plan: moment A in a dark studio; the bedroom comes at 2.9 s as the surprise.
   - The material has no empty studio, only a black corner of the man's own clip. (Began here: I gathered the material and nobody told Opus that this corner holds nothing.)
   - Reviewer, round 2: "take another object-bearing area of a clip that shows neither man nor microphone".
   - Manager of the places: takes the bedroom clip, mirrored. It writes down its doubt: "The viewer will not clearly recognise it as the same room. This needs a check on the next viewing."
   - There is no next viewing after round 2. The one who compares old and new does not know the plan, sees "a lamp, table and headboard" and prefers it.
   - In the film he sits before a bed from the first picture. On the stills one sees it at once.
   Changed for 3c: whoever compares gets what the plan wants to be seen at these seconds, and the doubts of the one who mended.
9. On the stills 3a stands level with 2e **[mine; stills only]**: Haikus as builders cost no quality that I can see there, when the order is complete.

### 3b: aims in place of calls, three Haikus build each job, a Sonnet picks (the same plan and answers of Opus as 3a, copied, so that only the level below differs)
Why tried: 3a's orders were the finished code. Here the manager writes what is meant and the limits; the numbers are the worker's, who sees the clips at six seconds each.
1. The manager writes less, but not much less: 104, 70, 89 and 110 credits against 117, 67, 118 and 126. Most of its price is thinking, not the order.
2. The Haiku decides and it goes well: "places" right at the first try in all three takes (with crops chosen from the stills). At 22.6 s, where 3a stood still for six tries, take A put the lines apart at its second try, because the numbers were its own to change.
3. **Three takes of one model on one order are the same take three times.** The pickers: "almost indistinguishable", "nearly identical", "practically identical", "taken on a tie", in 8 of 10 picks. Three takes and a pick cost about 10 to 20 credits a job and bought one real difference (a take that lost the man altogether). For real choice the takes would need different ideas, not different dice.
4. Faults that came with freedom: a line of words sent out of its box, YOUR MIND behind his head. Code found both, two of three takes mended them or were dropped.

### 3c: each thing decided once, by the lowest one who can see it
Why tried: until here every number was written three times (Opus works it out blind, the manager copies it into an order, the Haiku copies it into code). In 3c Opus gives meaning, seconds and limits and gets only eight lines about what the kit can do; the manager gives aims; ONE Haiku a job finds the numbers, with the clips before its eyes, and may say "ORDER: this cannot be". No round of questions before the work. The reviewer may say "finished".
1. **Opus's part fell from 660 to 1,080 credits (2a to 3a) to 309.** The plan is 16,000 letters in place of 30,000 and holds what only it can know (why the phone clip is NOT used; that a drawn toothbrush would look poor among photographs; silence of letters before YOUR MIND).
2. **The way up was used four times by the Haikus of Words**, always with something true: "the word makeup is said until 10.84, but the band leaves at 10.7"; "a line of this size will always cover part of him".
3. **My check bent the film, and everybody below obeyed it.** At 3.0 s the bedroom arrives and the man of the scene before is just being wiped away; the check still counted him.
   - The Haiku made YOU WOULD NEVER LET smaller three times (1,200, 1,100, 700 points) and then said that it cannot be.
   - The manager, asked for a new order, believed the check and split the line: YOU WOULD at the left, NEVER LET at the right of a man who is not in that scene. In its log: "the words stay clear however high his head reaches".
   - Nobody of them could know better: neither the order nor the check says who is in the picture at that second.
   The same with the labels of YOUR MIND: they belong IN FRONT of him; I had told the managers to give no depth, the check said "his head covers", and the Haiku made the point of the film smaller (382, 313, 244 points) to get out from behind him. Its manager found the true cause by thinking: "his head covers even the label at y 664, far below a chin at about y 550, which points to draw order rather than position."
   Repaired 04:21: in the first 0.75 s of a scene the check leaves the man out; it names both ways out ("beside him, or in front of him: 50"); every job carries its depth.
   **The lesson that matters more than the fault: a cheap worker treats a check as an order that counts more than the meaning. A false check is therefore worse than none, and what a check says has to name the ways out.**

### 3d: 3c's plan again, with depth in the job and the check repaired
1. **What it cost: 998 credits, with 3c's plan copied; with its own plan (309) it would be about 1,307.** 3a cost 2,348. Stage by stage: five managers 496, reviewers and corrections of a whole film 385, Haiku 54.
2. **The speaker was missing for the whole last scene (18.8 to 24.9 s), and four places passed it.**
   - The manager's order said it: "One unbroken man from 10.7 to 24.9". It did not say HOW, and the kit's text says that a thing leaves with its scene unless it is given `through: true`.
   - The Haiku forgot that one word. The fault began there **[mine]**.
   - The check of the single piece passed: it only asked whether the thing is seen SOMEWHERE in its seconds.
   - The check of the pieces together and the check of the whole film passed as well.
   - The reviewer of the whole film saw it at the first look. Its manager found the true cause, one Haiku call mended it. Price of the way round: 47 credits.
   Repaired in the app at 04:38: "your things are last seen at 17.4 s, your seconds run to 24.9". Proven on the Haiku's own code of that moment (it is caught) and on 19 good pieces (no false alarm). Runs up to 3e did not have it.
3. **A check can be wrong a second time, in the same place.** "YOUR/PHONE: his head covers 50 of 459 points" was sent back six times. The manager answered: "The order wants both words behind him and allows up to one hidden letter; about 11% of a five-letter word is less than one letter", kept its order and named the check as the place where the fault began. It was right. It is the first time in the night that somebody below could say "the tool is at fault", because the form of the answer now offers that. The limit went from 10 to 15% (04:32).
4. A third false alarm: at 3.0 s the words of the old scene are being wiped away while the new ones arrive, and the check called that "stand on each other". Repaired 04:41. **(Corrected: false only where the scene goes with a quick wipe, as in 2f, 3f, 3g and 3h. In 2a, where it fades, and in 3a the new YO really stands on DON'T LOOK AT for a moment; looked at in stills of 3.1 s. My repair makes the check blind to that. It would have to tell a fade from a wipe. Not repaired.)**
5. **My own proof of that repair failed at first, and I had already written "proven" here.** Words laid on each other on purpose were NOT reported, before the repair and after it: two texts of one layer that have the same name (the kit's default name is "words") were never compared. Repaired 04:48. Now the planted overlap is found and the finished films 2e and 3a to 3e give no alarm. Of step 2, only 2d has true overlaps (YOUR MIND at 15.4 s, REPLY TO THIS at 23.8 s); 2b and 2c had only the one at the change of scene; 2a none that the check sees (but see point 4). 3f began before this repair: its Words may or may not have had it.

### How much can ONE Haiku carry? (04:34 to 04:40, 136 credits)
Why tried: every run so far cut the work into 10 to 14 jobs because "a Haiku can carry little" was assumed by me. It had never been measured. The orders of 3a (13 jobs, 53 things on the picture that can be measured) were given again: one job a Haiku, all jobs of one agent to one Haiku, the whole film to one Haiku; three times each; ONE answer, no second try. Code compared with the finished pieces of 3a: is every thing there in its seconds, and within 40 points of its place.
| given to one Haiku | calls | things missing | in another place | credits a call |
|---|---|---|---|---|
| one job | 30 | 0 | 0 | 1.3 to 5 |
| an agent's jobs (3 or 5) | 6 | 0 | 0 | 3 to 10 |
| the whole film (13 jobs, 53 things) | 3 | 0 | 0 | 9 to 13 |

The comparison was tested on broken code: a job left out and a stack moved by 120 points were both found.
- **With an order that says everything, one Haiku carries the whole film without a loss.** Cutting the work into small jobs is not needed because of Haiku.
- What this does NOT say: that a Haiku decides well for 13 things at once. The orders of 3a are finished numbers; this is copying. The light (3 jobs) has no names and was not compared. Looks were not judged.

### 3e: all anew, managers told to think less, one shared text for all five
Why tried: after 3d the five managers are half of what is spent below Opus (496 of 998 credits), and they think with 6,400 tokens each. Two savings at once: effort low, and the 7,100 tokens that are the same for all five (kit, style, material) paid once. The plan was written anew, so 3e is also a second plan of Opus.
1. **1,273 credits with everything in it: Opus 352, Sonnet 873, Haiku 48.** The cheapest whole run of the night so far.
2. The managers cost 461 in place of 496. **Telling them to think less saves little**: 4,900 tokens in place of 6,400, and one line of text read again costs almost as little as it saves. Nearly all of a manager's price is what it writes, not what it reads.
3. The orders were no worse: 16 of 17 Haiku pieces passed at the first try (3d: 13 of 17; 3a: 2 of 13, though half of 3a's failures were false alarms of mine). In 3e the Haiku of Man did use `through: true`.
4. Both rounds of the reviewer named "YOUR MIND" first as too small and drowned, then as lying over his beard. The correction of the first made the second. This is the same seesaw as in step 2.

### 3f: 3d once more, nothing changed but the checks, to see how much is chance
1. **The same fault came back.** The Haiku of Man left out `through: true` again, in another run with an order written anew. So it is no chance: the order names the wish ("one unbroken man"), nobody names the word of the kit that does it.
2. The new check said it one second later; the Haiku mended it for 1.3 credits. In 3d the same fault went through four checks to the reviewer of the whole film and cost 47. **A fault costs about 35 times less when it is caught beside the one who made it.**

3. **The way up was used six times, each time by a Haiku that had done the sum, and it was right each time.** The reviewer of the film asked for YOUR MIND's three labels at heights that end at y 718; the manager passed the numbers on; the job's old box ends at y 685 and code enforces it. The Haiku: "the feedback's sizes stack to 168 px, which fits the order's 506 to 674 stack, but its y values push the last label to 718, outside the box. Smallest fix: keep the new sizes and stack them from y 506." Neither the reviewer nor the manager had added the three numbers up.
   **Where the fault began: between two orders [mine].** The first order gave a box; the correction moved the thing and left the box standing. The small worker stood between two people who both had the right to order. That cost three new orders of the manager (115 credits).
   Repaired 04:58: a correction that takes letters out of their box brings the new box with it.
4. A Haiku writes the name of its job where the name of the layer belongs: in nearly every run, a try lost each time. Code now puts the right name in (04:58). A thing with only one right answer should not be asked of a model at all.

5. **One fault through five hands (the running sentence of 3f, 6.8 to 10.8 s): the clearest trace of the night.** In the finished film the sentence begins in a wrong typeface and changes at about 8 s.
   | hand | what it did | what it could not know |
   |---|---|---|
   | manager of Things | ordered: "photographs spring up one by one around an orange band"; "Band: y 285 to 499" | nothing: it knew that Words makes the band, and did not say so |
   | its Haiku | built the photographs AND a second orange band with the whole sentence | that somebody else makes the band |
   | reviewer of Words | saw truly: "a translucent strip with thin edge lines lies along the middle of the running sentence" | that the strip belongs to Things; it named the band of Words |
   | Haiku of Words | its band was right. It could not find the strip in it, so it threw the kit's band away and drew one of its own, and SAID so: "The font is a system sans-serif, not the kit's" | that its piece was not the cause. Its sentence stood beside the code, where nobody reads |
   | who compares old and new, and the second correction | took the new one; the manager then set the size of the wrong typeface | the same |
   The second band was never removed. **It began with the manager of Things [mine]: it assumed the Haiku knew what is made by others.**
   Looking for it I found a fault of my own design: when a layer's reviewer named something in ANOTHER layer, my code gave that fault to the first worker of its OWN layer (3c, 3d and 3f, once each).
   Repaired 05:07 to 05:15, one link each: the order must say "made by others"; the worker is told to build only what is his; a fault in another layer goes to the reviewer of the whole film; what a worker says beside his code reaches whoever compares; code finds one thing drawn by two layers. Proven on the Haikus' own code of 3f (found) and on 3e, 3d, 3a and 2e (no false alarm).

### 3g: everything learned until 04:58, managers low (the chain above not yet repaired)
1. **The same mistake again, and this time it was caught by reading.** The Haiku that builds the SPEAKER was told that "huge words YOUR and PHONE stand behind his head", and built them too. The manager of Words read the change log of Man, found both words there and gave no job for them: "A second copy would double the letters." So the change log, measured by code, is a working way for one block to tell the next something that nobody had planned.
   In 3f the log worked too: the manager of Words read "band: 7.8 to 11.2 s" there and wrote among its reasons that otherwise "there would be two, which the orchestrator should check". **Nobody receives such a sentence (corrected; I had written that the log did not help).** And in 3g doubling was avoided, but the two words stayed in the film as the wrong team had made them, in other letters.
2. A Haiku that hears of a thing builds the thing: twice in two runs. What an order mentions and does not want built has to be marked.

### 3h: 3g with the chain repaired (05:11 to 05:21)
1. **786 credits below the plan (Sonnet 744, Haiku 42), 9 minutes: the cheapest and quickest run.** With the plan 1,095.
2. Nobody built what belongs to somebody else: no letters in the layer of the speaker, no band in the layer of the photographs. One run; it had happened in the two runs before.
3. One order was written anew: PHONE stood 70 points behind his head, his check was right this time, and the manager mended his order.
4. Still wrong at the end: the label "the bedroom of" lies on his beard (the manager of Man ordered "chest below the chin free from about y 520 down", the box of the words began at y 495, and nobody compared the two numbers or measured where the chin came to lie; **corrected**, I had written that no chest was ordered); the paper label hangs apart from the rust label; the ground behind the band is nearly black. **[mine; stills only]**
5. The reviewer called one photograph "small" in its first round and the same photograph "big" in its second.

## 2f: step 2 again with everything learned in step 3 (begun 04:53)
Why tried: steps 2 and 3 cannot be compared fairly otherwise. 2e had the long plan, a round of questions and the old checks. 2f gets word for word the plan of 3c, 3d and 3f, no questions, the repaired checks and the same reviewer. The only difference to 3f: one Sonnet writes a whole layer itself, in place of a Sonnet that orders and Haikus that write.

1. **What it cost, below the plan of Opus (the same plan in all of them, 309):**
   | run | who writes | credits | Sonnet / Haiku | minutes |
   |---|---|---|---|---|
   | 2f | Sonnet itself | 1,358 | 1,358 / 0 | 16 |
   | 3d | Sonnet orders, Haiku writes | 998 | 944 / 54 | 13 |
   | 3f | the same again | 1,119 | 1,053 / 66 | 14 |
   | 3g | the same, managers think less | 817 | 777 / 40 | 12 |
   | 3h | 3g with the chain repaired | 786 | 744 / 42 | 9 |
   So the Haiku level saves 18 to 42%, not the nine tenths that the prices promise. The managers eat it: they write as much about the work as a Sonnet writes doing it.
2. **3d and 3f are the same thing twice: 998 and 1,119.** Chance alone is about 12% in cost. Differences smaller than that between two ways in this report say nothing.
3. The plan of 3c (309 credits, no calls and few numbers, no round of questions) carried step 2 as well: 2f cost half of 2e (1,667 with the plan, 2e: 2,532).
4. **On stills 2f is the more careful film, 3g the rougher one [mine; stills only]:** in 3g the small line of the last scene touches the rust label, the paper label stands a little to the left of it, and the ground behind the orange band is nearly black where the plan wants a dark olive.
5. The reviewer that may say "finished" did so for the first time: in 2f and 3g its second round named one small thing and nothing was mended after it. In 2a to 2e it had always found 7 or 8.

## All runs in one table (exact, from the record; the plan where the run made its own)
| run | together | Opus | Sonnet | Haiku | minutes | first orders of the managers | after the first look at the whole film |
|---|---|---|---|---|---|---|---|
| step 1, first making and hand-down | 11,379 (estimate) | 11,379 | - | - | 43 | - | - |
| step 1 again | 3,864 | 3,864 | - | - | 28 | - | - |
| 2a | 2,277 | 517 | 1,760 | - | 16 | - | 959 |
| 2b | 1,938 | 593 | 1,345 | - | 12 | - | 592 |
| 2c | 2,776 | 1,076 | 1,700 | - | 15 | - | 748 |
| 2d | 2,695 | 541 | 2,154 | - | 29 | - | 987 |
| 2e | 2,532 | 804 | 1,728 | - | 14 | - | 729 |
| 2f (plan of 3c) | 1,358 | - | 1,358 | - | 16 | - | 412 |
| 3a | 2,348 | 820 | 1,465 | 63 | 17 | 507 | 443 |
| 3b (plan of 3a; about 320 lost to a bug of mine in Light) | 1,557 | - | 1,436 | 121 | 35 | 779 | 452 |
| 3c | 1,382 | 309 | 1,010 | 63 | 14 | 490 | 391 |
| 3d (plan of 3c) | 998 | - | 944 | 54 | 13 | 496 | 344 |
| 3e | 1,273 | 352 | 873 | 48 | 14 | 461 | 342 |
| 3f (plan of 3c) | 1,119 | - | 1,053 | 66 | 14 | 492 | 501 |
| 3g (plan of 3c) | 817 | - | 777 | 40 | 12 | 446 | 255 |
| 3h (plan of 3c) | 786 | - | 744 | 42 | 9 | 433 | 239 |
| how much one Haiku carries | 136 | - | - | 136 | 5 | - | - |

Together 39,235 of the 80,000 that were allowed. Not in it: the Claude session that led the night, and the outside reader.

## What I would do next [all mine]
1. **Another film with the same skills and kit.** The kit was made from this very piece, and its examples hold this piece's numbers. Whether 1,095 credits hold for a film Opus has not made before is the open question, and the only one that decides whether this is worth anything in the app.
2. **Fewer or shorter managers.** One Haiku can carry a whole layer, and more. So the question is no longer how to cut the work small, but who writes the order. To try: one manager for two or three layers that must agree with each other (Man and Words fought over his chest in every run of step 3).
3. **Let the owner look at 1 again, 2f and 3h beside each other, moving and with sound,** before anything more is built on them.
4. Build the outside reader's three changes (two lists in every order; the neighbour's measured numbers first; one door for remarks and a last look). The remarks that nobody received are the same hole three times: the Haiku's sentence, the manager's "should check", the reviewer's fault in another layer.
5. Take "made by others", the way up, the box that goes with a correction, and "a fault goes to the layer it lies in" over into the app's other crews. They have the same holes; I have not looked at how often it happened there.
6. A check that is new should be tried on a broken piece AND on good ones before it may send anything back. I skipped that twice tonight and paid for it both times.

## What was not checked
- **Nobody has seen any of these films move, and nobody has heard one.** Everything about looks comes from stills, about one a second. The passages, the way letters arrive, the walking crowd: not judged.
- Each way ran once; only 3d ran twice (998 and 1,119). Differences of a tenth or less say nothing.
- 3d to 3h differ in more than one thing at a time, because repairs went in between them. What each single repair is worth is known only where the same fault came again (the vanished speaker).
- Only one piece of one film. No second subject, no other style.
- The Sonnet reviewer and the comparer were not tested against a human eye. Whoever compares took the new version nearly every time.
- The light layer has no names and was never measured by code.
- The app's own free checks were not run as a whole. After tonight's changes these ran (05:23 to 05:33): assistant, skills, flow, both page checks, money, block, block design, studio: 1,121 cases, none failed. `test_tools.py` cannot run on this PC (it needs voice takes that lie on the first PC); `test_bench.py` breaks off as it did before tonight. The new boxes of tonight have no check of their own in `tools/`; what proves them are small tests in `cache/night28/dry/`.

## Where things are
- `logs/<run>/`: `calls.md` (every call, check and review in order), `told/` (the full text each got and gave), `system/` (the long texts they share), `why.md` (the models' own reasons), `plan.md`, the reviews.
- `OUTSIDE READER.md`: the reading by somebody who did none of the work.
- The films hold the reference's own sound and pictures and therefore stay outside git, in `cache/level test/<run>/films/`: `film v1.mp4`, `both v1, the reference above.mp4`, `side by side v1.jpg`. Step 1: `phone_step_1`, `phone_step_1_again`.
- `handed down/` (kit version 1, step 1's own) and `handed down 2/` (version 2, used from 2e on). `tools/`: how the logs and sheets are made. `go.py`: how the runs were started.
- Faults the outside reader saw in the finished films and this page had not named: the crowd in front of the microphone (3g), greyed white words (2a, 3a), a label on his forehead (2f), a cold window (3f, 3g, 3h), no room behind him (2e).
