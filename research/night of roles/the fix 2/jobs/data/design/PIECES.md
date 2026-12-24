# Pieces to draw once (Sonnet writes them; no video needs a new one unless `missing` says so)
Form for all: `draw(t, box, settings, anchors)`. `anchors` = word numbers and `after word` moments, turned into seconds by code. `box` = the stage. Every piece states what it takes over and leaves (the states of `CATALOGUE.txt`), and gives the exact place, size and colour of every unit, person, value and outline at its last frame: the next piece starts from that list.

## The base (all in the first video)
| piece | what it shows | settings | moves |
|---|---|---|---|
| unit store | the N units, each with a number of its own; which pile it lies on | whole, ground | fly, fall, sink, rise |
| people store | the N people, each with a number; in the row or on the stage, never both, never neither (or `leaving`) | groups, awake group | walk, wake |
| big value | digits that count, land and shrink home; also a year or a question mark | value id, colour, size word: first, landing, pair, rest | count, shrink home |
| ground | the stage's colour with its wipe from the top | role | wipe |
| band | label row, caption with spoken words bright, source line | from tables | fade |

## The stage pieces
| piece | what it shows | settings | takes -> leaves | KEY | first video |
|---|---|---|---|---|---|
| big opener | value with its people in one line under it | value, under | empty -> one value | K4 | yes |
| answer holder | value and a dashed empty place, two small labels, question mark | value, hidden value, mark | one value -> value and empty place | K4, K5 | yes |
| value striker | grey value, one thick stroke | value | same -> value and empty place | - | yes |
| crowd opener | all people in rows, near ones large and dark, far ones small and pale | way | any -> crowd | K3 | yes |
| pile maker | units fall on one pile, counter | whole, people | crowd -> full pile | K1 | yes |
| share dealer | units fly to the groups, or from group to group; remainder stays | set, order, last | full pile or group piles -> group piles | K2 | yes |
| level marker | piles sink, dashed outlines with labels stay, heading large then small | old set, turn | group piles -> outlines | K6 | yes |
| pile raiser | piles grow through or under the outline | set, groups, over | outlines -> piles with outlines | K6 | yes |
| gap asker | question mark over the empty label | group | piles -> open question | K5 | yes |
| unit close-up | one unit as a large disc, a part filled by the value, its people under it | value, group, shape | open question -> one unit | K7 | yes |
| set recall | the set's piles at once, the year | set | one unit -> group piles | - | no (plain: piles without the year) |
| year mover | year counts, dots join up, how long after | from set, to set | any -> year | - | if the script has two years |
| people regrouper | people walk into new blocks with their sizes | old set, new set | any -> people groups | K3 | if the people are divided twice |
| pile lifter | two groups on their piles, true to scale, many small people against few large ones | two values, first | people groups -> lifted pair | K9 | if two groups are set against each other |
| frame breaker | frame, pile fills it, value hidden, pile goes through, corners bend, outline of the lower value, closing line in the pile | lower, higher, hidden | any -> framed pile | K8, K10 | yes |

For OTHER subjects of this kind, not in the reference, drawn only when `missing` names it: `row of piles` for five to eight groups; `one pile of people` when people are the thing shared; `unit split` when a unit is divided among three or more.

## Objects to ask the shelf for
1. One flat standing figure from the front, no face, one colour, readable at 1.5% of the frame's height. 2. The same figure in two walking poses. 3. A thin slab seen from the side with uneven ends (code can draw it). 4. The same unit seen from the front as a disc (code).
Figures: code can draw them from a circle and rounded boxes. Fetched ones need a licence. None is taken from the reference.

## Missing
| what | without it |
|---|---|
| tool `facts_check` (table, sums, every spoken number found in the table) | wrong numbers may be drawn: the kind falls. Build first |
| tool `number_words` (spoken number -> value and word numbers) | landings must be set by a worker: more faults |
| tools `plan_split`, `stage_check`, `stage_build`, `stage_film` for this kind | nothing runs |
| the pieces above | plain: heading, big value and caption alone; loses eight of ten KEY pictures |
| font D-DIN Condensed | Barlow Condensed: near, digits a little rounder |
| a voice with word seconds | assumed to exist in the app (not looked at); if not, the user gives a recording |
| a way to hear | nobody checks how a value's word is spoken, or any sound |
