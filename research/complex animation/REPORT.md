# Complex animation videos: the domain study (2026-12-22)

How sure: **[several]** = seen in several sources · **[one]** = one source · **[own files]** = measured or written down in
the owner's own `D:\Claude\animation channels\` (read only, nothing changed) · **[mine]** = my own inference.

**The answer in five lines**
1. Agents writing code can honestly reach the level of *paper-puppet animation*: jointed characters, drawn places, a moving
   camera, everything timed to the voice. They cannot reach hand-drawn acting or Kurzgesagt's richness.
2. Nothing has to be generated: characters, places and props come from a **kit**, built once out of shapes (or the owner's
   drawings, or free libraries) and used by every video of the channel.
3. The owner already has a first such kit, made by Claude in November: `animation channels\shared\studio\src\lib\`
   (jointed puppets, places, cameras, an automatic check). It works. He left that look in December for cut-out photos.
4. An agent sees still pictures, so it is a good judge of a *picture* and a bad judge of *motion*. Motion needs numbers
   measured by code, and the owner's eyes on two short things: the animatic and one finished sample scene.
5. What the app lacks most: a scene as data with a player, a shared kit that grows, and work on a list item by item.

---

## 1. The kind of video

A video that is animated from the first second to the last: a narrator (sometimes characters who talk), characters, places,
a camera, everything placed on the voice. Two families: the **explainer** (an idea is shown) and the **story** (something
happens to somebody).

| Example | What it shows us |
|---|---|
| **Kurzgesagt**, [How to Make a Kurzgesagt Video in 1200 Hours](https://www.youtube.com/watch?v=uFk0mgljtns) | The top of explainers. Flat vector art, about 1,200 hours for about 9 minutes. Out of reach as a level; its order of work is not. |
| **OverSimplified**, [WW1 (Part 1)](https://www.youtube.com/watch?v=dHSQAEam2yc) | History told with very simple figures. Its strength is the writing, the jokes and the timing, not the drawing ([one](https://async.com/blog/who-is-oversimplified/) on the simple figures; the rest is mine). |
| **Primer**, [Simulating Natural Selection](https://www.youtube.com/watch?v=0ZGbIKd0XrM) | Characters moved by **code**: Python inside Blender, simple "blobs". The proof that a loved channel can stand on one simple rig ([its code](https://github.com/Helpsypoo/primer)). |
| **3Blue1Brown**, [How I animate 3Blue1Brown](https://www.youtube.com/watch?v=rbu7Zu5X1zI) | Almost everything is code (Manim), made as single clips and edited together afterwards ([FAQ](https://3blue1brown.com/faq)). |
| **TED-Ed**, [The Silk Road](https://www.youtube.com/watch?v=vn3e37VWc0k) | One animator (a partner helped on some parts), 5 weeks for a short lesson, kept simple on purpose because of the time ([her account](https://steff-lee.squarespace.com/news/2014/06/making-of-the-silk-road-animation.html)). |

I did not watch these films frame by frame; what I say about them comes from their makers' words and the pages linked.

**What separates the good ones**
- **Every movement has a reason.** 3Blue1Brown warns against animation without a purpose ([FAQ](https://3blue1brown.com/faq)).
- **The picture adds something to the words.** Kurzgesagt's sketching phase is a search for visual metaphors
  ([their process page](https://kurzgesagt.org/youtube/)). Drawing the sentence again is the weak version [mine].
- **Simple drawing, exact timing.** South Park times movement to the joke; its staff calls bad animation "too floaty" or "too
  digital"; characters blink before they speak, and the head turns before the body
  ([one](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation.aspx)).
- **Sudden change, then rest.** A 12-minute animated film the owner gave as his reference, measured in December: 12 cuts a
  minute plus 17 things a minute that appear at once inside a shot, a typical shot of 2.6 s, a fifth of the frames almost
  still. Claude's pilot had 10 changes a minute, all fading and drifting [own files].
- **People on screen.** The owner's posted long film failed partly here: only 5 of its 87 scenes had a person, and in half of
  its seconds the picture barely moved [own files].

---

## 2. How makers make it today

### The steps
| # | Step | Who | With what | How long | Quality decided? |
|---|---|---|---|---|---|
| 1 | Research, script | writer, experts | books, papers | Kurzgesagt: weeks to years, about a dozen drafts ([1](https://kurzgesagt.org/youtube/), [2](http://gigazine.net/gsc_news/en/20200217-science-animation-making/)) | **Yes, most** |
| 2 | Voice | narrator | studio | short; the voice then sets the timing of everything ([1](https://kurzgesagt.org/youtube/)) | sets the clock |
| 3 | Storyboard: rough sketches of each shot | illustrator | paper, tablet | not stated; several rounds. Settled BEFORE any final drawing, because final art is slow ([MinuteEarth](https://rosetta.to/u/minuteearth/how-we-make-minuteearth-videos-behind-the-scenes)) | **Yes** |
| 4 | Animatic: the board timed on the voice | director | Premiere, Flash | changed until it is locked ([Sarah & Duck](https://www.provideocoalition.com/karrot-animation-expands-2d-possibilities/amp/)); approved before the final art ([TED-Ed](https://steff-lee.squarespace.com/news/2014/06/making-of-the-silk-road-animation.html)) | **Yes: pace** |
| 5 | Design: characters, places, props ("art pack", signed off) | art director, designers | Illustrator, Photoshop | Kurzgesagt: 8-12 weeks, 2-3 people ([one](http://gigazine.net/gsc_news/en/20200217-science-animation-making/)) | **Yes: the look** |
| 6 | Rigs: the drawing cut into parts with joints, spare hands, mouths, views | rigger | Harmony, Moho, CelAction, Maya | once per character, used in every film ([Toon Boom](https://docs.toonboom.com/help/harmony-16/essentials/library/about-library.html)) | what can move at all |
| 7 | Animation | animators | After Effects, Harmony, CelAction | Kurzgesagt 8-12 weeks, 2-3 people, every movement by hand. Sarah & Duck: 4 animators, about 6.5 s a day, three weeks for 6.5 minutes | **Yes: life** |
| 8 | Compositing: layers, light, texture, camera | animator | After Effects | inside step 7 | finish |
| 9 | Music, effects, mix | sound people | – | not stated | **Yes: feeling** |

**The numbers side by side:** Kurzgesagt about 1,200 hours for a video. CGP Grey (simple figures): 10-20 hours of writing and
animating per finished minute ([his words](https://rosetta.to/u/cgpgrey/grey-answers-your-most-common-questions)). Puppet
animation for TV: about 6.5 s a day; blogs and forums give about 5 s a day or 20-50 s a week for others
([one](https://blog.cgcookie.com/?p=11052), [two](https://bucksanimation.blogspot.com/2022/04/how-many-seconds-per-week.html)).
South Park makes an episode in six days ([several](https://en.wikipedia.org/wiki/6_Days_to_Air)): mostly in Maya, with rigs
that hold at least four views and, for the front view alone, 12 hands to swap
([one](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation.aspx)).
Lesson [mine]: **the speed comes from the kit, the quality from the script, the board and the timing.**

I found no reliable account of how the storytime channels (TheOdd1sOut, Jaiden) or OverSimplified work inside.

### The owner's own numbers, the most useful of all [own files]
Claude has already made animated films with code on this laptop (Remotion + three.js):
- A 56 s film in the puppet style on a line of helpers: **3 h 58 min**, about 2.7 million tokens, three animators at a time,
  four rounds each. Three fresh checkers found 21, 20 and 17 faults: milder each time, never none.
- Its automatic check passed while the pictures still had 19 real faults (an earlier film).
- Rendering: 56 s in about 4 minutes; older films of about a minute took 30-40 minutes per look; a simpler 23:37 film took
  68 minutes in 48 pieces.
- Three helpers with the same instructions had the same idea three times.

### The tools compared
"Weak laptop" = this PC: Core Ultra 5 125H, Intel Arc built-in graphics, 16 GB.

| Tool | What it can animate | How an agent drives it | To install | On 16 GB | Licence, cost |
|---|---|---|---|---|---|
| **Remotion** (+ three.js, SVG, canvas) | anything a web page can draw: puppets, places, camera, text, 3D | writes code; stills and films from the command line | **already there** in `shared\studio` | proven here, one render at a time | free for a person or a firm of up to 3 people; else paid ([licence](https://raw.githubusercontent.com/remotion-dev/remotion/main/LICENSE.md)) |
| **Plain SVG / canvas / WebGL in the app's own page** | the same | writes data or code; the preview plays the same thing that is rendered | nothing | light in 2D | the owner's own |
| **Motion Canvas** | vector explainers, code-like timing | writes code, but its documentation starts a render only with a button ([docs](https://motioncanvas.io/docs/rendering)) | Node packages | light [mine] | MIT (seen on a mirror) |
| **Revideo** (fork of it) | the same | renders without a window ([readme](https://raw.githubusercontent.com/midrender/revideo/main/README.md)) | Node packages | light [mine] | MIT |
| **Manim** | maths, graphs, diagrams; not characters | writes Python | Python packages | light to medium [mine] | MIT |
| **Theatre.js** | moves the values of a web scene; it draws nothing itself | keyframes as data | Node package | light | core Apache ([readme](https://github.com/theatre-js/theatre)); its editor was AGPL in an old copy |
| **Lottie** | small ready vector animations | plays a file; writing one by hand is hard | a small player | light | free files may be used commercially without credit; changed versions keep the same licence ([licence](https://lottiefiles.com/page/license)) |
| **Rive** | rigged vector characters with states | a command line tool exists for building and screenshots ([pricing page](https://rive.app/pricing)); rigging is made by hand in its editor [mine] | editor, player | light | free plan puts a splash screen on exports; $9 a month removes it |
| **Blender** | everything in 3D, also 2D drawing | Python, with no window (`-b`) ([manual](https://docs.blender.org/manual/en/4.5/advanced/command_line/arguments.html)) | Blender | 8 GB minimum, 32 GB advised ([guide](https://www.renderahouse.com/blog/blender-system-requirements)): simple scenes only, slow | free; what you make is yours ([blender.org](https://www.blender.org/?p=942)) |
| **After Effects** | everything in 2D | scripts, expressions, `aerender` ([Adobe](https://helpx.adobe.com/en/after-effects/using/automated-rendering-network-rendering.html)) | Adobe subscription | 16 GB is the minimum ([Adobe](https://helpx.adobe.com/after-effects/desktop/get-started/technical-requirements/2026.html)); nothing else beside it | monthly; price not checked |
| **Toon Boom Harmony** | the best puppets and drawn animation | scripts run on a scene without opening it ([docs](https://docs.toonboom.com/help/harmony-24/premium/scripting/about-scripting.html)) | Harmony | not checked | $30 / $77 a month (Essentials / Advanced; [shop](https://shop.toonboom.com/en/products/harmony)) |
| **Moho Pro 14** | puppets with bending bones, own lip sync | Lua scripts ([features](https://moho.lostmarble.com/pages/features)); rendering without a window not confirmed | Moho | light: 4 GB minimum ([requirements](https://moho.lostmarble.com/pages/requirements)) | $399.99 once |

**My choice:** draw in the browser and keep the owner's kit in code. No studio program is worth it here: their strength is a
hand on a mouse, and an agent has none. Blender only later, for a channel like Primer.
Research agrees on the limit: code written by language models falls back on "coarse, rigid transformations"; free bending of
drawn shapes comes out wrong ([one](https://arxiv.org/html/2605.30174)). A puppet with joints IS rigid transformations, so the
puppet style turns the weakness into the look.

### What is honestly reachable
| Level | Agents with code |
|---|---|
| Moving diagrams, maps, charts, numbers, text | yes, at a professional level [mine; 3Blue1Brown is code] |
| Puppets: stand, walk, point, react, hold, sit; faces with swapped eyes and mouths; drawn places; camera with depth | yes, good. Done here in November [own files] |
| Many scenes in one look, 10 minutes | yes with a kit; risk of sameness |
| Two characters touching: a hug, a fight, handing a thing over | only as a prepared motion in the kit; often clumsy |
| Hands doing fine work, cloth, hair, animals running | poor; hide it by cutting to the result |
| Subtle acting, comic timing that surprises | sometimes; only the owner can tell |
| Hand-drawn animation, characters turning smoothly, Kurzgesagt richness | **no** |

---

## 3. The workflow in the app's logic

### 3.0 The things this domain needs, as resources
- **Kit** (fixed, shared by five agents, grows): everything reusable of ONE look. It holds:
  - **Rig** = a character as parts + joints + spare pieces + limits: 4 views (front, three-quarter, side, back), 8-12 hands,
    9 mouths, 6 eyes, brows, outfits; points where things are held; how far each joint may turn; feet that know the floor.
  - **Motion** = a named movement any rig can play: `idle, blink, walk, turn, point, react, sit, carry, cheer, slump`.
  - **Place** = a background in layers (far, middle, near) with marks where people stand, doors that open, signs with free text.
  - **Prop**, **camera move**, **transition**, and the **style sheet** (colours, line, light, fonts, never-list).
  - each with a picture, its handles in words, its **source and licence**.
- **Shot list** (made, data): per shot: first and last word, place, who, pose, action on which word, camera, text, what it says.
- **Board** (made): one real still per shot, drawn from the kit, grey boxes for what is still missing.
- **Animatic** (made): the board on the real voice, with camera moves and positions but no acting. 480p, no sound effects.
- **Scene** (made, data): the finished staging of 5-12 seconds. Never free code, except for one marked special piece. Example:

```
scene 04 · words 61-88 · place street(shop, night) · camera medium(hero) -> close(hero) on "alone"
hero   enters left, walk to mark 2, stops on "stopped"; face tired; turns head to door on "door"
door   closes on "closed" · sign text "SORRY" appears at once on "sorry"
```

**Where the pictures come from when nothing may be generated**
| Source | Good for | Rights | Cost |
|---|---|---|---|
| Drawn by code from shapes | everything; one look; joints by nature | the owner's | about 300-1,000 credits a rig or place, once [mine] |
| **The owner's drawings** (paper or tablet, photographed; code cuts them out) | the hero and a look nobody else has | his | an evening for one character: body parts apart, 4 views, hands, mouths [mine] |
| [Humaaans](https://www.humaaans.com/), [Open Peeps](https://openpeeps.com) | people as mix-and-match vector parts | their own pages say CC0; one guide disagrees on Humaaans: keep a copy of the page | free; seen everywhere |
| [Kenney](https://kenney.nl/support) | props, tiles, game-like places | CC0 (search excerpt of its page; the page refused my reader) | free |
| [unDraw](https://undraw.co/license) | single scenes | commercial yes, no credit; **automated downloading and training AI forbidden** | free, he downloads by hand |
| [Storyset](https://storyset.com/terms) | single scenes | credit needed, or a paid subscription | – |
| [OpenMoji](https://openmoji.org/faq) / Twemoji | small signs | CC BY-SA (changed versions keep the licence) / CC BY (credit) | free |
| Envato and other paid character packs | ready rigs, mostly for After Effects | read each licence; not usable by our code as they are [mine] | subscription |

Mixing libraries breaks the look: one source for people, everything recoloured by the style sheet [mine].

### 3.1 The kit is built once, in a small workflow of its own (project "Build a kit")
`references` + `his drawings` (variable) -> **Style designer** (Opus): three looks as stills -> `style sheet` GATE -> list of
parts -> **Rig and place builders** (crew, Opus, one per part) -> `rigs and places` GATE (as picture sheets) -> **Motion
makers** (crew, Opus, one per movement) -> `motion reel` GATE (short clips) -> **Kit keeper** (tool) -> `kit`.
It takes one or two sessions, and every video after it is cheaper. A shared starting point could be the November kit.

### 3.2 The resources of a video
| Id | Name | Kind | Type | Gate | What it is |
|---|---|---|---|---|---|
| subject | Subject | text | variable | | topic, length, Short or long, the owner's point of view |
| facts | Facts | list | made | | each claim with two opened sources; what could not be confirmed |
| script | Script | text | made | **yes** | as spoken |
| voice_ins | Voice instruction | text | made | | lines with pace and character |
| model_script | Model script | text | made | | the script in beats: what the viewer must feel and see |
| voice, voice_time | Voice, Voice timeline | sound, list | made | | with every word's second |
| mouth | Mouth track | list | made | | mouth shapes; only for characters who speak |
| shots | Shot list | list | made | | see 3.0 |
| board | Storyboard | list | made | **yes** (off for a Short) | one still per shot |
| animatic | Animatic | video | made | **yes** | the film's pace |
| asset_need | Parts to make | list | made | | what the kit does not have |
| draw_ask | Drawings request | list | made | | what the owner could draw himself |
| drawings | The owner's drawings | list | variable, asked by draw_ask | | "go without" allowed |
| new_assets | New parts | list | made | **yes** | as sheets; nothing new, no stop |
| kit_list | Kit of this video | list | made | | exact names, handles, licences |
| pilot | Sample scene | change | made | **yes** (off for a Short) | the hardest scene, finished |
| briefs | Scene briefs | list | made | | one per scene, with what carries over from its neighbours |
| scenes, an_log | Scenes, Animation log | change, log | made | | |
| scene_check | Scene check | list | made | | what code measured |
| motion_review | Motion review | list | made | | |
| sd, sd_log | Sound and captions: change, log | change, log | made | | |
| preview | Half-size film | video | made | **yes** | the whole film, last stop before the long render |
| final, credits | Final video, Credits | video, text | made | | licence lines and sources for the description |

Fixed inside agents: approved scripts, narrator's character (Script writer); the kit's index (Storyboard artist, Asset maker,
Lead animator, Animators, Motion reviewer); worked examples of good scenes (Animators); music and sounds (Sound and captions).

### 3.3 The agents
| Agent | Kind, model | Reads | Works in order | Gives |
|---|---|---|---|---|
| Fact finder | one, Sonnet | subject | search and open sources · two per claim · list what is unsure | facts |
| Script writer | one, Opus | subject, facts | write it · *after approval:* voice instruction, model script | script · voice_ins, model_script |
| Voice maker | tool | voice_ins | make the voice, time the words | voice, voice_time |
| Mouth maker | tool | voice, voice_time | mouth shapes per speaking character | mouth |
| **Storyboard artist** | one, Opus | model_script, voice_time | shots · draws the board with the kit and looks at it · *after approval:* animatic, missing parts, request for drawings | shots, board · animatic, asset_need, draw_ask |
| Asset maker | crew, Opus, **one per part** | asset_need, drawings | build, draw every pose on a sheet, look, repair; code checks and joins | new_assets |
| Kit keeper | tool | new_assets | file it in the kit with source and licence; list what this video uses | kit_list |
| **Lead animator** | one, Opus | shots, animatic, kit_list | build the hardest scene · *after approval:* write the brief of every other scene | pilot · briefs |
| **Animators** | crew, Opus at low effort, **one per scene, 4 at a time** | briefs, pilot | stage, move, look at the strip, repair (3 rounds at most) | scenes, an_log |
| Scene check | tool | scenes | the measurements of 4.3 | scene_check |
| **Motion reviewer** | one, Opus, **fresh every round**, sends back | scenes, scene_check, an_log | read the measurements · look at strips of every scene · name the fault and the rule | motion_review |
| Sound and captions | one, Sonnet | scenes, motion_review | captions, one music track per chapter, an effect where something lands | sd, sd_log |
| Final reviewer | one, Opus, sends back | scenes, sd, sd_log, motion_review | code renders half size · whole film against the script, in order · **routes the owner's notes** | preview |
| Full render | tool | preview | render in pieces, join, measure; write the credits | final, credits |

**Order:** facts -> script (stop) -> voice -> board (stop) -> animatic (stop) with the missing parts made at the same time
(stop) -> sample scene (stop) -> all scenes -> check and review loop -> sound -> half-size film (stop) -> full render.

**Why he approves there**
- *Script*: most of the quality, and free to change.
- *Board*: the look and the idea of every shot. A still costs seconds; a finished scene costs hundreds of credits.
- *Animatic*: the only cheap moment to judge pace, and no agent can judge it.
- *New parts*: a face he dislikes would be in every video from then on.
- *Sample scene*: his long film was judged only when all 23 minutes were finished; this stop prevents that [own files].
- *Half-size film*: before the long render.

That is six stops for a long film. A **branch "Short"** has four (script, animatic, new parts if any, half-size film).

**Reviewers send back:** the Motion reviewer to Animators (one scene), Lead animator (scenes that do not join), Asset maker (a
rig that breaks). World faults first, then scenes. The Final reviewer to Sound, Animators or Storyboard artist.

---

## 4. The three agents that decide the quality
(The script decides more than any of them, but its craft is not special to animation.)

### 4.1 Storyboard artist
1. **Write the idea of the shot before the shot.** One line: "the viewer understands ___". Then find the picture that *shows* it.
   Ladder, best first: it happens to a character · a comparison you can see · a metaphor · a thing · text. Text alone is the last
   resort, never twice in a row. *"Prices doubled": not "2x" in big letters, but the same coin buys one loaf where it bought two.*
2. **Do not draw the sentence again.** Narrator: "he was ruined". Weak: a sad man. Strong: he counts the coins, stops, and
   puts the ring from his finger on the pile.
3. **One subject, one action, one place to look per shot.** The change comes on the word that names it (0-3 frames before).
4. **Rhythm in numbers.** Typical shot 2-4 s, never three of the same length in a row; one held shot of 5 s or more per minute,
   where the feeling is. Long form: 20-30 sudden changes a minute counting things that appear inside a shot; then let it stand.
5. **Size tells feeling.** Wide = where, or alone. Medium = doing. Close = deciding. Change the size at every cut; never jump
   from medium to nearly the same medium. Who walks right keeps walking right until we see him turn.
6. **A person in at least three shots of four** in a story. Everybody on screen does something, however small.
7. **Vertical is another board, not a crop:** two people side by side at most, heads under the top tenth, nothing important in
   the lowest fifth.
8. **Stage what the kit can do.** List first, order parts second. At most 3 new parts for a Short, 10 for a long film. If a
   movement is on the kit's cannot-list (hug, fight, writing hands), cut from before to after.
9. **A picture is a claim.** In a true story do not show a person doing what the facts do not say.
10. Look at every still yourself: *who is it, where, what happens, in one second?* If you would name a picture as your weakest,
    it is not ready.

### 4.2 Animators (and the Lead animator, who sets their example)
1. **Pose first, movement second.** Put the 2-4 key poses on their words and look at them as stills. They must tell the shot
   with nothing in between. A silhouette that does not read is a wrong pose, not a wrong movement.
2. **Every action has three parts:** a small move the other way (2-4 frames), the fast action (4-8), an overshoot that settles
   (4-8). *He points: the hand drops a little, flies up past the spot, comes back.* At 30 frames a second.
3. **Nothing moves evenly.** No straight-line timing except machines and slow camera drift. "Floaty" = too long and too even:
   halve the length before anything else.
4. **Parts do not arrive together.** Eyes, then head, then body, then arms, 2-3 frames apart. Blink on the turn of the head and
   before speaking.
5. **Hold.** After the action the pose rests 10 frames or more, alive only in blink and breath. Still is allowed; frozen for
   over 3 seconds is not. Never keep everything moving to look lively.
6. **Feet stand on the floor.** A walk moves as far as its steps; a standing foot does not slide; the shadow stays with it.
7. **One thing moves for the story at a time.** The others wait, or look at it.
8. **Hide the seams:** swap a hand, a view or a mouth during the fastest frame or on a blink.
9. **The camera is a second actor.** Move it for a reason (come closer when he decides), and not together with a big gesture.
   Three layers of depth in every place.
10. **Join your neighbours.** The brief gives where people stand, look and what they hold at your first and last frame. Keep it.
11. **Use the kit's movements; do not invent a walk.** If the kit lacks it, write "missing: ___" in the log instead of faking it.
12. A repair touches the fault and leaves the rest of the shot as good as it was: look at the whole strip again.

*Good:* "On 'stopped' (f 212): lean back f 208-211, feet planted f 212, head up f 214, hold to f 240, blink f 226."
*Bad:* "He walks in and looks sad."

### 4.3 Motion reviewer: how to judge motion with eyes that see only pictures
**Why it is needed.** Models read pictures well and motion badly. When they rebuild an animation from a film, the best score is
0.84 for the look and 0.32 for the timing ([one](https://arxiv.org/html/2606.28593v3)). When they rate human movement, the best
agrees with people at 0.45 and 0.38, people among themselves at 0.72 and 0.71; purpose-made measurements reach 0.61 and 0.64
([one](https://arxiv.org/html/2512.01803v1)). So: **measure first, look second, and never write "the movement is smooth".**

1. **Read the numbers of the Scene check first.** Each has a limit and a frame:

| Measured by code (from the scene's data, exact) | Fault when |
|---|---|
| event against its word | more than 3 frames early or 2 late |
| a standing foot that slides | more than 1% of the character's height |
| a joint beyond its limit, a part detached | ever |
| a jump of a part in one frame that is not marked as a swap or a cut | ever |
| share of movements with even speed | any movement of a body |
| nothing changes | more than 3 s |
| everything moves | more than 4 s without a rest |
| head cut off, hero smaller than 12% of the height, text outside the safe area, text on a face | ever |
| position or hand-held thing differs across a cut inside one place | ever |

2. **Then look at three pictures per scene, made for this:** the *strip* (12 frames, closer together around each action), the
   *trail* (first to last pose drawn over each other, with the path of hands and head: a good path is an arc with dots close at
   the ends and far apart in the middle), and the *full-size still* of the most important word.
3. **Ask of every strip:** What is the story of this strip without the words? Which frame is the action? Is there a frame before
   it that prepares it, and one after that settles? Where does the eye go? Is anyone doing nothing?
4. **Name the fault and the rule, never the fix.** "Scene 7, f 212-224: the arm arrives with the body; rule 4." Not "delay it by 3".
5. **Sort:** *a viewer notices* / *only on a still*. Only the first kind goes back after round 2. Three rounds, then hand over
   with an honest list.
6. **Be new each round.** You do not see the earlier review until you have written your own list.
7. **Say what you cannot know:** whether it is funny, whether it is alive, whether the pace holds. Give the owner the three
   seconds you doubt most, as a clip, not as a sentence.

---

## 5. New functions the app needs

I did not read the app's drawing or export code (the brief), so the sizes are estimates.

| # | Function | Which step fails without it | Size | A way around it |
|---|---|---|---|---|
| 1 | **Scene as data + one scene player**: rigs, places, layers, camera with depth, movements, events tied to words; the same drawing in the preview, in a still and in the render | board, animatic, scenes, everything | **large** | the owner's Remotion studio makes the clip outside, the app lays it as footage: works at once, but not editable in the app |
| 2 | **The kit**: a library of rigs, places, props and movements with sheet, handles, source and licence, shared by agents and by videos | all agents that draw | **medium** (its first contents are a workflow, 3.1) | start from `shared\studio\src\lib\`: copy, never change it |
| 3 | **Stills without a new start**: the drawing window stays open and gives a still in a second or less | board; animators who look 10-20 times | small to medium | in the old studio a start costs about 40 s and a still 2-6 s: bearable for a Short, hours for 10 minutes |
| 4 | **Motion strip and trail** (4.3) | Animators, Motion reviewer | small | `look` at 12 moments one by one: dearer, no trail |
| 5 | **Scene check** (the table in 4.3) | Motion reviewer | medium | none good: this is what replaces the missing sense of motion. The old studio's `Check.tsx` does the camera and framing half |
| 6 | **Animatic maker**: board + voice + camera -> small video | the pace approval | small, once 1 exists | stills laid on the voice with today's app: possible now |
| 7 | **Render by scene, half size first**: each scene its own piece, only changed ones again, goes on after a stop | preview, final | medium | render everything again after each note |
| 8 | **Drawing cutter**: photo of a drawing -> parts with transparent background and joints marked | the owner's drawings | medium | the pieces are cut by hand or by an agent with ready Python tools |
| 9 | **Web reading for an agent**, if it has none today | Fact finder | small | the owner gives the facts |
| 10 | **Mouth shapes from the voice** | only films with talking characters | small | a mouth that opens with the loudness, or no talking on screen. [Rhubarb](https://github.com/DanielSWolf/rhubarb-lip-sync) (MIT, 6-9 mouth shapes, runs on Windows) does it, **but the owner would have to install it** |

Leave out for now: 3D, Blender, a timeline for keyframes, free bending of shapes.

---

## 6. Weak parts of the app's logic

| # | What cannot be expressed | Where it bites | The smallest change |
|---|---|---|---|
| 1 | **A list whose items live alone.** `scenes` is one resource with one state and one version. A note on scene 7 makes a new version of all 60; one failed scene fails the step | Animators, Asset maker, board | a resource may be `items: true`: each item has its own state, version, note and approval; the resource is ready when all are |
| 2 | **Two crews in one step for the same item.** Scene 1 waits until scene 60 is finished before it is checked | Animators -> check -> review | with items, an agent may be marked "starts per item": then scene 1 is reviewed while 30 is made |
| 3 | **A resource shared by several agents and by videos, that grows.** `fixed` lives inside one agent; `made` dies with the video | the kit | a third type: `project` resource: belongs to the project, any agent reads it, an agent may add to it after approval, versions kept, a video remembers which version it used |
| 4 | **A note on something a tool made**, or on the whole film. "This part is boring" goes to the maker of the file, which is code | animatic, preview | a note goes to a named agent ("notes go to"); a reviewer may read it and pass it on. In my design the maker is always a model with a tool, which avoids it |
| 5 | **Approve several things in one sitting.** Board, new parts and sample scene stop him three times | owner's evenings | a "sitting": things waiting for approval are shown together, and the work goes on around them |
| 6 | **A gate that depends on the case.** No new parts, no stop; a stop only for long films | new_assets, board, pilot | "skip the gate when empty"; the rest with a branch, which exists. A step that waits for a gate must then simply go on when the branch has taken that gate away (to be tested) |
| 7 | **A limit on the loop.** Reviews never reach zero faults (21, 20, 17) | send_back | rounds at most (3), then on, with the list of what is left |
| 8 | **A fresh reviewer.** One that keeps its work defends it | Motion reviewer | a tick on the agent: "new each round" |
| 9 | **Neighbours.** An animator must know how the scene before ends; crew members do not see each other | joins between scenes | done here by the briefs. Engine: when an item changes, its two neighbours are checked too |
| 10 | **A wait for the owner blocks everything that reads it.** One missing drawing stops all new parts | drawings | with items it stops only its own part; "go without" stays |
| 11 | **One queue for heavy work.** 60 animators asking for stills wait in one line | stills | light stills (one warm window) apart from heavy renders |
| 12 | **A choice between tries.** The best way to get one good look is three tries and a pick | style, board of the first shot | an agent may give 2-3 versions of a gated resource; approving one is the choice |

If only three are changed: **1, 3 and 4.** Many other kinds of video will need 1 and 3 as well [mine].

---

## 7. Real boundaries

| Boundary | Why | What it costs the owner |
|---|---|---|
| **Life in the movement** | no agent sees motion; research and his own films agree | 10-20 minutes of looking per film: animatic and sample scene |
| **A look of his own** | code-drawn puppets look like code-drawn puppets; free libraries are everywhere. He called an earlier film "too Claude-like" | one evening drawing one hero, or accept the plain look |
| **The top level** (hand-drawn, Kurzgesagt) | about 1,200 hours of experts; also 2-3 people for months on drawing alone | cannot be bought with credits |
| **Sameness** | YouTube does not pay for mass-made videos "made with a template with little to no variation" ([help page](https://support.google.com/youtube/answer/1311392?hl=en)). Reusing a hero is normal; reusing the film's skeleton is the danger | each film needs its own idea, places and jokes |
| **Sound** | Claude makes none. A film has one narrator; dialogue needs more service voices, never a real person's | voice service per film; library music with credit |
| **Truth** | an animated picture of a real person is a claim | two sources per claim; no invented dialogue in true stories |
| **Rights** | each library has its rules; unDraw forbids automated downloading | he downloads by hand; the licence is filed with the part |
| **The laptop** | one heavy job at a time | see section 8; the PC is busy during a render |
| **Voice limit** | the service stops at a daily limit | a long film may need two days |
| **Programs** | Claude installs none | needed: nothing. Optional: Rhubarb (talking mouths); Blender (3D) |

---

## 8. How near to full automation

| Step | Today | With section 5 | The owner |
|---|---|---|---|
| Facts, script | script yes; facts if the agent can read the web | yes | approves the script |
| Voice, word times | yes | yes | – |
| Kit: look, rigs, movements | no | mostly, once per channel | chooses the look; may draw |
| Shot list | yes (as text) | yes | – |
| Board | no (a text list only) | yes | approves (long films) |
| Animatic | by stills on the voice | yes | **approves: only he can judge it** |
| New parts | no | yes | approves |
| Scenes | simple ones: text, shapes, cut-outs | yes, puppet level | approves one sample |
| Check of motion | no | framing, timing, feet: yes. Life: no | watches the half-size film |
| Sound, captions | captions yes; music by library | yes | his ear |
| Render | yes, for today's videos | yes | – |

By steps about nine tenths can run alone; by *what makes the film good* about two thirds [mine].

### Credits and minutes per video: an estimate, right within a factor of two at best
Prices per million tokens for Opus 5.6: new input $4, saved input written $5, saved input read $0.20, output $20
([price list](https://platform.claude.com/docs/en/about-claude/pricing)). One animator, one scene, three rounds: about 25,000
tokens written ($0.13), 600,000 read again ($0.12), 9,000 of output ($0.18) = **about 0.4 dollar, 400 credits**.

| | Short, 60 s | Long, 10 minutes |
|---|---|---|
| Scenes | 8 -> 3,200 credits | 65 -> 26,000 |
| Facts, script, board, lead | 2,000 | 6,000 |
| New parts (400 each) | 3 -> 1,200 | 10 -> 4,000 |
| Reviews, sound, final | 1,500 | 5,000 |
| **Models in all** | **about 8,000 credits ($8)** | **about 41,000 credits ($41)** |
| The voice | not counted: I do not know its price | not counted |
| Time of the agents and stills | 1.5-2.5 hours | 6-10 hours |
| Full render | 5-30 minutes | 30-45 minutes flat; 5 hours or more in the old heavy style |
| The owner | 15-20 minutes | 45-60 minutes |

Reasoning: the 56 s film here took 4 hours with a kit, but as free code, with four rounds, one new place and long waits for the
queue; scenes as data, quick stills and three rounds should save a third to a half. Render: 7-10 frames a second in the films of December, about 1 in the heaviest style of November. A Short of this kind
costs about 16 times the Among Us Short (about $0.5), because every second is built. **Build the kit first: about 8,000-15,000
credits, once** [mine].
Cheaper: try Sonnet for easy scenes (text, map, chart), and compare on three scenes before trusting it.

**Try first (small, before building the large function):** one 20-second story scene, twice: with the November kit, and with a
hero he draws. If neither pleases him, no engine will save this domain.

---

## 9. Questions for the owner
1. **Which look?** Puppets from shapes (ready soon, plain), your own drawings (yours alone, one evening of work), or the cut-out
   photos of Pham's notebook (then a different kit)?
2. **Explainer or story first?** An explainer needs few characters and is much nearer to being automatic.
3. **Do characters talk on screen**, or does only the narrator speak? Talking needs mouths, more voices, more money.
4. **Short or long first?** I advise three Shorts with one hero, then a long film from the same kit.
5. **May the first engine be your existing Remotion studio** (works now, outside the app's editing), or only something inside the
   app (better, a large build)?
