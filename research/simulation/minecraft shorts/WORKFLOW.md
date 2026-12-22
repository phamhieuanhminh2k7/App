# A Minecraft Short filmed inside the game, nobody playing: the workflow, by simulation

Made on paper on 2026-12-22 with the skill `workflow-builder`. Nothing was made and nothing was run. The cards behind it are in
`cards.md` (7 subagents: 6 in the first round, 1 in the second). In all: **59 components, 13 agents (12 for each video, 1 only
once), 197 connections, 3 gates.** Times, limits and the behaviour of mods are what the cards say: guesses, not measured.

## 1. The finished video
Tall, 30 to 60 seconds. One question or promise in the first two seconds, answered near the end, and an end that runs back into the start.
From the bottom up:
1. **The world**: a place, a build or a test set-up in it, in the game's own look.
2. **What happens in it**: characters (players with skins, mobs with one fixed face), a crowd, a blast, a machine, on a clock.
3. **The camera**: moving in most shots, narrow view, no name tags or buttons. 12 to 25 shots, a new one every 1.3 to 4 seconds. The
   picture shows the very thing being said.
4. **One narrator**, about 200 words a minute, 100 to 200 words.
5. **Text**: captions word by word; sometimes a counter, an arrow, a label.
6. **Sound**: the game's own sounds, one or two effects on the turn, quiet music.
7. **Around it**: title, description, a first frame that works as the cover.

What makes this kind different from the others: **the picture comes from a world that answers back.** The game can say no (the claim is
false), and the laptop can say no (too many chickens). And what is recorded is the event, not the picture: the camera can be redone
without acting again, the acting and the build cannot.

## 2. Components
"In the app" was filled in last, against the list at the end of the skill.

| Component | What it is | Made by | In the app |
|---|---|---|---|
| The idea | one line, or only a subject, or nothing (text) | the user | exists |
| The user's own things | a skin, a world, a build, music (often nothing) (files) | the user | missing |
| The user's permissions | yes to downloads and paid voice; the hours the laptop is free (text) | the user | missing |
| The user's taste | his wishes and limits in his own words, a Short he likes (text) | the user | exists |
| The filming studio | one tried set-up: game version, mods, look, render settings, the ways in for a program, a clean world (running program + sheet) | The studio maker | missing |
| The can-film list | what this studio on this laptop can do, each row tried, with its limit; grows with every video (table, kept) | The studio maker, The fact finder | missing |
| The house rules | one page: truth rule, free areas of the picture, frame rate, spare seconds, loudness, caption style, voice (text, kept) | The studio maker, The director | missing |
| The cleared library | skins, builds, music and effects we may use, each with its licence (files + list) | The studio maker | missing |
| The channel's memory | questions, answers and titles already used (table, kept) | The director | missing |
| The report on the user's things | each thing opened and tried: usable, or not and why (text) | The game runner | missing |
| The page of decisions | kind, length, mood, look, number of places, truth class (real / staged / changed rule), what may be dropped (text) | The director | exists |
| The angle | the question, the expected answer and a second ending if the trial says otherwise, what is held back, first and last picture (text) | The writer | exists |
| The facts of the game | numbered claims with number, version, conditions, chance or certain, SURE or MUST BE TRIED and how to try it (list) | The fact finder | missing |
| The trial's raw log | what the game did: counts, seconds, number of tries, stills and a rough preview clip (data + pictures) | The game runner | missing |
| The trial's verdict | per claim: holds / the GAME says no / this LAPTOP says no, with chance rate and timing (list) | The fact finder | missing |
| The opening and loop order | what the first and last picture must be, working title (text) | The writer | exists |
| The script **(GATE 1)** | numbered lines: words, speaker, what must be seen, claim number, how to say hard names, pauses (text) | The writer | exists |
| The cold read | faults per line, and what a stranger thinks the promise and answer are (list) | The cold reader | exists |
| The check of the claims | per script line: matches the trial and facts, or not (list) | The fact finder | exists |
| The shot list | 12 to 25 rows: words covered, what is seen, who, place, size and side of view, scene it comes from, WHAT MUST BE COUNTED, label, proof of a good shot (list) | The writer | missing |
| The narrator's voice | one sound clip per line, with length (sound) | The voice and clock tool | exists |
| The word times | start and end of each spoken word (table) | The voice and clock tool | exists |
| The timing sheet | seconds per shot and moment, first estimated, then measured; turns voice time, game ticks and video time into each other (table) | The voice and clock tool | missing |
| The stage map and recording plan | names, block coordinates, marks, camera zones, scenes to record, where the recording player stands (data + drawing) | The stage master | missing |
| The set | the place, light, weather, frozen clocks (world orders) | The stage master | missing |
| The builds and test set-ups | block plans with key spots by name (plan files) | The stage master | missing |
| The changed rules and machines | commands or a data pack with on, off and delay (code) | The stage master | missing |
| The cast | name, kind, count, skin, how each is moved (list + files) | The stage master | missing |
| The built world | everything placed, saved clean, with a way back to that state (game world) | The game runner | missing |
| The stills of the world | each build from four sides, above and eye height (pictures) | The game runner | missing |
| The camera spots | one standing camera per shot (list) | The camera maker | missing |
| One still per shot | the tall picture from each spot, before anything is acted (pictures) | The game runner | missing |
| The look at the world | per build and per shot still: good, or what is wrong and where (list) | The looker | missing |
| The draft **(GATE 2)** | the real voice over one still per shot (the trial's preview where movement is the point) (video) | The editor | missing |
| The action | per scene: who does what at which tick, the end state that counts as good, the reset (cue list + code) | The stage master | missing |
| The recorded takes | one replay per scene: what happened, not yet a picture (replay files) | The game runner | missing |
| The event log | place, count and tick of what really happened, and how many tries it took (data) | The game runner | missing |
| The check of the takes | per scene: good / act again / cannot; usable seconds (list) | The looker | missing |
| The camera paths | per shot: points at ticks, view width, speed (data) | The camera maker | missing |
| The path stills | start, middle and end of each path (pictures) | The game runner | missing |
| The look at the paths | per shot: may be rendered, or what is wrong (list) | The looker | missing |
| The rendered shots | one tall clip per shot, with spare at both ends (clips) | The game runner | missing |
| The on-screen positions | where each named thing sits in the picture, frame by frame (data) | The game runner | missing |
| The check of the shots | per shot: keep / new camera / act again / rebuild; usable seconds (list) | The looker | missing |
| The cut | which part of which clip plays when (timeline) | The editor | exists |
| Labels, arrows, counters | text, times, place or path, and the source of each number (change of the video) | The editor | missing |
| The sound effects and game sounds | sound, time, loudness, the shot it belongs to (list) | The editor | not checked |
| The music | track, start, dips, stop, loop point (sound + data) | The editor | exists |
| The captions | every word at its time, kept off the subject (change of the video) | The finishing tool | exists |
| The sound mix | voice, music, effects in one track, measured (sound) | The finishing tool | not checked |
| The rights list | every outside thing: use / credit / do not use; credit lines (list) | The fact finder | missing |
| The title and description | title with two spares, description, version, credits (text) | The writer | exists |
| The cover | the first frame as a picture (picture) | The finishing tool | not checked |
| The final video **(GATE 3)** | the finished file (video) | The finishing tool | exists |
| The measures | length, gaps, loudness, caption sync, first frame against last (numbers) | The finishing tool | not checked |
| The check of the finished video | faults with second and maker (list) | The last reviewer | not checked |
| The "cannot be done" slips | from any maker: which order, why, the nearest thing that works (slips) | The stage master, The game runner, The camera maker, The voice and clock tool, The editor | missing |
| The rulings | which order changes, whose, and what is now out of date (text) | The director | missing |
| The ledger | version of every piece, what each was made from, what is old now, whose turn on the laptop (data, kept by code) | The director | missing |

## 3. Agents
Every order to the game passes through one tool, the game runner. The stage master and the camera maker also look into the running game
while they work.

| Agent | Kind and model | Reads | Its works in order, and what each gives |
|---|---|---|---|
| **The studio maker** | one model, Opus | The user's taste, The user's permissions | 1. Set up and try the game once; write the first house rules with the user (after once, before the first video) -> The filming studio, The can-film list, The house rules, The cleared library<br>*works only before the first video, and when the studio changes* |
| **The director** | one model, Opus | The idea, The report on the user's things, The house rules, The can-film list, The channel's memory, The "cannot be done" slips, The ledger, The final video, The check of the finished video | 1. Write the page of decisions -> The page of decisions<br>2. Rule when an order cannot be filled, or a fault came back twice; route the user's notes (after whenever called) -> The rulings, The ledger<br>3. After the last yes, keep what was learnt (after GATE 3) -> The channel's memory, The house rules |
| **The writer** | one model, Opus | The page of decisions, The idea, The can-film list, The channel's memory, The angle, The facts of the game, The trial's verdict, The house rules, The cold read, The check of the claims, The rulings, The script, The opening and loop order, The rights list, The cut | 1. Find the angle, with a second ending -> The angle<br>2. Write the script and the opening order (after the trial) -> The script, The opening and loop order<br>3. Make the shot list (after GATE 1) -> The shot list<br>4. Write title and description (after the cut) -> The title and description |
| **The cold reader** | one model, reviewer, Opus | The script, The house rules | 1. Read as a stranger, then judge hook, leaks, logic -> The cold read<br>*sends back at most twice, then the director* |
| **The fact finder** | one model (reads the web), Opus | The angle, The filming studio, The house rules, The trial's raw log, The facts of the game, The script, The trial's verdict, The cast, The builds and test set-ups, The music, The cleared library, The user's own things | 1. List the claims and how to try each -> The facts of the game<br>2. Turn the trial's log into a verdict (after the trial) -> The trial's verdict, The can-film list<br>3. Check every script line against facts and trial (after the script) -> The check of the claims<br>4. Clear the outside things (after when a thing is chosen) -> The rights list |
| **The stage master** | one model, Opus | The shot list, The timing sheet, The can-film list, The trial's verdict, The page of decisions, The stage map and recording plan, The facts of the game, The house rules, The report on the user's things, The cleared library, The filming studio, The look at the world, The rulings, The draft, The built world, The check of the takes, The check of the shots | 1. Draw the stage map and recording plan -> The stage map and recording plan<br>2. Write the orders for set, builds, machines, cast -> The set, The builds and test set-ups, The changed rules and machines, The cast<br>3. Write and rehearse the action, scene by scene (after GATE 2) -> The action |
| **The camera maker** | one model that looks, Opus | The shot list, The stage map and recording plan, The built world, The stills of the world, The house rules, The recorded takes, The check of the takes, The event log, The timing sheet, The look at the paths, The check of the shots | 1. Choose one spot per shot -> The camera spots<br>2. Make the paths on the good takes (after the check of the takes) -> The camera paths |
| **The looker** | one model that looks, reviewer, Opus | The stills of the world, One still per shot, The shot list, The event log, The action, The recorded takes, The path stills, The rendered shots, The word times | 1. World and spots against the shot list -> The look at the world<br>2. Takes against the action order -> The check of the takes<br>3. Path stills, before the long render -> The look at the paths<br>4. Rendered shots -> The check of the shots<br>*each fault goes back at most twice, then the director* |
| **The editor** | one model, Sonnet | The narrator's voice, The timing sheet, One still per shot, The look at the world, The trial's raw log, The rendered shots, The check of the shots, The shot list, The word times, The check of the finished video, The cut, The on-screen positions, The event log, The house rules, The cleared library, The page of decisions | 1. Make the draft -> The draft<br>2. Make the cut (after the check of the shots) -> The cut<br>3. Place labels, arrows, counters (after the cut) -> Labels, arrows, counters<br>4. Choose sounds and music (after the cut) -> The sound effects and game sounds, The music |
| **The voice and clock tool** | tool + outside voice service, voice service, code | The script, The house rules, The user's permissions, The shot list | 1. Speak each line (after GATE 1) -> The narrator's voice<br>2. Measure word times and fill the timing sheet (after the voice; first with estimates) -> The word times, The timing sheet |
| **The game runner** | tool (the game, its mods, the link), code | The user's own things, The facts of the game, The filming studio, The user's permissions, The stage map and recording plan, The set, The builds and test set-ups, The changed rules and machines, The cast, The ledger, The camera spots, The built world, The action, The recorded takes, The camera paths, The look at the paths, The house rules | 1. Open and try what the user gave (after start) -> The report on the user's things<br>2. Run the trials -> The trial's raw log<br>3. Place the world, save it clean, take the stills -> The built world, The stills of the world<br>4. One still per shot -> One still per shot<br>5. Act and record each scene, from the clean copy each time -> The recorded takes, The event log<br>6. Three stills along each path -> The path stills<br>7. Render the cleared shots (after the look at the paths) -> The rendered shots, The on-screen positions<br>*no crew: one after another, because there is one laptop* |
| **The finishing tool** | tool, code | The script, The word times, The cut, The on-screen positions, The narrator's voice, The sound effects and game sounds, The music, The house rules, The captions, The sound mix, Labels, arrows, counters, The rendered shots, The opening and loop order, The rights list | 1. Make the captions, mix the sound (after the cut) -> The captions, The sound mix<br>2. Export, measure, take the cover -> The final video, The measures, The cover |
| **The last reviewer** | one model that looks, reviewer, Opus | The final video, The measures, The script, The trial's verdict, The event log, The title and description, The cover | 1. The whole video against its promise and the trial -> The check of the finished video<br>*sends back at most twice, then the user sees it with the fault named* |

Also: the stage master, the camera maker, the editor, the game runner and the voice tool can each write a **"cannot be done" slip**
instead of their work. It goes to the director.

What was folded, and why: map, set, builds, machines, cast and action are one kind of thinking (commands on one map), so one maker. The four
looks at pictures are one judgement (is what I see what was ordered?), so one looker. The cold reader is apart because he must not
know the answer. The fact finder is apart from the writer because a writer wants his claim to be true.

## 4. Connections
136 connections of reading, then 61 of giving. Where one agent reads one thing for two reasons, both kinds stand in one row.

| From (thing) | To (agent) | Kind | What passes | Must or better | Why |
|---|---|---|---|---|---|
| The user's taste | The studio maker | user gives, at the start | wishes and limits | must have | the rules start from his words |
| The user's permissions | The studio maker | asked in the middle | yes to game, mods, disk | must have | nothing is downloaded without it |
| The idea | The director | user gives, at the start | the line, or nothing | must have | the job |
| The report on the user's things | The director | gives | which of his things work | better with | nobody should plan on a world that does not open |
| The house rules | The director | kept from video to video | truth rule, taste | must have | one rule instead of each maker's own assumption |
| The can-film list | The director | kept from video to video | limits | must have | an idea that cannot be filmed dies here for nothing |
| The channel's memory | The director | kept from video to video | what was made | better with | no repeats |
| The "cannot be done" slips | The director | asks back | the slip | must have | the order changes, not the maker's work |
| The ledger | The director | traced back (new) | which pieces hang on which | must have | to change the cheapest thing and name what is old |
| The final video | The director | stops for approval | accepted video and his notes | must have | only what he accepted is kept |
| The check of the finished video | The director | gives | faults still open | must have | he is told what is wrong before he says yes |
| The page of decisions | The writer | gives | kind, length, mood | must have | frame of the story |
| The idea | The writer | user gives, at the start | the line | must have | the subject |
| The can-film list | The writer | kept from video to video | limits | must have | the one picture worth staying for must be filmable |
| The channel's memory | The writer | kept from video to video | old questions | better with | no repeats |
| The angle | The writer | gives | question, answer, reveal point | must have | the spine |
| The facts of the game | The writer | gives | claims with allowed wording | must have | each line points to a claim |
| The trial's verdict | The writer | the game decides (new) | what truly happened, in which order, how long | must have | it picks the ending and gives the numbers |
| The house rules | The writer | kept from video to video | tone, words to avoid, wording for staged things | must have | same truth rule as the stage |
| The cold read | The writer | sent back by a reviewer | faults per line | must have | mended before anything is paid |
| The check of the claims | The writer | sent back by a reviewer | lines that say more than was seen | must have | no false fact |
| The rulings | The writer | asks back | order changed | must have | a line without a possible picture changes |
| The script | The writer | stops for approval + gives | locked lines; final promise | must have | nothing is planned on a script that may change; promise the same thing |
| The opening and loop order | The writer | ordered ahead (new) | first and last picture | must have | the cover and the loop must be filmed, they cannot be added later |
| The rights list | The writer | gives | credit lines | must have | credits owed |
| The cut | The writer | gives | the real first shot | better with | title and picture together |
| The script | The cold reader | gives | only the lines | must have | a stranger sees only this |
| The house rules | The cold reader | kept from video to video | words, length | must have | limits |
| The angle | The cold reader | kept away from (new) | NOTHING: he must not see it | must have | who knows the answer cannot judge whether it is clear |
| The angle | The fact finder | gives | question and expected answer | must have | what must be true |
| The filming studio | The fact finder | set up once | version and mods | must have | a fact is true only in a version |
| The house rules | The fact finder | kept from video to video | truth rule | must have | what may be changed and must be said |
| The trial's raw log | The fact finder | the game decides (new) | counts, tries, seconds | must have | the game overrules the web page and the writer |
| The facts of the game | The fact finder | gives | what counts as yes | must have | compare |
| The script | The fact finder | gives | lines with claim numbers | must have | new claims appear in the writing |
| The trial's verdict | The fact finder | gives | verdicts | must have | one lucky try is not a rule |
| The cast | The fact finder | gives | skins | must have | whose are they |
| The builds and test set-ups | The fact finder | gives | plans taken from others | must have | whose are they |
| The music | The fact finder | gives | the track | must have | licence |
| The cleared library | The fact finder | set up once | cleared things | must have | usually everything comes from here |
| The user's own things | The fact finder | user gives, at the start | whose they are | better with | his downloads may be another's |
| The shot list | The stage master | gives + ordered ahead (new) | things, places, scenes, sides; what must be counted, spare seconds | must have | it is the order list; a counter can only show what was logged while acting |
| The timing sheet | The stage master | tied to a word or event | seconds per moment | must have | scene lengths |
| The can-film list | The stage master | kept from video to video | crowd, bots, recording range | must have | limits |
| The trial's verdict | The stage master | gives | set-up that worked | must have | the filmed set must match the tried one |
| The page of decisions | The stage master | gives | mood, look, number of places | must have | light and place |
| The stage map and recording plan | The stage master | gives | coordinates, sizes, names | must have | every order is written on the same map |
| The facts of the game | The stage master | gives | conditions and counts | must have | 1,000 means 1,000 |
| The house rules | The stage master | kept from video to video | what may be faked | must have | truth |
| The report on the user's things | The stage master | gives | which of his things work | better with | use his skin |
| The cleared library | The stage master | set up once | skins, builds | better with | less to make |
| The filming studio | The stage master | set up once | version | must have | block and command names |
| The look at the world | The stage master | sent back by a reviewer | faults with coordinates | must have | mend |
| The rulings | The stage master | asks back | order changed | must have | smaller number, other place |
| The draft | The stage master | stops for approval | his yes | must have | acting and rendering are the dear part |
| The built world | The stage master | works inside (new) | marks, triggers | must have | moves are made in the real place |
| The check of the takes | The stage master | sent back by a reviewer | failed points | must have | act again |
| The check of the shots | The stage master | sent back by a reviewer | shots where the event itself is wrong | must have | act again or rebuild |
| The shot list | The camera maker | gives | subject, size, side | must have | what to show |
| The stage map and recording plan | The camera maker | gives | zones, coordinates | must have | where to stand |
| The built world | The camera maker | works inside (new) | looked at from inside | must have | a spot is found by looking |
| The stills of the world | The camera maker | gives | four sides | better with | good sides |
| The house rules | The camera maker | kept from video to video | free areas | must have | captions and phone buttons cover part of the picture |
| The recorded takes | The camera maker | many from one (new) | the replay | must have | several shots from one scene; filmed again at will |
| The check of the takes | The camera maker | needs a look first | which take is good | must have | no camera work on a bad take |
| The event log | The camera maker | gives | places by tick | must have | to follow a moving thing |
| The timing sheet | The camera maker | tied to a word or event | seconds per shot | must have | length and speed |
| The look at the paths | The camera maker | sent back by a reviewer | faults | must have | mend before the long render |
| The check of the shots | The camera maker | sent back by a reviewer | faults | must have | one shot again |
| The stills of the world | The looker | gives | pictures | must have | eyes |
| One still per shot | The looker | gives | one per shot | must have | eyes, in the tall shape |
| The shot list | The looker | gives | what must be seen | must have | the one thing compared with |
| The event log | The looker | gives | counts and places | must have | code compares first |
| The action | The looker | gives | end state ordered | must have | what good means |
| The recorded takes | The looker | gives | a few stills | must have | readable or only correct? |
| The path stills | The looker | gives | three per shot | must have | cheap look |
| The rendered shots | The looker | gives | frames | must have | eyes |
| The word times | The looker | tied to a word or event | when it is said | better with | the event falls on its word |
| The narrator's voice | The editor | gives | clips | must have | real length |
| The timing sheet | The editor | tied to a word or event | seconds per shot | must have | places |
| One still per shot | The editor | gives | pictures | must have | the look |
| The look at the world | The editor | needs a look first | stills are good | must have | the user is not shown known faults |
| The trial's raw log | The editor | gives | preview clip | better with | a still cannot show an explosion |
| The rendered shots | The editor | gives | clips with spare | must have | material |
| The check of the shots | The editor | needs a look first | usable seconds | must have | only good shots |
| The shot list | The editor | gives | order | must have | plan |
| The word times | The editor | tied to a word or event | word times | must have | cuts on words |
| The check of the finished video | The editor | sent back by a reviewer | faults of his | must have | mend |
| The cut | The editor | gives | his own timeline | must have | times of the finished order |
| The on-screen positions | The editor | gives | where the thing sits | must have | an arrow must hit |
| The event log | The editor | gives | true counts by tick | must have | no invented number |
| The house rules | The editor | kept from video to video | free areas, style | must have | one style |
| The cleared library | The editor | set up once | cleared sounds, tracks | must have | he cannot make sound |
| The page of decisions | The editor | gives | mood | must have | fits |
| The script | The voice and clock tool | stops for approval + gives | locked lines, how to say names; right spelling, estimated lengths | must have | each voiced line is paid; align |
| The house rules | The voice and clock tool | kept from video to video | which voice, speed | must have | one voice |
| The user's permissions | The voice and clock tool | pays a service | yes to the cost | must have | his money |
| The shot list | The voice and clock tool | gives | which words each shot covers | must have | seconds per shot |
| The user's own things | The game runner | user gives, at the start | files | better with | trouble is found on the first minute |
| The facts of the game | The game runner | gives | set-up, count, tries | must have | what to try |
| The filming studio | The game runner | set up once | the game | must have | where |
| The user's permissions | The game runner | takes its turn (new) | the laptop is free | must have | the window holds the PC |
| The stage map and recording plan | The game runner | gives | coordinates | must have | where |
| The set | The game runner | gives | orders | must have | cannot work without it |
| The builds and test set-ups | The game runner | gives | plans | must have | cannot work without it |
| The changed rules and machines | The game runner | gives | code | better with | often none |
| The cast | The game runner | gives | who | must have | placed for the stills |
| The ledger | The game runner | takes its turn (new) | whose turn | must have | one heavy job at a time |
| The camera spots | The game runner | gives | camera | must have | where to look from |
| The built world | The game runner | works inside (new) | clean copy | must have | cannot work without it |
| The action | The game runner | gives | cues | must have | what |
| The recorded takes | The game runner | many from one (new) | the replay | must have | one take, many shots |
| The camera paths | The game runner | gives | points | must have | camera |
| The look at the paths | The game runner | needs a look first | cleared shots | must have | rendering is the longest wait |
| The house rules | The game runner | kept from video to video | frame rate, spare | must have | one number for all |
| The script | The finishing tool | gives | right spelling | must have | captions |
| The word times | The finishing tool | tied to a word or event | times | must have | captions |
| The cut | The finishing tool | gives | timeline | must have | cannot work without it |
| The on-screen positions | The finishing tool | gives | where the subject is | better with | captions keep off it |
| The narrator's voice | The finishing tool | gives | clips | must have | cannot work without it |
| The sound effects and game sounds | The finishing tool | gives | sounds | must have | cannot work without it |
| The music | The finishing tool | gives | track | better with | may be none |
| The house rules | The finishing tool | kept from video to video | caption style, loudness | must have | cannot work without it |
| The captions | The finishing tool | gives | captions | must have | cannot work without it |
| The sound mix | The finishing tool | gives | one track | must have | cannot work without it |
| Labels, arrows, counters | The finishing tool | gives | labels | must have | cannot work without it |
| The rendered shots | The finishing tool | gives | clips | must have | cannot work without it |
| The opening and loop order | The finishing tool | ordered ahead (new) | which frame is the cover | must have | cannot work without it |
| The rights list | The finishing tool | gives | nothing uncleared inside | must have | code refuses an unlisted thing |
| The final video | The last reviewer | gives | frames and a transcript | must have | as a viewer |
| The measures | The last reviewer | gives | numbers | must have | sound can only be measured |
| The script | The last reviewer | gives | promise and lines | must have | the thing compared with |
| The trial's verdict | The last reviewer | gives | verdicts | must have | never says more than was seen |
| The event log | The last reviewer | gives | tries needed | must have | best of five shown as "always" is a lie |
| The title and description | The last reviewer | gives | promise | must have | same promise |
| The cover | The last reviewer | gives | picture | better with | readable small |

What each agent gives:

| From (agent) | To (things) | Kind |
|---|---|---|
| The studio maker | The filming studio, The can-film list, The house rules, The cleared library | gives |
| The director | The page of decisions, The rulings, The ledger, The channel's memory, The house rules | gives |
| The writer | The angle, The script, The opening and loop order, The shot list, The title and description | gives |
| The cold reader | The cold read | gives |
| The fact finder | The facts of the game, The trial's verdict, The can-film list, The check of the claims, The rights list | gives |
| The stage master | The stage map and recording plan, The set, The builds and test set-ups, The changed rules and machines, The cast, The action, The "cannot be done" slips | gives |
| The camera maker | The camera spots, The camera paths, The "cannot be done" slips | gives |
| The looker | The look at the world, The check of the takes, The look at the paths, The check of the shots | gives |
| The editor | The draft, The cut, Labels, arrows, counters, The sound effects and game sounds, The music, The "cannot be done" slips | gives |
| The voice and clock tool | The narrator's voice, The word times, The timing sheet, The "cannot be done" slips | gives |
| The game runner | The report on the user's things, The trial's raw log, The built world, The stills of the world, One still per shot, The recorded takes, The event log, The path stills, The rendered shots, The on-screen positions, The "cannot be done" slips | gives |
| The finishing tool | The captions, The sound mix, The final video, The measures, The cover | gives |
| The last reviewer | The check of the finished video | gives |

**The dependencies that matter most**
1. **The trial comes before the script.** The game's answer picks the ending, gives the numbers and says how long things take. A script
   written first is a guess that would already be voiced and built.
2. **The recorded take stands between the action and the camera.** After it, words, lengths and cameras can change without acting
   again. A change of world, crowd or action makes every shot of that scene again.
3. **What cannot be added afterwards must be ordered before filming**: the cover picture, the loop, what is counted, the spare half
   seconds, the free areas for captions. The one who needs it works last; the order must stand in the shot list or the house rules.

Two more: the **game version** was needed by almost every card and given by nobody, so it is fixed once (the studio). And the **event log**
is needed by the camera, the counters, the sounds and three checks.

**The assumptions that did not fit each other, and the rule that settles each**

| Question | What the makers assumed | The one rule |
|---|---|---|
| May something be faked? | "yes, but said"; "only in a what-if"; "real, and fakes reported"; "plain rules" | The page of decisions gives the video one truth class. In a fact or experiment game behaviour is never faked; a changed rule is said aloud or labelled |
| A thing of chance | the recorder: try 5 times and keep the best; the fact finder: one lucky try is not a rule | Retrying is allowed, but the number of tries is logged and the words must fit it |
| Game version | newest the mods support; newest; the installed one | The studio's version |
| Spare at the ends | half a second; one second; three seconds | Three seconds on a take, half a second on a shot |
| Pictures per second | 60; 30 or 60; "all the same" | One number in the house rules (60 assumed) |
| No answer at the script | go on after a second reader; wait | Gates wait. Questions do not |
| Show the user something before filming? | no; yes, once | Yes, once: the draft |
| Do rendered shots have the game's sound? | "silent or with sound"; "assume silent or wrong speed" | Sounds are laid from the event log |

**Circles found, and how each was opened**
- The script needs the trial, the trial needs the question: a first angle with two endings, the trial, then the script.
- The shot list needs the builds' coordinates, the builds need the shot list: the shot list names things, the stage map gives coordinates.
- The camera needs the takes, the takes need the camera (only what is near the recording player is saved): first zones, later exact paths.
- Lengths need the voice, the plan needs lengths: estimated seconds first, measured ones after.
- The builder must see what he builds, and the built world comes from his orders: he tries in the open game; the clean world is placed later.

## 5. The order
1. **Once:** the studio, the can-film list, the first house rules, the cleared library.
2. The user's things are opened and tried -> the page of decisions -> the angle -> the claims -> **the trial in the game** -> its verdict ->
   the script -> *side by side:* the cold read and the check of the claims -> **GATE 1**.
3. *Side by side:* the voice (light on the PC) and the shot list -> word times and timing sheet -> the stage map -> the orders for the
   world -> the world is placed and saved clean -> one still per shot -> the looker -> the draft -> **GATE 2**.
4. The action, scene by scene -> the takes -> their check -> camera paths -> three stills each -> the looker -> the render -> the check
   of the shots.
5. The cut -> *side by side:* labels; sounds and music; title and description -> the rights list -> captions and mix -> export -> the last
   reviewer -> **GATE 3**.

Everything in the game, the render, the export and a local speech-to-text wait for one another: **there is one laptop.** While it renders one
scene, the thinking for the next goes on. Shots of a scene whose take is good need not wait for the other scenes.

## 6. Gates
| Gate | What he approves | How he judges it | What a wrong yes costs |
|---|---|---|---|
| 1. The script | the words, with the trial's result and two pictures from it beside them | he reads one minute | the voice (paid) and the whole world: about an hour of laptop, and most of the model work |
| 2. The draft | the real voice over one still per shot | he watches and listens for one minute; the first moment he can hear the voice and see the look | acting and rendering: one to two hours of laptop (guess) |
| 3. The final video | the file, with any fault still open named | he watches and listens; only he can judge the sound and the fun | a bad video on his channel |

Not gates: the shot list, the map, the orders for the world. He cannot judge them by reading.

## 7. What the user is asked
| Question | When | What it saves | Without an answer |
|---|---|---|---|
| What is the idea? Do you have a skin, a world or a build of your own, and whose is it? | at the start | building a world he has; using another's work | the subject is chosen for him; nothing of his is used |
| May the game, the mods and tracks be downloaded? Do you own Java Edition? | once, before the first video | everything | **no assumption: the work stops here** |
| What do you like, and what never? Which voice? (one page, once) | once | the same correction in every video | child-safe, plain game look, one lively English narrator |
| May game behaviour be staged or changed, if we say so? | once, in the house rules | refilming, and "fake" comments | staged yes, faked never |
| Which of three angles? | without waiting, with the angles | a video about the wrong question | the one with the strongest picture that can be filmed |
| The game says your idea is false: show the true answer, or change the idea? | in the middle, without waiting; he sees it at gate 1 | a second script | the true answer |
| May this voice be paid for? | with gate 1 | a surprise | none is bought; a free voice stands in the draft |
| When is the laptop free, and how long? | with gate 2, and before the trial | a film window opening while he works | nothing in the game runs; all light work goes on |

## 8. Missing parts
Many of these are the same three abilities seen again: the link to the game, pictures and tables as things, and memory from video to video.

| Missing component | What it must do | Made by | Size |
|---|---|---|---|
| The filming studio | one tried game version with mods, a way in for commands, stills, recording and rendering | tool, set up once with a model | **large** |
| The game runner's things: the trial's log, the built world, the stills, the stills per shot, the takes, the path stills, the rendered shots | restore the clean world, start, act on the clock, stop, take pictures, render a list without a hand on the mouse | tool | **large** |
| The event log | write place, count and tick of everything named, while it happens | tool in the game | medium |
| The on-screen positions | from place and camera to a point in the picture | tool | medium |
| The timing sheet | seconds, ticks and video time in one table, estimated then measured | tool | small |
| The can-film list | rows with number, proof and studio version; grows | model + tool | medium |
| The house rules, the channel's memory | kept from video to video, read by all | a kind of thing the app lacks | medium |
| The cleared library, the rights list | every outside thing with licence; an unlisted one is refused | tool + model | small |
| The user's things, his permissions, the report | take files in, open and try them; hold his yes and his hours | tool | small |
| The facts, the trial's verdict | look things up on the web; claims with a state per row | model with web | medium |
| The shot list | a table whose rows have their own state | a kind of thing the app lacks | medium |
| The stage map, the set, the builds, the machines, the cast, the action | orders in block coordinates and commands, tried in the game | model with the game's door | medium (the skill of building well: **large**, and unproven) |
| The camera spots and paths | points on a clock in the world | model that looks | medium |
| The four looks (world, takes, paths, shots) | pictures and numbers against the order, a verdict per row | model that looks | medium |
| The draft | voice over still pictures as a video | tool + editor | small |
| Labels, arrows, counters on moving things | follow a point; take the number from the log | tool | medium (fixed text on words exists) |
| The slips, the rulings, the ledger | "cannot" as a result; what is old after a change; whose turn | the app's own logic + director | **large** |

Not checked: game sounds laid by a log, the mix, the measures, the last reviewer's look at a whole video, a cover picture.

## 9. The walk
**The video:** "What if 1,000 chickens were in one block? In my castle world, with my skin. And at the end the eggs explode."

**The three flaws**
1. **The claim is false in the plain game**: crowded creatures hurt each other, so the pile dies far below 1,000 (from memory: above 24 in one
   place; the trial must show it). And exploding eggs do not exist.
2. **The castle world does not open**: it was saved in a newer version than the studio's. It also turns out to be another maker's.
3. **He never says whether faking is allowed**, and does not answer when asked.

| Where it broke | What was changed in the drawing |
|---|---|
| Nobody opened the user's things until the stage was built | New first work of the game runner: open and try them; a **report** goes to the director |
| "Cannot run" and "is false" came back as the same no | The trial's verdict has two kinds of no: **the game says no** (the story changes: "why you can never have 1,000") and **the laptop says no** (try a slowed clock and play it back at speed, or a smaller number) |
| The exploding eggs mix a true test with a fake | The decisions give each video one **truth class**. The eggs need a changed rule, so they are said aloud or dropped; he sees which at gate 1 |
| The recorder would keep the best of five tries; the script said "always" | The number of tries stands in the event log; the last reviewer reads it |
| The draft showed a still of a pile: the dying is a movement | The draft takes the trial's rough clip for such a shot |
| The editor wanted a counter of living chickens; nobody had counted | The shot list has a column **what must be counted**, read before acting |
| The world was slowed so 1,000 could run; sounds and words lost their time | One clock: everything is logged in game ticks, and the timing sheet turns them into seconds |
| The skin was fine, but whose were castle and builds? The rights list comes late | Nothing from outside enters the world unless it is his or in the cleared library; the late list is only the last check |
| "The chicken part is boring" said at gate 3: one picture has five makers | Each shot carries its history (line, row, path, take, world), and the director sends the note to the right one |

**What each change costs**

| Change | Made again | Kept |
|---|---|---|
| He changes one line of the script after the takes, same meaning | that line's check and voice, word times, timing, captions; the cut from there on. If the shot grows past its spare: its path and render | world, action, takes, all other shots |
| He changes the number (1,000 to 300) after the takes | trial, claims, the lines with the number and their voice, that scene's action, take and all its shots, counter, title | world, other scenes, the look, music |
| One shot is refused: wrong view | its path, stills, render; swap in the cut | everything else, the other shots of the scene too |
| One shot is refused: the thing did not happen | the action, the take, and **all shots of that scene**. Their paths are kept if places and ticks are the same | other scenes, world, voice |
| The build is refused at gate 2 | the build, the stills that show it, the draft | script, voice, lengths. Nothing was acted, so nothing is lost |
| The voice service is down for an hour | nothing. Shot list, map and world go on with estimated seconds; the draft waits | everything |
| The game crashes in the third scene | that scene, from the clean world | scenes 1 and 2 |
| He gives no answer about faking, or the laptop | nothing: "staged yes, faked never"; the laptop is not touched | but a **gate** without an answer waits |
| The looker sends shot 7 back twice | the third time it goes to the director: another view, another picture for the line, or the line is cut | the other shots |
| The studio gets a new game version | can-film rows and facts are tried again; world and takes in work must be finished in the old one | finished videos |

After these changes the walk went through to the end. A third round of cards was not needed: the walk added columns, rules and one report by
a tool, no new maker that thinks.

## 10. New kinds of connection
| New kind | What it means | Where |
|---|---|---|
| **The game decides** | the answer comes from the world, not from a maker; nobody can send it back, and it picks between two prepared ways | trial -> script; trial's log -> verdict |
| **Ordered ahead** | a need of the last maker that must already stand in the first order, since it cannot be added later | opening -> shot list; shot list (what is counted) -> action; opening -> cover |
| **Many from one** | one take feeds several shots and can be filmed again at will; one bad take makes several shots old. Rows of one list hang on rows of another | takes -> camera, takes -> render |
| **Works inside** | the thing is not handed over: makers look into and change one live world. It needs a clean state to go back to, and one maker at a time | the open game or built world -> stage, camera, runner |
| **Takes its turn** | nothing passes; the work only waits for the laptop and for the hours he gave | laptop -> trial, world, takes, render |
| **Kept away from** | an agent must NOT see a thing, or his judgement is worthless | angle -> cold reader |
| **Traced back** | from a fault in the finished picture back to the maker, through the history of that shot | ledger -> director |

**What the logic could not say**
- An agent that both gives orders and *watches them happen* before it gives: "reads, works, gives" has no word for trying.
- A thing with two states, a first rough one and a final one (the timing sheet), read by different agents. Here it is one thing filled twice.
- A thing with many makers: the slip box, and lists kept from video to video that two agents add to.
- Rows: refusing one row, and rows of one list that depend on rows of another.
- A gate waits and a question does not; both are "the user", yet the difference decides what happens while he sleeps.

**What is not known:** how well a model builds (the cards call it their weakest skill); whether a program can start every render without a hand
on the mouse; how many creatures this laptop holds; whether a replay shows a slowed or changed world rightly; whether stills are enough to
judge movement. The studio's first set-up must answer these.

## 11. The workflow as data
Sections 2, 3, 4 and this one were made from one list by a small script. It found: nothing without a maker, nothing without a reader, no circle
(leaving out what is sent back, asked back or kept from video to video). Things with several makers, on purpose: the can-film list, the
house rules, the slips. A step's `reads` may name something its own agent gave earlier.

```json
{
"resources": [
{"id": "idea", "name": "The idea", "kind": "text", "class": "variable"},
{"id": "things", "name": "The user's own things", "kind": "files", "class": "variable"},
{"id": "yes", "name": "The user's permissions", "kind": "text", "class": "variable"},
{"id": "taste", "name": "The user's taste", "kind": "text", "class": "variable"},
{"id": "studio", "name": "The filming studio", "kind": "running program + sheet", "class": "fixed"},
{"id": "canfilm", "name": "The can-film list", "kind": "table, kept", "class": "fixed"},
{"id": "rules", "name": "The house rules", "kind": "text, kept", "class": "fixed"},
{"id": "library", "name": "The cleared library", "kind": "files + list", "class": "fixed"},
{"id": "memory", "name": "The channel's memory", "kind": "table, kept", "class": "fixed"},
{"id": "report", "name": "The report on the user's things", "kind": "text", "class": "made"},
{"id": "decisions", "name": "The page of decisions", "kind": "text", "class": "made"},
{"id": "angle", "name": "The angle", "kind": "text", "class": "made"},
{"id": "facts", "name": "The facts of the game", "kind": "list", "class": "made"},
{"id": "triallog", "name": "The trial's raw log", "kind": "data + pictures", "class": "made"},
{"id": "trial", "name": "The trial's verdict", "kind": "list", "class": "made"},
{"id": "opening", "name": "The opening and loop order", "kind": "text", "class": "made"},
{"id": "script", "name": "The script", "kind": "text", "gate": "GATE 1", "class": "made"},
{"id": "reading", "name": "The cold read", "kind": "list", "class": "made"},
{"id": "claims", "name": "The check of the claims", "kind": "list", "class": "made"},
{"id": "shotlist", "name": "The shot list", "kind": "list", "class": "made"},
{"id": "voice", "name": "The narrator's voice", "kind": "sound", "class": "made"},
{"id": "words", "name": "The word times", "kind": "table", "class": "made"},
{"id": "timing", "name": "The timing sheet", "kind": "table", "class": "made"},
{"id": "map", "name": "The stage map and recording plan", "kind": "data + drawing", "class": "made"},
{"id": "set", "name": "The set", "kind": "world orders", "class": "made"},
{"id": "builds", "name": "The builds and test set-ups", "kind": "plan files", "class": "made"},
{"id": "machines", "name": "The changed rules and machines", "kind": "code", "class": "made"},
{"id": "cast", "name": "The cast", "kind": "list + files", "class": "made"},
{"id": "world", "name": "The built world", "kind": "game world", "class": "made"},
{"id": "stills", "name": "The stills of the world", "kind": "pictures", "class": "made"},
{"id": "spots", "name": "The camera spots", "kind": "list", "class": "made"},
{"id": "spotstills", "name": "One still per shot", "kind": "pictures", "class": "made"},
{"id": "v_world", "name": "The look at the world", "kind": "list", "class": "made"},
{"id": "draft", "name": "The draft", "kind": "video", "gate": "GATE 2", "class": "made"},
{"id": "action", "name": "The action", "kind": "cue list + code", "class": "made"},
{"id": "takes", "name": "The recorded takes", "kind": "replay files", "class": "made"},
{"id": "log", "name": "The event log", "kind": "data", "class": "made"},
{"id": "v_take", "name": "The check of the takes", "kind": "list", "class": "made"},
{"id": "paths", "name": "The camera paths", "kind": "data", "class": "made"},
{"id": "pathstills", "name": "The path stills", "kind": "pictures", "class": "made"},
{"id": "v_path", "name": "The look at the paths", "kind": "list", "class": "made"},
{"id": "shots", "name": "The rendered shots", "kind": "clips", "class": "made"},
{"id": "screen", "name": "The on-screen positions", "kind": "data", "class": "made"},
{"id": "v_shot", "name": "The check of the shots", "kind": "list", "class": "made"},
{"id": "cut", "name": "The cut", "kind": "timeline", "class": "made"},
{"id": "overlays", "name": "Labels, arrows, counters", "kind": "change of the video", "class": "made"},
{"id": "soundlist", "name": "The sound effects and game sounds", "kind": "list", "class": "made"},
{"id": "music", "name": "The music", "kind": "sound + data", "class": "made"},
{"id": "captions", "name": "The captions", "kind": "change of the video", "class": "made"},
{"id": "mix", "name": "The sound mix", "kind": "sound", "class": "made"},
{"id": "rights", "name": "The rights list", "kind": "list", "class": "made"},
{"id": "title", "name": "The title and description", "kind": "text", "class": "made"},
{"id": "cover", "name": "The cover", "kind": "picture", "class": "made"},
{"id": "final", "name": "The final video", "kind": "video", "gate": "GATE 3", "class": "made"},
{"id": "measures", "name": "The measures", "kind": "numbers", "class": "made"},
{"id": "v_final", "name": "The check of the finished video", "kind": "list", "class": "made"},
{"id": "cannot", "name": "The \"cannot be done\" slips", "kind": "slips", "class": "made"},
{"id": "rulings", "name": "The rulings", "kind": "text", "class": "made"},
{"id": "ledger", "name": "The ledger", "kind": "data, kept by code", "class": "made"}
],
"agents": [
{"id": "studio_maker", "name": "The studio maker", "kind": "one model", "model": "Opus", "reads": ["taste", "yes"], "steps": [{"works": "Set up and try the game once; write the first house rules with the user", "reads": ["taste", "yes"], "gives": ["studio", "canfilm", "rules", "library"], "after": "once, before the first video"}]},
{"id": "director", "name": "The director", "kind": "one model", "model": "Opus", "reads": ["idea", "report", "rules", "canfilm", "memory", "cannot", "ledger", "final", "v_final"], "steps": [{"works": "Write the page of decisions", "reads": ["idea", "report", "rules", "canfilm", "memory"], "gives": ["decisions"]}, {"works": "Rule when an order cannot be filled, or a fault came back twice; route the user's notes", "reads": ["cannot", "ledger"], "gives": ["rulings", "ledger"], "after": "whenever called"}, {"works": "After the last yes, keep what was learnt", "reads": ["final", "v_final"], "gives": ["memory", "rules"], "after": "GATE 3"}]},
{"id": "writer", "name": "The writer", "kind": "one model", "model": "Opus", "reads": ["decisions", "idea", "canfilm", "memory", "angle", "facts", "trial", "rules", "reading", "claims", "rulings", "script", "opening", "rights", "cut"], "steps": [{"works": "Find the angle, with a second ending", "reads": ["decisions", "idea", "canfilm", "memory"], "gives": ["angle"]}, {"works": "Write the script and the opening order", "reads": ["angle", "facts", "trial", "rules", "reading", "claims", "rulings"], "gives": ["script", "opening"], "after": "the trial"}, {"works": "Make the shot list", "reads": ["script", "opening", "canfilm", "trial"], "gives": ["shotlist"], "after": "GATE 1"}, {"works": "Write title and description", "reads": ["script", "rights", "cut"], "gives": ["title"], "after": "the cut"}]},
{"id": "coldreader", "name": "The cold reader", "kind": "one model, reviewer", "model": "Opus", "reads": ["script", "rules"], "must_not_read": ["angle"], "steps": [{"works": "Read as a stranger, then judge hook, leaks, logic", "reads": ["script", "rules"], "gives": ["reading"]}], "limit": "sends back at most twice, then the director"},
{"id": "factfinder", "name": "The fact finder", "kind": "one model (reads the web)", "model": "Opus", "reads": ["angle", "studio", "rules", "triallog", "facts", "script", "trial", "cast", "builds", "music", "library", "things"], "steps": [{"works": "List the claims and how to try each", "reads": ["angle", "studio", "rules"], "gives": ["facts"]}, {"works": "Turn the trial's log into a verdict", "reads": ["triallog", "facts"], "gives": ["trial", "canfilm"], "after": "the trial"}, {"works": "Check every script line against facts and trial", "reads": ["script", "trial"], "gives": ["claims"], "after": "the script"}, {"works": "Clear the outside things", "reads": ["cast", "builds", "music", "library", "things"], "gives": ["rights"], "after": "when a thing is chosen"}]},
{"id": "stage", "name": "The stage master", "kind": "one model", "model": "Opus", "reads": ["shotlist", "timing", "canfilm", "trial", "decisions", "map", "facts", "rules", "report", "library", "studio", "v_world", "rulings", "draft", "world", "v_take", "v_shot"], "steps": [{"works": "Draw the stage map and recording plan", "reads": ["shotlist", "timing", "canfilm", "trial", "decisions"], "gives": ["map"]}, {"works": "Write the orders for set, builds, machines, cast", "reads": ["map", "facts", "rules", "report", "library", "studio", "v_world", "rulings", "studio"], "gives": ["set", "builds", "machines", "cast"]}, {"works": "Write and rehearse the action, scene by scene", "reads": ["draft", "world", "shotlist", "timing", "v_take", "v_shot"], "gives": ["action"], "after": "GATE 2"}], "may_ask_back": "cannot"},
{"id": "camera", "name": "The camera maker", "kind": "one model that looks", "model": "Opus", "reads": ["shotlist", "map", "world", "stills", "rules", "takes", "v_take", "log", "timing", "v_path", "v_shot"], "steps": [{"works": "Choose one spot per shot", "reads": ["shotlist", "map", "world", "stills", "rules"], "gives": ["spots"]}, {"works": "Make the paths on the good takes", "reads": ["takes", "v_take", "log", "timing", "v_path", "v_shot"], "gives": ["paths"], "after": "the check of the takes"}], "may_ask_back": "cannot"},
{"id": "looker", "name": "The looker", "kind": "one model that looks, reviewer", "model": "Opus", "reads": ["stills", "spotstills", "shotlist", "log", "action", "takes", "pathstills", "shots", "words"], "steps": [{"works": "World and spots against the shot list", "reads": ["stills", "spotstills", "shotlist"], "gives": ["v_world"]}, {"works": "Takes against the action order", "reads": ["log", "action", "takes"], "gives": ["v_take"]}, {"works": "Path stills, before the long render", "reads": ["pathstills", "shotlist"], "gives": ["v_path"]}, {"works": "Rendered shots", "reads": ["shots", "shotlist", "words"], "gives": ["v_shot"]}], "limit": "each fault goes back at most twice, then the director"},
{"id": "editor", "name": "The editor", "kind": "one model", "model": "Sonnet", "reads": ["voice", "timing", "spotstills", "v_world", "triallog", "shots", "v_shot", "shotlist", "words", "v_final", "cut", "screen", "log", "rules", "library", "decisions"], "steps": [{"works": "Make the draft", "reads": ["voice", "timing", "spotstills", "v_world", "triallog"], "gives": ["draft"]}, {"works": "Make the cut", "reads": ["shots", "v_shot", "shotlist", "words", "voice", "v_final"], "gives": ["cut"], "after": "the check of the shots"}, {"works": "Place labels, arrows, counters", "reads": ["cut", "screen", "log", "rules", "shotlist"], "gives": ["overlays"], "after": "the cut"}, {"works": "Choose sounds and music", "reads": ["cut", "log", "library", "decisions", "words"], "gives": ["soundlist", "music"], "after": "the cut"}], "may_ask_back": "cannot"},
{"id": "voicetool", "name": "The voice and clock tool", "kind": "tool + outside voice service", "model": "voice service, code", "reads": ["script", "rules", "yes", "shotlist"], "steps": [{"works": "Speak each line", "reads": ["script", "rules", "yes"], "gives": ["voice"], "after": "GATE 1"}, {"works": "Measure word times and fill the timing sheet", "reads": ["script", "shotlist"], "gives": ["words", "timing"], "after": "the voice; first with estimates"}], "may_ask_back": "cannot"},
{"id": "runner", "name": "The game runner", "kind": "tool (the game, its mods, the link)", "model": "code", "reads": ["things", "facts", "studio", "yes", "map", "set", "builds", "machines", "cast", "ledger", "spots", "world", "action", "takes", "paths", "v_path", "rules"], "steps": [{"works": "Open and try what the user gave", "reads": ["things"], "gives": ["report"], "after": "start"}, {"works": "Run the trials", "reads": ["facts", "studio", "yes"], "gives": ["triallog"]}, {"works": "Place the world, save it clean, take the stills", "reads": ["map", "set", "builds", "machines", "cast", "ledger"], "gives": ["world", "stills"]}, {"works": "One still per shot", "reads": ["spots", "world"], "gives": ["spotstills"]}, {"works": "Act and record each scene, from the clean copy each time", "reads": ["action", "world", "map"], "gives": ["takes", "log"]}, {"works": "Three stills along each path", "reads": ["takes", "paths"], "gives": ["pathstills"]}, {"works": "Render the cleared shots", "reads": ["takes", "paths", "v_path", "rules"], "gives": ["shots", "screen"], "after": "the look at the paths"}], "may_ask_back": "cannot", "crew": "no crew: one after another, because there is one laptop"},
{"id": "exporter", "name": "The finishing tool", "kind": "tool", "model": "code", "reads": ["script", "words", "cut", "screen", "voice", "soundlist", "music", "rules", "captions", "mix", "overlays", "shots", "opening", "rights"], "steps": [{"works": "Make the captions, mix the sound", "reads": ["script", "words", "cut", "screen", "voice", "soundlist", "music", "rules"], "gives": ["captions", "mix"], "after": "the cut"}, {"works": "Export, measure, take the cover", "reads": ["captions", "mix", "cut", "overlays", "shots", "opening", "rights"], "gives": ["final", "measures", "cover"]}]},
{"id": "finalcheck", "name": "The last reviewer", "kind": "one model that looks, reviewer", "model": "Opus", "reads": ["final", "measures", "script", "trial", "log", "title", "cover"], "steps": [{"works": "The whole video against its promise and the trial", "reads": ["final", "measures", "script", "trial", "log", "title", "cover"], "gives": ["v_final"]}], "limit": "sends back at most twice, then the user sees it with the fault named"}
]
}
```
