# The skill canvas: what it must show, learnt from the app itself

Written 2026-12-19 from the seven real skill files, the creator's and the runner's own step lists
(`engine/skills.py`: `STEPS`, and the plan of `run`), and how workflow builders handle plugs.
`CANVAS.json` beside this file is the same thing as data; the page draws whatever it says.

## What was learnt

1. **The jobs are different in every skill.** pov_yasb has: write the moments (Opus), find things on
   screen (code), checks, build. text_explainer has: write the moments (Haiku), check, build.
   meme_short has five other jobs, fact_explainer four others, and a skill that is still learning
   has only a first guess of its jobs. So the middle of the canvas cannot be a fixed list of boxes:
   it is drawn from the skill's own `jobs`, laid over the runner's real steps.
2. **The runner's steps are the same for every built skill**, some only when the skill has that part:
   write the list of moments -> find things on screen -> (the sound: voice file, voices, fetch what is
   missing, music and effects) -> build -> check -> (sound check) -> judge.
3. **Creating a skill has its own five steps**: read the examples, style and words -> take the
   examples apart -> rebuild them to check -> find the cheapest model for each job -> save.
4. **Three kinds of plugs, which behave differently:**
   - plugged ONCE into the skill and kept: what it learns from, resources, services, the allowance;
   - asked for EVERY video: the skill's `inputs` (a recording, a script...), different in every skill;
   - plugged once for the whole APP: services (the Claude models, the voice service and its key
     file). One service serves every skill; it is never copied into a skill file or a shared copy.

## What is compulsory

| To... | must be plugged in |
|---|---|
| exist | a name. Nothing else: an empty skill is allowed and shows everything as missing. |
| be followed by the chat's Claude (state "learning" or "rules") | a style (from finished videos) or the owner's own words |
| be built | two videos of this kind made in the app and kept as examples; the Claude models |
| make a video by itself | built (pieces and a frame exist); its writer's model; every required input, given for that video; the voice service when the skill has voices; every resource it needs, each either there or switched to "run without it" by the owner; an allowance |

"Make a video" and "Build" are refused, by the button and by the server, with the list of what is
missing. Optional things never block and are drawn fainter.

## What changes over time (and must be visible without opening anything)

- where the skill stands (learning -> first videos -> built -> trial -> automated);
- each job: who does it (code, Haiku, Sonnet, Opus) and how far it is proven (not tested ->
  tested alone -> proven on a whole video);
- the rules learnt from notes (the count, and the newest one);
- the resources (how many, megabytes of the allowance);
- the version, with what changed last and a way back;
- what waits for the owner;
- real cost against the estimate, per step.

A box that changed in the newest version carries a small mark; a job whose proof is missing looks
unfinished, not broken.

## Rules for the page

1. The graph comes from the skill, never from a list in the page.
2. One state per box, shown by colour and one short line: plugged in / ready, needs something (and
   what), not built yet, working, failed (and why), waiting for a limit, optional and empty.
3. Problems are counted in one bar at the top and listed there; clicking one opens its plug.
4. A service is shown on every box that uses it, but plugged in at one place.
5. Nothing private or secret is drawn: the key file is "there" or "not there", never its content.
6. The owner plugs; the app wires. Free rewiring is not in this version.

## Learnt from other workflow builders (n8n, ComfyUI, Node-RED, Make; their own docs and forums)

- **A warning must be true.** The most common complaints about n8n are false "credentials not set"
  marks on boxes that work. So a plug's state comes from a real check (the file is there, the
  resource is in the index, the service answered) made when the canvas opens and after each change,
  never from a guess; a box that worked in the last run is never marked as missing.
- **Services live apart from the workflow** and many boxes point at one; an exported workflow carries
  only the service's name, never the secret. Show on a service how many skills and boxes use it.
- **Problems show before the run, not after** (ComfyUI only shows a red input after you press run;
  Node-RED shows a triangle at once and says why on hover: do it that way).
- **Switching a box off is a real state** (ComfyUI: bypass): our "Run without it".
- **What ran is kept per box**: for the newest video, each box can show what went in, what came out,
  how long it took and what it cost (the run's own records). Version history with a way back is a
  paid extra elsewhere; here it is part of the skill.
- **A change is a draft until it is proven**: the version that makes videos is the last proven one.
