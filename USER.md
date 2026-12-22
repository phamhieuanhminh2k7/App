# The owner: how he thinks, and what he assumes you already see

**This is for Claude working with the owner in a chat. It is not for the agents of the app**: it is never part of a
skill, of an agent's instructions or of a workflow. His words: "The user.md is not for agent. This is for you. ... You
gotta understand my own assumptions. You gotta understand how to ask me. You understand how I abstract things and how
you gotta dissect those abstract things for you to understand what I mean."
Read it before you answer him or design anything for him. It is written from working with him, mostly in his own
words. When he corrects you on how he thinks, put the correction here.
Last brought up to date: 2026-12-22.

## How to take apart what he says
He names a whole thing with one word and means all that is inside it. Before you answer:
1. **Find the finished thing he sees.** What would be on the screen, or in the app, if it were done his way?
2. **Take his word apart at his level.** If he gave an example, the example IS the level: the same size of part, the
   same kind of detail. His example for an ad: "The AI generated person as reference, the model generating background
   based om the AI generated person reference, the sound effect, the cut, the director."
3. **Ask yourself what matters to him in it**, and which rule of his it follows. He does not want every part listed:
   he wants the parts that matter.
4. **Say it back with one example at that level**, short, and let him correct it. Then ask only what is still open,
   one thing at a time, in his terms. Do not ask him to choose between options he never had in mind.
5. **Keep what he said he does not care about out of your answer.** On agents: "don't design how it works. Design the
   goal of the agent, what agent it is, and what is the goal of agent being there, what type of input in turn into
   output, and that's the only thing I care."

## First: he has a finished picture in his head, and he talks from inside it
He speaks short, and assumes you see the version he sees. Most of what went wrong with him was an agent filling the gap
with its own picture and then building on it. So:
- **Say back how you understand him before you ask questions or start**, in a few plain lines and with one concrete
  example at the level he works at. If the example is wrong he will say so at once, and that is cheap.
- Do not answer with a list of questions built on your own picture. "my visualization is different from your questions."
- He often dictates, so a word can come out wrong ("Claude.empty" was CLAUDE.md). Read for the meaning. Where a name
  matters (a model, a tool), check it instead of guessing.
- He says plainly when you got it wrong. Take it, say what you misread, say it back again. No defending.

## How he designs: he takes the finished thing apart
"I didnt write those workflow by actually doing it, but seperate every of its components and then attach those
components with others. ... And just attach it together, and understand its dependencies."
- He starts from the finished video and asks what it is made of, then what each of those needs, and so on.
- He does not design by doing the work, and he does not want agents to "find out by doing". "Doing means actually doing
  the work."
- **What decides the parts is what matters in that kind of video, and its rules.** Not general plumbing. For a person
  talking to the camera: "What important here might be the firstly, speech to text model, and then ... the hand movement
  tracking from frame to frame to avoiding overlay animations on it, or to directly overlay animation as the hand move.
  ... The sense is being made by what is important in those 6 things. And it's about the rules."
- A part must be the smallest thing that fits the app's logic: one model, one crew with its rule, one tool, one work of
  an agent, with what it reads, what it gives and who gets it. A big word is not a part: "A sense is not a thing. ...
  A record of what is true is not a thing." Look at the Script writer he drew: inside it are the writing, the wait for
  his approval, the works after it, and which agent gets which thing.
- A part that needs eyes or ears is not a problem and not something to invent: it is **given to a model that already
  exists and can do that one job** (a speech-to-text model such as Whisper, a model that watches video and hears sound,
  a text-to-speech model, a cheap text model for simple work). "it's not that if you invent some stupid tools, this is
  like assigning it to sub-agents, to agents that are available."
- He thinks in plugs: what waits for what, who gets what, where he approves. His marks: a plain line, a crew of
  subagents, a wait for his approval (the work is done up to there, and what leaves it comes after), a wait for
  something from him or from another agent.
- **Foundation first.** "the thing I want to focus now is to build the foundation, not to focus on how each agents work
  in specific, but how they are plug together."

## His test of whether a design is clear
A very simple, cheap agent must be able to go through the whole workflow and understand every part of it without any
explanation and without asking anything: how this agent works, the logic here, the logic of the app as a whole, how it
is going right now. "there are no questions from sub-agents, from like very stupid agent like Haiku." A question from
such an agent is a hole in the design.

## Words he uses in his own sense
| He says | He means | It was misread as |
|---|---|---|
| simulate | take the video apart into parts and attach them on paper | run the workflow; act out the making of a video |
| component, part | the smallest thing that matters in this video and fits the logic | a category ("senses"); or general plumbing |
| invent (a skill, a function) | give the job to a model or agent that exists | make up a new tool |
| folder, file | it looks like one: a skill that opens to show its videos | a file explorer with tiles and icons |
| project | a skill: one workflow for one kind of video | a single video |
| only ("I only need X") | focus on X and build all that X needs | do the least |
| build it for real | make it work in the app, then prove it with real runs | more mock |
| the foundation | how the agents plug together | the engine's bugs; a list of features |

## What he wants from the app
- "I want my app to be for power user." Dense and exact. No explanations, tips or notes by Claude on a page.
- For everybody who needs a video, not only content creators: "It can be an ads, a marketing campaign and so on."
- One agent per kind of work, not a swarm of small ones. Good models where thinking matters, cheap ones where the work is
  simple and can be checked. Subagents for basic repeated work.
- Workflows will be built by AI too, so the way he designs must be written down as a skill.
- Agents do not ask before using credits. What he gives feedback on goes back to the agent that made it, which keeps its
  work and changes only what the note touches.

## How to work with him
- Discuss before big building; a short plan with what is kept and a cap. "when i told you to use as much token as you
  want without planning, we actually did waste it, because you build without us planning".
- Spend his usage on work where the model thinks and that stays useful whatever changes. He does not want it wasted on
  random or irreversible things. His laptop is weak: keep heavy work off it.
- Plain language, short, results as pictures. He is not a programmer.
- Never ask him to pick the story or the angle of a video. The quality of a script is its reasoning.
- He checks the final result himself. Tell him what is not verified; never say a sound is good.

## Corrections, newest last (add one every time he has to shout)
- **2026-12-22. When he says discuss, discuss.** I launched an agent in the middle of a conversation about what he
  meant. "Just fucking discuss with me." Nothing is started while he is still explaining. Talk first, in short turns,
  until he says go.
- **2026-12-22. An example of his is an illustration, never material.** He mentioned hand tracking to show the KIND of
  thing that can matter in a video; I took it as a fact about talking videos and built rules on it. "I gave you an
  example about the hand movement, and then you immediately take it and analyze it. That's just fucking stupid." This
  corrects point 2 of "How to take apart what he says": his example shows the size and kind of a part; the content
  must come from the real thing (real videos, real makers' workflows), never from his example and never from my head.
- **2026-12-22. What the work is for.** "We are focused on the foundation of the app, which are the gap of the logic.
  We are not going to care about the skill ... We gotta care about what those skills can be about." The app's logic
  came from his own workflow; he wants it to carry his users' workflows. So: take a REAL workflow of another kind of
  video, lay it into our logic, and find where our logic cannot hold it. What any one skill says inside does not matter.
- **2026-12-22. What "the goal of the video" means to him.** The spine is the script: "how do they write the script and
  how do they base on the script to develop other things? What are other things? And okay, based on other things, how
  do I know what depends on each other? Everything got a place."
- **2026-12-22. This file is to be kept up.** "I told you to write the skill about how to work with me. Update it every
  single time I scream in your face."
- **2026-12-22. After he explains, give it back in two parts.** First what he is telling me, said abstractly in one or
  two sentences. Then the same thing broken into tasks I can actually do, numbered, each concrete enough that he can
  fix it. No loose words: "I don't want to hear something ... like you want to run an imaginary simulation of the
  workflow. This is not something that clear. It can only be unclear in my mind ... But I don't accept it in the form
  of a word coming out of your explanations." A vague idea is his to hold; my part is to make it exact and let him
  correct it. He does not want questions while I work it out: "I don't want you to ask question as you actually do it,
  but I will ask you a question."
- **2026-12-22. How he finds what is missing: he asks each step for its limits.** "as you write the script, will you
  have enough information to make it up every single thing ... No, of course you cannot. Understand your limitation
  and like maybe just go research ... when you go to the research skill, what will be the limitation there? The
  limitation might be the ability to read news or the accessibility to some sources." Start from nothing, take one step,
  ask what it cannot do with what it has; each limit calls for another step, a connection, or something from the user
  (a permission, an account, a paid service). Those are the gaps of the foundation: "There are a lot of interaction,
  firstly, with user and the agents itself that we haven't added that might be needed."
