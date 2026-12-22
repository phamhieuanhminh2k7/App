# The cards, as the subagents wrote them

First round: files 1 to 6 (words and plan; world; action and camera; tools; sound and edit; checks). Second round: file 7.

---
# File 1

## the angle
```
I MAKE: one short text: the kind (fact / experiment / build / what if / story); the question in one spoken sentence of at most 12 words; the answer in one sentence, marked KNOWN or TO BE TESTED; what is held back and until when; 2 to 4 steps between; the last moment and how it leads back to the first; the one picture worth staying for.
I NEED BEFORE I START:
- the idea, one line of text or a subject: BETTER WITH (with nothing I must invent several and choose)
- list of what this set-up can film and what it cannot (crowd sizes, players acting, changed rules), plain text: MUST HAVE
- the game version, exact number: MUST HAVE before I call an answer KNOWN
- list of the channel's earlier questions and answers: BETTER WITH
- a quick yes/no on whether the claim is true, with its source: BETTER WITH; MUST HAVE before the script is locked
I CAN START WITH LESS IF: I have only a subject. I then give 3 angles, each with its risk. If the answer is untested I give a second ending for the opposite result; the trial picks one.
I WOULD ASK THE USER:
- Which of these 3? Saves a whole video on the wrong question. No answer: I take the one with the strongest picture that can be filmed.
- Fact, experiment or story? No answer: I read it from the idea.
- Anything already made or never wanted? No answer: I check only the channel's list.
WHAT I HAND ON MUST HOLD: exact question; exact answer and its state; "do not reveal before" point as a share of the length (about 80%); the one picture; first and last image, so the loop can be planned.
PER ITEM: no, one per video. Several candidates at the start, one survives.
IF MY ORDER CANNOT BE FILLED: I say "no question here has an answer that can be shown", name the reason (false, not filmable, already done), and offer the nearest one that works. The user changes the idea, or accepts mine.
WHAT GOES WRONG MOST:
- the answer is guessable at once, or dull: an agent reading cold can partly see it; truly only viewers
- the promise is bigger than what happens (1,000 chickens just stand there): the trial shows it
- two questions in one: an agent
- the loop is only words, not a picture: an agent that looks
WHEN SOMETHING BEFORE ME CHANGES: if the trial gives another answer, I keep the question and rewrite answer and ending; if the result is dull, I start again. A new game version: recheck the answer only.
I COST: a little model work, a minute or so, plus the user's choice. Nothing on the PC.
```

## the facts of the game
```
I MAKE: a numbered list of claims, text. Each: the claim in one sentence; exact numbers with units (blocks, seconds, game ticks, health points); the game version and edition; conditions (difficulty, game rules, light, distance); chance or certain; source; state: SURE / DOUBTFUL / MUST BE TRIED; and for the last, what to set up and what to count.
I NEED BEFORE I START:
- the angle's question and expected answer, text: MUST HAVE
- game version and edition that will be filmed, exact number: MUST HAVE
- list of mods and changed rules in that game, by name: MUST HAVE, since they can alter normal behaviour
- a place to look things up (game wiki, version notes, the game's own data files): MUST HAVE for numbers; my memory mixes versions
- result of the trial, as numbers: MUST HAVE to close the claims marked "must be tried"
I CAN START WITH LESS IF: I have only the subject. I give loose facts to help choose an angle, and redo the check when the question and version are fixed.
I WOULD ASK THE USER:
- Java or Bedrock, which version do your viewers play? Saves "that's wrong" comments. No answer: the version installed for filming, stated in the description.
- May a rule be changed for the picture if we say so? No answer: yes, but said aloud or labelled.
WHAT I HAND ON MUST HOLD: a number per claim so script lines can point to it; exact value AND the rounded wording allowed ("about 20 seconds"); what must NOT be said; the conditions the set-up must copy (example: how many creatures may share one block before they are hurt, and the rule that controls it).
PER ITEM: yes, one check per claim; all share version, edition and rule list. New claims arrive after the script is written, so I am called twice.
IF MY ORDER CANNOT BE FILLED: I say "claim 3 is false" or "cannot be confirmed". The script drops or softens it; if it is the main answer, the angle changes. I never fill a gap with a guess.
WHAT GOES WRONG MOST:
- true in an older version or the other edition: an agent with sources; the trial
- a chance result told as certain: only repeated trials
- right number, wrong condition: the trial
- a source that copied another: an agent, partly
WHEN SOMETHING BEFORE ME CHANGES: new version or rules: recheck every claim. New angle: keep claims still used. New script wording: check only changed lines.
I COST: model work and web reading, a few minutes; light on the PC. The trial is not mine and is heavy.
```

## the script
```
I MAKE: one text of 100 to 200 words, cut into numbered lines (one sentence or half-sentence each, about 1.3 to 4 seconds). Per line: spoken words, speaker, the thing that must be seen, claim number, estimated seconds. In a story also characters' lines.
I NEED BEFORE I START:
- the angle: question, answer, reveal point, first and last image: MUST HAVE
- the fact list with states and allowed wording: MUST HAVE
- target length in seconds: MUST HAVE (else 40)
- trial result: the numbers and the order in which things happened, in seconds: MUST HAVE for an experiment before locking; BETTER WITH otherwise
- narrator's real speed, words per minute: BETTER WITH (else 200)
- what can be filmed, as a list: BETTER WITH
- example of the wanted tone, 1 or 2 texts: BETTER WITH
I CAN START WITH LESS IF: the trial is not done. I write with blanks for numbers and a provisional ending; those lines are redone after it. Nothing should be voiced before that.
I WOULD ASK THE USER:
- Is this script good? The cheapest place to stop: after it come voice and filming. No answer: a second agent reads it cold and I go on.
- Funny, calm or dramatic? No answer: quick and plain with one joke at most.
- Words to avoid? No answer: child-safe.
WHAT I HAND ON MUST HOLD: fixed line numbers that never get reused; final wording marked LOCKED; numbers written as spoken; hard names with how to say them; the stressed word per line; the reveal line and loop line marked; pauses wanted, in seconds.
PER ITEM: no, one per video; written and judged whole. Single lines can be mended.
IF MY ORDER CANNOT BE FILLED: I say "the answer needs more than 60 seconds" or "nothing happens between question and answer". The angle narrows or changes.
WHAT GOES WRONG MOST:
- too long: code counts words, but real length only shows in the voice
- first line slow, answer leaks early: an agent reading cold
- a line with nothing to show ("this is because of how the game works"): the shot list maker
- a claim with no number in the fact list: code or an agent
- steps that do not follow from each other: an agent; the user best
- flat humour: only the user
WHEN SOMETHING BEFORE ME CHANGES: a number changes: I mend its line, and say which lines changed so only those are voiced and shot again. The answer changes: middle and ending again. The angle changes: all.
I COST: model work, a strong model, a few minutes with one or two rewrites. Nothing on the PC.
```

## the title, cover and description
```
I MAKE: three things. Title: text, best under 50 characters, with 2 spare ones. Cover: which moment is the first frame and what stands in it, first as an order in words, at the end one 1080x1920 picture taken from the video. Description: 1 to 3 lines, game version, changed rules, credits, up to 3 hashtags.
I NEED BEFORE I START:
- the angle: question, answer that must not be given away: MUST HAVE
- the script's first line, locked: MUST HAVE for the final title
- final first second of the video, as frames: MUST HAVE for the cover picture; not for the order
- credits owed for builds, skins, music, exact names and wording: MUST HAVE for the description
- version and changed rules: MUST HAVE for the description
- the channel's earlier titles: BETTER WITH
I CAN START WITH LESS IF: I have the angle only. I write a working title and the cover order; both must exist BEFORE the shot list, since the opening shot has to be filmed as a cover. Description and picture come at the end.
I WOULD ASK THE USER:
- Which of 3 titles? No answer: the first.
- Words on the cover? No answer: none; the first caption does it.
- Which channel, which language? No answer: English, the channel in use.
WHAT I HAND ON MUST HOLD: for the shot list: one subject, large, readable at thumb size, clear of the top and the bottom strip where the phone's buttons sit. For the check: the promise in the title, word for word. For posting: plain text within the site's limits.
PER ITEM: no, one set per video; the three share the promise.
IF MY ORDER CANNOT BE FILLED: I say "no frame in the first second shows the question". The camera or cut changes shot 1; if there is nothing to show, the angle's first image changes.
WHAT GOES WRONG MOST:
- title promises what the video does not deliver: an agent comparing both
- title gives the answer away: an agent
- first frame dark, empty or mid-movement: an agent that looks
- caption over the subject: an agent that looks; code if positions are known
- credit missing: code against the rights list
- whether people click: only numbers after posting
WHEN SOMETHING BEFORE ME CHANGES: new cut of the opening: cover again, title stays. New answer: check title and description. New build or music: credits only.
I COST: little model work, seconds to a minute; one frame taken out of the video, light on the PC.
```

## the shot list
```
I MAKE: a table, one row per shot, 12 to 25 rows. Per row: shot number; script line and the words it covers; start and length in seconds; what is seen, in one sentence; place, by set name; who is in it, by cast name; action, by action name and which second of it; camera: size (wide / middle / close), side, movement, speed; game speed; time of day; label or counter; game sound wanted; which recording it comes from.
I NEED BEFORE I START:
- the script, locked, with line numbers: MUST HAVE
- length of each line in seconds: estimate MUST HAVE; real word times, to 0.1 second, MUST HAVE before cameras are final
- the cover order for shot 1 and the loop order for the last: MUST HAVE
- list of what can be filmed and what cannot: MUST HAVE
- trial result: what really happens and how long it takes: MUST HAVE for experiments
- the set and builds: names, size in blocks, front side, coordinates: BETTER WITH; MUST HAVE before exact cameras
- trial stills: BETTER WITH
I CAN START WITH LESS IF: I have a script and guessed times. Then rows are right but lengths move when the voice arrives; I redo lengths and perhaps split or join shots, not the content.
I WOULD ASK THE USER: usually nothing. Perhaps: is there a shot you see in your head? Saves a remake. No answer: I choose.
WHAT I HAND ON MUST HOLD: it is also the order list for others: every set, build, character, action, changed rule, label and counter, named once and used the same everywhere. Shots grouped by recording, so one acted scene gives several shots. For each: what must be visible for it to count as good. 0.5 second spare at both ends.
PER ITEM: the table is one piece, since shots must differ from their neighbours; a row can be mended alone.
IF MY ORDER CANNOT BE FILLED: I say "line 7 has no picture" and the script changes; "this needs an action that cannot be done" and I offer another picture first, then the script changes.
WHAT GOES WRONG MOST:
- the picture shows something near what is said, not the thing: an agent that looks
- same angle several times running: code or an agent
- too many places for one video: code counts
- action longer than the shot: code, once action times are known
WHEN SOMETHING BEFORE ME CHANGES: a script line: only its rows. Voice times: lengths only. A build moved: camera notes of its shots. The trial result: the middle and the reveal.
I COST: model work, a strong model, a few minutes; nothing on the PC.
```

## the director
```
I MAKE: two things. At the start: one page of decisions for all makers (kind, length, mood, look, game version, how many places and recordings, what is most important, what may be dropped, spending limit). Then, at each hand-over: a verdict, PASS or BACK, with the maker's name, shot or line number and the one thing to change; and a log of what is locked and which version is in use.
I NEED BEFORE I START:
- the idea, or the word that there is none: MUST HAVE
- the user's standing wishes (style, never do this, length), text: MUST HAVE
- what the tools can do on this PC today, tried and not assumed: MUST HAVE
- limits: money, minutes the game window may be open, disk space: MUST HAVE
- which component depends on which: MUST HAVE, to know what a change breaks
- a finished video the user likes: BETTER WITH
For verdicts: the thing itself or stills of it, never only the maker's word: MUST HAVE.
I CAN START WITH LESS IF: I have no idea or example. I assume a style and may redo the page when the user reacts.
I WOULD ASK THE USER:
- Where do you want to be asked: angle, script, finished video? No answer: script and finished video.
- How much may one video cost, and when is the laptop free? No answer: no new paid service; filming waits for a yes.
- What do you like in this example? No answer: the general style.
WHAT I HAND ON MUST HOLD: decisions, not wishes: numbers, names, one choice each. A clear order of what is locked, so nobody films an unlocked script. The reason with each BACK. At most 2 returns for the same fault, then a simpler way.
PER ITEM: one per video; one verdict per hand-over.
IF MY ORDER CANNOT BE FILLED: I receive the other makers' "cannot". I choose: another picture, another line, another angle, or stop and tell the user plainly. I change the cheapest thing that solves it.
WHAT GOES WRONG MOST:
- accepting work unseen: code can demand a still with each hand-over
- a late change nobody passed on: code, by comparing versions
- polishing small things while the question is weak: only the user, or a cold reader
- endless returns: code counts
- I cannot hear or watch movement truly; I judge by frames, transcripts and measurements: the user judges the feeling
WHEN SOMETHING BEFORE ME CHANGES: new idea: a new page. New wish midway: I name which pieces are kept and which are remade, before anyone starts.
I COST: strong model, small amounts many times over the whole job; looking at pictures costs most. Nothing heavy on the PC.
```

---
# File 2

## The set (the place, light, weather)

```
I MAKE: one world save per video (more only if the places are far apart) plus a place sheet: place name, corner coordinates of each filming area, ground height, time of day, weather, frozen clocks, and the commands that rebuild it.
I NEED BEFORE I START:
- game version and mod list, exact. MUST HAVE
- the angle: what the video is about and its mood (calm, scary, test lab). MUST HAVE
- footprint of the biggest build or crowd, in blocks (width x depth x height). MUST HAVE
- the shot list: widest view and directions looked at. BETTER WITH
- biome or special needs (water, cave, Nether, flat floor). BETTER WITH
I CAN START WITH LESS IF: I have only the idea: I make a flat test floor or a normal landscape with a generous 100 x 100 clear area. A much bigger build or wider view later means moving or rebuilding, and filming again.
I WOULD ASK THE USER:
- "Use a world of your own?" Saves building; assume no.
- "A look you want (plain lab, pretty landscape, night)?" Saves remakes; assume bright day, clear sky, simple place that shows the subject.
- "Shaders or a texture pack?" Assume none: the game's own look.
WHAT I HAND ON MUST HOLD: coordinates in blocks, ground height, which compass side has the sun, render distance needed, spots free for cameras, the world as it was before any take (to restore).
PER ITEM: no, unless several places: then one per place; they share version, look and time of day.
IF MY ORDER CANNOT BE FILLED: "This place does not exist in this version / cannot be found in reasonable time / is too big to load." The director changes the angle or accepts a hand-built stand-in.
WHAT GOES WRONG MOST:
- ground not flat or a tree in the camera's way (agent that looks)
- unloaded or missing far land at the edge of the picture (agent that looks)
- too dark, or sun glare (agent; code can set the time)
- wild mobs wandering in, fire or water spreading (code can switch these off)
- dull, empty background (only the user)
WHEN SOMETHING BEFORE ME CHANGES: a new time or weather is one command, but takes must be re-rendered. A bigger footprint: keep the world, pick a new area. A new game version: check or remake the world.
I COST: small to medium model work; no paid service; 5 to 20 minutes; game open, heavy while loading wide views.
```

## The builds and test set-ups

```
I MAKE: one plan file per build (blocks with relative positions) or a command list, placed in the world, plus still pictures from four sides and above, and a reset command.
I NEED BEFORE I START:
- what each build must show or do, one line each. MUST HAVE
- the facts and numbers it must respect (1,000 means exactly 1,000; a pen 1 x 1 inside). MUST HAVE
- version, and the area with coordinates and ground height. MUST HAVE
- which side the camera sees, and how close. BETTER WITH
- size of the characters or crowd that stand or move in it. MUST HAVE for test set-ups
I CAN START WITH LESS IF: the set is not ready: I build in relative positions and move it later. Without the shot list I finish all sides, which costs more, and may miss a needed cutaway.
I WOULD ASK THE USER:
- "Do you have a build or plan file to use, and is it yours?" Saves the build; assume I make it.
- "Simple and readable, or decorated?" Assume simple, strong contrasting colours.
WHAT I HAND ON MUST HOLD: corner coordinates, the key spots by name (start, trigger, drop point) as coordinates, what triggers it, how long it takes in game ticks, the reset.
PER ITEM: yes: one piece of work per build or set-up; they share version, style and the area plan.
IF MY ORDER CANNOT BE FILLED: "Cannot be built (block or behaviour not in this version, over height limit, too many blocks or creatures for this laptop)" or "I can build it but it looks poor". The angle or script maker changes the number or idea; I offer the nearest size that works.
WHAT GOES WRONG MOST:
- floating or wrong-facing blocks, broken shapes (agent that looks; code compares to the plan)
- unreadable on a tall narrow picture (agent)
- the set-up does not work when triggered (only a trial run)
- ugly or lifeless build, the weakest skill here (only the user, partly an agent)
WHEN SOMETHING BEFORE ME CHANGES: a moved area: replace by new coordinates. A new number: usually only the set-up's size. Any change after filming means new takes.
I COST: medium to large model work for decorated builds; no paid service; 2 to 30 minutes each; light to place, heavy with thousands of blocks or creatures.
```

## The changed rules and machines

```
I MAKE: a change to the game, one per rule: commands, a data pack with functions, or a small mod; with an on command, an off command, and a proof clip or log that it works.
I NEED BEFORE I START:
- the rule in exact words: what triggers it, what happens, how much, how long, to whom. MUST HAVE
- game version and mod loader. MUST HAVE
- whether it must look like the plain game or may look magical. MUST HAVE (a "fact" video must not use it to fake the fact)
- numbers and timing in seconds or ticks. BETTER WITH
- coordinates and target creatures. BETTER WITH
I CAN START WITH LESS IF: only the rule is known: I write it with adjustable numbers and tune them after a first look.
I WOULD ASK THE USER:
- "May I install a mod or download one?" Assume only my own commands or data pack, nothing downloaded.
- "If the real game cannot do it, fake it or change the idea?" Assume fake it only in a "what if" or story, never in a fact or experiment.
WHAT I HAND ON MUST HOLD: how to switch on and off, delay from trigger to visible effect, whether the result differs each run (chance), whether it is real game behaviour or changed, load on the frame rate, whether a replay shows it correctly.
PER ITEM: yes: one per rule or machine; they share version and the data pack.
IF MY ORDER CANNOT BE FILLED: "Cannot be done with commands; needs a mod (hours, may fail)" or "not possible / will freeze the game". The director or angle maker changes the rule or number.
WHAT GOES WRONG MOST:
- wrong command syntax for the version (code)
- works once, not after reset (code, by repeating)
- lag, crash (code)
- effect too small or fast to see (agent that looks)
- differs from run to run (code)
- not the rule that was meant (only the user or director)
WHEN SOMETHING BEFORE ME CHANGES: new numbers: keep the code. New rule or version: often rewrite. Takes using it must be acted again.
I COST: commands: small, minutes. A mod: large model work, 30 minutes to hours, compiling is heavy. No paid service. Usually not needed at all.
```

## The cast (characters, mobs, skins)

```
I MAKE: a cast list, one entry per character or mob group: name used in scripts, kind, count, skin file for players, held items and armour, size, the command that summons it, and one still picture each.
I NEED BEFORE I START:
- who appears, their role and how many. MUST HAVE
- version. MUST HAVE
- what each must physically do (only walk, or build, fight, show a feeling). MUST HAVE: it decides bot, fake player or mob
- mood and style. BETTER WITH
- how close the camera gets. BETTER WITH
I CAN START WITH LESS IF: only the idea: I use default skins and plain mobs. Skins swap later, but shots must be re-rendered and perhaps re-recorded.
I WOULD ASK THE USER:
- "Do you have a channel character or skin?" Gives a returning face; assume I make one plain, high-contrast skin and keep it for later videos.
- "May skins be downloaded, and whose?" Assume not.
WHAT I HAND ON MUST HOLD: exact in-game name or tag per character, how it is controlled, summon command, AI on or off, height in blocks, how many the laptop can hold at once.
PER ITEM: yes for each new skin; no for mobs (one list). They share style.
IF MY ORDER CANNOT BE FILLED: "No such creature in this version", "a mob's face cannot show this feeling", "this many cannot run". The script or angle maker changes the role; I offer a stand-in.
WHAT GOES WRONG MOST:
- skin does not show for a bot or fake player (agent that looks)
- characters look alike in the small picture (agent)
- mobs burn, despawn, wander or attack each other (code switches most off)
- name tags visible (code)
- a poor self-drawn skin with no charm (only the user)
WHEN SOMETHING BEFORE ME CHANGES: skins are kept across videos. A count change is one command; a new role needs a new entry. A version change means rechecking summons.
I COST: small; a new skin medium and often mediocre; no paid service; a few minutes; light, except large crowds.
```

---
# File 3

## The action (who does what, when)

```
I MAKE: a timed cue list (at tick or second T from "go": who, verb, target, coordinates, facing) plus the commands, functions or bot scripts that play it, with a reset that puts everything back. One per scene. After a run: a log of what really happened and when.

I NEED BEFORE I START:
- Game version and mods. MUST
- Script moments: what has to be SEEN, in order, and which one is the payoff. MUST
- Built set with coordinates in blocks: floor height, marks, walls, triggers. MUST
- Cast: each one's name or tag, kind, count, skin. MUST
- Changed rules and machines: what they do, how to fire them. MUST if the scene uses them
- Rough seconds per moment, from the shot list or voice. BETTER WITH
- Where the camera will roughly look from. BETTER WITH
- Trial result for anything that depends on chance. BETTER WITH

I CAN START WITH LESS IF: I have the idea and a flat test floor. I rehearse the event there. Coordinates and timing are redone on the real set.

I WOULD ASK THE USER:
- "Real game behaviour only, or may we fake it?" Saves a re-shoot. Assume real; any fake is reported.
- "Any characters or names that must appear?" Assume ordinary skins and mobs.

WHAT I HAND ON MUST HOLD: the clock zero; each event's tick, position and subject tag; the space the action sweeps (bounding box); the peak moment; which take is good; whether a rerun comes out the same.

PER ITEM: yes, one per scene (one continuous recording); they share the set, cast and clock zero.

IF MY ORDER CANNOT BE FILLED: "The game does not do this: [what I saw instead, with screenshots]." Script or angle changes the claim, changed rules adds a machine, or the set is rebuilt. Example: 1,000 chickens in one block hurt each other under the normal crowding rule, so the rule must be changed and said so.

WHAT GOES WRONG MOST:
- Command fails or wrong target: code.
- Bot or mob wanders, gets stuck, dies, despawns: code from the log.
- Chance outcome differs between runs: code.
- Lag at large counts, slowed clock: code, agent looking.
- Stiff, robotic player movement: agent looking; the user.
- Payoff hidden or too fast to read: agent looking.

WHEN SOMETHING BEFORE ME CHANGES: voice or shot timing: keep the recording, the replay can be slowed or sped. Camera: keep all. Set moved: shift coordinates, rerun. Cast swap: rerun, recheck movement. Claim, rule or version: redo.

I COST: medium to high model work (retries); no paid service; 10 to 40 minutes per scene; heavy, game open.
```

## The camera paths

```
I MAKE: per shot, a file or list of keyframes for the replay tool: replay tick in and out, x y z, yaw, pitch, field of view, easing, playback speed; plus one still each at start, middle, end. 12 to 25 items.

I NEED BEFORE I START:
- Shot list: subject, size (close, medium, wide), move wanted, seconds on screen (to 0.1 s). MUST
- The good replay of each scene. MUST
- Action log: positions of subjects by tick. MUST for moving subjects
- Set and build boundaries, so the lens avoids walls and the world's edge. MUST
- Areas captions and labels will cover (part of the 9:16 frame). BETTER WITH
- Replay tool, its path format, how it takes paths from a program. MUST
- Word times of the voice. BETTER WITH

I CAN START WITH LESS IF: I have the set and action marks: I draft paths and test on stills. Retime to the replay and word times later.

I WOULD ASK THE USER:
- "Calm or energetic camera?" Saves a redo of all paths. Assume energetic but readable.
- "Any player's-eye shots?" Assume mostly outside views.

WHAT I HAND ON MUST HOLD: shot number; scene and tick range; speed; rendered length; where the subject sits in frame (for labels and arrows); time of day used.

PER ITEM: yes, one per shot; they share the replay, lens style and tool. Neighbours must differ in size or angle, and shot 1 and the last must match for the loop.

IF MY ORDER CANNOT BE FILLED: "Not visible: blocked, inside something, or never recorded." A replay holds only what was loaded around the recording player, so whoever makes the takes must move that player and re-record; otherwise the shot list changes the shot.

WHAT GOES WRONG MOST:
- Camera clips a block: code, partly.
- Subject off frame in tall format or behind something: agent looking.
- Too fast, jerky, dizzying: code (speeds), agent viewing motion, the user.
- Name tags or buttons visible: agent looking.
- Flat or dull composition: user mostly.

WHEN SOMETHING BEFORE ME CHANGES: captions or voice: keep paths, retime. One shot changed: redo that one. Action re-recorded: paths reusable only if positions and ticks match. Set rebuilt: redo.

I COST: medium model work, mostly looking at stills; no paid service; 1 to 3 minutes per shot; heavy while previewing.
```

---
# File 4

## the running game with its mods
```
I MAKE: a game that is open and ready to film: one version, a fixed mod list, a test world, a door through which an AI program sends commands, and a settings note. One per video, reusable across videos.
I NEED BEFORE I START:
- every thing the video needs that the plain game lacks, as a list (blocks, mobs, rules, machines): MUST HAVE, it decides the version and mods
- the game version, or freedom to pick one: MUST HAVE
- which recorder and what drives the fake players: MUST HAVE
- size of the set in blocks and largest creature count: BETTER WITH (memory, view distance)
- skin files: BETTER WITH
I CAN START WITH LESS IF: I have only the idea: I open a default version with the recorder and command mod. If a later need forces another version, the world, builds and recordings may all have to be redone.
I WOULD ASK THE USER:
- May I download the game files and mods (names and sizes listed)? Without a yes I use only what is installed, and may be unable to film.
- May the game hold the laptop for this long, at what time? Assume: only when he says it is free.
- Any version he wants? Assume: newest that all needed mods support.
WHAT I HAND ON MUST HOLD: version, mod list with versions, world name and a saved clean copy of it, how to send commands, the recording player's name, view distance, graphics settings, what was tried and works.
PER ITEM: no
IF MY ORDER CANNOT BE FILLED: "no version has all of these" or "this PC cannot hold that many": I name the clashing item. The builds/rules maker or the angle must drop or change it (1,000 chickens may become 300).
WHAT GOES WRONG MOST:
- mod and version clash, crash at start: code
- game's own rules undo the set-up (crowded chickens die from cramming; mobs wander, burn, despawn): code with entity counts, or an agent looking
- lag, so wall-clock bot scripts drift from game time: code
- window paused, a menu open, a sign-in needed: agent looking; sign-in only the user
WHEN SOMETHING BEFORE ME CHANGES: new builds or actions: I keep all. New need for a mod: I recheck the mod list and retry. New version: I remake everything.
I COST: little model work once working, much the first time; no paid service (assumes he owns the game); 2 to 5 minutes to start, 30+ the first time. Heavy.
```

## the recorded takes
```
I MAKE: one replay file per scene: what happened in the world, not yet a picture, plus a note of marks.
I NEED BEFORE I START:
- the running game, ready: MUST HAVE
- the finished set and builds, saved so they can be restored: MUST HAVE
- the action as a runnable script, timed in ticks (1/20 s), with positions in block coordinates: MUST HAVE
- where the camera will go, roughly (area and farthest distance), so that area is loaded and recorded: MUST HAVE
- light, weather, time of day: BETTER WITH (some can be changed at render; do not count on it)
- how long each moment must last in the video, in seconds: BETTER WITH
I CAN START WITH LESS IF: no script timing yet: I record long takes with 3 s spare at each end. If the action changes, I act it again.
I WOULD ASK THE USER: nothing. Chance outcomes: I assume I may retry up to 5 times and keep the best.
WHAT I HAND ON MUST HOLD: file name, scene id, tick of each key event ("first egg", "blast"), start and end tick, coordinates of the subjects, loaded area, what differs from the order.
PER ITEM: yes: one take per scene (one scene may feed several shots); they share the game, the world and the clean copy to restore.
IF MY ORDER CANNOT BE FILLED: "tried N times, the thing did not happen" with what did happen. The action maker changes the staging, or the angle/script changes the claim. I never fake the result without saying so.
WHAT GOES WRONG MOST:
- bot walks into something, is late, faces wrong way: code (positions), agent looking
- chance event fails: code
- world not restored, leftovers from the last take: code by block check, agent looking
- subject outside the recorded area: seen only at render: agent looking
WHEN SOMETHING BEFORE ME CHANGES: camera or script wording: I keep all, unless a new angle leaves the loaded area. Action, build or cast: I re-record those scenes.
I COST: moderate model work (retries); no paid service; 1 to 5 minutes per take. Heavy.
```

## the rendered shots
```
I MAKE: one silent-or-game-sound video clip per shot, 1080x1920, fixed frame rate (60), rendered frame by frame.
I NEED BEFORE I START:
- the take and its event ticks: MUST HAVE
- per shot: camera points (x, y, z, yaw, pitch, field of view) at ticks, start tick, length in the video to 0.1 s, speed (slow motion, time-lapse): MUST HAVE
- which shot shows which words: BETTER WITH
- what to hide (names, hand, buttons): MUST HAVE, I assume all hidden
- where captions and labels will sit, to keep the subject clear: BETTER WITH
I CAN START WITH LESS IF: no final lengths: I render each shot 1 s long at both ends for the cut to trim. A shot that must be much longer or slower is rendered again.
I WOULD ASK THE USER: nothing. Shader look: assume the plain game look.
WHAT I HAND ON MUST HOLD: clip file, shot id, take and tick range, real length, frame rate, which clip frame each event falls on, and, if labels follow things, the subject's position on screen over time.
PER ITEM: yes: one clip per shot (12 to 25); they share takes, export settings and the one game, so they run one after another.
IF MY ORDER CANNOT BE FILLED: "from there the camera is inside a wall / the subject is hidden / that area was not recorded". Camera maker moves the path; if the area or the action is missing, the take is recorded again.
WHAT GOES WRONG MOST:
- subject off the narrow tall frame or blocked: agent looking (test stills first, cheap)
- camera clips through blocks or jerks: code partly, agent looking
- missing chunks, far mobs not drawn: agent looking
- particles differ between renders: agent looking
- wrong size or length: code
WHEN SOMETHING BEFORE ME CHANGES: a changed camera or length: only that shot. A new take: all shots from it. Voice timing shifts: trim in the cut if my spare covers it.
I COST: little model work for rendering, more for looking at stills; no paid service; roughly 0.5 to 2 minutes per shot, 15 to 45 minutes in all, longer with shaders or crowds. Heavy.
```

## the word times
```
I MAKE: a list, one row per spoken word: word, start, end, speaker, in seconds to 0.01 from the start of the voice file.
I NEED BEFORE I START:
- the finished voice audio file(s): MUST HAVE
- the exact script text that was spoken, in order: MUST HAVE (for correct spelling; I align to it, I do not guess)
- any pauses the cut will add or remove: BETTER WITH
I CAN START WITH LESS IF: only the script: I estimate from 200 words a minute, good to about 0.5 s per line, enough for planning shot lengths, not for captions. All times are redone once the voice exists.
I WOULD ASK THE USER: nothing.
WHAT I HAND ON MUST HOLD: the rows; which voice file (name and length) they belong to; sentence breaks; a flag on words that are unsure; numbers as written for captions ("1,000") beside as spoken ("one thousand").
PER ITEM: no (one per voice file; character lines each need their own file or a speaker mark)
IF MY ORDER CANNOT BE FILLED: "the audio does not match the script at word N": the voice is made again, or the script text is corrected to what was said.
WHAT GOES WRONG MOST:
- words drift or merge at speed: code (gaps, impossible lengths)
- numbers and game names misheard: code comparing with the script
- voice mispronounces a name: transcript may hint; only the user can truly judge sound
- times are for the raw voice file, not the finished timeline: code, if the offset is recorded
WHEN SOMETHING BEFORE ME CHANGES: new voice or new words: redo (cheap; whole file or changed line). Only the cut moved a line: shift the numbers, no redo.
I COST: almost no model work; free if local speech-to-text, or nothing extra if the voice service returns times (not all voices do); under 2 minutes. Local listening is a heavy job, so not while filming.
```

## the final video (the export)
```
I MAKE: one MP4 file, H.264 with AAC sound, 1080x1920, 30 or 60 fps, 30 to 60 s; a cover image; a small copy under 30 MiB if the file is larger.
I NEED BEFORE I START:
- the cut as a timeline: clips with in and out in seconds, order: MUST HAVE
- voice file and its place: MUST HAVE
- captions, labels, counters with times and screen positions: MUST HAVE
- music and effects with start times and volumes: MUST HAVE, unless the video is to go without
- which frame is the cover: BETTER WITH (assume the first)
- check results on picture and facts: BETTER WITH
I CAN START WITH LESS IF: clips and voice only: I export a rough draft for the checks. Captions and sound are added and I export again; nothing is lost.
I WOULD ASK THE USER: "Is this one good?" after he watches it, and whether it sounds right; only he can hear. Assume not approved: nothing is posted.
WHAT I HAND ON MUST HOLD: the file, the cover, length, loudness and peak figures, the timeline it came from, so one thing can be changed and exported again.
PER ITEM: no
IF MY ORDER CANNOT BE FILLED: "a clip is missing / shorter than its slot / the total is over 60 s". The cut maker fixes the timeline; the shot renderer or script maker if footage or words must change.
WHAT GOES WRONG MOST:
- gap, black or frozen frame, audio late: code
- music covering the voice, clipping: code by levels; final judgement only the user
- captions over the subject or under the Shorts buttons: agent looking
- picture not matching the words: agent looking
- the loop jumps (last to first frame or sound): agent looking; feel of it only the user
WHEN SOMETHING BEFORE ME CHANGES: keep the timeline; swap the changed piece and export again. A new voice changes word times, so captions and shot lengths move too.
I COST: little model work; no paid service; 1 to 5 minutes; moderately heavy on the PC.
```

---
# File 5

## the narrator's voice
```
I MAKE: sound clips, one per sentence or shot line, one voice throughout, about 200 words a minute, clean, no music in it. With each: its real length in seconds. Character lines are separate clips, one voice per character.
I NEED BEFORE I START:
- final script text, split into lines, each with a line number and speaker: MUST HAVE
- which voice service and voice, language and accent: MUST HAVE
- the user's yes if the voice costs money: MUST HAVE
- how to say odd words, numbers, mob and item names: BETTER WITH
- words to stress, where to pause (seconds, e.g. 0.3 before the answer): BETTER WITH
- a time limit for the whole (e.g. 45 s): BETTER WITH
I CAN START WITH LESS IF: a draft script or a free robot voice gives rough lengths. Every changed line is re-made, and shot lengths move with it.
I WOULD ASK THE USER:
- "Which voice?" (listening to three samples saves redoing all.) Else: the same voice as last time, or one lively English one.
- "Paid voice all right for this Short?" Else: none is bought; free voice as placeholder.
- "Should characters speak?" Else: narrator only.
WHAT I HAND ON MUST HOLD: audio file per line, line number, exact length to 0.05 s, the text as really spoken, speaker, loudness.
PER ITEM: yes, one per line; they share voice, speed, loudness and tone. Changing voice remakes all.
IF MY ORDER CANNOT BE FILLED: "the voice cannot say this word" or "this text runs 70 s, limit is 60": the script writer cuts or respells. No key or no credit: the user decides. I will not copy a real person's voice.
WHAT GOES WRONG MOST:
- names and numbers misread: agent with speech-to-text (partly), user
- too slow or too long: code
- clipped ends, uneven loudness: code
- flat or wrong tone, hook without energy: only the user (I cannot promise it sounds good)
WHEN SOMETHING BEFORE ME CHANGES: keep every line whose text, voice and speed are unchanged; remake only edited ones.
I COST: little model work; a paid service (about 1,000 characters) or free and local; 1 to 3 minutes; light.
```

## the music
```
I MAKE: one sound clip (a track, or a chosen part of one) as long as the video, with its beat times, volume level and where it dips, changes or stops.
I NEED BEFORE I START:
- length of the video in seconds (within 2 s): MUST HAVE
- kind of video and mood (test, story, horror), one line: MUST HAVE
- a library of tracks we may use, with proof of the licence: MUST HAVE (I cannot compose or hear)
- second of the turn and of the answer: BETTER WITH
- voice clips, to set level under them: BETTER WITH
I CAN START WITH LESS IF: mood and "about 45 s" only; I redo the fit, the turn and the dips once the cut is fixed.
I WOULD ASK THE USER:
- "Do you have music you like, or own?" Saves guessing taste. Else: a calm track from the free library.
- "Music at all?" Else: yes, quiet.
- "May I download a track?" Else: only what is already on the PC.
WHAT I HAND ON MUST HOLD: file, start offset, beat times in seconds, volume (dB below voice), dips and stops with times, the loop point, credit line if the licence asks one.
PER ITEM: no: one track per video. A series can share a small set.
IF MY ORDER CANNOT BE FILLED: "no allowed track of this mood": the director takes another mood or no music; the user approves a download. I never use the game's copyrighted records or chart songs.
WHAT GOES WRONG MOST:
- too loud over the voice: code
- loop seam clicks or jumps: code, agent partly
- copyright claim: rights check, then the platform
- mood wrong: only the user
WHEN SOMETHING BEFORE ME CHANGES: keep the track if mood holds; refit start, turn and end for a new length.
I COST: tiny model work; free if the library exists; under 2 minutes; light.
```

## the sound effects and game sounds
```
I MAKE: a list of sound events (time, sound name, volume) plus the sound files, or one mixed effects track. Game sounds (steps, clucks, blasts) and 1 or 2 added effects on the turn.
I NEED BEFORE I START:
- the cut's timing: shot order, in and out, speed changes: MUST HAVE
- what happens in each shot, with times to 0.1 s (who steps, hits, explodes, where): MUST HAVE
- the camera's distance to each event in blocks: BETTER WITH
- whether the recorded takes render any game sound: MUST HAVE to know. I assume the rendered picture may be silent or wrong-speed, so I rebuild from the action log
- game sound files of the version used, from the user's own install: MUST HAVE
- licensed added effects: BETTER WITH
- voice word times, to avoid covering key words: BETTER WITH
I CAN START WITH LESS IF: only the action plan; I place sounds roughly and re-time all after the cut.
I WOULD ASK THE USER:
- "Game sounds loud and busy, or soft under the voice?" Else: soft.
- "Any signature effect of your channel?" Else: a plain whoosh or hit.
WHAT I HAND ON MUST HOLD: per sound: time in the video (0.05 s), file, length, volume, which shot it belongs to (so it moves with it).
PER ITEM: yes, one per shot; shared: overall loudness, the sound set, the limit on how many at once (1,000 chickens must become a handful of clucks, not 1,000).
IF MY ORDER CANNOT BE FILLED: "no sound for this" (a changed rule or new machine): I offer a stand-in; the director accepts. No event times: the action maker must log them.
WHAT GOES WRONG MOST:
- sound early or late against the picture: agent with frames against times, user
- crowd noise drowning the voice: code
- missing sound on a visible event: agent looking
- cheap or annoying: only the user
WHEN SOMETHING BEFORE ME CHANGES: recut: keep choices, move times by shot. New take: redo that shot's list.
I COST: moderate model work; no paid service; 3 to 10 minutes; light.
```

## the cut
```
I MAKE: the timed video: a list saying which part of which rendered clip plays from second to second, with speed, transitions (mostly hard cuts), sound tracks laid in, and a joined picture file.
I NEED BEFORE I START:
- shot list: shot number, script line it shows, wanted content: MUST HAVE
- rendered shots, 9:16, same size and frame rate, each with 0.5 s spare at both ends: MUST HAVE
- voice clips with lengths, and word times: MUST HAVE
- in each clip, the second where the key event happens: BETTER WITH (else found by looking)
- the check of the shots (good or bad): BETTER WITH
- music beats: BETTER WITH
- which shot closes the loop into the first: MUST HAVE
I CAN START WITH LESS IF: voice plus still pictures or placeholders gives a timing draft; this is worth doing before filming, as it tells camera and action how long each shot must be. Then clips are swapped in and trimmed.
I WOULD ASK THE USER:
- "Faster or calmer?" Else: a new shot every 1.3 to 4 s.
- "Show me a draft first?" Else: yes, once.
WHAT I HAND ON MUST HOLD: timeline with each shot's start and end (0.05 s), source clip and in-point, speed, voice line positions, total length, first and last frame.
PER ITEM: no: one timeline. Looking through clips can be split per shot.
IF MY ORDER CANNOT BE FILLED: "clip 7 is 1.0 s, line needs 2.3 s" or "event not visible": camera re-renders from the replay; if the action or build is wrong, the action or build maker redoes and re-records; or the script line is shortened.
WHAT GOES WRONG MOST:
- picture not showing what is said: agent looking
- shots too long, gaps, over 60 s: code
- black or repeated frames: code
- loop jump: agent, user
- dull rhythm or weak opening: only the user
WHEN SOMETHING BEFORE ME CHANGES: new clip of equal length: swap. New voice line: retime from there on. New script: re-lay the changed part.
I COST: moderate model work, more if looking at many frames; no paid service; 5 to 15 minutes; joining is medium-heavy on the PC.
```

## the captions
```
I MAKE: a change of the video: words shown one by one (or two), as a timed list and a style (font, size, colour, place), then drawn on.
I NEED BEFORE I START:
- word times, start and end to 0.05 s, from the real voice clips: MUST HAVE
- the script text for correct spelling: MUST HAVE
- the voice line positions in the timeline: MUST HAVE
- areas to leave free per shot (the subject, labels, the platform's buttons at bottom and right): BETTER WITH
- words to highlight: BETTER WITH
- the channel's caption style: BETTER WITH
I CAN START WITH LESS IF: the script and line lengths only: I guess word times, then replace them all with measured ones.
I WOULD ASK THE USER:
- "A caption style you like?" (a picture is enough). Else: big white, black edge, middle-low, one word at a time.
- "Which language?" Else: that of the voice.
WHAT I HAND ON MUST HOLD: word, start, end, position box in pixels, style; kept as a separate list so it can be changed without refilming.
PER ITEM: no (one pass by code over all words); style is shared.
IF MY ORDER CANNOT BE FILLED: "no times for this word" (voice misspoke or skipped): voice is remade or word times redone.
WHAT GOES WRONG MOST:
- out of step with the voice: code, agent
- speech-to-text spelling of game names: code against script
- covering the thing shown or hidden by app buttons: agent looking
- hard to read on snow or sky: agent looking
- style taste: only the user
WHEN SOMETHING BEFORE ME CHANGES: recut: shift times by line. New voice line: redo its words. Style kept.
I COST: very little model work; free; 1 to 3 minutes; drawing is light to medium.
```

## the labels, arrows, counters
```
I MAKE: a change of the video: overlays, one per item: a label (text), an arrow, a counter (start, end, how it climbs).
I NEED BEFORE I START:
- which moments need one and what it says, from shot list or director: MUST HAVE
- the finished timeline: MUST HAVE
- for arrows or labels on a moving thing: its place on screen per frame in pixels. Either world coordinates of the target plus the camera path and field of view (so code projects it), or I track by looking: MUST HAVE one
- true numbers for counters, with times (from the game run, e.g. how many are alive at second 12): MUST HAVE; never invented
- caption area: BETTER WITH
- style: BETTER WITH
I CAN START WITH LESS IF: moments and texts only, placed by eye on stills; arrows redone after the final camera. On moving shots, a fixed corner label or counter is safe, an arrow is not.
I WOULD ASK THE USER:
- "Counters and arrows, or a clean picture?" Else: only where the point is hard to see, at most a few.
WHAT I HAND ON MUST HOLD: type, text, start and end (0.05 s), position or path in pixels, size, the number's source.
PER ITEM: yes, one per overlay; shared: style, safe areas.
IF MY ORDER CANNOT BE FILLED: "target is hidden or off screen": camera maker re-renders. "No real count": action or trial maker must log it from the game, or the script drops the number.
WHAT GOES WRONG MOST:
- arrow points at nothing or drifts: agent looking at frames
- counter disagrees with what is seen or said: code against the log, agent
- overlaps captions: code
- clutter, ugliness: only the user
WHEN SOMETHING BEFORE ME CHANGES: texts and style keep; any new camera, take or cut means positions and times are redone.
I COST: low for fixed ones; high for tracking by looking; no paid service; 2 to 15 minutes; light.
```

---
# File 6

## The trial in the game
```
I MAKE: one verdict per claim (holds / fails / holds only if... / cannot be tried), as a short list: game version, set-up used, number of tries and how many succeeded, measured values (seconds, blocks, counts, lag), 1-3 still pictures.
I NEED BEFORE I START:
- Each claim as one testable sentence with what counts as "yes" (MUST)
- Game version and mods, the same as for filming (MUST)
- Numbers: how many, how far, how long, which difficulty and rules (MUST)
- The running game with its command mod (MUST)
- A spare flat test world (BETTER)
I CAN START WITH LESS IF: I have only the question ("1,000 chickens in one block"). I choose the numbers and test in a rough box. If the real set differs in size, floor, light, rules or version, I try again.
I WOULD ASK THE USER:
- Which version? Saves a repeated test; I assume the newest the mods support.
- May the video use mods or changed rules? If none: plain rules, and any change is said aloud in the video.
- If it fails, show the true answer or pick another idea? I assume the true answer.
WHAT I HAND ON MUST HOLD: verdict, exact commands and settings, chance rate, how long it takes in game seconds, what it looks like, lag or crash, limits of the claim ("only in this version").
PER ITEM: yes, one trial per claim; they share the version and test world.
IF MY ORDER CANNOT BE FILLED: I say "false", "too rare" or "the PC cannot run it", with numbers. The angle and script change the claim or number. The builds maker changes the set-up.
WHAT GOES WRONG MOST:
- One lucky try taken as the rule (code: require several runs)
- Test differs from the filmed set (code compares settings)
- Command reports success but nothing happened (code counts; an agent looks)
- "Fact" true only in another version (agent)
- Result is true but dull to see (agent or user)
WHEN SOMETHING BEFORE ME CHANGES: new wording keeps the verdict. New number, rule, version or mod means a new trial.
I COST: little to medium model work; no paid service; 2-20 minutes per claim; heavy, the game is open.
```

## The check of the set and builds
```
I MAKE: pass or a fault list, one line each: what, where (x y z), expected against found, how bad (blocks filming / visible / small), with still pictures.
I NEED BEFORE I START:
- The finished set and builds loaded in the game (MUST)
- What was ordered: plan files, size in blocks, coordinates, light, time, weather (MUST)
- The list of things the video will show or say, with counts (MUST)
- Roughly which sides and distances the camera will use (BETTER)
I CAN START WITH LESS IF: only the order exists with no camera plan. I look from four sides, above and eye height; later camera paths may show places I did not check.
I WOULD ASK THE USER:
- Want to see the stills before filming? Saves refilming; I assume no and go on.
WHAT I HAND ON MUST HOLD: verdict, fault list, checked area (box of coordinates), good viewing points, things that must not be in frame (world edge, hidden machinery).
PER ITEM: yes, one per place or build; they share the world and version.
IF MY ORDER CANNOT BE FILLED: "cannot check" (game will not load, no plan to compare with). If the build is impossible as ordered, the builds maker or script changes it.
WHAT GOES WRONG MOST (in the sets):
- Wrong or missing blocks against the plan (code)
- Floating parts, dark corners, stray mobs, world edge (agent looking; mobs and light partly code)
- Water, sand or redstone behaving after placing (code plus a second look later)
- Looks ugly or unlike the thing named (agent; taste only the user)
WHEN SOMETHING BEFORE ME CHANGES: I recheck only changed boxes; light, time or version changes need all pictures again.
I COST: medium model work (pictures); no paid service; 3-10 minutes; heavy, the game is open.
```

## The check of the shots
```
I MAKE: a verdict per shot (keep / re-render with new camera / act again / rebuild), with the fault, the time in seconds and a frame.
I NEED BEFORE I START:
- Each rendered shot, 9:16, final resolution (MUST)
- Shot list: what each shot must show, the script words, wanted length (MUST)
- Word times from the voice, to check the moment of the event (BETTER)
- Camera and action data: positions per tick (BETTER)
I CAN START WITH LESS IF: only low-resolution previews or stills from the camera points. I catch framing and blocked views; motion, flicker and fine faults need checking again on the final render.
I WOULD ASK THE USER: nothing. I flag doubtful cases for him only if two retries fail.
WHAT I HAND ON MUST HOLD: shot number, verdict, usable start and end (seconds), where the main thing sits in frame (for labels and captions), who must fix it.
PER ITEM: yes, one per shot; they share the shot list and the look. A last pass compares neighbours (same light, no jump).
IF MY ORDER CANNOT BE FILLED: "cannot be shown": the director changes the shot list or the script line.
WHAT GOES WRONG MOST:
- Camera inside a block or view blocked (agent; code with positions)
- Subject off-centre or too small for a phone (agent)
- Event happens before or after the shot (code with times, agent)
- Name tags, buttons, hand, missing chunks, black frames (agent; black frames by code)
- Camera barely moves or jerks (code and agent; feel of motion best judged by the user)
- Characters look lifeless or slide (agent weakly; user)
I see sampled frames, not true motion: a one-frame glitch can slip past.
WHEN SOMETHING BEFORE ME CHANGES: verdicts stay for untouched shots; a new script line or length means rechecking match and timing only.
I COST: medium to high model work (many frames); no paid service; 3-10 minutes; light on the PC.
```

## The check of the finished video
```
I MAKE: pass or fail with a fault list: time (seconds), what, which maker must mend it.
I NEED BEFORE I START:
- The exported video file (MUST)
- Final script, shot list, trial verdicts (MUST)
- Word times, caption file, separate sound tracks or a mix log (BETTER)
- Title, description, cover frame (MUST for the packaging)
I CAN START WITH LESS IF: a rough cut without music or effects. I judge order, pace and match; sound, captions and the loop are checked again on the final.
I WOULD ASK THE USER:
- Watch and listen before it counts as done? Only he can hear it; I assume yes, and nothing is posted without him.
- What matters most to him? I assume hook, clarity, truth.
WHAT I HAND ON MUST HOLD: verdict, faults with owners, what was measured (length, loudness, caption sync), what I could not judge (voice tone, music taste).
PER ITEM: no, one per video (again after each mend).
IF MY ORDER CANNOT BE FILLED: "cannot pass": the director decides whether to mend, change the script, or drop it.
WHAT GOES WRONG MOST:
- Weak first 2 seconds, answer too early or never (agent)
- Picture does not show what is said (agent)
- Captions late, misspelt, over the subject or under phone buttons (code, agent)
- Music drowns voice, clipping, silence gaps (code by levels; how it sounds only the user)
- Voice misreads game words (speech-to-text partly; user)
- Loop seam visible or audible (code compares frames; user)
- Claim not matching the trial (agent)
- Boring (only the user)
WHEN SOMETHING BEFORE ME CHANGES: any new export gets code checks in full; I re-look only at changed seconds plus the start and loop.
I COST: low to medium model work; no paid service; 2-5 minutes; speech-to-text is a heavy step.
```

## The rights
```
I MAKE: a list of every outside thing used (mod, resource or shader pack, skin, build, map, music, sound, font, voice) with source, maker, licence, what it demands; a verdict (use / use with credit / do not use); credit lines and any disclosure for the description.
I NEED BEFORE I START:
- Name and source of each outside thing (MUST)
- Where the video goes and whether it earns or advertises (MUST)
- Names or real people or brands shown or said (MUST)
- The licence text or page (BETTER; without it the thing counts as not cleared)
I CAN START WITH LESS IF: only the planned kinds of things. I give rules up front (own builds, default or own skins, cleared music); each real item is checked later, and a refused one must be swapped, maybe after filming.
I WOULD ASK THE USER:
- Monetised, an ad for a business, or personal? Decides which licences pass; I assume it earns.
- Do you own or have permission for any supplied skin, build or music? If no answer, I do not use it.
- Is it made for children? Affects platform settings; he must declare it.
WHAT I HAND ON MUST HOLD: item list, verdicts, exact credit text, banned items, platform notes (game maker's usage rules, "not official" wording, AI voice disclosure where required).
PER ITEM: yes, one per outside thing; they share the use (platform, money). A library of cleared items is reused.
IF MY ORDER CANNOT BE FILLED: "not cleared": the maker who chose the item swaps it; the director if the idea itself depends on it.
WHAT GOES WRONG MOST:
- Build or skin by another taken as free (code flags unlisted items; agent reads licence)
- Music that triggers a claim (only shows after upload; user)
- Credit forgotten (code)
- Real person's skin or name, brand (agent)
- Outdated rules; I am not a lawyer and without web access cannot verify current terms
WHEN SOMETHING BEFORE ME CHANGES: cleared items stay; recheck new items, or all if the use becomes commercial or an ad.
I COST: little model work; no paid service; a few minutes; light.
```

---
# File 7

## The filming studio
```
I MAKE: one fixed, tried set-up plus a one-page sheet: exact game version, loader, mod list with versions, texture/shader look, window and export settings (1080x1920, fps, view angle), how a program gets in (commands, plan files, stills, bots, replay, export), where files land, a saved clean starting world.
I NEED BEFORE I START:
- the laptop's specs, free disk space and a disk limit in GB: MUST HAVE
- the user's yes to each download, and a legitimately owned game account: MUST HAVE
- the kinds of video wanted and the biggest scenes expected (mob counts, players on screen): BETTER WITH
- the look wanted (plain or shaders), as a reference picture: BETTER WITH
I CAN START WITH LESS IF: I know only "tall Short, plain look". A later need (a particular mob, a shader, a new mod) may force another game version; then saved builds, plans and replays may not carry over.
I WOULD ASK THE USER:
- "Do you own Java Edition, and may I use it here?" Without it nothing starts. No assumption.
- "Plain game look or prettier light?" Saves a second setup. Assume plain.
- "How much disk?" Assume 3 GB including recordings, until he says.
WHAT I HAND ON MUST HOLD: versions, what a program can drive and what still needs a click, render seconds per second of video (measured), how to reset the world, what must stay open.
PER ITEM: no; once, shared by every video.
IF MY ORDER CANNOT BE FILLED: I name the missing ability and the failed try. The angle changes the idea, or the user approves another version or mod.
WHAT GOES WRONG MOST: mods that do not load together (code); export needing a mouse click (agent that can look); game updates itself (code); look dull or name tags and hand visible (agent that can look); laptop stalls (code).
WHEN SOMETHING BEFORE ME CHANGES: keep the sheet; after any version or mod change repeat the whole trial.
I COST: heavy first time: hours of model work, hundreds of MB to a few GB downloaded, no paid service beyond the game; heavy on the PC. Later near zero.
```

## The list of what can be filmed
```
I MAKE: a table kept across videos. One row per ability: what was tried, the number reached, frames per second while acting and seconds per rendered frame, verdict (yes / with a trick / no), a still or clip as proof, studio version.
I NEED BEFORE I START:
- the working studio: MUST HAVE
- the questions to try, each with a number ("1,000 chickens in one block, moving, 20 s"): MUST HAVE
- commands or plans to set up the trial: BETTER WITH
- how big and long the shot must look: BETTER WITH
I CAN START WITH LESS IF: I have only the studio: I try a basic set (mob counts 100/300/1,000, a bot walking, jumping, building, attacking, a 60 s recording). Untried rows are marked "unknown", never "yes".
I WOULD ASK THE USER:
- "If only 300 run smoothly, may the video say 300?" Saves a dead idea. Assume we say the true number.
- "May the laptop be busy for N minutes now?" Assume only when he agrees.
WHAT I HAND ON MUST HOLD: the limit, the conditions it was measured in, the trick used (slowed clock, frozen mobs) and whether it changes the truth of the claim, unreliable or chance behaviour.
PER ITEM: yes: one trial per ability; all share the studio and the one PC.
IF MY ORDER CANNOT BE FILLED: "no: crashed at N / bot cannot do X / differs every time". The angle or script lowers the number or changes the act; the facts check whether the claim still holds.
WHAT GOES WRONG MOST: a row assumed, not tried (code: no proof attached); tried empty but failing inside the real set (agent that can look); recording file or replay behaves differently from live, such as mobs jittering (agent that can look); stale after an update (code).
WHEN SOMETHING BEFORE ME CHANGES: new video: keep all rows, add only new ones. New studio version or laptop: rows become "to re-try".
I COST: little model work, no paid service; 2 to 15 minutes per trial; heavy on the PC.
```

## The house rules
```
I MAKE: one page of short numbered rules, each with its source (the user's words and date, or a measured limit) and a way to check it.
I NEED BEFORE I START:
- the user's taste and hard limits, in his words: MUST HAVE
- the platform's format and ad rules: MUST HAVE
- limits from the studio and the can-film list: BETTER WITH
- his comments on finished videos: BETTER WITH
I CAN START WITH LESS IF: I have only the brief: 9:16, 30 to 60 s, about 200 words a minute, no human playing. Defaults are marked "assumed". A later change of frame rate or free areas means re-rendering or moving captions.
I WOULD ASK THE USER:
- "What may be staged (scripted characters, altered rules, slowed clock), and must the video say so?" Assume staging is fine, game behaviour is never faked without saying "with commands" or "with a mod".
- "Words or themes to avoid?" Assume child-safe, no gore talk, no politics.
- "Which voice and language?" Assume one English narrator.
- "A Short you like?" Saves several corrections. Assume none.
WHAT I HAND ON MUST HOLD: frame rate (assume 60), size, caption and platform-button free areas in pixels, spare seconds on each clip (assume 0.5 before and after), loudness target (assume -14 LUFS, peak -1 dB), what may be faked and its wording, banned words, who is asked before spending or downloading.
PER ITEM: no; one page shared by all videos and makers.
IF MY ORDER CANNOT BE FILLED: two rules clash, or a rule blocks the idea: I quote both and the user decides.
WHAT GOES WRONG MOST: page grows too long to be read (code: length); a one-time wish turned into a rule (only the user); vague rules such as "make it lively" (agent); a maker ignores it (code for numbers, agent for the rest).
WHEN SOMETHING BEFORE ME CHANGES: keep the rest, edit the one rule, and name which finished parts now break it. Accepted videos are not touched.
I COST: tiny model work, no paid service, a minute; not heavy.
```

## The stage map and recording plan
```
I MAKE: one sheet (data file plus a top-view drawing): origin and names; block coordinates of builds and marks (x y z, facing); each character's start and path; camera zones and keep-clear areas; acted scenes with length in seconds and game time/weather; table "shot number -> scene, seconds from-to, camera zone"; where the recording player stands.
I NEED BEFORE I START:
- shot list with what must be visible and rough seconds per shot: MUST HAVE
- size of each build or set-up in blocks, and the place (flat test world or real ground height): MUST HAVE
- the cast with count and size, the action in order: MUST HAVE
- can-film limits (entity distance, bot moves, crowd size): MUST HAVE
- the script's timing: BETTER WITH
I CAN START WITH LESS IF: I have shot list and build sizes only: I reserve boxes. A build that grows past its box moves marks and camera paths.
I WOULD ASK THE USER: nothing normally; he should not read coordinates. At most "open field or night cave?" if the set maker has not fixed it; assume open field, noon.
WHAT I HAND ON MUST HOLD: unique names used by all, exact coordinates, trigger order and times in seconds (or ticks), the reset for each scene, the recorder's position close enough that everything filmed gets saved.
PER ITEM: no: one sheet per video; the scene and shot rows are items sharing its coordinates.
IF MY ORDER CANNOT BE FILLED: "shot 7 needs a view from inside the pile" or "these two builds are outside what one recording saves". Shot list merges or changes the shot, or the builder shrinks or moves the build, or the scene is split.
WHAT GOES WRONG MOST: overlaps and wrong ground height (code); recorder too far or visible in shot (agent that can look); camera zone inside a wall (code, then still); action too long or short for its shots (code).
WHEN SOMETHING BEFORE ME CHANGES: new words with same shots: change times only. New shot: add a row; re-act only if its thing is not in an existing recording. Bigger build or new ground: redo the coordinates.
I COST: moderate model work, 3 to 10 minutes, a short visit to the world to read heights; light.
```

## The cold read of the script
```
I MAKE: a short list of findings, each: the line, the fault, why a first-time viewer stumbles, must fix / could fix; then pass or send back.
I NEED BEFORE I START:
- the script as numbered lines, with character lines marked: MUST HAVE
- house rules: MUST HAVE
- the checked facts (with what was tried in game): BETTER WITH
- the idea's one line, given to me only after my first read: BETTER WITH
- NOT the angle's explanations or the writer's chat: I must not know them
I CAN START WITH LESS IF: I have only the script text. Fact and promise-matching checks are then repeated later.
I WOULD ASK THE USER: nothing by default. If two versions pass: "which opening?" Assume the clearer one.
WHAT I HAND ON MUST HOLD: what I think the video promises after line 1, what I think the answer is, word count and estimated seconds, lines with nothing to show, unexplained jumps, hard words, whether the end runs back into the start.
PER ITEM: no: one per script version; a new reader, or at least a fresh one, after a big rewrite.
IF MY ORDER CANNOT BE FILLED: "the answer does not follow from the question" or "the hook gives it away". The writer rewrites; if it happens twice, the angle changes.
WHAT GOES WRONG MOST: I approve because it reads smoothly while the logic has a hole (only the user finds it in the end); I rewrite to my taste (agent); endless rounds (code: cap at two, then show the user); I cannot judge how it sounds aloud or whether it is truly funny (only the user).
WHEN SOMETHING BEFORE ME CHANGES: a few words changed: recheck those lines and the loop. New answer, hook or order: read all again, cold.
I COST: small model work, no paid service, 1 to 2 minutes; not heavy.
```

## The draft
```
I MAKE: one rough tall video: the real narrator audio, one still per shot held for that shot's time, plain captions, shot number in a corner; plus a list of shot, in-time, out-time, still file.
I NEED BEFORE I START:
- approved script and its real voice file: MUST HAVE
- word times (to 0.05 s): MUST HAVE
- shot list tied to words: MUST HAVE
- set and builds in place in the world, cast placed: MUST HAVE
- stage map: a camera position, angle and view width per shot: MUST HAVE
- house rules (free areas): BETTER WITH
I CAN START WITH LESS IF: builds are unfinished: flat placeholder blocks, marked. Or no paid voice yet: a silent timed track, but every time must then be redone.
I WOULD ASK THE USER:
- "Watch this: right story, right look?" It saves acting and rendering the wrong video. If he gives none, I continue after an agent's look and say so.
- "Voice speed and tone right?" Saves redoing all times. Assume yes.
WHAT I HAND ON MUST HOLD: the real length, each shot's seconds, the stills with their camera coordinates for reuse, and marked shots where a still cannot show the point (explosions, movement).
PER ITEM: yes: one still per shot; all share the world, map and voice.
IF MY ORDER CANNOT BE FILLED: "shot 9's thing is not visible from any angle" or "voice is 68 s". Shot list or map changes, or the script is cut and voiced again.
WHAT GOES WRONG MOST: still shows the wrong thing or too small on a phone (agent that can look); times drift (code); name tags or buttons visible (agent); a still hides that movement is dull or impossible (only seen at takes); how the voice sounds (only the user).
WHEN SOMETHING BEFORE ME CHANGES: new word: re-voice, re-time, keep stills. New shot: one new still. New build or light: retake the stills that show it.
I COST: little model work; voice by paid service, needs the user's yes; 5 to 15 minutes; game must be open, moderately heavy.
```

## The check of the takes
```
I MAKE: a verdict per acted scene (good / act again / change the order), with the failed points, times in the recording, and a few stills or a fixed-view preview clip as proof.
I NEED BEFORE I START:
- the replay file and its scene name: MUST HAVE
- the order as checkable points: who, what, where (coordinates), when (seconds), end state ("at 8 s at least 900 chickens alive inside this box"): MUST HAVE
- a log taken during acting (positions, counts, deaths, command errors): MUST HAVE, since a replay is hard to question by program
- stage map and can-film list: BETTER WITH
I CAN START WITH LESS IF: no log: I judge only from stills at chosen moments, and may miss short faults found later at rendering.
I WOULD ASK THE USER: "It happened differently but looks better (or funnier): keep it?" Saves another take. Assume keep only if every spoken claim stays true.
WHAT I HAND ON MUST HOLD: usable seconds with spare, the exact moment of each key event (for camera, cut and sound effects), surprises, things that must be kept out of view.
PER ITEM: yes: one per scene; they share the map and the order's form. Chance scenes may need several takes compared.
IF MY ORDER CANNOT BE FILLED: after three failed takes: "cannot be acted as ordered", with what happened instead. The action maker changes the method; if the game itself will not do it, facts, script and shot list change.
WHAT GOES WRONG MOST: bot stuck or late (code from log); mobs spread, die or drown (code); event off the recorder's range so not saved (agent that can look at a preview); wrong time of day or leftover items from the last take (code, agent); action correct but unreadable or boring (agent, finally only the user).
WHEN SOMETHING BEFORE ME CHANGES: camera or words change: verdicts stand. Order, build or set change: check the new take. Times moved: recheck that events still fit.
I COST: small to moderate model work, no paid service, 2 to 5 minutes per scene; needs the game for previews, one job at a time.
```
