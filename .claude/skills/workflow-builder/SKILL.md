---
name: workflow-builder
description: How to turn "I want this kind of video" into a workflow of the owner's video app by SIMULATION - take the finished video apart into its components, let a subagent answer for each component what it needs and gives, attach them, and walk one video through on paper. Nothing is made and nothing is run. Use when a new kind of video (a new project / skill) is to be designed, when a workflow's dependencies are to be found, or when the owner says simulate.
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
- An **agent** has a name, what it reads, its works in order, and what it gives. It is one of: **one model** that
  thinks; a **crew** of subagents for simple repeated work (one per item, by a rule); a **tool** (code, no thinking);
  an **outside model or service** called by a tool (a voice service, a picture or clip generator).
- **An agent links to resources only, never to another agent.** Two agents are joined by the thing one gives and the
  other reads.
- A **gate** on a resource: the work stops there until the user approves; what reads it comes after. An agent's later
  works may sit behind a gate on its own earlier output.
- A **reviewer** reads what others made (or their change logs) and may send work back to its maker.
- A **note** of the user goes to the agent that made the thing; later agents adjust.

## The five steps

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
a crew repeats it per item / a tool / an outside model). Mark it `exists` or `missing` in the app; missing changes
nothing in the design.

### 3. One subagent per component
Hand each component to a subagent (model "sonnet"; components that hold the whole, such as the script or the plan, to
"opus"). It does not do the work. It **answers as the maker of that component**, on this card and nothing else:

```
I MAKE: <the thing, in what form: text / list / picture / clip / sound / a change of the video; one or one per item>
I NEED BEFORE I START: <each need on its own line: what exactly, in which form, how exact it must be, and what I do with it>
I CAN START WITH LESS IF: <what I could begin from, and what I would have to redo later>
I WOULD ASK THE USER: <each question, what his answer saves, and what I assume if he gives none>
WHAT I HAND ON MUST HOLD: <what a later maker will need to find in my thing>
PER ITEM: <no / yes: one piece of work per ... ; what the items share>
WHAT GOES WRONG MOST: <the usual faults of my thing; who can see each: code / an agent that can look or listen / only the user>
WHEN SOMETHING BEFORE ME CHANGES: <what I can keep and what I must make again>
I COST: <rough: model work, a paid service, minutes; heavy on the PC or not>
```
Give the subagent the description of step 1, the list of components (names only) and the card. Do not tell it what the
others answered: needs that do not fit each other are the finding.

### 4. Attach
Lay the cards side by side and join every NEED to a HAND ON. This is where the dependencies show.
- **A need nobody gives**: a component is missing. Add it (a maker, a tool, an outside model), or make it a thing the
  user gives, or a question to him.
- **A give nobody needs**: drop it, unless it is the result.
- **A need in the wrong form** (one gives a text, the other needs a list with seconds): add the small tool or agent
  that turns one into the other, or change one card.
- **A circle** (A needs B, B needs A): split one of them into a first rough work and a later final work, or put a gate
  between.
- **Two makers of one thing**: merge them, or split the thing.
- **A fault only eyes or ears can find**: add a component that can look or listen (a tool that turns the picture or
  sound into something a model can read: frames, a transcript, measures), then a reviewer that reads it. Only what no
  component can judge goes to the user.
- **Gates**: put the user's approval where a mistake is cheap now and dear later: usually the idea or script, the plan
  before the costly making, the final. As few as possible. For each, say what he approves and what it costs if it is
  wrong.
- **What to ask the user**: collect every question from the cards, keep the few that save the most, and say when each
  is asked: at the start (a thing he gives) or in the middle (the work waits).
- **Side by side**: whatever does not depend on each other runs at the same time. Say what waits for what.
- **Per item**: where a component is made per item (scene, shot, line), say the rule that splits it, what all items
  share, and what happens to the others when one item changes.
- **Name every connection by its kind**: gives; the user gives (at the start / asked in the middle); stops for
  approval; split among a crew; waits for another agent; sent back by a reviewer; needs a look or a listen first; pays
  a service. If a connection is none of these, **name the new kind**: finding new kinds is part of the job.

### 5. Walk one video through it
Pick one imaginary video and go through the workflow from the first thing to the last. At each step: does it have
everything its card needs, in the form it needs, at the moment it starts? Then walk the changes: the user changes the
script late; one item of a list is refused; a service is down for an hour; he gives nothing where he was asked; a
reviewer sends work back twice. Each time say exactly what must be made again and what is kept. Wherever the walk
breaks, go back to step 4.

## What you leave
One file, in exactly these sections, so that workflows of different kinds can be laid side by side:
1. **The finished video** (step 1).
2. **Components**: a table: component | what it is | maker (kind, model) | exists or missing.
3. **Connections**: a table: from | to | kind | what passes | why it is needed. This table is the heart.
4. **The order**: what starts when, what runs side by side, in a few lines.
5. **Gates**: what the user approves, where, and what a wrong yes costs.
6. **What the user is asked**: the question | when | what it saves | what is assumed without an answer.
7. **Missing parts**: each component the app does not have: what it must do | tool, model or agent | small / medium / large.
8. **The walk**: what broke on the way and how the drawing was changed; what happens at each of the five changes.
9. **New kinds of connection** you had to name, and anything in the logic that could not say what this video needs.
10. **The workflow as data**: resources (id, name, variable / made / fixed, kind, gate) and agents (id, name, kind,
    model, reads, steps with works / gives / after, crew rule, tool).

## Rules
- Do no real work of any component. If you catch yourself writing the script, stop: say what the script must hold.
- Never bend the design to what the app has. Never invent a part that no card asked for.
- One agent per kind of thinking. Do not split one judgement into many small agents, and do not give two different
  judgements to one agent. Where no thinking is needed, it is a tool.
- The user's words for things. Plain language. A table where things are compared.
- Say what you do not know. A guess is marked as a guess.
