# Minecraft Shorts filmed by Claude

Study on paper, 2026-12-22. Nothing was installed and no game or mod was run, so every claim about how a mod behaves comes
from its page or its public source code, not from a test. How sure I am is marked: **[several]** several sources,
**[one]** one source, **[mine]** my own inference or general knowledge, **[measured]** measured here on a small copy of
the video.

**The answer in short.** Yes, "filmed completely by Claude" looks possible, for one half of the domain. Staging a world,
placing things, moving characters and flying a camera can all be done by software today, and mods exist that render the
result to a file. No finished product does the whole chain from a shot list. The half that does not work well is talking
faces: the biggest "Minecraft" Shorts with acting villagers are made in a 3D program, not in the game.

## 1. The kind of video

A vertical video of 20 to 60 seconds set in Minecraft's world. Four sub-kinds matter here, because they differ in how well
software can film them:

| Sub-kind | What it is | Can it be filmed inside the game without a player? |
|---|---|---|
| Fact or mechanic | one surprising thing about the game, shown as it is said | Yes, the best fit |
| Experiment, "what if" | 1,000 of something, a rule changed, a machine tested | Yes, and the game gives the true result |
| Build or atmosphere | a place appears, a flight through it, a mood | Yes; the quality of the build is the risk |
| Acted story | characters with feelings and dialogue | Partly: bodies and crowds yes, faces no |

**Examples** (views read on 2026-12-22):

| Video | Views | Length | What it shows us |
|---|---|---|---|
| camman18, [how are there still minecraft mechanics...](https://www.youtube.com/watch?v=nLdlQF1_hNw) | 6.0 M | 26 s | one mechanic ("trusting" foxes and ocelots), real game footage; 6 cuts **[measured]** |
| camman18, [DONT BUILD A HOUSE](https://www.youtube.com/watch?v=ZX_zRUh2vQs) | 2.6 M | 24 s | advice with a reason; 17 cuts, a new picture about every 1.3 s **[measured]** |
| Element Animation, [ONE HEAD PAT CHANGED EVERYTHING](https://www.youtube.com/watch?v=t34Efp3wul8) | 16.3 M | 28 s | a four-beat joke with villagers; 14 cuts **[measured]**. The faces are animated, so this is not game footage |
| Element Animation, [THIS VILLAGER BRIEFING...](https://www.youtube.com/watch?v=XR4hqi72Los) | 9.0 M | 34 s | dialogue, close faces; the last line turns the joke around |
| Grox, [tax season for the villagers part 4](https://www.youtube.com/watch?v=UGu_g_dhhQs) | 4.9 M | 51 s | a villager story as a series (I read only its title and numbers, I did not watch it) |

**What separates the good ones**
1. **One question, answered at the end.** A breakdown of camman18 says each Short answers one question, speaks to "you"
   first, and holds the answer back ([DexFindsFacts](https://www.youtube.com/watch?v=QqA7tcqj2Lw)) **[one]**; the two I
   studied fit it. A maker of animated Shorts found the same the hard way: showing the intruder in the first five seconds
   killed the video ([Aneeque Asim](https://www.youtube.com/watch?v=HfyzOLx3WJc)) **[one]**.
2. **The picture shows the very thing being said**, and changes about every 1.3 to 4 seconds **[measured, 4 videos]**.
3. **The camera moves.** That same maker had 37 Element Animation videos measured: only about 7% of shots stand still, a
   shot lasts about 2 seconds, from under half a second to over five **[one, his own numbers]**.
4. **Understood by a child, short enough to watch twice** ([DexFindsFacts](https://www.youtube.com/watch?v=QqA7tcqj2Lw)) **[one]**.
5. **The idea outweighs the finish.** A Minecraft creator on [TubeTalk](https://www.buzzsprout.com/271511/episodes/19242264-how-a-minecraft-creator-built-a-channel-with-grit-ideas-and-strategy)
   says the idea matters most **[one]**. camman18's footage is plain play with captions.
6. **Fast talk.** Both camman18 Shorts run at about 220 to 230 words a minute **[measured from the transcripts]**.

**Two different crafts share the name.** Element Animation's own words, as quoted by [Aneeque Asim](https://www.youtube.com/watch?v=HfyzOLx3WJc),
are that such videos take a lot of time and money. He copied the look with Claude driving Blender: 14 shots in about 50
minutes for the first version, by his account **[one]**. Animals and villagers in the game itself have one fixed face. If
the owner wants acting faces, that is the "complex animation" domain, not this one.

## 2. How makers make it today

| Step | Who and with what | How long | Decides the quality? |
|---|---|---|---|
| Idea | the maker; some remake what went viral on another platform ([Ventura](https://www.youtube.com/watch?v=caWOmBbqepo)) | not said | **Yes, most** |
| Script and voice | camman18: writes, records himself, then records the game, then edits ([Tubefilter 2021](https://www.tubefilter.com/2021/08/04/creators-on-the-rise-camman18/amp/)) | whole video 3 to 5 hours | **Yes**: hook and payoff |
| Staging | creative mode by hand; WorldEdit or a second player for big changes ([Ventura](https://www.youtube.com/watch?v=caWOmBbqepo)) | not said; minutes to days **[mine]** | Yes for builds |
| Filming | playing while a screen recorder runs ([Akos & Grot](https://www.youtube.com/watch?v=STedYg3To2Y) use OBS), or a replay mod | the length of the scene | Yes for cinematics |
| Camera | in a replay: camera points on a timeline, a narrow view (about 40 to 50 instead of 90), name tags off, time of day chosen ([Opticality](https://www.youtube.com/watch?v=KVqOTtCLff8)) | not said | **Yes** for cinematics |
| Extra actors | the maker plays each character in turn into the same replay ([Flashback Studio](https://www.youtube.com/watch?v=PswxwbP-neQ)) | one take each | Yes for stories |
| Edit | 9:16 crop, captions, one sound effect on the turn, music, an ending that loops | not said | Less |

Ventura's advice, to remake others' viral videos five to ten times a day, is what YouTube's 2026 wording on
[generic, repetitive content](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/)
is aimed at. I would not build on it.

**The key idea of a replay.** A replay mod saves what happened in the world, not the picture. The same action can then be
filmed again from any side, at any speed, and rendered frame by frame, so a slow laptop gives a smooth film, only later
([Replay Mod docs](https://www.replaymod.com/docs/), [Flashback guide](https://www.youtube.com/watch?v=KVqOTtCLff8)) **[several]**.
For agents this matters most: **a wrong camera is fixed without acting the scene again.**

### 2b. What can control Minecraft from outside

| Tool | Stage and film: what it can do | What it cannot | Owner installs | Weight on his laptop | Licence |
|---|---|---|---|---|---|
| **MineCut** 0.7 ([page](https://github.com/epikchadi-ctrl/minecut)) | records replays; camera moves, titles, export at any size through FFmpeg; **has a built-in door for Claude Code**: set camera moves, start a recording, export, look at a preview picture | builds nothing, moves no actor; no clouds, stars or falling rain in replays; Minecraft 1.21.1 only | Fabric, Fabric API, the mod | game + render | closed source; free, also for videos that earn. **Very new: 94 downloads on CurseForge** |
| **MCPFabric** ([page](https://modrinth.com/mod/mcpfabric)) | Claude runs any command, builds from plans or `.schem` files and checks the build, takes screenshots, moves the player, opens a world; 1.21.1 to 26.3 | no camera paths, no video | mod + Fabric API, a Node program | game | MIT, open source |
| **Flashback** ([page](https://modrinth.com/mod/flashback)) | a much used replay mod (13.9 M downloads on Modrinth); camera, orbit, follow, shake, zoom, speed and time-of-day points; exports video, and sound from the game; 1.21 to 26.4 | **no door for a program to start an export.** Its source shows the camera work saved as a JSON file and a queue of export jobs, so a small add-on could | mod | game + render | all rights reserved; no redistribution |
| **FlashBatch, CineWolf** ([1](https://modrinth.com/mod/flashbatch), [2](https://modrinth.com/mod/cinewolf-autodirector)) | add-ons that queue every scene, or write camera points into Flashback by themselves: proof that the add-on route works | started by hand from the menu | mod | as above | MIT; MPL-2.0 |
| **Replay Mod** ([docs](https://www.replaymod.com/docs/)) | the classic replay tool (20.0 M downloads), now to 26.3 | no door for programs in its docs; an old forum post lists start-up settings for rendering, I could not open it and did not find them in the current render code I read | mod | game + render | GPL-3, open source |
| **BBS mod** ([page](https://modrinth.com/mod/bbs-mod)) | films with actors, poses and camera clips inside the game, has a video recorder; `/bbs films play` | made for a person at its screens | mod | game + render | source on GitHub under an MIT-style text, Modrinth says all rights reserved |
| **Carpet** ([page](https://github.com/gnembon/fabric-carpet)) | fake players by command: spawn, look, move, sprint, jump, use, attack, ride | no camera, no picture; simple moves only | mod | light | MIT |
| **Mineflayer** ([page](https://github.com/PrismarineJS/mineflayer)) | bots that join as real players, walk, dig, build, chat; 1.8 to 26.1 | no picture of the real game | Node package | light | MIT |
| **prismarine-viewer** ([page](https://github.com/PrismarineJS/prismarine-viewer)) | films a bot's view to MP4 without the game | its own simple drawing, not the game's look; to 1.21.4 | Node package | light | MIT |
| **Commands, functions, data packs** | build (`fill`, `clone`, `place`), actors (`summon`, mannequins with a skin and pose since [1.21.9](https://minecraft.wiki/w/Mannequin)), time, weather, freeze and slow the game (`tick`); a camera by [watching through an invisible display](https://modrinth.com/datapack/cinemalya) | Java has no `/camera` command; turning is stepped unless worked around; no recording | nothing | light | Mojang's rules |
| **Structure files** (`.nbt`, `.schem`, WorldEdit) | whole builds placed at once and kept for reuse | builds by others belong to them | WorldEdit is optional | light | the builder's |
| **Minescript** ([docs](https://minescript.net/docs/)) | Python inside the game: commands, block packs, look, keys, screenshots, start on joining a world | no camera path, no video | mod | light | not stated on its docs page |
| **Fabric's own test tools** ([docs](https://docs.fabricmc.net/develop/automatic-testing)) | code that makes a world, runs commands, waits until the land is drawn, takes pictures; built to run with nobody there | written for tests, pictures only | Java 25 and a build tool | game | open source |
| **Paper or Spigot plugin, RCON** | control of a server: world, creatures, events | the server has no picture **[mine]** | a server | extra memory | open source **[mine]** |
| **NeoForge, Forge** | same powers as Fabric for writing our own mod **[mine]** | Flashback is Fabric only | loader | game | open source **[mine]** |
| **Bedrock** ([`/camera`](https://learn.microsoft.com/en-us/minecraft/creator/documents/camerasystem/cameracommandintroduction)) | the best built-in camera: eased moves, follow a target, fades; scripts in add-ons | no render to a file found; the screen must be recorded live | Bedrock Edition | light game, live recording | Mojang's rules |
| **Research simulators** ([CraftGround](https://yhs0602.github.io/CraftGround), [MineStudio](https://craftjarvis.github.io/MineStudio)) | the game stepped by a Python program, picture by picture | written for training AI, documented mostly for Linux | much | heavy | not checked |

**Without a window?** On Linux the game runs on a pretend screen (Xvfb): Fabric's tests do this on rented machines
([docs](https://docs.fabricmc.net/develop/automatic-testing)) **[several]**. I found nothing equal for Windows. On his
laptop, plan for the game window being open and the PC left alone while it films.

**What Mojang allows** (read on the official pages):
- Videos may earn from ads if they are free to watch and add enough of your own content, such as commentary; Mojang decides
  what is enough. No sale of the video, no advertising of unrelated products ([usage guidelines](https://www.minecraft.net/en-us/usage-guidelines)).
- Mods are allowed. A mod you write yourself is yours. A changed copy of the game may never be given to others ([EULA](https://www.minecraft.net/en-us/eula)).
- I found no line there about bots or AI. The permissions can be withdrawn at any time.

### 2c. The routes compared

| Route | Pieces | For | Against |
|---|---|---|---|
| **A. Ready-made** | 1.21.1 + MineCut + MCPFabric + Carpet | no code to write; possible as soon as he has installed it | hangs on one very new closed mod by one person; old game version |
| **B. Flashback + a small bridge mod we write** | newest version + Flashback + Carpet + our bridge | a strong, much-used renderer; new blocks and creatures | the bridge must be written, and mended when Flashback changes |
| **C. Our own full camera mod** | newest version + our mod | depends on nobody | we must rebuild smooth rendering, the hard part others solved |
| **D. No replay** | data pack + screen recorder, the game slowed by `/tick rate` and the film sped up after | almost no mods | every new angle needs the scene acted again; untested idea of mine |

**My advice: A for the first proof, B for real use, D as the fallback.**

## 3. The workflow in the app's logic

The idea in one line: **the script and the voice come first, the voice's seconds decide the length of every shot, the game
acts each take once, and the camera can be corrected as often as needed.**

### Resources
| Resource | Kind | Type | Gate | What it is |
|---|---|---|---|---|
| Idea | text | variable | | the owner's wish, as loose as he likes |
| Premise | text | made | | the one question, the kind of video, the payoff, what is claimed as true |
| Trial request | list | made | | what must be tried in the real game first; may be empty |
| Trial log | log | made | | what the game really did, with counts and pictures |
| **Script** | text | made | **yes** | the spoken words and what is seen under each line |
| Voice instruction | text | made | | the lines with their acting and pace |
| Beats | list | made | | one row per picture: words, what must be seen, what must stay hidden |
| Set list | list | made | | one row per set: place, look, light, actors, props |
| Voice, Voice timeline | sound, list | made | | as in the Among Us skill |
| Set files | list | made | | one build file per set, with named spots ("marks") |
| World | list (should be a new kind) | made | | the saved world folder, its game version, the sets and marks |
| Set pictures | list (should be a new kind) | made | | four pictures per set |
| Set review | list | made | | what is wrong with a set |
| Acting | list | made | | per take: who stands where and does what at which tick |
| Shot list | list | made | | per shot: take, seconds, camera points, view angle, what is in frame |
| **Stills** | list (should be a new kind) | made | **yes** | three pictures per shot from the real game: the film as a picture book |
| Clips | video | made | | one upright clip per shot |
| Filming log | log | made | | what the game measured: who was in frame, how large, hidden or not |
| Shot review | list | made | | per shot: good, or the one thing to change |
| Change: the cut | change | made | | the clips laid on the voice |
| Finish: change, log | change, log | made | | captions, labels, music, sounds |
| Final video | video | made | | with at most five lines for the owner |

Fixed resources, inside their agents: approved premises, approved scripts, the narrator's character, the set library (good
builds kept as files), block palettes, the commands of the one game version we stay on, shot types with ready camera
points, the actions actors can do, music and sounds, the caption style.

### Agents
| Agent | Kind, model | Reads | Works in order | Gives |
|---|---|---|---|---|
| Idea maker | one, Opus | idea | choose the one question and payoff; list what must be tried | premise, trial request |
| Game trial | **tool** (new) | trial request | try each claim; write down what happened | trial log |
| Script writer | one, Opus | premise, trial log | 1. write the script. After approval: 2. voice instruction, beats, set list | script; then the three |
| Voice maker | tool (exists) | voice instruction | make the voice; time every word | voice, voice timeline |
| Set builder | **crew**, Opus, one per set, at most 3 | set list (always: beats) | write the build of each set; name the marks | set files |
| Stage | **tool** (new) | set files | build; check every block; four pictures per set | world, set pictures |
| Set reviewer | one, Opus, sends back to Set builder | set pictures (always: set list) | say what is seen; find what is wrong | set review |
| Shot director | one, Opus | beats, voice timeline, world, set review (always: script, set pictures) | 1. plan the acting and every shot. 2. code takes three pictures per shot | acting, shot list; then stills |
| Film | **tool** (new) | shot list, acting, world, stills | record each take; render each shot; measure each shot | clips, filming log |
| Shot checker | **crew**, Sonnet, one per shot, sends back to Shot director | clips, filming log (always: shot list, beats) | say what is seen; compare with the beat | shot review |
| Cut | **tool** (new, small) | clips, shot list, voice, voice timeline, shot review | lay the clips on the voice | the cut |
| Finisher | one, Sonnet | the cut (always: script, voice timeline, beats) | captions; labels; music and sounds | finish change, log |
| Final reviewer | one, Opus, tells the owner | finish change, log (always: script, trial log, shot review) | see the whole; hold each claim against the trial log | final video |

### The order
1. Idea, premise, trial in the game, script. **Owner approves the script**: the idea is decided here, and nothing costly is made yet.
2. At the same time: the voice; and the sets (build, look, send back at most twice).
3. The director plans acting and shots to the voice's seconds; the game gives three pictures per shot. **Owner approves the
   stills**: he sees the film as pictures before the long render, and one sentence from him is cheap here.
4. Filming (the long, heavy step, alone on the PC). The checkers send back single shots; only those are filmed again.
5. Cut, finish, final look by the reviewer, then the owner.

### What each new tool must take and hand back
One shot, as the director writes it and the tool films it:
```json
{"id": "s04", "take": "t2", "from_word": 31, "to_word": 38, "seconds": 2.4, "fov": 45,
 "camera": [{"at": 0.0, "pos": [12.5, 71.2, -3.0], "look": "fox"}, {"at": 2.4, "pos": [9.0, 70.4, -1.5], "look": "fox"}],
 "ease": "smooth", "must_see": ["fox", "player"], "must_not_see": ["wolf"], "key_moment": 1.6}
```
One take of the acting: `{"id": "t2", "set": "meadow", "time": 1000, "weather": "clear", "tick_rows": [{"tick": 0, "who":
"player", "do": "walk_to", "mark": "gate"}, {"tick": 40, "who": "fox", "do": "flee_from", "whom": "player"}]}`. The game runs 20
ticks a second, so a second in the voice is 20 ticks in the world.

Behind the tool sits one of the routes of 2c. The agents never see which: they write the same rows for A, B or D.

### How an agent checks a shot it cannot watch
1. **The game measures, because it knows the truth.** For every half second the tool works out from coordinates who is
   inside the frame, how tall they are in it, whether a block stands between, whether the camera is inside a block, whether
   the land is loaded. This finds the common faults with no model at all.
2. **Pictures of moments**: two a second, and six close together around the key moment, on one sheet in order. Movement is read
   from the change between neighbours.
3. **Numbers from the clip**: black pictures, a picture frozen too long, a sudden jump, brightness.
4. **Say first, compare after**: the checker writes what it sees before it reads what it should be. An agent told the
   answer first tends to find it.
5. What stays unseen: whether a movement *feels* good. That is the owner's eye, at the end.

## 4. The three agents that decide the quality

These texts go into `workflow.json` as they stand. The rules marked (m) come from the measured videos or makers' own words
in section 1; the rest are my design and must be proven on real videos.

### 4.1 Script writer
**One question, one answer, at most 85 words for 25 seconds; never above 45 seconds.** The narrator speaks about 200 words a
minute here; the best of this kind go faster (m), so short words and no filler.
- **First line: the viewer's own world, with something wrong in it.** Speak to "you" or name the odd thing at once (m).
  Good: "Foxes run from you. This one will die for you." Bad: "Today we look at trust in Minecraft."
- **The first picture is already the odd thing.** No walking in, no landscape, no title.
- **Hold the answer.** Write the payoff first, as one picture. Then strike out every line and every prop that gives it away
  earlier (m). In the beats, fill "must not be shown yet" for each picture before the payoff.
- **Every sentence can be filmed.** Under each line write what is SEEN: who, does what, where. "He felt betrayed" cannot be
  filmed; "the villager turns his back and shuts the door" can. No line may need a face to change or lips to move.
- **A new picture every 1.5 to 4 seconds** (m): about one beat for every 5 to 13 words. Vary it: a long one before the turn, short ones
  in the action.
- **Join lines with "but" and "so", never with "and then".** Each line changes what we expect.
- **Only what the trial log says.** If the log says 14 of 20 foxes attacked, write "most", or the number; never "always".
  A trial that surprised us is better than the idea we had: change the script to it.
- **A story is played as a story.** Never say or hint that an invented scene happened to a real player.
- **Last line: the payoff, then stop.** If the first line can follow the last one naturally, the video loops (m); never bend the
  ending for it. No "subscribe".
- **Cheap to stage.** At most three sets, four named actors, and one big effect. Reuse a set from another side before asking for a new one.

After the approval, make the beats (every word belongs to exactly one) and the set list. For each set write what the camera
must be able to see from where, not only what the place is: "a well in the yard, seen from the gate, with the hill behind".

### 4.2 Set builder
**You build a film set, not a house: only what the camera sees, and that part well.** Tests of models as Minecraft builders find
them weak at planning in space ([MineAnyBuild](https://arxiv.org/html/2505.20148v3)) and prone to dropping one axis or mixing up left and right
([Madge and Poesio](https://arxiv.org/html/2407.12734v1)). So never trust the picture in your head: count, write down, check.
- **Axes first.** Write at the top: x grows to the east, z grows to the south, y grows up; the camera stands at ... and looks toward ...; ground is
  y = 64. Every coordinate follows from this corner, never from "left" or "behind".
- **Build in layers, in this order:** ground, big shape, roof, openings, depth, light, small things. One group of commands per layer with one
  line on what it is, so one layer can be repaired alone.
- **Write code for repetition.** Fences, roofs, trees, crowds: a loop with numbers, not fifty lines by hand.
- **Scale to the actor.** An actor is 1.8 blocks tall. Doors 2 high, rooms at least 4 high and 7 wide, or no camera fits. Paths 3 wide.
- **Depth is what separates a build from a box.** No wall longer than 5 blocks without something 1 block in or out: a beam, a sill, a post. The roof
  stands out 1 block. Behind the action always something farther away: a hill, trees, a second house.
- **Three materials and one accent.** One for mass, one for frame, one for ground; the accent only where the eye must go. Mix two similar blocks on
  big faces, about one in six, never in a regular pattern.
- **The actor must stand out from what is behind him**: a dark skin before a light wall. Name the background block at each mark.
- **Light by hand.** Light sources hidden behind beams. Every mark has light 10 or more, unless the beat wants darkness.
- **Ask the library first.** An approved set, changed, beats a new one.
- **Marks.** Give each place where an actor stands or a camera looks a name and coordinates, on solid ground with 2 free blocks above:
  `{"mark": "gate", "pos": [12, 65, -4], "faces": "south"}`.
- **Before you answer**, take three marks and three walls, and work out from the commands which block is really there.

### 4.3 Shot director
**The words decide what we look at; the seconds decide how long; you decide from where.** You get every word with its second. A shot starts
up to 0.15 seconds before the word it belongs to, and its key moment falls on the word that names it.
- **One shot, one thing.** Say it in five words ("the fox turns on the wolf"). If you need "and", make two shots.
- **Frame for a phone.** Upright, 1080 by 1920. The main thing fills 35 to 70 percent of the height and stays in the middle three fifths. Nothing
  important in the top 12 percent, the bottom 20 percent or the right 12 percent: the player's buttons lie there. Captions take the middle third.
- **View angle 40 to 50 for people and things, 60 to 70 for places** (m). The game's own 70 to 90 makes it look like play, not film.
- **The camera nearly always moves, slowly and for a reason** (m): toward the thing (it matters), away (we see where we are), along with
  the actor (we go with him), around a build (it is big). At most one still shot in eight, kept for the shock. Two camera points are enough; three at most.
  Never faster than a third of the picture's width a second, except in a chase.
- **Eye height of the actor by default** (1.6 blocks above his feet). Low for power, high for loneliness or a crowd.
- **Change enough between neighbours**: the size (wide, middle, near) or the side by at least 30 degrees; never both the same. Stay on one side of two who
  face each other.
- **First shot near, not wide.** The odd thing must be readable at once on a small picture.
- **The payoff gets the longest shot**, and the plainest: nothing else moves.
- **Actors can do only what is in the list of actions**: walk, run, sneak, jump, look at, use, hit, ride, fall, vanish. Feeling is shown by
  distance, speed, turning the head and what they do with a thing. A crowd that turns at once is stronger than any one actor.
- **Mobs do not obey.** An animal that must hit its mark is moved by code, tick by tick; its own mind is used only when the trial showed it does this alone.
- **Take and shot are two things.** Act the scene once; film it from several sides. Change a camera without touching the acting; touch the acting only when
  what happens is wrong.
- **When a shot comes back**, change that shot only, and write in one line what you changed and why.

## 5. New functions the app needs

| # | Function | Which step cannot work without it | Size | A way around it |
|---|---|---|---|---|
| 1 | **The game stage**: one piece of code between the app and the running game: open the video's world, run commands, read results, act a take tick by tick, take pictures, record, render, measure who is in frame | Game trial, Stage, Stills, Film: all of the filming | **large** | Route A: MCPFabric, Carpet and MineCut do most of it; the code only translates our rows. For the proof an agent can press their buttons itself |
| 2 | **A long job as a step**: runs for minutes, says how far it is ("shot 7 of 12"), can be stopped, goes on from the last finished shot, knows when the game has died | Film | medium | cut the film step into one short job per shot |
| 3 | **Hands for the builder**: the Set builder may build in a trial corner and look at the picture, several times, inside its own step | Set builder. Blind building is my biggest doubt | medium (needs 1) | build, picture, send back: works, but each round is a whole new answer |
| 4 | **Pictures and worlds as kinds of resource**: stills shown in order under their words; a world with its game version | the owner's approval of the stills | small to medium | a list of picture files |
| 5 | **Clips onto words**: lay each clip from its start word to its end word | Cut | small | the existing cut by seconds, with the numbers worked out first |
| 6 | **Checks by code before filming**: unknown block, camera path through a block, words without a shot, a mark that does not exist | saves whole rounds of Shot director and Film | small | the checkers find it later, for more money |
| 7 | **A set library that grows**: "keep this set for later videos" | not needed for the first video; later the main saving | small | copy the file by hand |

Not needed: an own 3D engine, live streaming of the game into the app, a general remote control of the PC.

## 6. Weak parts of the app's logic

| Weak part | Where it bites here | Smallest change |
|---|---|---|
| **A list is one thing.** It has one version and one state for all its rows | one bad shot of twelve would mark all clips as old and film everything again | a list may have **rows with their own id, version and state**; a note, a send-back and an adjust name the rows; makers redo only these |
| **A note goes to whoever made the thing, and here a tool made it** | the owner writes "too far away" on a still; the camera program cannot understand a sentence | a resource may say **"notes go to"** another agent (stills to the Shot director, set pictures to the Set builder). I put the stills in the director's second step so the note at least reaches the right agent |
| **A send-back has no written end** | builder and reviewer could go round for ever | **at most N rounds** per reviewer; what is left becomes an open problem that travels with the video |
| **No choice of paths** | a fact needs a trial, a build does not | a maker may answer **"not needed"**, and steps that read only that are passed over. For now an empty list does it |
| **A crew's size is only words** ("1 per set") | the number of sets and shots differs per video | the crew's rule names the list it is split by: **one subagent per row** |
| **A resource is a file that never moves** | a world lives in a running game; two steps touching it at once spoil it | one lock, **"the game"**, like the lock for heavy jobs; the truth is the set files, from which the world can always be built again |
| **An agent speaks once per step** | building and camera work are try, look, try | let a step use a tool **several times inside its work**, with a limit (function 3) |
| **A reviewer either sends back or tells the owner** | the Final reviewer may see something only the director can fix | allow both, with one round |
| **A tool gives no numbers to the next check** | the checks need "in frame: 0.0 to 1.8 s" | a tool's log has fixed fields, not only sentences |

The first row matters most. Without it, every note on one shot costs the whole filming.

## 7. Real boundaries

| Boundary | Why | What it costs him |
|---|---|---|
| **The game and the mods** | Claude may not download or run programs | about an hour once; Minecraft: Java Edition if he does not own it (check the price; I did not) |
| **The laptop** | Mojang asks 12 GB of memory with built-in graphics as the least and 16 GB as recommended, on new versions ([Mojang, 2026](https://www.minecraft.net/en-us/article/minecraft-java-edition-system-requirements)). His has 16 GB and built-in Intel Arc graphics | filming must be the only heavy job, with browser and other chats closed; the PC is not usable meanwhile. Plan small views (8 to 10 chunks), no shaders at first |
| **The window** | I found no way on Windows to run the game with no screen | PC on, plugged in, not asleep, not locked |
| **Faces and lips** | the game has one face per creature | such stories need another way of making |
| **Versions** | each game update can break mods; Flashback's own add-ons name exact versions | stay on ONE version; move on purpose, half a day each time **[mine]** |
| **Trust in mods** | a mod is a program with full rights on his PC. MineCut is closed and nearly unknown | his decision; a separate game folder does not protect the PC |
| **Sound** | Claude makes nothing that is heard. A recorded game sound is a real sound, but MineCut's live recording has none | voice from the service, sounds from the library; Flashback can export the game's own sound |
| **Rights** | game footage: allowed with own content and free viewing. Builds, skins, resource packs, shaders and data packs belong to their makers. Game music: Mojang [allows](https://help-redesign.zendesk.com/hc/en-us/articles/44251000052237-Using-Minecraft-Music-in-Videos-and-Streams) only its approved tracks (seen in a search result; the page itself refused me) | use only our own builds and plain skins; no real player's skin or name |
| **Truth** | an experiment must really have been run | the trial log is kept with the video |
| **Sameness** | YouTube stops paying channels of template videos ([TechCrunch](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/)); Mojang too judges if content is "unique enough" | his ideas and his eye on each script; not ten a day |

### What he installs, in order (route A, for the proof)
Already there, seen on this PC: FFmpeg, Node. A `.minecraft` folder exists but with no game version in it. Free: 111 GB on D.
1. **Minecraft: Java Edition**, signed in by himself.
2. A launcher that keeps games apart (**Prism Launcher** or the **Modrinth App**), with its folder on D. It fetches the right Java **[mine]**.
3. A new game, **1.21.1 with Fabric**, 4 GB of memory for it. Fabric Loader 0.19.5 or newer, which MCPFabric asks for.
4. In its mods folder, each for 1.21.1: **Fabric API**, **MCPFabric**, **Carpet**, **MineCut**. Nothing else at first.
5. Start it. Settings: view distance 8, no pause when the window loses focus. Make a flat creative world with commands allowed, named `proof`.
6. In MineCut: Settings, AI assistants, connect Claude Code. For MCPFabric: its one-line setup for Claude Code (`npx -y mcpfabric-mcp-server`), which also downloads, so he runs it.
7. Open a new chat with Claude and leave the world open.

For route B later: the newest game version all pieces share (26.3 today, by their pages), Flashback, Carpet, a Java 25 kit, and his yes to let the
build tool fetch its parts, so that Claude can write the bridge mod.

### The first small proof: ten seconds, no hand on the keyboard
**The shot:** sunset; a wooden bridge over a ravine; a runner crosses toward us; the camera goes back before him and rises; at second 8 lightning
strikes the far end behind him.
1. By commands: build the bridge, set the time, clear the weather, stop random creatures.
2. Carpet puts the runner at his mark. MineCut starts to record. The runner sprints; at tick 160 the lightning command; stop at tick 220.
3. MineCut: two camera points, view angle 45, export 1080 by 1920, 60 pictures a second, 10 seconds.
4. Claude looks at ten pictures from the file.

**It passed if:** nobody touched the PC after "go"; the file has 600 pictures and none is black or empty; the runner is in frame in all ten; **a second
version from another side is made without running again**; it works three times in a row. Write down the minutes and the highest memory use.
**If it fails:** at recording or export, MineCut is out and we go to B. At moving the runner, use a creature moved by commands. At memory, lower the view
distance, then try 720 by 1280.
It should take one evening. It answers the one thing paper cannot: whether these young pieces work together on this laptop.

**What will break most often**, in my judgement (no source counts it): 1. the land or creatures not yet loaded when a take starts; 2. an actor stuck on
a block or an animal wandering off; 3. a camera inside a wall or leaves; 4. a mod broken by an update; 5. a command written for another game version;
6. memory running out in long exports; 7. sleep, a pop-up or a pause screen. 1, 3 and 5 can be caught by code before filming.

## 8. How near to full automation

| Step | Today | With the new functions | Needs the owner |
|---|---|---|---|
| Idea to premise | yes | yes | a wish, or nothing |
| Trying a claim in the game | no | yes | |
| Script | yes | yes | **approval** |
| Voice and word times | yes | yes | his yes to the paid voice |
| Building sets | the text of the commands only | yes; quality is the doubt | |
| Acting | no | yes for bodies and crowds, no for faces | |
| Camera and stills | no | yes | **approval** |
| Filming | no | yes, PC left alone | |
| Checking shots | no | mostly; not the feel of a movement | |
| Cut, captions, sounds | mostly | yes | |
| Last look and posting | reviewer only | reviewer only | **yes, always** |

**So: about 5 to 10 minutes of the owner per video, at three moments** (script, stills, final). Everything between could run by itself.

**Credits, a rough guess, not measured.** 1,000 credits are 1 dollar.

| Part | Credits | Why |
|---|---|---|
| Idea, script, lists | 350 | Opus, little to read |
| Sets | 950 | up to 3 builders with long code, one reviewer with 12 pictures |
| Acting and shots | 500 | Opus, much to hold at once |
| Checking 12 shots | 300 | Sonnet, a sheet each |
| Finish and final look | 350 | |
| One round of repairs | 550 | about a quarter again |
| **Together** | **about 3,000** (2,000 to 5,000) | the voice comes on top; a library of sets should bring it down |

**Minutes, also a guess:** 25 to 35 for the agents, 10 for building and stills, 10 to 20 for filming (35 seconds at 60 pictures a second is 2,100 pictures;
at 10 to 30 a second that is 1 to 4 minutes, plus loading and takes), 10 to 20 for a round of repairs. **About 60 to 90 minutes.** The proof will replace
these numbers by real ones.

## 9. Questions for the owner

1. **Do you own Minecraft: Java Edition, and may this laptop be left alone with the game open for about half an hour per video?**
2. **Which kind first?** I advise facts and experiments: the game films these best and the truth comes free. Or do you want stories with characters, knowing
   that their faces cannot move?
3. **May the proof use MineCut**, a closed mod from one unknown maker with very few users? It is the short road. If not, we go straight to writing our own
   bridge for Flashback, which takes longer.
4. **May the app itself start and close the game** for filming, or will you always open it?
5. **Plain game look, or shaders** (soft light, shadows)? They look richer but are heavy on this laptop, and I would only try them after the proof.
