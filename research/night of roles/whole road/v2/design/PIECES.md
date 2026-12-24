# PIECES: what is written once for the kind, what is drawn per video, what is missing

No piece is written yet. In CATALOGUE.txt the lines are NOT marked "not drawn", because the leader would then see an empty list and plan.txt could not pass. Whoever builds adds the mark to each line whose piece is not in the first build.

## Shared parts (first)
| part | what it does |
|---|---|
| Being | draws one drawing file in one form at a place and size; puts the face on its slot (11 moods = eyes, brows, mouth; looks at a point; blinks), two thin arms with hands that reach a point, sway. Changes: grey share 0 to 1, swell, shrink, wrinkle, shake |
| Place | 2 or 3 layers of a place in well / harm cold / harm hot / rest colours, ground cut open below, things falling or drifting, one tiny side creature |
| Ledger | per id the form, grey share, last mood; carried from line to line |
| Caption | group of 2 to 4 words, spoken word in `voice`, middle at 0.75 |

Which head name lands on what: `hero` = the Being of that id, tag `hero` in every view, also its hollow outline, both halves of Split view and its small picture on a Sheet or Board. `trouble` = the Being, tag `trouble`; Watcher is always this id. `sign` = the Being, tag `sign`; only Sign and Stand may show it. `ends: like the start` = the last line takes place, forms and layout of the first still of line 1, with Watcher.
Other tags for the checks: face, target (first target of the line), caption, spoken_word, cross, tick.

## Abilities
(F = needed for the first video, the stretch and the cold subject of DESIGN.md; settings are those of the catalogue)
| name | shows | states | moves on act_word | KEY | F |
|---|---|---|---|---|---|
| Stand | one Being whole, or its empty place | wide | gesture | K1 | F |
| Face close | the Being at 2.2 times, face at 0.35 of the height | close | face change | K1 | |
| World turn | Place A to B behind the same Being | wide | an uneven edge crosses in 0.6 s, or the light fades | K8 K9 | F |
| Beside others | Being and 1 to 3 others on one ground | wide | arrive, leave, show what they have | K1 | F |
| Cut open | hollow outline on `outline` ground, level with a small wave; dashed mark | cut open | level reaches its end on the word | K4 | F |
| Step inside / Step out | round window with white rim on the Being, grows to the whole frame / the reverse | inside / close | the window passes the frame's edge | K4 | F |
| Pull back | the small thing repeated in rows, 1 to over 1000, or reverse | many | distance grows, slows at the end | K4 | F |
| Chain | column or row of one crowd Being hand in hand, endless at both ends | inside | run, stop, pale, let go (gap opens, the two at the gap throw up their arms, burst) | K2 | F |
| Route | lines, or beings along them, drawn from slot to slot | wide | the tip arrives, or stops, or some stay | K2 | F |
| Meet | two Beings, hands on each other or not | wide | grip closes, opens, pushes, swallows | K2 | F |
| Surround | 4 to 8 small Beings round one, small things travel between | inside | the one swells, wrinkles, hardens | K2 | F |
| Grow | one Being changes size against its neighbour | wide | size | | F |
| Shed | up to 80 copies of one part leave the Being and pile at its foot, or return | wide | burst, then fall | K8 | |
| Split view | two halves, same Being in two forms, same act, two amounts | side by side | amounts part; tick | K6 | F |
| Trial | two holders with faces, gauge between | side by side | one changes | K6 | |
| Sheet | paper on a desk, two small ways side by side | sheet | cross, then tick | K6 | F |
| Board | teacher Being with stick, sheet on two strings unrolls, 2 to 4 numbered pictures | board | unroll | K5 | |
| Cover | layer creeps round a Being, a small one bumps on it | inside | bump lines | K2 | |
| Stand in | one object on turning rays, label on it | card | lands with a squash | K7 | F |
| Open up | flaps of a closed thing open, someone inside | close | flaps | K7 | |
| Size beside, Time run | see the catalogue; the reference has neither | wide | | | |
| + Sign, Watcher, Thought, Hand, Step badge, Label, Mark, Number tag | see the catalogue | | pop, sink, one stroke | K3 K5 K9 | F except Step badge |

A missing ability in a first film: Stand with the same targets and captions (code), and the report says so.
A text shorter than 60 words: no Board, one Pull back at most, hero back after every inside line. Made for 100 to 150 words.

## Drawn per video (the drawer): 8 to 14 beings, 4 to 8 places
The hero first, in all its forms: most of the picture depends on it. Then the trouble, sign, crowd; then others and places. The form of a drawing file is `assets_note` in design.json.

## To ask the library for, then make by code, then find online with licence
Flat outlined everyday things: suitcase, glass with straw, thermometer, pencil, mug, eraser, paper with tape, spectacles, stick, thought cloud, hat, scarf; crystals; clouds, moon, sun; rows of far trees; fonts Open Sans ExtraBold and Patrick Hand.

## Missing
- The drawer's skill: no such skill lies in the app. Its order stands in flow.json, untested. Without a good hero drawing this kind fails.
- A tool that measures a drawing's slots and refuses a face slot outside the body: without it faces slip.
- Sounds: the reference was given without sound; nothing planned.
- Checks of the design are not run by any tool yet (the skill says so).
