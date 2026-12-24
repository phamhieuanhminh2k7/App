# DESIGN: a story acted by small figures on a map of rooms
**Designed, not proven** (section 10 of the skill needs a film; none was made).

**He gets:** a silent upright video of 45 to 60 s in which our own small figures live on one map, one of them has a secret only the viewer knows, and a deed, a talk with votes and a last turn follow.
**He does not get:** a voice, music, the figures of a known game, a real recording of a game, faces talking close.
**He gives:** a few lines of what happens (or nothing: the leader invents it).

## What was seen (120 stills, 0.2 to 59.8 s)
Layers, bottom up: space (always) / rooms and corridors (always on the map) / things in rooms / figures with names / dark or red cover (when) / board (23 to 40 s) / sign (22 s) / empty space (40 to 44 s) / end card (from 57 s) / common gauge (map only) / caption (nearly always).

Changes and what each answers:
| second | change | answers |
|---|---|---|
| 0.2 to 1.2 | whole crew in the middle room, camera goes in on the marked one | caption "who is the foe" |
| 2.8 to 5.2 | the marked one walks two rooms, camera with it | nothing said: ordinary life |
| 6.2 / 8.2 / 10.8 | three others each do a job; bars fill; gauge 0 to 67 % | each a new caption, a named thing |
| 8.8 to 12.8 | the marked one passes at the upper edge, twice, and comes nearer | nothing said: found only by looking on purpose |
| 13.2 | dark, camera back; lights only round figures | "the lights go out" |
| 13.8 to 14.8 | marked light walks to the lone light | |
| 15.2 | red burst, first body | caption begins with the hit |
| 17.2 | light returns, the marked one stands by another as if nothing happened | |
| 17.8 to 19.2 | one walks through, finds the body | caption only after she is there |
| 21.8 | sign, red tint; all in the middle room (22.8) | "reports it" |
| 23.2 | board rises, two statements, 8 s | caption |
| 31.8 / 34.2 / 36.2 / 38.2 | four votes, each with its reason; count 1, 2, 3, then 1 | each a new caption |
| 40.2 | empty space; one drifts, sentence typed, "not" is read before the end | "is thrown out" |
| 44.2 to 48.2 | back in the middle room; one wanders off and returns, the marked one stands still | "still hides" |
| 48.8 to 51.2 | two figures through three rooms in one wide picture | caption stays, then nothing |
| 52.2 | second hit, in full light | "again" |
| 57.2 | end card, first large figure | "one against one" |
Same all through: map, letters, colour of each figure, one caption form, gauge. What changes: whom the camera is with. Carried through the whole: the marked figure, and the body (15.8 to 21.2, same place).
Spine for want of words: captions and events. For the next video the brief takes that place (assumed).

Paper walk: the reference written in the plan's form needs 21 lines (Opening, Walk, Work x3, State, Attack, State, Find, Sign, Board x6, Removal, Return, Chase, Attack, End). It fits the closed states. It shows one trap: after an attack in the dark a State change to normal must stand before the sign.

## Not seen
Movement between stills, easing, how the board leaves, whether the burst shakes the picture, any sound, frame rate, the real pixel size. The unnamed rooms' names. Whether the two statements at 23 and 28 s were true: no still shows it. What the gauge's 67 % counts.

## Is it new
The picture is made of a drawn world on a map. No list of workflows was given and no other file was opened, so all of it is designed new.

## Decision table (count = how often in the reference)
| id | decided | from what | who decides | depends on | count | KEY |
|---|---|---|---|---|---|---|
| 1 | viewer learns the secret at once, figures do not | story | leader | | 1 | KEY 1 |
| 2 | who is marked | brief | leader | 1 | 1 | |
| 3 | number of figures | brief, vote | leader | | 1 | |
| 4 | names | brief | leader | 3 | 5 | |
| 5 | colour of each | closed list | leader | 4 | 5 | |
| 6 | order of the story's parts | sheet | leader | 1 | 1 | |
| 7 | which moments exist | brief | leader | 6 | 21 | |
| 8 | which agent for each | catalogue | leader | 7 | 21 | |
| 9 | who acts, on whom | story | leader | 7 | 21 | |
| 10 | room a moment ends in | story, map | leader | 9 | 15 | |
| 11 | what the disturbance is | story | leader | 7 | 1 | KEY 3 |
| 12 | the dark leaves light only round figures | piece | code | 11 | 1 | KEY 3 |
| 13 | the deed happens in that dark | story | leader | 11 | 1 | KEY 3 |
| 14 | who stands alone there | story | leader | 10 | 1 | |
| 15 | who finds it, how much later | story | leader | 13 | 1 | |
| 16 | body stays at its place until found | rule of the world | code | 13 | 2 | KEY 2 |
| 17 | statements: by whom, about whom, true or false | story | leader | 10 | 6 | KEY 5 |
| 18 | who votes for whom | story | leader | 17 | 4 | KEY 5 |
| 19 | the marked one votes first | sheet | rule | 18 | 1 | KEY 5 |
| 20 | statement and vote by turns | order of worker | rule | 17 | 4 | KEY 5 |
| 21 | an innocent goes | story | leader | 18 | 1 | KEY 6 |
| 22 | count of each row, leading row yellow | votes | code | 18 | 4 | |
| 23 | verdict sentence, telling word late | order of worker | rule | 21 | 1 | KEY 6 |
| 24 | second of each typed letter | frame | code | 23 | 26 | |
| 25 | calm before the last turn | sheet | leader | 21 | 1 | |
| 26 | last turn is a chase, then the deed again | story | leader | 25 | 1 | KEY 7 |
| 27 | both in one wide picture over several rooms | camera | rule | 26 | 1 | KEY 7 |
| 28 | end follows from the count | world | code checks, leader decides | 26 | 1 | |
| 29 | end words | story | rule | 28 | 2 | |
| 30 | only here a large figure | sheet, build | code | 28 | 1 | KEY 8 |
| 31 | rooms of the map | brief | leader | 10 | 11 | |
| 32 | place of each room on the grid | list | choices | 31 | 11 | |
| 33 | things in each room | list | choices | 31 | 25 | |
| 34 | place of thing in the room | frame | code | 33 | 25 | |
| 35 | corridors and doors | grid | code | 32 | 14 | |
| 36 | which thing is worked at | order | rule | 33 | 3 | |
| 37 | where all others are meanwhile | world | choices | 9 | 60 | KEY 2 |
| 38 | the marked one passes at the edge | sheet | leader, places by rule | 37 | 2 | KEY 2 |
| 39 | path and steps of each walk | map | code | 37 | 25 | |
| 40 | caption text | tell | rule | 7 | 17 | |
| 41 | caption high or low | rule | rule | 7 | 17 | |
| 42 | caption size, box, one or two lines | length | code | 40 | 17 | |
| 43 | second and length of each caption | timing | code | 40 | 34 | |
| 44 | sign words | order | rule | 15 | 1 | |
| 45 | colour of sign, tint | tone | code | 44 | 1 | |
| 46 | camera's way | closed list | choices | 9 | 21 | |
| 47 | camera's width | closed list | choices | 9 | 21 | |
| 48 | camera's path, no cut | frame | code | 46 | 13 | KEY 2 |
| 49 | red burst over all at the hit | piece | code | 13 | 2 | KEY 4 |
| 50 | the marked one's face turns only at the hit and the end | piece | code | 13 | 3 | KEY 4 |
| 51 | gauge value | jobs done | code | 36 | 4 | |
| 52 | gauge stops at the deed | world | code | 13 | 1 | KEY 9 |
| 53 | order of layers, names under feet | frame | code | | 1 | |
| 54 | when board, sign, empty space come and go | plan | code | 8 | 8 | |
| 55 | which way one drifts | closed | code | 21 | 1 | |
| 56 | look of 12 things, figure, board | pieces | middle model, once | | 14 | |
Counts are by my reading of stills; those over 20 are estimates. Sum about 505: code 183, cheap (rule and choices) 185, leader about 123, pieces 14.

## KEY: which seat holds it, which check sees it lost
| KEY | what a viewer would name | seat | check |
|---|---|---|---|
| 1 | I know it, they do not | leader | line 1 is Opening mark with a secret; Cold viewer question 1 |
| 2 | one living world: camera never cuts, the marked one passes by, the body stays | leader, Crowd mover, code | World walker: no jump; marked one in the frame at least twice between line 1 and the deed; body on every map frame of its room until the call |
| 3 | the dark, two small lights drawing near | leader, piece | State change stands before the first Attack; exactly two lights in that room at the hit |
| 4 | the turned face and the hit | piece | turned face only in Attack and End; red covers the frame at the hit |
| 5 | the guilty one starts the vote and the count climbs | leader, Board keeper | first vote by the marked one; counts right; no two statements running without a vote |
| 6 | he drifts off, and it was the wrong one | leader, Sign writer | telling word in the last third of the sentence; not in the caption |
| 7 | the second hunt seen from far | leader, Camera picker | Chase before the last Attack; both in the frame all through |
| 8 | suddenly large | code | figure over 20 % of height only on the end card |
| 9 | the gauge that never fills | code | value after the deed never rises (unless jobs go on) |
The reference breaks its own KEY 5 (two statements, 8 s without any change); the design does not copy that.

## Agents
Leader (Opus, one call). Cheap workers, all Haiku, one call each: Room dresser, then side by side Crowd mover, Caption writer, Camera picker, Board keeper, Sign writer. Reviewers: Caption reviewer, Cold viewer. Code: Brief cutter, Order splitter, World walker, Table checker, Builder, Film.
Crowd mover is ONE worker: people share rooms and time. If it fails on a cold subject, give it to Sonnet before splitting it.
The twelve scenes of the catalogue are pieces and code called by the plan, not model calls. All are drawn by the pieces' writer.

## Checks code runs
Tables: 1 every moment has one caption, place, camera line. 2 only closed words. 3 states join. 4 no jump: one room a step. 5 true statements were shown; false ones marked. 6 votes: one each, none by or for one who is out; the one sent away has the most. 7 the end follows from the count. 8 captions at most 36 letters, none twice. 9 14 to 21 lines, 45 to 60 s.
Frames: 10 all captions once, in order, one at a time, at least 1.0 s + 0.045 s a letter (G). 11 nothing cut off at the frame except rooms and passing figures; captions, signs, board whole. 12 caption never on an acting figure, its name or that room's name. 13 no name on a name. 14 caption capitals at least 2.2 % of height; acting figure at least 6 %. 15 the acting figure inside the frame for the whole moment. 16 caption of a deed not before the hit; verdict not told before its letters. 17 colour of a figure the same all through. 18 camera: no step in place or speed inside the map. 19 no stretch over 3 s in which only the caption changes. 20 no treatment more than three times running. 21 last third has as many moments a second as the first, within 30 %. 22 no name or number that is not in the plan.
Then a look at 6 stills: opening, a job, the dark, the hit, the vote, the end.

## Asked and assumed
Ask: what happens in the next video; mine or admired. Assumed: admired; silent stays silent; invented story allowed; new figures, not those of the known game this looks like; English captions; one map for all videos of a run of videos may be kept, only the rooms' names change.

## Proof (to do)
Rebuild seconds 12 to 23 (KEY 3, 4, a plain finding) with a Sonnet leader from catalogue and sheet; compare row by row; then a cold subject with other people, other rooms and no weapon. Cost and seconds: not known, nothing was run.

## Unsure
Whether Haiku can keep 5 figures' places right over 21 moments. Whether 36 letters at 2.2 % fit one line (else two). Whether the story holds without sound. Whether the font is right. Whether a scene with a knife suits every user's channel.
