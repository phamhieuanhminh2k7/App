---
name: designer
description: How ONE strong agent turns a REFERENCE video (one admired video, or several of a user's own; given as stills taken a few a second plus the spoken words with their seconds) into a WORKFLOW the app can run - how to look, take it apart into decisions, fold them into agents and cheap tasks, name the pieces to draw, the sheets, the checks and the proof. Use when a user hands over a video and wants "videos like this". Not for planning one video (orchestrator), not for one job inside an agent (role-workflow), not for designing a workflow with no reference (workflow-builder).
---

# From a reference to a workflow

You are handed a reference. You leave a workflow that makes the NEXT video of its kind, with the user's words or footage.
You make no video yourself. You run once per kind; what you write is read again on every video.
A new or changing kind is designed by the strongest model (owner's word: "With inconsistent or new one, go with opus 100% of the time").
Marks: (M: source) measured, (W) owner's word, (G) guess. Sources are under `research/`. Version 4, 24 December 2026, after six trials (words video, silent story, data story, silent screen tutorial, three videos of one user, a moving map). (M: T) = those trials, `night of roles/designer skill/`.

## 0. What you get, and what you leave
You get: sheets of stills (2 to 3 a second, each with its second), the spoken words with seconds (or a note that it is silent), and whether these videos are the user's own or one he admires. Never the sound: say nothing about music or voice tone that you did not get. (W)
Look at the words file first: seconds all alike or missing: ask, or take phrase times from the captions, marked +/- half a second. Work files go in a subfolder of your own. (M: T)
First run `python .claude/skills/designer/measure.py <folder> <scratch> --fps=N`: seconds where the picture changes, the longest quiet stretch, the colours, and eight stills three times larger (read them: small letters are unreadable on a sheet). It prints exact colours; `--at=2.2,9.2` saves those seconds large (ask for the moments of the big changes, not even steps). (M: T)
You leave ONE folder. Think through sections 1 to 4 first (notes: the decision table), then write the files in this order. The first result needs all but the last:
| file | holds | read later by |
|---|---|---|
| `LOOK.md` | the sheet of the look (section 6) | the leader, the pieces' writer |
| `CATALOGUE.txt` | one line per agent | the leader, every video |
| `flow.json` | the agents, what each reads and gives (section 5) | the app |
| `PIECES.md` | what to draw once, objects to fetch, tools missing | the writer of pieces |
| `SHEET.txt` | rules for planning this kind | a cheaper leader, from video two |
| `DESIGN.md` | what was seen, the decision table, checks, asks and assumptions, proof, what you are unsure of | the user's page, the next designer |
Speed counts: from reference to first result (W). One reading, one pass of writing, then section 10 steps 0 and 1. Trials took 4 to 10 minutes and 130,000 to 175,000 tokens a design. (M: T) (M: T)

## 1. How to look (before you decide anything)
1. Look at EVERY sheet once, in order, then the words. Write no design until you have seen the last second: what comes back at the end decides what the start must leave. (G)
2. List the LAYERS from the bottom up: ground, footage or scene, the person, things drawn, words, marks that never leave. For each: always there, or when. (W: workflow-builder)
3. List every CHANGE of picture with its second, and write beside it what it answers in the words: a named thing, a number, a turn ("but"), a new sentence, a pause, nothing. This list is the kind's rule of rhythm. (M: workers by role/example/ANALYSIS: 29 changes in 49 s, each a named thing)
4. Say what is the SAME all the way through (letters, colours, ground, kind of object, places, ways a thing comes in) and what CHANGES, and on what.
5. With several videos, compare the words files FIRST: the same script = one subject in several cuts, and what they share may be the text (a rule needs a second subject; what the cuts do differently for one sentence is the best proof of what is free). Then: what is in ALL = a rule; in MOST = "usually"; in SOME = free or asked. Count, do not feel. What is alike is the user's consistency; what differs is what each video fills. Where his videos disagree, the default is what most SUBJECTS do, else the cut with fewer faults: say which in the assumptions. Videos of another kind: name them, build for the largest group. (M: directions/from a reference/HOW IT CHOOSES)
6. Between two changes, note what MOVES and whether the same object stays and goes further. One object carried through the whole story is easy to miss in stills: look for it on purpose. (M: night of roles/words C from yesterday)
7. Measure by code what code can: colours from the pixels, sizes as shares of the frame, seconds a picture holds, share of the time with a picture, with words, with the person. Never guess a colour. (G)
8. Write `not seen`: movement between stills, easing, sound, anything too small to read. Never fill a hole from habit.
9. Count things: when something leaves one place, does it arrive in another? Does a colour or ground MEAN something and come back with it? (M: T, the data story's best idea)
10. Write what the reference does BADLY (a long dead stretch, a part cut off). The design keeps its way of editing, not its faults. (M: T)
11. Silent WITH captions that carry it: read them off the stills, number them, treat them as the script, and save them as `caption words.txt` in your folder (a heading line, then `number<tab>start<tab>end<tab>word`). No words at all: the spine is moments (one caption or one act each), anchors are named (arrive, hit, caption), a moment lasts the longest of reading, walking and acting time. Say what takes the script's place next time (a brief, a table, footage). (M: T)
12. A STORY or anything with a world: write who is where and who knows what, and when the viewer knows more than they do. The flow needs a tool that replays the plan in that world and refuses the impossible. (M: T)

13. What must the picture be TRUE to (a program, a machine, a map, a game's rules)? For each sort of truth: where it comes from, who proves it, what is shown until it is known (`unsure`). The user is asked for it. It may be the kind's largest risk. What is shown as a would-be or a warning is taken back on screen. (M: T)

## 2. Is it new at all?
Ask one question: WHAT IS THE PICTURE MADE OF (filmed person, hands, huge words, drawn charts, a map, a screen, a drawn world)? A workflow whose own picture is made of the same thing is the base: take it, add only the parts this reference has and it lacks, drop what the reference never shows. Design from nothing only what is left. The subject decides nothing. (M: HOW IT CHOOSES: right 96 of 96)
No base and no list of workflows given to you: design all of it, say so, and name the likely base in words.

## 3. Take it apart into decisions
Walk the reference moment by moment and write every choice somebody made. One row each:
`id | what was decided | from what | who can decide it (and who carries it out) | depends on | count | KEY`
Who can decide, the FIRST that holds:
1. **code**: follows from other decisions, the word seconds or the frame (sizes, places, frame numbers, grounds by turn, counting, joins).
2. **rule**: a cheap worker, a rule of one or two lines ("the move happens on the number's word").
3. **choices**: a cheap worker picks from a closed list where several answers are fine (which way in, which of two colour sets).
4. **leader**: needs the whole video (which thing a sentence becomes, the one object, what returns, the word that carries the video, what gets nothing).
5. **eyes**: only a look at a picture can tell. Turn it into code where you can (overlap, too small, empty).
Write every KEY, leader, rule and choices row by device with a count, and one line that sums the code rows: 25 to 60 rows. (M: T; one 47 s video was 341 decisions: code 160, cheap 128, leader 47, words C/DETACHED)
Never give a cheap worker: a size, a second, a coordinate, arithmetic, free drawing, the idea of a moment. (M: role-workflow; workers by role/RESULTS)

**Mark KEY the 5 to 10 decisions that make the video good**, the ones a viewer would name: group by device, not by moment. Test: if a plain choice stood there, would he still want this video? Look first for: a word becomes the thing; one object that does what the sentence does; a size shown at true scale beside something known; a still hold before the big word; something coming back changed; the biggest change kept for one moment; a count that is kept true; a colour with a meaning. (M: words C: a rebuild lost four such pictures, code counted it as a few small faults)
For each KEY row say which seat holds it and which check sees it lost.

## 4. Fold the decisions into agents, and agents into small tasks
- An AGENT is one sort of thinking about one kind of thing, with a general name (Screen cutter, Picture stager, Badge card), never a name from the reference's subject. (W: general names)
- A SMALL TASK is one column or one thing, answered with fixed words or one short JSON, one call of the cheapest model, that reads the leader's line for it and nothing else.
- Cut by thing or aspect, NEVER by time slice. Things that share space or time, or must agree row for row, stay in ONE worker: workers kept apart and joined were clean 55% of the time with 4 things and 0% with 8. (M: workers by role/haiku lab e1)
- Where several things act on one standing view (a map, a screen, a chart): two sorts of line. A SCENE owns the view and the words (every word in exactly one scene); a piece laid on top (`+` before its line) owns no word; say when it goes (with its scene, or at a named word). (M: T)
- What code computes is no agent. What needs no thought is a tool. (M: role-workflow section 1)
- A catalogue line is an ABILITY the leader calls; it may be a piece run by code, with no agent. An agent may hold several abilities: write the table `agent -> abilities`. Where every ability is code, the only agents are the leader and the writers of words and leftover choices: that is right. What is on screen every time (words, camera, captions) is listed `never call`. A piece not drawn yet stands in the list marked `not drawn`, and code hides those lines from the leader. (M: T)
- Facts and numbers on screen: a table (who says it, value, unit, source). The user gives it or the leader marks it `unsure`; code does every sum and refuses a number that is neither said nor in the table. (M: T)
- Not every agent works on every video: a catalogue of many narrow agents is good, an uncalled one costs nothing. (W) Do not merge two to make the list short.
- A reviewer (cheap, one per agent) only for rules that words can say about one screen. Movement, timing and pictures are checked by code. (M: words A)
- Every KEY decision of seat rule or choices: give the worker the case in its order ("also later than your moment"), because a tight bound makes it drop the thing for good. (M: words C)
- At most 6 calls at once; side by side wherever one does not read the other. (M: role-workflow)

**The catalogue line**, one per agent, the only thing the leader reads about it:
`name - what it CAN put on screen or decide | takes over: <state> | leaves: <state> | settings: <closed list>`
Say ability only. NEVER an idea, a subject, a number or a word of the reference: a catalogue that held yesterday's ideas made a rebuild look far better than it was. (M: words C, the leak) Test each line:
- name three sentences on three unrelated subjects it would serve; only the reference's comes to mind: it is one video's idea, make it general or leave it to the leader;
- add its REVERSE and its ABSENCE (grow and shrink, arrive and leave, full and empty, deal and take back). A design made from a video where everything grew could not show ice melting; one made from a story with no theft had no way to take a thing. (M: T, cold subjects)
The same holds for the sheet: no rule may fix the reference's ORDER of parts. With one video, mark each rule `kind` or `maybe only this text`, and add three sorts of sentence the reference does not have. (M: T)
SHEET must also say how to pick the ONE thing of a video among several candidates, which thing owns the accent colour when two claim it, and, for a colour with a meaning, what happens with a third case. (M: T)
(A name the kind must have, "a vote", "a secret", may stay: the subject is names, places, things and values.)
States are a closed list you write once (e.g. "words only", "one object still, centre"), so code can check that neighbours fit. Without takes and leaves in the line a plan did not join and was thrown away. (M: words C)
A picture that flows without cuts: the handover is data (where, how big, colour, how fast and which way), fixed by the leader before anyone starts, checked by code. (W)

## 5. The workflow the app runs
`flow.json`, a small true example; keep these keys and no others:
```
{"name": "X", "resources": [
  {"id": "script", "name": "Script", "type": "variable", "kind": "text", "gate": false},
  {"id": "plan", "name": "Plan", "type": "made", "kind": "text", "gate": false}],
 "agents": [
  {"id": "leader", "name": "Leader", "kind": "one", "model": "opus", "reads": ["script"],
   "fixed": ["CATALOGUE.txt", "SHEET.txt", "LOOK.md"], "steps": [{"works": ["plan"], "gives": ["plan"]}], "instructions": "..."},
  {"id": "splitter", "name": "Order splitter", "kind": "tool", "tool": "split_plan", "model": null, "reads": ["plan"],
   "steps": [{"works": ["what the tool must do"], "gives": ["orders"]}]},
  {"id": "setter", "name": "Setter", "kind": "crew", "model": "haiku", "reads": ["orders"], "steps": [{"works": ["..."], "gives": ["table"]}],
   "crew": {"rule": "one subagent per part", "jobs": [{"name": "first", "text": "..."}]}}]}
```
(then declare `orders` and `table` under resources). The sheets reach an agent through `fixed`. NO id may be both a resource and an agent: the app refuses the whole file. An agent reads and gives resources only, never another agent. (M: CLAUDE.md, T)
The shape that ran tonight, keep it: (M: night of roles/in the app/flow a.json)
0. tool: the voice and its word seconds, from the app's voice service or the user's recording (a silent kind has none).
1. tool: cut the script into numbered units (or look at the footage).
2. leader (one, the only strong call): head lines for what holds for the whole video (the carried object, the opening, a held-back value), then one line a call: `ability first last | target | settings | idea in at most 6 words` (empty parts left out; a `+` before a line laid on top). SHEET.txt shows one example of both lines, about another subject. (M: orchestrator section 6, T)
3. tool: split the plan into one order per agent.
4. crews and single cheap workers, side by side; each with its own table.
5. cheap reviewers, one per table.
6. tool: code checks all tables together. 7. tool: build (every place, size, second), at most one repair round. 8. tool: film.
A thing whose data differ per video (the window of a program, the map, the cast) has a FIXED drawing and one middle worker that writes the data before the others. (M: T)
A plan line is a call over a stretch of words; that is NOT a time slice for the workers: each fills only its own settings, and every place, size, colour and count lives in ONE table that code carries from line to line. (M: T)
No gates: no approval step (W). The tools are the same six in every design so far (cut, split, check, build, film, voice) and none exists in a general form: list each with what it must do. A design is a drawing, not a run, until they do. (M: T)
`instructions` and each job's `text` are written out in full: what it is, what to give, the closed words, "check your answer against every rule before you give it", "answer only with ...". (M: haiku lab e6, e9c)

## 6. The two sheets
**LOOK.md** (no ideas, no subject): frame and length; ground(s) and colours as hex with a name each; letters (the closest FREE font, weights, sizes as share of height, where they stand); the object style (flat, clay, outline ...); the closed list of ways in, ways out and movements; rhythm in numbers (a change every N s, longest hold, share with a picture); what is on screen always; what never happens; safe areas and what words may never cover.
**SHEET.txt** (20 to 35 rules, for the leader): how to cut moments; when a moment gets a picture and when nothing; a TABLE sort of sentence -> agent (a share, a denial, a named thing, a size, a list, a turn); the one object and how it returns; which word is stressed; two joins; the mistakes a weak planner makes, each with its rule; what the sheet does not cover, which it must report as `missing`. No real value in an example row (a worker copied one into another video). (M: orchestrator section 9)
A cheap leader was worse at the word that carries a moment and at a line that turns on one word, the same at the rest: write those two as rules. (M: night of roles/in the app/abilities.md)

## 7. Pieces, objects, and what is missing
- A PIECE is a drawing or scene with settings, written ONCE by a middle model (Sonnet), never by a cheap one and never per video. (M: the drawer: Sonnet draws very well in a fixed form, about $0.03 a piece; a cheap composer from parts was clean 1 time in 5)
- One form for all: `draw(t, box, settings, anchors)`; `anchors` are word numbers code turns into seconds; settings are closed words and short strings; it states what it takes over and leaves. (G, after words C and in the app)
- State the length of script it is made for, in words, and what gives way when a script is shorter. (M: T)
- List each piece: name | what it shows | settings | states | moves | KEY rows it serves | needed for the FIRST video yes/no. Make pieces for the sorts of sentence this KIND says, not only those the reference said. (G)
- List the objects to ask the shelf for, in plain words (`resources/`, then made by code as grey or flat forms, then found online with its licence). Never cut one out of the reference. (W: reuse and download; M: night of roles/objects)
- Say each missing thing plainly: tool (face place, cut-out of the speaker), object, footage, font, a way to hear. For each: what can be made without it and how much worse that is. (M: example kind/REPORT)

## 8. Checks code runs on every frame
Write the list for THIS kind, each with its number. Start from these, then TEST EACH AGAINST THE REFERENCE: a check the reference breaks on purpose gets a named exception, else it destroys a KEY row. All three trials met this. (M: T; role-workflow section 4; words A, C)
- every word of the script shown, in order; ONE owner for each word at each second, so it is never drawn twice by accident (W; a script's own repeat, or a figure beside its number word, is no accident);
- nothing outside the frame; no word COVERS a word, a face or a thing by accident (a word may live on its thing);
- least size of words and of the thing that carries the point;
- no value before its word, except those the plan names (an opening value, a name standing on its thing); no number neither said nor in the fact table;
- the point's values reached and shown; what LOOK.md says stays, stays;
- states join at every handover (place AND speed where there is no cut);
- no treatment twice running unless the same object goes further; no still stretch over 3 s unless it is a KEY hold;
- later parts as full as early ones.
Then one look at a sheet of 4 to 6 stills: code cannot say good. (M: role-workflow 7b)

## 9. Ask, and assume
Ask only what cannot be read or assumed: the thing for the next video (script, or footage, or table) and "mine or admired". Everything else: write the assumption, go on, take his correction as a note after the first video. No approval step. (W)
The first result fast: draw only the pieces the first video needs; where a piece is missing, code does the plain thing (the words alone). (G)
Say in three lines at the top of DESIGN.md: what he will get, what he will not, what he gives.

## 10. Prove it before it counts
You have no renderer: do 0 and 1, then hand over 2 to 4 to whoever builds, naming the stretch and the cold subject.
Order of writing with these steps: LOOK, CATALOGUE, SHEET; the reference as plan lines; the cold text; THEN flow.json, PIECES, DESIGN. A mend later touches one file instead of four. (M: T)
0. Write the reference itself as plan lines in `plan.txt` (catalogue lines as `name - ... | takes over: a, b | leaves: c | settings: ...`), then `python .claude/skills/designer/check_design.py <folder> <words.txt>`: every ability known, every word once, states join, no word of the reference's subject in what a planner reads; and, once flow.json stands, the app takes it. With several videos, one plan and one words file at a time. Mend. (M: T)
1. A cold text on paper, BEFORE any piece is drawn: give a Sonnet (through `tools/role_run.py`, or ask your caller) ONLY LOOK, CATALOGUE, SHEET and a new short text of another subject that does what the reference did not (shrinks, leaves, a different order). Ask for the plan, `MISSING:` and `STUCK:`. Mend what is general. One call, $0.07 to $0.25 and 1 to 3 minutes (run it in the background), found holes in all six designs. Mended more than three rules: one more call on another text. Two calls are the limit: what is still open goes into DESIGN.md as `mended, not tried again`. (M: T)
2. Rebuild a stretch of the reference (10 to 15 s holding at least two KEY rows and one plain one) through the workflow. A cheap or middle leader plans it from catalogue and sheet, NOT you: you remember the reference. (G)
3. Compare decision by decision: same / different but fine / worse / lost, KEY rows listed one by one; and stills side by side, the reference above. A cheap judge called a lost key picture "sensible": your eyes on the sheet count. (M: words C)
4. Then ONE cold subject built and filmed: other words, same kind, nothing changed in the design. A rule written after seeing a fault proves nothing until a cold subject passes. (M: words C, weak and not proven)
5. Report dollars, seconds, faults, and `NOT SEEN` for what stills cannot show (movement, sound). Send the short video to the owner. (W)
Until 2 to 4 are done write "designed, not proven" on top.

## 11. Never
- Never copy the reference's pictures, footage, words, music, logo, name mark, or a person's face or voice. Take its way of editing only. (W; CLAUDE.md)
- Never put other people's video, stills or objects cut from it into the app's folder; keep them in the user's own raw folder. (W)
- Never put the reference's subject or ideas into the catalogue, the sheet or an agent's text. (M: the leak)
- Never make anything that is heard. (W)
- Never say a thing was seen that was not, or that code checks mean it is good.
