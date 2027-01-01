# The film studio: how it works inside

1 January 2027. The plain overview for the owner: [THE FILM STUDIO.md](THE%20FILM%20STUDIO.md). What an agent reads: `studio/GUIDE.md` (the whole language on one page, given by the tool `studio`, `do: guide`).

## In one paragraph
An agent writes one text, `film.txt`. `studio/studio.mjs` (Node, no packages) opens a hidden Chrome on this PC, which draws the scene with its own 3D program (plain JavaScript and WebGL2, `studio/page/`) and packs the pictures with the graphics chip's own video encoder; ffmpeg only adds the voice. The same text gives the grey draft and the finished film. No game, no window, no model inside.

## The way of a film
| Step of a film studio | Here | Costs |
|---|---|---|
| Script, voice | writer, voices: as before. The voice is the clock | |
| Breakdown, floor plan, shot list | the Allocator: scenes first (one place, one hour, who stands where), then shots | one answer |
| Staging and rough layout (previs) | the Animator writes `film.txt`; `look` with `draft` gives a grey sheet, 3 stills a shot | about 10 s |
| Checking the plan | code: hidden faces, faces in the strip of the words, jumps between shots, sliding feet, somebody before the lens | free |
| Locked draft | `draft`: draft.mp4, grey, people by the colour of their side, blocks as outlines | under a minute |
| Shooting | `film`: 1080 x 1920, 60 pictures a second, about 8 to 13 pictures a second are made, with sun, shadows and haze | 7 to 11 minutes for 90 s |
| A take again | every shot has a print (`shotKey` in `film.js`) of all it depends on: its scene, the signs and words in it, and the content of the figures that stand in it. Only changed ones are filmed; a new soldier of the project changes nothing for the others; when the studio itself changed, all | seconds |
| Voices later | Voices plans the seconds (silent file, list of words, room for each line). The mouths move from the list of words, so the real voice only films the shots with words again, no agent. Tried with the draft: of 5 shots the 3 with words were made again, in 7 to 10 s | no model |
| Script supervisor | `log`: change log written by code, to the hundredth of a second | free |

## The files
| `studio/page/` | |
|---|---|
| `script.js` | reads `film.txt`; every mistake becomes one sentence with its line. Here the language is defined |
| `film.js` | the film: opens it, stills, sheets, draft, film, log, checks (`check`), list of names |
| `scene.js` | one scene: named people, crowds, pairs, presses, arrows, smoke. `draw(t)` asks who is seen at second t and gives only those to the card |
| `places.js` | the parts of a place (road, woods, trench, house ...). A new part is one line |
| `world.js` | the ground and blocks, in pieces of 16 x 16; a piece is made only when a camera looks at it. Light of the sky and dark corners are worked out as the game does |
| `cast.js`, `people.js` | figures: boxes on bones, faces, states, things in the hands; thousands drawn in one call |
| `moves.js` | takes a movement by name: measured ones (`motion.bin`) and described ones (`keys.js`); blends, feet that stay on the ground |
| `scene.js`: `g_fight`, `g_press`, `g_column`, `flight` | many: pairs that fight, two walls that shove, an army on the march, an army that breaks and runs |
| `pairs.js` | blow and answer of two men on the same frame |
| `camera.js` | turns "waist of HENRY front-left low 50mm" into a place and a lens |
| `light.js`, `glsl.js`, `stage.js` | the hours of the day as a table; how a surface is lit; the order in which a picture is made |
| `bits.js` | dust, sparks, mud, smoke, breath, rain |
| `studio/take/` | `blocks.py` takes the block pictures out of the game on this PC; `motion.py` with `motions.txt` turns recorded movements into `motion.bin` |
| `studio/wardrobe/` | makes soldiers of any war by picking |

`engine/studio.py` is the door for the agents, `filmed` in `engine/hand_tools.py` the tool, `tools/test_film_studio.py` the check (24, with made-up pictures and people, about half a minute).

## The data, outside the program
`D:\App data\Studio\`: `packs\minecraft` (block pictures), `motion`, `wardrobe`. **The pictures are exchangeable**: another folder under `packs` with the same three files gives another look. Nothing of it is ever in git (the repository is public). Missing block pictures are taken from the newest game on the PC at the first use.
A project's own people lie in the project, `Code\<agent>\cast`; the studio reads every such folder.

## The light: the shader look, own code
Nothing was taken out of the shader pack of the game (its files were not opened). Pictures of the old film served only to compare. Brightness is counted as in nature and made into a picture at the very end.
| What one sees | How |
|---|---|
| Warm sun, long shadows with soft edges | the scene is drawn three times from the sun (near, middle, far; 2048 points each); the further the thing that throws a shadow, the softer its edge. Men outside the picture whose shadow falls into it are drawn too (`inView` in `scene.js`) |
| Cool shade, dark corners | light from the sky above and from the ground below; what lies close together gets less (`CLOSE_F`) |
| Steel, wet mud, puddles | `lit`: how much a thing mirrors, how smooth it is; puddles mirror the clouds and what stands beside them (`JOIN_F`) |
| Haze, sun rays | `air`, and `RAYS_F`: where the air is lit and where a shadow stands in it |
| Clouds | soft heaps with sun behind them (`clouds`) |
| Glow, film colours, an eye that gets used to the dark | `DOWN_F`, `UP_F`, `METER_F`, `LAST_F` |
The grey draft uses none of it (`uDraft`). `node studio.mjs took film.txt --t 12` tells where the time of one picture goes.

## Only what the camera sees
- Ground: only pieces inside the camera's view are made.
- People: each is asked whether he stands in the view; the others are not moved, not clothed, not drawn. Far men get fewer parts and a simpler pose, and are moved fewer times.
- A man of a crowd needs no memory: his place, step, face and start are worked out from his number and the second. So any second can be filmed without the ones before it.
- Who of the many would hide somebody the camera films is found before the shot (`scout`, `hides` in `scene.js`: the shot is walked through every 0.16 s without drawing) and left out of the whole shot, so nobody pops in or out.

## Tried by fresh agents before the real work
On 1 January 2027, at about 17:15, three agents who knew only the guide each filmed one part (speech, battle, ending) side by side. They found 35 faults; the ones that mattered were repaired within the hour: a change at a cut came a quarter of a second late, nobody could get off a horse, the hood did not change heads, a dead man stood up when his hand was held, blows were too quick to read, the crowd covered the king, arrows hit nobody, the two lines had no crash. This is a cheap way to test a tool: about 165,000 tokens each, 8 to 13 minutes.

## Added for the three wars of 1 January 2027 (evening)
| What | Where |
|---|---|
| Signs: box, colour of the edge, four sizes, never wider than 78 % of the picture; letters of other languages are the plain letter and its mark | `BOX`, `SIGN`, `MARK`, `write` in `film.js` |
| Gas: a bank that crawls, follows the ground, soft at its edge | `gas` in `scene.js`, the haze in `glsl.js` |
| Riders break into men on foot: each man knows when the rider in his lane reaches him; he is thrown back, or runs first; horses part round a named man on foot | `ridden_down`, `struck` in `scene.js` |
| Guns: flash and smoke at the second of the shot | `shot` in `scene.js`, `muzzle`, `gunsmoke` in `bits.js` |
| Shields: `shield_wall`, `shield_roof`, `shield_run`; `ride_lance` | `keys.js` |

## The night of four films (1 to 2 January 2027)
Four war shorts made by the agents of `War shorts`, all at the same time. Credits (1000 = 1 dollar), first version, longer version and corrections together:

| Film | Scenes | Seconds | Animator | Characters | Whole video |
|---|---|---|---|---|---|
| Agincourt once more (filmed once, 5 scenes corrected) | 91 | 136 | 13,042 | 1,101 | 49,900 |
| Thermopylae (filmed twice, speaking scenes a third time to the real voices) | 85 | 149 | 17,967 | 10,651 | 98,900 |
| Vienna (the same) | 81 | 136 | 19,570 | 12,743 | 97,700 |
| Osowiec (filmed twice, still without voices) | 70 | 127 | 14,933 | 8,604 | 65,700 |

- **The goal of a tenth (3,000) was missed**: a film of about 90 scenes costs 13,000 in the studio; the same kind of film in the game had cost 30,052. About 145 credits a scene.
- The three new films were filmed twice because their voice plan changed; the first versions alone had cost 8,503, 4,214 and 6,073.
- Added in `studio/` since: a rider knocked out of the saddle (`unhorsed`), nothing hides the lens, a clearer dawn, a named person with empty hands, a shot filmed again only when somebody in it changed.
- **Two causes of waiting taken out of the app**: one agent on several videos at once (`side_by_side`), and `later` (sounds and words begin from the plan). With four videos at once the processor is full, the memory reached 97 %, and the Claude plan ran into its limit at 00:52.
- **Voices later works**: all lines of Thermopylae (32) and Vienna (33) lay inside their planned rooms at once; 19 and 15 takes. From the finished voices to the finished video: 71 and 104 minutes, most of it the sounds (Astra was asked again and again about single sounds). It was not cheap: 27,000 and 39,000 credits for a film that was ready without voices.
- **Left open**: Osowiec's voices (note on its voice; the text used for the others is in the talk of its speaker in Thermopylae). Vienna: "RIDE!" at 100.41 is 3 dB too loud against the army, the knocks at 54.5 come 0.12 s early, the king's and the narrator's lines want a second take. Thermopylae: 82.5 and 98.7 want a second take. The army's shouts sound a little like a stadium in all films.
- Weak in the studio still: no movement seizes a sleeve, coughs, ties a knot or lets go slowly; a rider cannot get off in the middle of a fight (let it fall on a cut); blows are often filmed too wide; a sign in one long line gets small letters (set it in short lines).

## The doors that stay open
- **Real light.** Everything about light goes through one function in `glsl.js` (`LIGHT`) and one table in `light.js`. Every surface already brings what a lamp needs: place, direction, colour, skylight, shadow from the sun. A lamp is then a line in a scene (place, colour, strength, follows whom). Scenes, people and cameras do not change.
- **Other kinds of animation.** A figure is data: boxes, bones, pictures, faces. Another body (a Roblox player) is another set of boxes with the same bone names, and every movement works on it. Animals show the way for another skeleton: a table of its bones and gaits in `cast.js`.
- **Other documentaries.** Wars are only in the wardrobe and in `pairs.js`. Places, cameras, crowds, light and draft know nothing about war.

## What the research said and what was taken from it
Read on 1 January 2027: how live-action studios, animation studios and virtual productions work (not the lighting). What changed the design:
| What they do | What it became |
|---|---|
| 1917: four months of rehearsal before a set was built; the action decides the size of the world ([StudioBinder](https://www.studiobinder.com/blog/1917-one-shot-cinematography/)) | the voice and the staging come first, the place is only a few words |
| Layout works on whole sequences first, single shots after ([FWD:labs](https://fwdlabs.com/blog/?p=3420)) | a `scene` holds the staging, its shots share it |
| The cut exists first as a rough film and is replaced piece by piece ([Dream Farm](https://dreamfarmstudios.com/blog/what-is-a-3d-animation-layout/)) | draft and film from one text, shot by shot |
| One asset carries a light and a final form ([OpenUSD](https://www.openusd.org/docs/USD-Glossary.html)) | the grey form is the same people with fewer parts |
| A Minecraft Movie: 500 fighters from 10 bodies, 2 to 5 costumes, about 300 action cycles ([Digital Domain](https://digitaldomain.com/news/digital-domain-gets-combat-ready-for-a-minecraft-movie/)) | units: a few men, heads and clothes mixed, each with his own start and pace |
| Battles: pairs of movements made for each other, laid out around one spot ([Golaem](https://help.autodesk.com/cloudhelp/ENU/GOLAEM-Maya/files/tutorials/creating-battles/glm_creating-synchronized-close-combat-actions.html)) | `duel`, `fight`, `press` |
| Simulated soldiers ran away by themselves (Massive, [AWN](https://www.awn.com/print/animationworld/two-towers-built-wetas-precious-mettle)) | nothing is simulated, everything is placed and timed by rule |
| Battle of the Bastards: a long lens from far stacks men into a wall ([DGA](https://www.dga.org/craft/dgaq/issues/1701-winter-2017/shot-to-remember-game-of-thrones)) | lenses up to 200 mm, sizes `mass` and `horizon` |
| Upright picture: depth and height, not width ([IAFOR paper](https://eprints.whiterose.ac.uk/180677/1/EuroMedia2019_52556.pdf)) | said in the guide, and how `cam` frames |
| One side of the line, 30 degrees between two shots ([StudioBinder](https://www.studiobinder.com/blog/what-is-screen-direction-in-film/), [No Film School](https://nofilmschool.com/30-degree-rule-dps-editors)) | `check` warns of jumps |
| The camera is given life after the animation | `drift`, `shake` |
Not found: dependable numbers on what holds viewers of shorts; shot-by-shot studies of film speeches.

## Whose things these are
| What | From | May be used |
|---|---|---|
| Block pictures | the owner's own copy of Minecraft 26.4.1 | Mojang's. Kept apart; to be exchanged before selling |
| Recorded movements | CMU motion capture | free, also in things that are sold; the movement files themselves may not be sold on, not even converted. **If the studio is sold one day, this file has to be looked at** |
| | ACCAD (Ohio State), CC BY 3.0; 100STYLE, CC BY 4.0 | free with their names in the credits |
| | Quaternius, KayKit | free (CC0) |
| Ideas for weapon pictures | Trenchline, Musket Mod (MIT), Medieval Combat (CC BY 4.0) | with their names |
The list with addresses: `WHAT LIES HERE.md` beside the raw material.
