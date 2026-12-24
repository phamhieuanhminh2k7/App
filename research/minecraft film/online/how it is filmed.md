# How Minecraft video is filmed

Marks: **[S]** = a source says it (number below). **[C]** = my own conclusion, not tested in the game.
Weak spot: I found no making-of post by a creator of Minecraft "facts" Shorts. The shot rules are mostly [C].

## Lens and distance
- Minecraft's FOV number is the **vertical** angle, 30 to 110, default 70 [1]. In an upright picture the sideways view is narrow: FOV 70 is about 43 degrees wide, FOV 40 about 23 [C, arithmetic].
- Use a low FOV for a clean look: 30 to 50 [2]. Wide FOV bends the edges [3]. Keep wide (60 to 70) for landscapes [C].
- At distance d, the picture is this tall: FOV 30 = 0.54 d, 40 = 0.73 d, 50 = 0.93 d, 60 = 1.15 d. Width = 0.56 x height [C]. Choose what must fit, then get d.

## Framing 9:16
- Keep text off the top ~180 px, the bottom ~390 to 500 px and the right ~150 px of 1080x1920. Guides disagree; none is official [4]. At 720x1280: top 120, bottom 300, right 100 [C].
- Subject's middle at 40 to 45% from the top. Captions in one fixed band under it, about 60 to 70% [C].
- Stack things up and down, or in depth, before putting them side by side [C].
- Push toward the subject rather than sliding sideways [5].

## Shots [C unless marked]
- **One block or item:** FOV 35, about 5 blocks away, turned ~35 degrees and ~25 above, so the top and two sides show. 1.5 to 2.5 s. A front-on block looks like a flat square.
- **Figure beside a thing:** FOV 40, about 6 to 7 blocks, camera at chest height, figure turned a bit to the thing. 2 to 3 s. Feet and head both in.
- **Looking up (big, scary):** camera low. **Looking down (small, weak):** camera high [6].
- **Crafting recipe:** build a 3x3 grid of cells with item displays, result below or to the side. Film from straight above or straight in front, FOV 30 to 35, no tilt, about 10 blocks away. Fill cells one by one (0.2 to 0.3 s each), hold the finished grid 1 s. The real crafting screen is a menu, not the world.
- **Comparison:** two equal stands, one lens, one distance. Show both (2 s), then each close, then both with the winner marked.
- **Slow push in:** move 10 to 20% closer over 2 to 4 s. Move the camera, or change FOV slowly; a fast, large FOV change looks like a mistake [2].
- **Orbit:** 20 to 60 degrees of arc is enough, constant speed, always looking at the same point. A full circle only as the point of the shot.
- **Whip between A and B:** 6 to 10 frames (0.2 to 0.3 s), blurred, then dead still on B.
- **Reveal:** start close on a detail, rise or pull back. An opening wide shot tells the size of the world [7].
- **Still shot:** fine if something in it moves.

## Time and pace
- Something should visibly change every 3 to 5 s; some say 2 to 3 [8, vendor blogs, unproven].
- Over 4 s on one view: add a slow push or a new element [8].
- One idea per shot. First frame already shows the subject; no empty build-up [C].
- At 30 pictures a second, 2 s = 60 frames [C].

## Smooth movement
- Ease start and stop. Flashback's "Smooth" eases at every keyframe; through many keyframes the speed pumps, so use a spline ("Hermite") for long paths and orbits [2]. In code: p = t*t*(3-2t) for one move; a spline with even speed for several points [C].
- Linear movement looks mechanical; corners are sharp [2].
- Compute every frame's camera from the frame number, never from the clock [C].
- Whole-number FOV may step visibly in a slow zoom. Zoom by moving the camera instead [C].
- Roll: a degree or two at most on a still shot, over ~5 looks wrong [2].
- **The game's time is not the video's time.** With 2 ticks waited per picture, water, fire, mobs and particles run about 3 times too fast at 30 fps. Try a changed tick rate, and test [C].

## Light, time, set
- Fix time and weather so light does not change between shots [9]. Noon for clear explaining; sunset for mood [3, 10]; night only with placed lights [C].
- Vanilla light can look flat; place light sources on purpose [11].
- Shaders are optional. Framing comes first; strong shaders can hide the subject [12].
- Set: a small stage on a flat or void world, one plain floor material, a backdrop wall or distant shape in a contrasting colour, nothing else in view [C]. Use colour to separate the parts [3].
- Put the thing you talk about on the lightest or most contrasting spot [C].

## Text and arrows in the world
- Text displays can have a background colour (its alpha too) and can show through blocks (`see_through`). Display entities blend smoothly with `interpolation_duration` and `teleport_duration` [13].
- For frame-by-frame filming, set each prop's place per frame rather than trusting in-game blending [C].
- Captions belong in editing, not in the world. In the world: short labels (1 to 3 words), numbers, "?" [C].
- Arrow: a large text character, or thin stretched block displays; let it bob a little [C].

## A figure with nobody playing
- **Mannequin** (from 1.21.9, commands only): a player-shaped body with a chosen skin, armour, held item. Poses are only standing, crouching, swimming, gliding, sleeping [14].
- **Armour stand** can pose each limb (from game knowledge, not checked here) [C].
- Acting: turn to face things, crouch twice for "yes", small hop on a surprise, step in or back, raise an item. Move eased, hold 0.3 s after each move [C].

## What looks cheap
- HUD left on (F1 hides it) [6, 12].
- Jerky or unplanned camera; view bobbing [7, 12].
- Chunks popping in: load the area first; set the distance high enough and test [7].
- Default wide FOV on a moving shot [2].
- Camera always moving, so nothing can be read [7].
- Also: camera clipping into blocks, shimmer on far textures, subject under captions, grass and flowers cluttering the foot of the frame [C].

## Tools and ideas worth copying
| Tool | What makes it smooth | Newest versions |
|---|---|---|
| Replay Mod | Record first, film later. Position keyframes on a cubic spline (or linear); separate **time** keyframes for slow motion and freeze; camera can follow an entity [15] | to 26.3; 26.4 not listed [16] |
| Flashback | Same idea; Smooth, Linear, Hermite; keyframes for FOV, roll, shake, time of day, speed; camera timing kept in real time through slow motion [2, 17] | lists 26.4 [18] |
| Minema | Slows the engine to the video's frame rate; motion blur of camera and objects [19] | 1.12.2 only |
| Freecam | Free camera and saved "tripods"; no paths [20] | 26.4 |
| Mine-imator | Outside the game: keyframes, Bezier transitions, depth of field, camera shake [21] | own program, imports builds |
| Blender + MCprep | Full 3D camera and light; rigs [22] | MCprep 3.6.3, Blender 2.83 to 5.2, resources to 26.2 |

Command-block or `/tp` camera paths: they step at 20 ticks a second, so they suit frame-by-frame capture, not live recording [C].

Copy into our film mod [C]:
1. Two separate tracks: camera path and world time.
2. Easing and spline helpers in the script.
3. Motion blur: render 4 in-between camera positions per picture and average them (whips only is enough).
4. Render at double size and shrink, against shimmer [9 mentions high-size capture].
5. Depth of field: plain vanilla gives none; it needs a shader or a depth picture. Low FOV alone does not blur.

## Sources
1. https://minecraft.wiki/w/Options
2. https://flashback-mod.com/camera-keyframes/ (fan site, I think)
3. https://www.planetminecraft.com/blog/tips-on-virtual-photography/ (search summary only; page refused)
4. https://vidiq.com/blog/post/youtube-shorts-vertical-video ; https://syllaby.io/blog/aspect-ratios-safe-zones-shorts-reels-tiktok/ ; https://www.hopperhq.com/blog/youtube-shorts-dimensions/
5. https://dev.to/cartney/vertical-video-composition-for-drama-4-rules-they-dont-teach-c0l (one opinion)
6. https://versusguy.com/how-do-you-get-cinematic-camera-shots-in-minecraft/
7. https://minecrafts.live/in-game-box-art-how-to-stage-cinematic-shots-and-trailers-th ; https://www.terminusclient.com/en/blog/best-minecraft-graphics-settings
8. https://faceless.so/blog/9-youtube-shorts-retention-tactics-that-work ; https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention
9. http://framedsc.com/GameGuides/MinecraftJE.htm
10. https://www.minecraftforum.net/forums/show-your-creation/screenshots/2355882-screenshots-and-how-to-get-a-perfect-angle
11. https://vapor-docs.readthedocs.io/en/latest/buildtheearth/rendering/blender/preparing-scene/
12. https://www.mc-mod.net/how-to-enable-a-cinematic-camera-angle/
13. https://minecraft.wiki/w/Display
14. https://minecraft.wiki/w/Mannequin
15. https://www.replaymod.com/docs/
16. https://modrinth.com/mod/replaymod
17. https://flashback-mod.com/about/
18. https://modrinth.com/mod/flashback
19. https://www.curseforge.com/minecraft/mc-mods/minema
20. https://modrinth.com/mod/freecam
21. https://mineimator.fandom.com/wiki/Mine-imator_2.0.0
22. https://github.com/Moo-Ack-Productions/MCprep/releases

Sources 5 to 8 and 10 to 12 were read only as search summaries, mostly thin blogs; the page behind a given claim may be another in that list.
