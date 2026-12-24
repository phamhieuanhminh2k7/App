# Grey clay objects for the videos (night of 24 December 2026)

For the owner, in ten lines:
1. It works: the app's OWN CODE describes an object from simple forms and the PC's hidden Chrome draws it.
2. It draws on your graphics card (RX 9060 XT): most objects take 2 to 10 seconds, the desk about a minute. No model, no money.
3. One look for all: grey clay, soft light, soft shadow, see-through ground, longest side 1024 pixels.
4. Rights: made here, no other people's file in it, nothing downloaded. Free to sell and to hand on.
5. 13 objects, two angles each, are in `sheet.png` here, and in the app's database (section `objects`).
6. The phone, the monitor and the badge carry the four corners of their screen or field, so code can put a video or words there.
7. Weaker than your example: the people have no faces or cloth folds; they are smooth clay dolls.
8. Free 3D files online exist (CC0), seen mostly for people and furniture. None was taken: downloading needs your yes.
9. A new object is written once by a stronger model; a cheap worker only picks it (card). Asking by settings is not built.
10. About 100 objects: a guess of a few dollars of model work and under an hour of drawing (see the end).

## The roads
| Road | Verdict |
|---|---|
| 2. Made by code (chosen) | works; one look; no rights question; a new angle or number (floors, rows, people) is free |
| 1. Free files online | read about only, nothing downloaded; would give better people, in mixed looks |
| 3. Blender (free, official Python package `bpy`) | not installed; not needed for these shapes. Worth it only for finer people. It is a download, so it asks your yes |

## Road 1: what the sources say (pages read 24 December by a helper; no file taken)
| Source | Licence line it showed | For us |
|---|---|---|
| polyhaven.com/license | "Our assets are all licensed as CC0" | light, textures, models; no people or office things looked for |
| quaternius.com (pack page "animatedman") | "License CC0" | standing and crowd people; FBX/OBJ/Blend; needs a 3D program to draw |
| poly.pizza/m/HMnuH5geEG ("Man", Quaternius) | "Public Domain (CC0)" | licence is per item: check each |
| openclipart.org/faq | "Creative Commons Zero / public domain" | flat drawings only, no 3D |
| Wikimedia Commons, STL files | per file | mostly molecules and 3D prints |
| kenney.nl, si.edu (Smithsonian) | refused the program (403) | left; a person may bring files |
Badge, paper pile, coins, bulb and desk-with-computer were not seen at any of them (not searched deeply).

## Rights of what was made
The shapes are written here; the picture comes out of our own shader (no 3D library, no model file, no texture). Chrome, Python,
Node and Pillow only run it. The blue words on the sheet use Anton (OFL) from `resources/files/fonts`.

## The set
standing man, standing woman, group of three, crowd (26), army (48 in rows), infinity sign of people, office tower, pile of paper,
name badge, phone with empty screen, desk with computer, coin stacks, light bulb. Angles: `front` (almost straight) and
`turned` (three quarters, faces right). Seen in stills by me only; nobody else has judged them; never seen moving in a video.
Faults seen: the man's hair sits like a cap; coins and bulb are plain; in the infinity sign the people are small (use it large).

## Time and cost
Making one object: 0 dollars, no model. Seconds of drawing per angle (measured): figures 3 to 10, crowd/army/infinity 1 to 3,
group 6, tower 10, desk 35 to 70, others 2 to 4. Waiting for the PC's one heavy-work lock was often longer than drawing.
My own work as lead (not the product's price): about 50 minutes of one Sonnet 5.6 helper and one small web helper; tokens not counted.

## How a worker asks
- Today, by card: `res_find` with plain words ("a tall office building" gives `grey-office-tower`); `res_fetch` lays the front
  picture, the turned one and a small `.json` (size, where it stands, screen corners) into the video.
- Not built: asking by settings, e.g. `{"thing": "army-in-rows", "rows": 4, "cols": 10}`. The functions in `things.py` take such
  numbers; it needs one code tool in the engine (the engine was not to be changed tonight).
- Not recommended, not tested: a cheap worker writing the forms itself. The afternoon found Haiku draws weakly from nothing.

## A library of about 100 objects (guess, not measured)
1. A list first, from real scripts: what sentences of the owner's kind of video ask for (`cache/resources lacking.jsonl` grows it).
2. A stronger model (Sonnet 5.6) writes each as 10 to 40 lines of forms, draws it, looks, fixes once or twice. Guess: 0.05 to
   0.15 dollars each, 5 to 15 dollars in all; a second model or the owner says yes before a card is written.
3. Shared parts make it faster and alike: the two people with poses (walk, sit, point, carry), furniture, devices, documents.
   Poses are the biggest gain and do not exist yet.
4. Move the drawing program into the app as a kit (`resources/kits.json`), with the settings tool above.

## Files
`things.py` (the objects), `clay.py` (forms to shader and camera), `render.mjs` (Chrome), `make.py` (`python make.py name`,
`--missing`; takes the heavy lock per object), `sheet.py`, `cards.py` (writes the database), `out/` (26 PNG + .json), `jobs/`.
In the app: `resources/cards/objects.json`, `resources/files/objects/`, `resources/pictures/grey-*.jpg`, one entry in
`resources/sections.json`. `python tools/test_resources.py`: 70 ok, 0 failed; database check: no fault. No commit.
The cards were written and looked at by the same agent that made the drawings.
