---
name: workflow-builder
description: How to turn "I want this kind of video" into a workflow of the owner's video app by SIMULATION - take the finished video apart into its components, let subagents answer for the components what each needs and gives, attach them, fold them into few agents, and walk one flawed video through on paper. Nothing is made and nothing is run. Use when a new kind of video (a new project / skill) is to be designed, when a workflow's dependencies are to be found, or when the owner says simulate.
---

# Building a workflow by simulation

The owner's way, in his words: "I didnt write those workflow by actually doing it, but seperate every of its components
and then attach those components with others." "Just attach it together, and understand its dependencies. Agents can do
it by assigning those jobs to subagents." What is being found is **how the parts plug together**, not how well any part
does its job. So: nobody writes the real script, makes a picture or runs a tool. And nothing is limited by what the app
can do today: "No eyes, no ears? then just build a tool? use subagents to analyze frame by frame, or use any agents that
is able to do that one work". A part the app lacks is named, described and plugged in like any other; it only lands on
the list of what to build.

## The logic you design in
- A **resource** is a thing agents read and give (the footage, the script, a voice, a list of shots). It is *variable*
  (the user gives it for each video), *made* (an agent gives it), or *fixed* (an agent's own: examples, a library).
- An **agent** has a name, what it reads, its **works in order**, and what it gives. It is one of: **one model** that
  thinks; a **crew** of subagents for simple repeated work (one per item, by a rule); a **tool** (code, no thinking);
  an **outside model or service** called by a tool (a voice service, a picture or clip generator).
- **An agent links to resources only, never to another agent.** Two agents are joined by the thing one gives and the
  other reads.
- A **gate** on a resource: the work stops there until the user approves; what reads it comes after. An agent's later
  works may sit behind a gate on its own earlier output (it writes the script, stops, and after the yes gives the rest).
- A **reviewer** reads what others made (or their change logs) and may send work back to its maker.
- A **note** of the user goes to the agent that made the thing; later agents adjust.

## The six steps

### 1. The finished video
Write, in a few lines, one typical finished video of this kind as it is seen and heard: its length and shape, and its
layers from the bottom up (what the picture is made of, who speaks, what text is on it, music, sounds, the pace). If you
do not know the kind well enough to do this, find out first how such videos are made, briefly; then come back.

### 2. The components
Take that video apart. A component is **a thing that must exist for this video to exist**, not a job: the idea, the
facts, the script, the voice, the person used as reference, the backgrounds, the clips, the cut, the captions, the music,
the final video. Go through the layers of step 1 and ask of each "what is this made from?" until you reach things the
user gives or a maker can make from nothing. Add the things nobody sees: the plan that says which part gets which
material, the rights, the checks, and **the one who holds the whole** (a director): somebody must decide when parts
disagree.
For each component, one line: what it is, and what kind of maker it needs (the user gives it / one model thinks it /
a crew repeats it per item / a tool / an outside model). Do NOT look yet at what the app has.

### 3. Cards from subagents
A subagent does not do the work. It **answers as the maker of a component**, on this card and nothing else:

```
I MAKE: <the thing, in what form: text / list / picture / clip / sound / a change of the video; one or one per item>
I NEED BEFORE I START: <each need on its own line: what exactly, in which form, how exact; MUST HAVE or BETTER WITH>
I CAN START WITH LESS IF: <what I could begin from, and what I would have to redo later>
I WOULD ASK THE USER: <each question, what his answer saves, and what I assume if he gives none>
WHAT I HAND ON MUST HOLD: <what a later maker will need to find in my thing>
PER ITEM: <no / yes: one piece of work per ... ; what the items share>
IF MY ORDER CANNOT BE FILLED: <how I say "this cannot be done", and who must then change what>
WHAT GOES WRONG MOST: <the usual faults of my thing; who can see each: code / an agent that can look or listen / only the user>
WHEN SOMETHING BEFORE ME CHANGES: <what I can keep and what I must make again>
I COST: <rough: model work, a paid service, minutes; heavy on the PC or not>
```
How to run it, so it stays cheap:
- Write the description of step 1, the component names and the card ONCE into one file. Each subagent reads only that
  file and writes its cards to its own file, at most 400 words a card. Join the files; never retype a card.
- **Every fresh subagent costs its own start-up (about 60,000 tokens), however short its card.** So group: one subagent
  answers for the components one kind of maker would make (all the reading of the material; all the story and words;
  all the sound; all the picture making; all the checking), one card per component. Tools that only turn one thing into
  another share one subagent. A thing the user gives gets no card. **At most 8 subagents** for a workflow of ordinary
  size; say the number before you start. Model "sonnet"; "opus" for the group that holds the whole (story, plan,
  director).
- Do not tell a subagent what the others answered: needs that do not fit each other are the finding.

### 4. Attach
Lay the cards side by side and join every NEED to a HAND ON. This is where the dependencies show. Look first for:
- **The same thing needed by three or more cards and given by nobody** (who is who, the rules of the subject, the
  style, the free areas of the picture): make it one shared thing, and make it **early**.
- **Different silent assumptions**: put all lines "what I assume if he gives none" side by side. Where two makers assume
  different things about the same question, make one rule that both read.
Then the rest:
- **A need nobody gives**: a component is missing. Add it (a maker, a tool, an outside model), or make it a thing the
  user gives, or a question to him.
- **A give nobody needs**: drop it, unless it is the result.
- **A need in the wrong form** (one gives a text, the other needs a list with seconds): add the small tool or agent
  that turns one into the other, or change one card.
- **A circle** (A needs B, B needs A): split one of them into a first rough work and a later final work, or put a gate
  between.
- **Two makers of one thing**: merge them, or split the thing.
- **A fault only eyes or ears can find**: add a component that can look or listen (a tool that turns the picture or
  sound into something a model can read: frames, a transcript, measures), then a reviewer that reads it. A reviewer
  compares ONE thing with ONE other thing; two comparisons that need different knowledge are two reviewers. Say how
  often each may send back and who ends it. Only what no component can judge goes to the user.
- **Gates**: put the user's approval where a mistake is cheap now and dear later: usually the idea or script, the plan
  before the costly making, the final. As few as possible. A thing he cannot judge by reading it (a list of a hundred
  shots) is no gate: find the first moment he can judge by looking or listening. For each gate, say what he approves
  and what it costs if it is wrong.
- **What to ask the user**: collect every question from the cards, keep the few that save the most, and say when each
  is asked: at the start (a thing he gives), in the middle (the work waits), or without waiting (the work goes on with
  an assumption and his answer comes in as a note).
- **Side by side**: whatever does not depend on each other runs at the same time. Say what waits for what.
- **Per item**: where a component is made per item (scene, shot, line), say the rule that splits it, what all items
  share, and what happens to the others when one item changes.
- **Name every connection by its kind**: gives; the user gives (at the start / asked in the middle / asked without
  waiting); stops for approval; split among a crew; waits for another agent; sent back by a reviewer; asks back (a maker
  cannot fill its order: nobody made a mistake, the order changes); needs a look or a listen first; orders a look (one
  result tells the eyes where to look closer); pays a service; set up once (made for the first video, then fixed); kept
  from video to video; tied to a word or event (it slides when the timing changes and is not made again). If a
  connection is none of these, **name the new kind**: finding new kinds is part of the job.
**Second round.** Every component added in this step that thinks (not a tool) gets its card from a subagent too (one
more subagent for all of them). Attach again. Stop when a round adds nothing; two rounds are usually enough.

### 5. Fold the components into agents
Components are things; agents are their makers, and there are far fewer makers than things. The owner's rule: "Each
agent I told you in the prompt was for one agent, not one for one thing, and one thing being done by multiple
subagents." So:
- Things made by **the same kind of thinking, one after another**, are the works in order of ONE agent (the story, the
  script and the script's lists for the others are one writer; a gate may sit between its works).
- Keep apart only what must be apart: two different judgements (a maker and the reviewer of its work), work that runs
  side by side, work on another model, a crew, a tool.
- Aim at the fewest agents that keep those apart. A workflow for a Short is usually about ten agents, not twenty-five.
Write the agents: name | kind and model | reads | its works in order, each with what it gives | gates between them.

### 6. Walk one video through it
Pick one imaginary video with **flawed** input: write down three things that are wrong with or missing from what the
user gave (the start is cut off, a part cannot be read, the hero loses). Go through the workflow from the first thing to
the last. At each step: does it have everything its card needs, in the form it needs, at the moment it starts? Then walk
the changes: the user changes the script late; one item of a list is refused; a service is down for an hour; he gives
nothing where he was asked; a reviewer sends work back twice. Each time say exactly what must be made again and what is
kept. Wherever the walk breaks, go back to step 4.
Only now compare with what the app has (the list at the end of this file) and mark each component `exists`, `missing`
or `not checked`.

## What you leave
One file, in exactly these sections, so that workflows of different kinds can be laid side by side. Sections 2, 3, 4 and
11 are ONE list seen four ways (components = resources, makers = agents, one connection = one agent reading or giving
one resource): write the list once as data and make the tables from it with a small script, which also says which thing
has no maker, which has no reader and where a circle is.
1. **The finished video** (step 1).
2. **Components**: component | what it is | made by (agent) | exists, missing or not checked.
3. **Agents** (step 5): agent | kind and model | reads | works in order and what each gives.
4. **Connections**: from | to | kind | what passes | must have or better with | why. This table is the heart.
5. **The order**: what starts when, what runs side by side, in a few lines.
6. **Gates**: what the user approves, where, and what a wrong yes costs.
7. **What the user is asked**: the question | when | what it saves | what is assumed without an answer.
8. **Missing parts**: each component the app does not have: what it must do | tool, model or agent | small / medium / large.
9. **The walk**: the three flaws; what broke on the way and how the drawing was changed; what happens at each change.
10. **New kinds of connection** you had to name, and what the logic could not say.
11. **The workflow as data**: resources (id, name, variable / made / fixed, kind, gate) and agents (id, name, kind,
    model, reads, steps with works / gives / after, crew rule, tool).

## Rules
- Do no real work of any component. If you catch yourself writing the script, stop: say what the script must hold.
- Never bend the design to what the app has. Never add a part that neither a card nor a break in the walk asked for;
  beside each added part, say which one asked.
- One agent per kind of thinking. Do not split one judgement into many small agents, and do not give two different
  judgements to one agent. Where no thinking is needed, it is a tool.
- The user's words for things. Plain language. A table where things are compared.
- Say what you do not know. A guess is marked as a guess.

## What the app has today (look only after the walk; brought up to date 2026-12-22)
Agents of the kinds one model (Opus 5.6, Sonnet 5.6), crew (one subagent per given file, or the built-in analysis of a
game recording by parts) and tool; gates; notes that go back to the maker and later agents that adjust; a reviewer that
sends work back; steps that run side by side. Tools: reading a game recording into text second by second; a voice from
a voice service with every word timed and brought to a written pace; laying footage and cutting it by seconds; crop and
camera moves on footage; text, stickers and simple drawn scenes timed to spoken words; captions from the word times;
music and sound effects from a library by rule; a look at any moment as a picture; a check that nothing lies over
another thing; export. It has NO: generated pictures, clips or music; web research; pictures or tables as kinds of
resource; lists whose rows have their own state; anything kept from video to video; several shapes of one video;
payment to outside services; a cut by spoken words; a link to a game or to other programs.
