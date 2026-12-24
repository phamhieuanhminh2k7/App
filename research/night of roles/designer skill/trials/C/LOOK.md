# The look (measured from stills of 216 x 384; shares are of the frame's height unless said)
Frame 1080 x 1920, 45 to 60 seconds. Everything is drawn flat by code: no photo, no texture, no shadow, no gradient, no camera.

## The frame
| band | from - to | holds |
|---|---|---|
| stage | 0 - 64.6% | the heading, the piles, the huge value, people when they act |
| label row | 66 - 68% | one name under each pile, the spoken one bright, the others dim |
| caption | 74 - 77% | one line of the spoken words |
| source | 77.5 - 79% | where the value on stage comes from, and its year |
| people row | 80 - 96% | every person of the count, in the groups' blocks, five rows deep |
The stage may be empty of piles; the lower part (`band`) never changes its ground and never leaves.
Left margin 6% of the width. Piles stand on the line at 64.6%, side by side, touching both edges of the frame.

## Grounds (stage only): each belongs to a ROLE of a set of values, never to taste
| role | name | hex | text | second and third pile |
|---|---|---|---|---|
| neutral, or what people wish | cream | #f3e7d3 | #161314 | #8f836f, #292f3f |
| what people believe | blue | #2e3b60 | #f6f2e5 | #647498, #f3e7d3 |
| what is recorded | black | #09090b | #f6f2e5 | #53586c, #f3e7d3 |
| a later record | pale | #dbe6ed | #161314 | #82919d, #292f3f |
Band #191a23. Sleeping people #50586b. Woken people #f3e7d3. Spoken caption words #f6f2e5, words to come #a5abb9. Source #acb2c2.
**Carrier colour: #f75a1a** with thin lines #da5017. It belongs to ONE group for the whole video, on every ground: its pile, its value, its people. Nothing else ever wears it.
A struck value: #6e7ea5 under a thick #f6f2e5 stroke. Outlines: dashed, #a4a9b7 (dark dashes where they cross the carrier's pile).

## Letters
One narrow, upright, engineered bold sans in the DIN manner: D-DIN Condensed Bold (free); if missing, Barlow Condensed SemiBold (free). Chosen by eye, not identified.
Sentence case. No box, outline or shadow behind letters.
| what | height of a capital or digit |
|---|---|
| the first value, alone | 30% |
| the last value | 26% |
| a value landing beside its pile | 21% (18% when a pair or a year) |
| a value of a pair on lifted piles | 12 - 14% |
| a value resting inside its pile | 5 - 6% |
| a heading at a turn / at rest | 8.6% / 3.9% |
| caption | 2.3% |
| label, outline's label, source | 1.2 - 1.8% (too small on a phone in the reference: use 1.6% at least) |

## Objects
- A UNIT is a thin flat slab, seen from the side, as wide as its pile, with slightly uneven ends, so that a pile shows its lines.
- A PERSON is one flat standing figure without a face. All have the same shape; only size and colour tell them apart.
- A pile's height is computed: 0.55% of the frame per unit (100 units = 55%). All piles seen together share one scale; a scene of its own may have another scale, the same for everything in it.

## Ways in, ways out, movements (closed list)
`wipe` (new ground from the top edge down) | `fly` (units travel one after another in an arc from pile to pile) | `fall` (units drop from above) | `count` (digits run up while the thing grows) | `shrink home` (the huge value becomes the small one inside its pile) | `sink` | `rise` | `walk` (people go from the row to the stage or back) | `wake` (a group in the row lights up) | `fade` (small letters only) | `strike` | `fill` (a part of one unit) | `break` (a pile goes through its frame, a few short strokes at the corners).

## Rhythm
A change of the stage or the people row every 1.6 to 1.9 s (counted by hand). Longest stretch with neither: about 2.5 s, only when a value has just landed, and at the end. The ending holds 2 s after the last word.
A ground stays 4 to 14 s; five to six wipes in all. A value that has landed stays huge 1 to 2.5 s, then shrinks home when the next is spoken.
A huge value, year or question mark is on stage about 70% of the time.
A value begins to count 0.4 to 1 s before its word and is complete between 0.2 s before and 0.5 s after the word begins.

## Never
A second letter style; a pile without its scale; the carrier colour on another group; a legend; an axis with ticks; an icon for decoration; letters over a face or across the edge of a pile (a value sits wholly inside or wholly outside); two huge values in motion at once.
Keep free: nothing that must be read in the lowest 4%, and nothing closer than 5% to the left or right edge except piles.
Captions never leave their line, and nothing covers it.

## Not seen
Easing, movement between two stills, the exact width of a unit's uneven ends, sound of any kind.
