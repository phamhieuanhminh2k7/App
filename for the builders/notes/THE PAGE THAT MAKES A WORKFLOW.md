# The page that makes a workflow (28 December 2026)

**Since 29 December 2026 a finished video fills fixed seats instead of making one agent for each seen thing: read `REPORT 2, THE MAKER ON HIS STRUCTURE.md` and the section of that day in `CLAUDE.md` first. What stands here about agents, layers and Haiku is the way before; what stands about the page still holds.**

For another Claude chat. What the owner asked: he gives a finished video, watches the app take it apart, and a workflow of agents comes out of it. His words of the day: one agent for each thing a viewer can see or hear and point at, one seat that assigns; each agent one Sonnet; no Haiku blocks, no single Opus making the whole video, no agent that rescues another; what code can measure stays with code; one Opus as the chat of the page, outside the workflow; nobody changes agents by hand any more.

He has judged none of this yet.

## What the page does now
A project without agents shows one place: "A finished video", a button, or drop a file. Then:
1. **The taking apart, live.** A timeline with rows (picture and its layers, spoken words, text on screen, movement, cuts, sound), filling in while code, the watchers and the readers work. Four marks above say who is at work and how far. Any moment can be clicked: what was found there stands below in words, beside it what was found over the whole video.
2. **The workflow is made by itself.** The chat (Opus) says little while it works; a line shows what it does ("Writes the skill of Photo band"). Stop is there.
3. **The drawing appears.** A click on an agent opens it: what it reads, gives, its works in order, its whole skill. A click on a thing shows who makes and who reads it. Nothing can be typed into except the project's name.
4. The chat says in a few plain sentences what kind of video it saw, which agents it made and why, what he has to give, and what cannot be made here.

A click on the video at the left goes back to the taking apart. "Another video" and "Make the workflow anew" ask first when a workflow stands there already; the old one is kept in the app's memory (`workflows before\`).

The given video and everything found in it lie in the project's `Reference videos\` (since 29 December; before, in the app's memory).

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

## Does such a workflow make a video? Yes
Tried with the first of the two workflows, in a test copy. There is no filmed talk on this PC and no key of the voice service, so I put a "talk" together: 45.7 seconds of a voice the app had made earlier (a script about the spotlight effect, a wholly different subject) over free footage of a man at a microphone, and three free clips. His lips do not fit the words. I said yes to the assignments in the owner's place.

- **The assignments** were thought through: 14 moments, each with its own picture; two drawn scenes that belong together; one strongest moment ("everyone is holding a spotlight": figures gather behind the speaker and each turns a light on himself). One agent (Icons) was not needed and cost nothing.
- **The film**: 45.7 s, 1280 x 720, every picture there. Giant words behind the head, a black-and-white world, a number card that rolls, a band with small drawn pictures, a last sentence led by a light. It has the manner of the given video and none of its content. In stills it is far above captions over a speaker.
- **The reviewer** saw the 31 stills and sent back two things, both right: the crowd was too far away to look at anybody, and it could not be seen that each figure lights himself. Both agents mended just that.
- A listener program hears every word of the talk in the finished film, so nothing covers the voice. Whether it sounds good nobody can say.
- Cost to the first film: 3,868 credits, 5 minutes of it filming. The dear ones: Scenes 816, Cut-out world 652, Word boxes 551.

Faults found on the way, repaired in code, so for every such workflow:
| What | Why |
|---|---|
| Agents saw black, or no speaker, where he will stand | they saw only the layers whose logs they read; now all they come after |
| The reviewer did not look again after a correction | new stills had the old names and counted as unchanged |
| All sounds equally loud, whatever the agent wrote | now each has its own loudness and length |
| The words of the chat were gone when another workspace was chosen | the talk was kept by folder; now by project |
| Holes at mouth and chin of the cut-out speaker (dark beard, dark room) | inside the face, whose place is known, he is now whole |

**The second round.** With these repairs I let the same video go on from the cutting-out. Layers that nothing broke were only run again by code and cost nothing. Four agents had to move things, for only now they saw the speaker where he really stands. The reviewer looked six times in all and sent back 2, 3, 3, 2, 1 and then nothing: a microphone on a shirt that looked like a magnifying glass, a band that grew too tall, a crossed-out word nobody could read, a light drawn as a hard square. All right in themselves.
It cost another 3,849 credits, as much as the whole first film: **7,717 in all, 7.70 dollars**. That is the weak side of this way: every correction is a whole new file of code from Sonnet, and "Scenes" alone came to 1,763. A normal first video, with the repairs in from the start, should lie nearer to the 3,868 of the first round. That is a guess.

The film lies in `D:\App data\Old things\Trial film, 28 December 2026\` (not in git).

Still wrong in the last film too: at 11.4 s a title of the scene that has just ended fades over the speaker's hair (a rule against it stands in `kinds\layers\agent.md` since then, not tried); a brown patch with a visible edge beside him from 26 to 31 s; the edge of his hair is rough. The reviewer sees single stills and misses such passages.

## What I decided
- The preview of a video was empty for a film that a workflow makes as a file. Now it plays there, and pictures stand under the words of what is chosen (nobody asked for it; without it he would not see his video in the app).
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
- Only this one video was taken apart with real models, and one film made. That the skill is general is meant and read, not proven on another kind.
- I looked at stills, also of the passages, never at a film in movement.

## Checks
`python tools\test_layered.py` (31, the tools and the film really made on a small test film), `node tools\test_apart_page.mjs` (23, the page), and `test_flowpages.mjs` (303, and 60 with `--count`), whose parts about hand editing were replaced; `test_security.py` got the new way to a film (66). `test_place_saving.mjs` and `preview\saving.ts` are gone with the hand editing.

When many checks run beside a film being made, some fail by time and are green alone (seen today: `test_workspace`, `test_phone`, `test_place_projects`). `test_short.py` cannot run on this PC (the film game was never started here), `test_tools.py` skips (no real voice takes here).
