# The owner: how he thinks, and what he assumes you already see

Read this before you answer him or design anything for him. It is written from working with him, mostly in his own
words. He adds to it and corrects it; when he corrects you on how he thinks, put the correction here.
Last brought up to date: 2026-12-22.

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
