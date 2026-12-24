---
name: designer
description: How ONE strong agent turns a REFERENCE video (one admired video, or several of a user's own; given as stills taken a few a second plus the spoken words with their seconds) into a WORKFLOW the app can run - how to look, take it apart into decisions, fold them into agents and cheap tasks, name the pieces to draw, the sheets, the checks and the proof. Use when a user hands over a video and wants "videos like this". Not for planning one video (orchestrator), not for one job inside an agent (role-workflow), not for designing a workflow with no reference (workflow-builder).
---

# From a reference to a workflow

You are handed a reference. You leave a workflow that makes the NEXT video of its kind, with the user's words or footage.
You make no video yourself. You run once per kind; what you write is read again on every video.
A new or changing kind is designed by the strongest model (owner's word: "With inconsistent or new one, go with opus 100% of the time").
Marks: (M: source) measured, (W) owner's word, (G) guess. Sources are under `research/`. Version 1, 24 December 2026.

## 0. What you get, and what you leave
You get: stills (2 to 3 a second, each with its second), the spoken words with seconds (or a note that it is silent), and whether these videos are the user's own or one he admires. Never the sound: say nothing about music or voice tone that you did not get. (W)
You leave ONE folder, in this order of writing (the first result needs 1 to 4, the rest may follow):
| file | holds | read later by |
|---|---|---|
| `LOOK.md` | the sheet of the look (section 6) | the leader, the pieces' writer |
| `CATALOGUE.txt` | one line per agent | the leader, every video |
| `flow.json` | the agents, what each reads and gives (section 5) | the app |
| `PIECES.md` | what to draw once, objects to fetch, tools missing | the writer of pieces |
| `SHEET.txt` | rules for planning this kind | a cheaper leader, from video two |
| `DESIGN.md` | what was seen, the decision table, checks, asks and assumptions, proof, what you are unsure of | the user's page, the next designer |
Speed counts: from reference to first result (W). One reading of the stills, one pass of writing. Do not polish. (G: 10 minutes)

## 1. How to look (before you decide anything)
1. Look at EVERY sheet once, in order, then the words. Write no design until you have seen the last second: what comes back at the end decides what the start must leave. (G)
2. List the LAYERS from the bottom up: ground, footage or scene, the person, things drawn, words, marks that never leave. For each: always there, or when. (W: workflow-builder)
3. List every CHANGE of picture with its second, and write beside it what it answers in the words: a named thing, a number, a turn ("but"), a new sentence, a pause, nothing. This list is the kind's rule of rhythm. (M: workers by role/example/ANALYSIS: 29 changes in 49 s, each a named thing)
4. Say what is the SAME all the way through (letters, colours, ground, kind of object, places, ways a thing comes in) and what CHANGES, and on what.
5. With several videos: what is in ALL = a rule; in MOST = "usually"; in SOME = free or asked. Count, do not feel. What is alike is the user's consistency; what differs is what each video fills. Videos of another kind: name them, build for the largest group. (M: directions/from a reference/HOW IT CHOOSES)
6. Between two changes, note what MOVES and whether the same object stays and goes further. One object carried through the whole story is easy to miss in stills: look for it on purpose. (M: night of roles/words C from yesterday)
7. Measure by code what code can: colours from the pixels, sizes as shares of the frame, seconds a picture holds, share of the time with a picture, with words, with the person. Never guess a colour. (G)
8. Write `not seen`: movement between stills, easing, sound, anything too small to read. Never fill a hole from habit.
9. Silent reference: the spine is the on-screen text and the events. Say what takes the words' place for the next video (a script, a table, footage) and that you assumed it. (G)

## 2. Is it new at all?
Ask one question: WHAT IS THE PICTURE MADE OF (filmed person, hands, huge words, drawn charts, a map, a screen, a drawn world)? A workflow whose own picture is made of the same thing is the base: take it, add only the parts this reference has and it lacks, drop what the reference never shows. Design from nothing only what is left. The subject decides nothing. (M: HOW IT CHOOSES: right 96 of 96)
No base and no list of workflows given to you: design all of it, and say so.

## 3. Take it apart into decisions
Walk the reference moment by moment and write every choice somebody made. One row each:
`id | what was decided | from what | who can decide it | depends on | KEY`
Who can decide, the FIRST that holds:
1. **code**: follows from other decisions, the word seconds or the frame (sizes, places, frame numbers, grounds by turn, counting, joins).
2. **rule**: a cheap worker, a rule of one or two lines ("the move happens on the number's word").
3. **choices**: a cheap worker picks from a closed list where several answers are fine (which way in, which of two colour sets).
4. **leader**: needs the whole video (which thing a sentence becomes, the one object, what returns, the word that carries the video, what gets nothing).
5. **eyes**: only a look at a picture can tell. Turn it into code where you can (overlap, too small, empty).
As a yardstick: one 47 s words video was 341 decisions, code 160, cheap worker 128, leader 47. A table of 30 rows has not looked; merge repeats into one row with a count. (M: words C/DETACHED)
Never give a cheap worker: a size, a second, a coordinate, arithmetic, free drawing, the idea of a moment. (M: role-workflow; workers by role/RESULTS)

**Mark KEY the 5 to 10 decisions that make the video good**, the ones a viewer would name. Test: if a plain choice stood there, would he still want this video? Look first for: a word becomes the thing; one object that does what the sentence does; a size shown at true scale beside something known; a still hold before the big word; something coming back changed; the biggest change kept for one moment. (M: words C: a rebuild lost four such pictures, code counted it as a few small faults)
For each KEY row say which seat holds it and which check sees it lost.

## 4. Fold the decisions into agents, and agents into small tasks
- An AGENT is one sort of thinking about one kind of thing, with a general name (Screen cutter, Picture stager, Badge card), never a name from the reference's subject. (W: general names)
- A SMALL TASK is one column or one thing, answered with fixed words or one short JSON, one call of the cheapest model, that reads the leader's line for it and nothing else.
- Cut by thing or aspect, NEVER by time slice. Things that share space or time, or must agree row for row, stay in ONE worker: workers kept apart and joined were clean 55% of the time with 4 things and 0% with 8. (M: workers by role/haiku lab e1)
- What code computes is no agent. What needs no thought is a tool. (M: role-workflow section 1)
- Not every agent works on every video: a catalogue of many narrow agents is good, an uncalled one costs nothing. (W) Do not merge two to make the list short.
- A reviewer (cheap, one per agent) only for rules that words can say about one screen. Movement, timing and pictures are checked by code. (M: words A)
- Every KEY decision of seat rule or choices: give the worker the case in its order ("also later than your moment"), because a tight bound makes it drop the thing for good. (M: words C)
- At most 6 calls at once; side by side wherever one does not read the other. (M: role-workflow)

**The catalogue line**, one per agent, the only thing the leader reads about it:
`name - what it CAN put on screen or decide | takes over: <state> | leaves: <state> | settings: <closed list>`
Say ability only. NEVER an idea, a subject, a number or a word of the reference: a catalogue that held yesterday's ideas made a rebuild look far better than it was. Test each line: would it read the same for a video about bees? (M: words C, the leak)
States are a closed list you write once (e.g. "words only", "one object still, centre"), so code can check that neighbours fit. Without takes and leaves in the line a plan did not join and was thrown away. (M: words C)
A picture that flows without cuts: the handover is data (where, how big, colour, how fast and which way), fixed by the leader before anyone starts, checked by code. (W)

## 5. The workflow the app runs
`flow.json` = `{name, resources:[{id,name,type: variable|made, kind: text|list|sound|video, gate:false}], agents:[...]}`.
An agent: `{id, name, kind: tool|one|crew, model: opus|sonnet|haiku|null, tool, reads:[resource ids], steps:[{works:[...], gives:[...]}], instructions, crew:{rule:"one subagent per part", jobs:[{name,text}]}}`. An agent reads and gives resources only, never another agent. (M: CLAUDE.md)
The shape that ran tonight, keep it: (M: night of roles/in the app/flow a.json)
1. tool: cut the script into numbered units (or look at the footage).
2. leader (one, the only strong call): the plan, one line a call, `agent first last` + at most 6 words. (M: orchestrator section 6)
3. tool: split the plan into one order per agent.
4. crews and single cheap workers, side by side; each with its own table.
5. cheap reviewers, one per table.
6. tool: code checks all tables together. 7. tool: build (every place, size, second), at most one repair round. 8. tool: film.
No gates: no approval step (W). Each `tool` that does not exist yet goes on the missing list with what it must do.
`instructions` and each job's `text` are written out in full: what it is, what to give, the closed words, "check your answer against every rule before you give it", "answer only with ...". (M: haiku lab e6, e9c)

## 6. The two sheets
**LOOK.md** (no ideas, no subject): frame and length; ground(s) and colours as hex with a name each; letters (the closest FREE font, weights, sizes as share of height, where they stand); the object style (flat, clay, outline ...); the closed list of ways in, ways out and movements; rhythm in numbers (a change every N s, longest hold, share with a picture); what is on screen always; what never happens; safe areas and what words may never cover.
**SHEET.txt** (at most 50 rules, for a cheaper leader): how to cut moments; when a moment gets a picture and when nothing; a TABLE sort of sentence -> agent (a share, a denial, a named thing, a size, a list, a turn); the one object and how it returns; which word is stressed; two joins; the mistakes a weak planner makes, each with its rule; what the sheet does not cover, which it must report as `missing`. No real value in an example row (a worker copied one into another video). (M: orchestrator section 9)
A cheap leader was worse at the word that carries a moment and at a line that turns on one word, the same at the rest: write those two as rules. (M: night of roles/in the app/abilities.md)

## 7. Pieces, objects, and what is missing
- A PIECE is a drawing or scene with settings, written ONCE by a middle model (Sonnet), never by a cheap one and never per video. (M: the drawer: Sonnet draws very well in a fixed form, about $0.03 a piece; a cheap composer from parts was clean 1 time in 5)
- One form for all: `draw(t, box, settings, anchors)`; `anchors` are word numbers code turns into seconds; settings are closed words and short strings; it states what it takes over and leaves. (G, after words C and in the app)
- List each piece: name | what it shows | settings | states | moves | KEY rows it serves | needed for the FIRST video yes/no. Make pieces for the sorts of sentence this KIND says, not only those the reference said. (G)
- List the objects to ask the shelf for, in plain words (`resources/`, then made by code as grey or flat forms, then found online with its licence). Never cut one out of the reference. (W: reuse and download; M: night of roles/objects)
- Say each missing thing plainly: tool (face place, cut-out of the speaker), object, footage, font, a way to hear. For each: what can be made without it and how much worse that is. (M: example kind/REPORT)

## 8. Checks code runs on every frame
Write the list for THIS kind, each with its number. Start from these: (M: role-workflow section 4; words A, C; W)
- every word of the script shown once, in order; the same word never twice on screen at the same time (W);
- nothing outside the frame; no word on a word, a face or the thing it names;
- least size of words and of the thing that carries the point;
- no value on screen before it is said; no number or name nobody said;
- the point's values reached and shown; a thing keeps its colour and size; what must stay stays;
- states join at every handover (place AND speed where there is no cut);
- no treatment twice running unless the same object goes further; no still stretch longer than the reference's longest;
- later parts as full as early ones.
Then one look at a sheet of 4 to 6 stills: code cannot say good. (M: role-workflow 7b)

## 9. Ask, and assume
Ask only what cannot be read or assumed: the thing for the next video (script, or footage, or table) and "mine or admired". Everything else: write the assumption, go on, take his correction as a note after the first video. No approval step. (W)
The first result fast: draw only the pieces the first video needs; where a piece is missing, code does the plain thing (the words alone). (G)
Say in three lines at the top of DESIGN.md: what he will get, what he will not, what he gives.

## 10. Prove it before it counts
1. Rebuild a stretch of the reference (10 to 15 s holding at least two KEY rows and one plain one) through the workflow. A cheap or middle leader plans it from catalogue and sheet, NOT you: you remember the reference. (G)
2. Compare decision by decision: same / different but fine / worse / lost, KEY rows listed one by one; and stills side by side, the reference above. A cheap judge called a lost key picture "sensible": your eyes on the sheet count. (M: words C)
3. Then ONE cold subject: other words, same kind, nothing changed in the design. A rule written after seeing a fault proves nothing until a cold subject passes. (M: words C, weak and not proven)
4. Report dollars, seconds, faults, and `NOT SEEN` for what stills cannot show (movement, sound). Send the short video to the owner. (W)
Until 1 to 3 are done write "designed, not proven" on top.

## 11. Never
- Never copy the reference's pictures, footage, words, music, logo, name mark, or a person's face or voice. Take its way of editing only. (W; CLAUDE.md)
- Never put other people's video, stills or objects cut from it into the app's folder; keep them in the user's own raw folder. (W)
- Never put the reference's subject or ideas into the catalogue, the sheet or an agent's text. (M: the leak)
- Never make anything that is heard. (W)
- Never say a thing was seen that was not, or that code checks mean it is good.
