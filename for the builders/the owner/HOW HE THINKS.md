# How the owner thinks, how to take apart what he says, and how to work with him

**For Claude working with the owner in a chat. Never for the agents of the app: never part of a skill, an agent's instructions or a workflow.**
The index is `USER.md` at the top of the app's folder.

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

### How he decides, in his own words (2026-12-22: "It is just how I think naturally")
Every choice is the cheapest arrangement that still works. Cost is tokens AND waiting. His examples below show the
moves; they are illustrations from his Among Us videos, not material for another kind of video.
- **Take everything apart, then join it again until it cannot be joined, or joining gets expensive.** "dissect
  everything, and put it together, until it can not, or it will be expensive attaching it together. ... can I let one
  subagent responsible for one sticker ...? yes, I can, but they are all stickers, right, so let one agent for all,
  and then one agent for all effects." Work of the same kind is one agent; a new agent starts where the kind changes.
- **A dependency is found by asking what could collide, and solved with the smallest thing handed over.** "since I got
  the allocator, I will not afraid of overlapping animation and videos at the same time, then that 2 agents can be run
  at the same time." Side things run through the whole video and must not sit on an effect: "write a change log of
  places where the effects are, and side things skill will be able to read that log, and it will avoid that places".
  An earlier agent that gives each one its place removes dependencies between the later ones, so they run together.
- **When the material itself limits the video, add a material that gives more room.** "each game is a seperate game,
  and I can not make changes of what happened in the game ... Then let me add a side footages. Answer question like
  what side footages I can make by what methods, so that I will have more options for my script, and ... the model
  will have way more space to make up the stories". A limit turns into a question, and its answer into options for the
  agent before it.
- **How agents work together is chosen by comparing the ways and their price.** "Another agent constantly make
  changes? No, to expensive, and have to wait too much, so what about an allocator exist before assigning specific
  resources/footages, instructions for each agents and let it works with its skill and make the scene." Coordinate
  once, in front, not all the way through.
- **The workflow has to be smooth; one agent's own skill may be rough.** "The skill, the work for one agent can be
  not perfect, but the workflow itself have to be smooth, so that the user can easily make changes, give feedback of
  that one thing. Therefor, dont break the work down into too small pieces like one for stickers, one for transitions,
  but attach them together, so that it is easier for the user to work with". An agent is also the place where the
  user gives a note: few agents, each one thing he can point at. The agent's inside gets better later, by his notes.
- **The workflow-building skill works the same way.** "Just a video, detached it all, and got its logic, and design
  the workflow."
So in anything designed for him, each agent and each link carries its reason, and the dearer way that was not taken.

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

## How to work with him
- Discuss before big building; a short plan with what is kept and a cap. "when i told you to use as much token as you
  want without planning, we actually did waste it, because you build without us planning".
- Spend his usage on work where the model thinks and that stays useful whatever changes. He does not want it wasted on
  random or irreversible things. His laptop is weak: keep heavy work off it.
- Plain language, short, results as pictures. He is not a programmer.
- Never ask him to pick the story or the angle of a video. The quality of a script is its reasoning.
- He checks the final result himself. Tell him what is not verified; never say a sound is good.
