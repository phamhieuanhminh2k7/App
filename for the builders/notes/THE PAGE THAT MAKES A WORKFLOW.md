# The page that makes a workflow (28 December 2026)

For another Claude chat. What the owner asked: he gives a finished video, watches the app take it apart, and a workflow of agents comes out of it. His words of the day: one agent for each thing a viewer can see or hear and point at, one seat that assigns; each agent one Sonnet; no Haiku blocks, no single Opus making the whole video, no agent that rescues another; what code can measure stays with code; one Opus as the chat of the page, outside the workflow; nobody changes agents by hand any more.

He has judged none of this yet.

## What the page does now
A project without agents shows one place: "A finished video", a button, or drop a file. Then:
1. **The taking apart, live.** A timeline with rows (picture and its layers, spoken words, text on screen, movement, cuts, sound), filling in while code, the watchers and the readers work. Four marks above say who is at work and how far. Any moment can be clicked: what was found there stands below in words, beside it what was found over the whole video.
2. **The workflow is made by itself.** The chat (Opus) says little while it works; a line shows what it does ("Writes the skill of Photo band"). Stop is there.
3. **The drawing appears.** A click on an agent opens it: what it reads, gives, its works in order, its whole skill. A click on a thing shows who makes and who reads it. Nothing can be typed into except the project's name.
4. The chat says in a few plain sentences what kind of video it saw, which agents it made and why, what he has to give, and what cannot be made here.

A click on the video at the left goes back to the taking apart. "Another video" and "Make the workflow anew" ask first when a workflow stands there already; the old one is kept in the app's memory (`workflows before\`).

The given video and everything found in it lie in the app's memory (`taken apart\`). In the project lies only `workflow.flow`.

## How the workflow is made
| Who | What | File |
|---|---|---|
| Code | words with their seconds, cuts, movement, changes between pictures, loudness and short sounds | `engine\take_apart.py` |
| Haiku, the watchers | one question about one stretch, from a few stills (about 140 calls for a minute of video) | same |
| Sonnet, the readers | one layer over the whole video: its kinds, sizes, colours, how it moves, when it comes. They look themselves and correct the watchers | same |
| Opus, the maker | reads all that, looks at stills and close at single moments, decides what the video is made of, makes the agents, writes a skill for each | `engine\flow_maker.py` |

What Opus knows is a skill of the app, `engine\kinds\maker\skill.md`: how to go from a video taken apart to agents, how to split, what each reads and gives, how a skill is written (what it makes and what that does for the viewer, its sorts with numbers, how it moves, its time, how it stands with the others, how to choose, what a cheap copy leaves out, how it is made here, what to ask of its own stills). No video is in it. `form.md` beside it is the form of the answer. The list of what code can do is taken from the tools themselves, not written by hand.

Code does not choose agents. It only checks: every thing has a maker, no circle, one seat assigns, a skill is long enough and holds no words of the one video. What is wrong goes back to Opus in plain words. While a skill is missing Opus is sent on, three times at most.

**What such a workflow runs on** (`engine\layered.py`, `flow_tools_layered.py`, `kinds\layers\`): a film is a pile of layers. Each seen thing is one agent that writes its layer for the whole film as code on a page. It gets the assignments that name it, the spoken words with their seconds, and the logs of the layers before it (code measures where their things stand and when). It sees stills of its layer on the others, corrects itself, hands in. Then code joins, a reviewer looks at the stills and sends faults back, code films it and lays voice and sounds under it. An agent the plan does not name is not called and costs nothing.

## Proven
- Twice from intro.mp4 (one minute), in test copies. The second time from the dropped file to the last skill with nobody touching anything: 9 minutes.
- Both times Opus came to nearly the same split by itself: speaker, full scenes, photo band, cut-out world, giant word behind the head, icons, boxed words, free words, around them the assigning seat, sounds, reviewer and four pieces of code. 11 agents with a skill of 850 to 1,140 words each.
- I read the skills. They are concrete (places, sizes, seconds, colours, what goes wrong) and general: no sentence and no subject of the video is in them (looked for by code and by eye).
- I read what was found through: it agrees with the stills I looked at; where the watchers were wrong the readers had corrected them. Not every moment was compared.

| Cost in credits (1000 = 1 dollar) | first | second, clean |
|---|---|---|
| Haiku | 160 | 155 |
| Sonnet | 410 | 434 |
| Opus | 2,957 (with an error of mine in between) | 2,195 |
| Together | 3,526 | 2,784 |
| Taking apart | 2:40 | 3:01 |

FIRST_VIDEO

## What I decided
- The making starts by itself when the project has no agents. With agents there, only the button starts it, after a question.
- One chat on this page. The chat of each agent, the learner with its proposals, the branches, numbers, rules and "Test this agent" are off the page. The engine still has them. The count of proposals is gone from the home page, for nothing could be opened from it.
- The project can still be renamed by hand at its name; the New video button stays.
- One given video for a project, 15 minutes at most.
- Each thing a viewer sees is one layer over the whole film, made by one agent in one go. Not one call for each moment: one agent keeps its things consistent.
- The workflow stops once for his yes, at the assignments, before the costly part.
- The maker may choose which tools of code it uses; it cannot invent tools.
- `engine\build_from_reference.py` (code choosing from a list) is no longer used by the page. I did not delete it. The older question, whether the engine code that only served the old workflows may go, is still open: `CODE OF THE OLD WORKFLOWS.md`.

## Not done
- Changing the workflow through the chat, feedback on a video, versions, Haiku as workers: he said not now. The chat has a tool to change an agent (`skill_ops`), nobody tried it.
- No link as a source, only a file.
- The drawing is wide. At first one sees its beginning; the row of names above it leads to every agent.

## Could not check
- Nobody here can hear. Sound is measured: how loud, where short sounds are. What they are is not known, and the skill of the sounds agent says so.
- Words are heard by a small English listener: another language comes out wrong.
- Only this one video was taken apart with real models. That the skill is general is meant and read, not proven on another kind.
- I looked at stills, never at a film in movement.

## Checks
`python tools\test_layered.py` (a workflow made and run with stand-in models), `node tools\test_apart_page.mjs` (the page), and `test_flowpages.mjs`, whose parts about hand editing were replaced.
