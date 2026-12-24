# PIECES: what is drawn once for the kind
Form of a piece: `PIECES["Name"] = (call, kit) => ...` plus `PIECES.always`. It schedules things at `kit.t(word)`; the world is ONE set of thing ids that live through the whole film. Made for 45 to 60 s, 12 to 17 captions, 4 to 6 people, 80 words. Shorter script: walks between captions go first, then `Look back`; never the hit, the count or the end card.

## New sorts of picture (own `KINDS` entries)
| kind | what | states |
|---|---|---|
| `room` | box, lamps, tiles, objects, name plate, from `map.json` | lit, dim, red |
| `corridor` | strip with dashed line | lit, dim |
| `person` | one flat drawing in any person colour, name tag below | standing, walking (4 steps), working, true face, lying, drifting, arms up, back turned |
| `light circle` | soft round light cut out of the dimness | on, off |
| `object` | the back-wall things, also as something that can be taken | there, gone, ringed, in a hand |

## PIECES.always (never called)
The map at one scale and shift (`camera`: follows the acting person, wide when two rooms apart matter), captions (whole line, two lines before shrinking), the work bar, name tags, and **the world table**: for every second, who is in which room, computed by the story replay. A piece reads places from it and never sets one.

## The pieces
| name | shows | settings that change the drawing | leaves in the world table | KEY rows | first video |
|---|---|---|---|---|---|
| Cast reveal | all at the round table, push in | an empty spot stays | - | K1 | yes |
| Walk | path room to room; `trailed`: the second one room behind | turns back halfway | rooms | K7, K9 | yes |
| Task | hand out, sparks, small bar, shared bar +1 share | undone: bar goes back; pretended: shared bar does NOT move | bar | - | yes |
| Power cut / Power back | dimness, circles / light | room after room | light | K2 | yes |
| Attack | step up, true face 0.5 s, rays, frame reddens; one lies there | misses; doer not seen: rays only, no figure | lying | K3 | yes |
| Unmask | visor changes | clean: back to blue | face | K3 | first cold text |
| Hand over | thing leaves its shelf, travels in the hand, is set down | swapped: two cross | place of the thing | K9 | first cold text |
| Find | walks in, stops, reaction | empty place: dashed outline where the thing was | - | K10 | yes |
| Show clue | the camera goes to the clue's room, a thin ring, 1.5 s | the six clue kinds, each its own small drawing | marks `clue:<id>` | K11 | yes |
| Alarm | striped band, everybody at the table | false: band greys | all at the meeting place | - | yes |
| Testimony | list slides up, row marked, the lost crossed out | nobody answers: three dots | - | K5 | yes |
| Look back | window 0.80 wide in the empty lower part of the list, plays the act small with the same drawings | only claimed: broken edge; false: struck through | - | K6 | yes |
| Vote | token hops to the row, tick, count, yellow on the leading row | taken back; for nobody: token falls below the list | votes | K4 | yes |
| Thrown out | void, turning figure, typed truth | not said: line stops after the name | gone | K6 | yes |
| Nobody goes | tokens fall, list slides down | - | - | - | first cold text |
| Regroup | those left at the table, dashed spots for the lost | two groups | - | K10 | yes |
| Comes back | steps out of the dark or a door | - | back | - | later |
| Quiet place | one room held, slow push, ring | empty / full | - | - | first cold text |
| End card | red ground with rays, huge figure, verdict, truth | group: `good` green ground, all small in a row; nobody knows: night ground, back turned | - | K8 | yes |
| Hidden way | not drawn | | rooms | - | no |

## Which things take a plan's head names
`one thing` = that person or object: the camera prefers it when two rooms compete, and it stands in the last picture. `last picture` = the huge figure of the End card. `secret` = code refuses culprit red, true face and an unhidden Attack before the line where it is told (`told at the start` = the first line).

## Clues on the frame
Each clue is a thing with the id `clue:<id>` and reports kind, room, who or what, box, opacity; a person reports id, room, state. The kit must be able to draw the same frame WITHOUT one id (check F4 in `STORY CHECKS.md`). Garments: four drawings on the figure and four as a piece on the floor.

## What every piece reports
Each letter as LINE (captions), LABEL (rooms, rows, stripe, verdict, truth), TAG (names under people, percent), MARK (ticks, counts, crosses). Tags for the checks: `name tag`, `work bar`, `light circle`, `look back window`, `vote token`, `typed truth`, `hit`, `alarm stripe`, `leading row`, `acting person`, `room of the act`. A row of equal floor tiles, lamps or stars is one pattern. `kit.fault()` when a person has no path, a room no such object, or more than 7 people.

## To ask the library for (plain words)
Flat, thick dark outline: a small space-suit figure with a round helmet (the user's own drawing first), breakfast table, plant in a pot, screen with bars, control desk, bed with heart monitor, wooden crates, engine with a fan, glass water tank, glowing core, wire panel, round table with a red button, a cup, a key, a bag, a short blade. Font: Archivo Black (free).

## Missing
- **Caption clock**: without it captions have no seconds, for there is no voice. Needed before the first video.
- **Frames against the table** (F1 to F8): on paper only. The story check itself is written: `check_story.py`; the replay's places per beat are inside it and must be handed on to the page builder.
- A `checks` runner in code, and an exception by tag: names under people are smaller than `least_letter` on purpose.
- The user's own drawings of figures and objects. Without them the drawer makes them; the look will be near, not the same.
- Sound: none was given; the video stays silent.
