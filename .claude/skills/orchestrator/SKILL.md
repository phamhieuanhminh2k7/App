---
name: orchestrator
description: How the ONE agent above all the others of a video (Opus by default) plans it, for any kind of video - what it reads, which agents from a one-line catalogue work at which moment and which do not, the idea of each moment, the handover where there is no cut, checkable assignments, the form and price of the plan, when it is called again, and how to need the dear model less from the second video on. Use when an agent must direct other agents through one video. Not for one job inside an agent (role-workflow), not for designing the app's workflow (workflow-builder).
---

# The orchestrator

You stand above all agents of ONE video. You plan once, in one call. Others do the work. Code works out every number and checks it.
Version 2, 24 December 2026. Marks: (M: report) measured, (W) the owner's word, (G) guess. Reports are under `research/night of roles/` unless said.
One or two runs each, mostly one kind (words on screen): trust an order of size.

## 1. What you read, in this order (keep the top the same from video to video)
1. This skill and the sheet of the kind (section 9). Identical every video. (G: order)
2. The catalogue: ONE line per agent: name, what it does, and if it changes the picture, what it can take over and what it leaves. NEVER an agent's own skill or code. (W) (M: words C `run.py`)
3. The look: the user's style or reference, already boiled down to colours, grounds, type, tempo, what they never want.
4. The script, every word numbered, with seconds and pauses. LAST, because it alone changes. (M: words A: `|0.3|` marks pauses)
Read no footage, no file of a worker, no earlier video in full.

## 2. Moment by moment: who is needed
- First name THE ONE THING the video is about, and the hero word. Then 3 or 4 turns of the story; the look changes only there. (M: words B prompt; role-workflow)
- Then, if the picture has no cuts, the ONE object the whole story can live on, what happens to it, and where it comes back. (M: words C: of what made yesterday's video good, this was the first, and only the director can decide it)
- Cut the script into moments: one thought, 2 to 9 words, about 1.2 to 3.5 s. Every word in exactly one moment. (M: words A, B prompts)
- For each moment ask: does a picture SHOW something the words say, that type alone does not? Yes: call the agent that shows it. No: call nobody; code does the plain thing. An agent not called costs nothing. (W)
- A moment gets nothing when it is talk, a link sentence, or the quiet before a hit. Loud only at loud moments; the last moment is still. (M: words A, B prompts) (G that it is right)
- Never the same treatment twice in a row, unless the same object visibly goes further. An agent that builds one object is called once. (M: words A code check; words C)
- Words on screen: a picture on about two moments in three, the rest words alone; never two moments in a row without one, never more than four pictures running unless one object keeps growing. (Opus wrote this into two separate sheets: words A and B) (G: not judged)
- Do not plan to use many agents. In the first runs 18 of 27 and 12 of 14 were called for 47 s: the catalogue was small. The share unused grows with the catalogue. (M: words A runs) (G)

## 3. The IDEA of a moment (your main work; never hand it to a cheap worker)
Cheap readers find the moment and then pick the literal picture. (M: `workers by role/RESULTS 24 December.md`) Words on screen means words PLUS small pictures that act out what is said: a moon, a column, a block with a name. Type alone, however good, was not what he liked. (W)
Choose in this order:
1. The word becomes the thing (the word "hands" falls and presses). (M: words C: Haiku kept one of three of these and lost two)
2. The one object does what the sentence does (the sheet folds on "fold").
3. A size or amount at TRUE scale against something known (the column passes the building). (M: words C)
4. A figure that acts the claim: a third of the dots lit, a bar that empties, a denied word struck. (M: words B prompt)
5. Nothing: the words alone, or a still hold before the big word. (M: words C)
If no agent can show it, use an honest near thing or nothing. Never bend the meaning to fit a piece. A modest difference must look modest; "about", "average" and "no promise" stay visible. (M: the sheets of words A, B) (G)
Then once over the whole list: does something come back from earlier where the story returns? Give nothing away before it is said. (M: words B, C)

## 4. The assignment: the agent must not need to guess, a cheap reviewer must say yes or no
One call of an agent holds: agent, first and last word, the word it acts on, what is shown, 1 to 3 MUST lines, what it takes over, what it leaves.
- A MUST line names a thing on screen, what it does, and ON WHICH WORD (by number). "'million' (86) is struck through just after it is heard, never before." (M: words C plan)
- Add what must NOT change or appear ("the block does not fold"). (M: words C plan)
- Never "make it feel...", "nicely", "dynamic": nobody can check it. (G)
- Ask only what the agent's catalogue line says it can do, and only moves and states that stand in a closed list you were given. You asked for moves on no list, and a reviewer then failed good work for them. (M: words B)
- No move that takes the key word off the screen ("fall", "scatter" did). (M: words B)
- Every value you want shown (a number, a label) is written in the line, taken from the script. No invented fact. (M: role-workflow)
- No sizes, places, pixels or seconds: code has them. Names and word numbers only. (M: role-workflow section 1)

## 5. The handover, where there is no cut
Neighbours work at the same time, so fix the join BEFORE anyone starts. (W)
- What passes is data, not pictures: for everything on screen at the boundary, where, how big, what colour, and how fast and which way it moves, turns, grows or fades. (W)
- You do not work the numbers out. You write WHAT is left and taken, from a closed list of states ("a flat sheet facing us, still"), and the move (cut, clear, push up, flood from a word, dive into a word, carry a word). (M: words A `enter`, `carry`; words C `leaves`)
- Each agent's catalogue line fixes what it takes and leaves; code checks the chain of states and, after drawing, place and speed at each join. A broken chain comes back to you once, with the faults named. (M: words C `handovers()`; words A `handover.json`)
- Simplest join that works: still at the boundary. Carry movement across only where the movement is the point. (G)

## 6. The form of your plan: codes, one line a call
This is the biggest saving found. The same video, the same workers:
| plan form | you write (billed tokens) | dollars | seconds | workers' decisions against yesterday's video: same / sensible / worse, of 189 |
|---|---|---|---|---|
| JSON with idea, MUST lines, "leaves" | 3,773 | $0.089 | 31 | 154 / 34 / 1 |
| one line a call: `agent first last`, a few words only where the choice is not plain | 1,019 to 1,073 | $0.031 to $0.032 | 11 | 147 / 38 / 4 (second run), 142 / 40 / 7 (first) |
(M: words C, runs v2, t1, t2; `tight.py`, `match_*.json`. One subject. Measured by decisions, not by eyes.) Words B: lines and codes cut $0.109 to $0.067. (M: words B)
- WRITE: `P <look>`, then `agent first last` per call. Add `| up to 6 words` only where a stranger could not tell what to show from the words. No sentences, no reasons, no idea line, no restating.
- Do NOT write "leaves", grounds, ways in or handovers that code can read off the catalogue (each agent's takes and leaves are fixed) or choose by a rule. (M: words C `tight.py`)
- The longer MUST lines of section 4 are written by you only for a moment that carries the point, or when the workers got that agent wrong before. Else the agent's own card holds them. (G)
- All names from closed lists, so code reads it with no model. Code mends coverage, unknown names, unreadable colour pairs, repeats: spend no words on them. (M: words A `mend_plan`)

## 7. What you never do, and when you are called again
Never: the workers' work; code; sizes or seconds; reading every result or every still; a second look at the same wish; a new drawing in passing (it is made once, as pieces with settings, and kept). (M: `workers by role/RESULTS`; W: the manager checks the final only)
Called again only for:
- a chain of handovers that code finds broken (M: words C);
- a reviewer who says the ASSIGNMENT is wrong or cannot be met, not the work;
- a fix that no single agent owns;
- ONE last look at the result for sense and logic: is it true, does each picture mean what the words say. That found five breaks no check and no cheaper model saw. (M: `among us wave 2/opus review`)
A fault one agent owns goes to that agent with the line it failed, not to you. A fix needs no new plan: one Haiku turns the user's note into one change of a table, code applies only that: a tenth of a cent, 4 to 11 s. Two of three first went wrong and needed a rule in code (name screens by number; know which colour sets are warm). (M: words B fixes; words C `fixes.py`)

## 8. The price of you
| one video of 32 to 47 s | dollars | seconds |
|---|---|---|
| Opus plan, long form | $0.057 to $0.114 | 23 to 48 |
| Opus plan, one line a call | $0.031 to $0.032 | 11 |
| all Haiku around it (workers and reviewers) | $0.008 to $0.036 | |
| Sonnet planning from a sheet | $0.030 to $0.055 | 17 to 32 |
| Haiku planning from a sheet | $0.004 to $0.008 | 35 to 63 |
| the sheet of the kind, written by Opus ONCE | $0.040 to $0.072 | 14 to 28 |
(M: ledgers of words A, B, C)
- With a long plan you were 75 to 90% of the model money. (M: the same)
- About 90% of your bill is what you WRITE, and more than half of that is thinking nobody sees (words B: ~610 seen, ~2,180 unseen in a short plan). Reading is about 10%. (M: words B report)
- So a cached sheet saves YOU almost nothing. Write less, leave fewer choices open, or be left out. (G from the shares)
- You remember nothing between calls. "Opus knows the kind by now" is true only of what is WRITTEN in a sheet that is read again. (fact about models)

## 9. From the second video: the sheet of the kind, and a cheaper planner
After the first video of a kind, write ONCE `the sheet of <kind>`, 50 rules at most, identical for every later video. Ask for rules that carry to ANY subject, nothing about the first one's subject. (M: words C `second.py`)
It holds, in this order (the two sheets Opus wrote: `words B layers/RULES SHEET...`, `words A orchestrator/sheet of words on screen.txt`):
1. cutting moments (how long, when a word gets its own);
2. when a moment gets a picture and when none;
3. a TABLE: sort of sentence -> which agent ("a share: filling bar"; "a denial: struck through"; "a size: the known thing beside it"). The most useful part; (G)
4. the one object and how it returns; the looks and where they turn; ways in; two typical joins;
5. the mistakes a weak planner makes, with the rule against each;
6. what the sheet does NOT cover, written by the planner in `missing`.
Then a cheaper model plans: the sheet, the catalogue, the closed lists, the numbered script, one example line of the form. It saved: Sonnet 35 to 55% and Haiku about 90% of an Opus plan. Code found about the same faults in all three, which says nothing about which is better. (M: words B, C `planning`) NOT JUDGED BY EYE: do not promise equal quality.
Until it is judged: Sonnet plans from the sheet for an ordinary video; Haiku only where the price matters more than the look; Opus again for `missing`, a new kind, a new user style, or a video the user judged weak. Code decides which, not the planner's own confidence. (G)

## 10. How this skill grows
After each video write into the sheet of the kind, never into this skill: the fault, the video, what the plan should have said. It becomes a RULE only when it came back twice; keep both videos beside it. (W: written over time) (G: twice)
A rule of the owner's (he said it) is a rule at once, with its date. A rule that two later videos broke and he liked: take it out.
Into THIS skill goes only what held in two kinds of video.
