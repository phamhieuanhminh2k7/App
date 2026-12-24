# PIECES: what is drawn once, what is fetched, what is missing (nothing here is built)
One form: `draw(t, box, settings, anchors)`. `anchors` are word numbers that code turns into seconds. Settings are closed words, ids from the ground table and short strings. Each piece says what it takes over and leaves (as in CATALOGUE.txt).
Made for 110 to 160 words. Shorter script: tops go first, then the size comparison, then one travel; the opening, the biggest change and the last view stay.

| piece | shows | settings | takes over -> leaves | moves | KEY | first video |
|---|---|---|---|---|---|---|
| map stage | globe, region, close, ground as ONE continuous map, with coast glow, grain, stars | centre id, view, paint | any -> any | travel, drift, turn | K2 | yes |
| waking | countries light up, all but one | order: spread, random; except id | bare -> awake | fade in steps | K1 | yes |
| owner paint | an area takes a side's colour | ids, side, bright or dimmed | any -> owned | spread, drain | K4 K7 | yes |
| course | a line on its real points, thick, glowing | id, colour, erase, move, break | any -> same | draw, undraw, morph | K3 | yes |
| between | the ground two courses leave between them | two course ids | same -> same | spread | K3 | yes |
| versions | the same areas, two owners by turns | side, name | any -> owned | spread | K4 | yes |
| loose area | an area leaves its hole, slides, comes home; the hole stays to be seen | id, to side, to and fro | close -> close | slide, lift | K6 | yes |
| copies | copies of the small area at true scale fill the big | two ids, count | any -> same | drop in, 8 to 12 a second; over 40 copies becomes a grid | K5 | yes |
| shape change | one outline becomes another | id at two dates, trace on or off | any -> same | morph | | no |
| damage | cracks, flood, dryness, fire, cover, hole; and healing | which, whole or part | any -> same | spread, morph | | no |
| moving away | many small things leave one outline and fill another | what, from, to | any -> same | stream | | no |
| under and over | the ground cut open from the side | depth, what lies there | close -> ground | open, sink | | no (`not drawn`) |
| arrows | flows between two places | from, to, stronger or weaker | region -> same | stream | | no (`not drawn`) |
| marker, year, number, name, speech tag, verdict, outline | as in the catalogue | short string, side | top | pop, count | K7 K8 | yes |
| vehicle | six vehicles from above on a course with a trail | which, there, back, stops short, carries what | top | ride | K8 | plane, ship |
| sign | eight things that are planted | which, whose colour | top | drop, fall | K8 | flag |
| figures | round head on a block, badge | number, badge | top | pop, walk, part | K8 | yes |

The cold texts also asked for: a pack animal, a line of vehicles, dots that go out one by one, a course that fades to a trace, a building carried on a truck, two kinds of goods that can be told apart.

## To fetch (free shelf first, then the web with its licence)
- world outlines of today: countries, coasts, lakes, rivers, towns (Natural Earth is public domain as far as I know: check the licence and the version). Its borders in disputed places are one party's view: the plan says which side.
- finer outlines for one town or island (OpenStreetMap asks to be named on screen or in the description).
- old borders, old shores: no safe shelf known to me. The user gives a picture or a source, else a stand-in marked unsure.
- fonts: Noto Sans Black, Barlow Semi Condensed, Gelasio (free as far as I know: check).
- six vehicles from above, eight signs, five badges: made by code as flat forms.

## Missing tools (none exists in a general form)
| tool | must do | without it |
|---|---|---|
| voice_words | voice or recording to words with seconds; refuse empty seconds | nothing moves on its word: no video |
| cut_script, split_plan | number words; one order a worker; views must join | done by hand, slower |
| fetch_shapes | names to outlines, area between two courses, true sizes, a map that keeps sizes | no map: the kind cannot be made. First to build |
| check_tables | the list in DESIGN.md | faults are found in the film |
| build_map_scenes | tables to places, sizes, views, seconds | no video |
| film_scenes | frames, frame checks, six stills, join the voice | no video |
Sound was not given: music and effects are left out and must be decided by somebody who hears.
