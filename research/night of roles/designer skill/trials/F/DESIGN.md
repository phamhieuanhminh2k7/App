# DESIGN: a story told on one map
**Designed, not proven.** Nothing was built or filmed.
- You will get: an upright video of 40 to 55 s in which one true map is the only picture; the camera falls from space to one place, lines and colours act on the narrator's words, and the end returns to the beginning.
- You will not get: this creator's pictures, words or voice; music (it was not given to me); the same smoothness of movement (I saw two stills a second).
- You give: the next script, or a recording of it. If you have them: old borders, sources, exact sizes.

## 1. What was seen
46.5 s, 93 stills, 151 words (about 195 a minute), one admired video. **The seconds in words.txt are all 0.00**: every second below is read from the captions on the stills, right to about half a second.

Layers, bottom up: space with stars (far views only) / land and water with grain and grid / owners' colours / courses / the loose area / vehicles, signs, figures / letters on the map / big year or number / caption (always, except about half a second at 41.2).

| s | words | change of picture | answers |
|---|---|---|---|
| 0.2 | Almost every | dark globe, red dot | nothing yet: opening value |
| 1.2 to 2.8 | piece of land ... somebody | countries wake one after another | "every ... claimed" |
| 3.2 | Not this one | question over the dot | the turn |
| 3.8 to 5.2 | It sits right here | unbroken fall from space to two countries | "here" |
| 5.8, 6.2 | between Egypt and Sudan | each takes its colour and name | names |
| 7.2 | In 1899 | year over the map, colours dim | number |
| 8.2 to 9.8 | one straight line across | yellow line runs along its course | named thing |
| 11.8 | Then in 1902 | closer, owners gone, red area shows, green year | number |
| 12.2 to 15.8 | a second line was drawn, because the tribes | green line creeps, two figures | named things |
| 16.8, 17.8 | dips down, bends up | line follows the words, camera follows it | verbs |
| 18.8 | So now there are two maps | ground between the lines fills | the result |
| 20.2, 22.2 | Egypt says, Sudan says | the same two areas swap colours, name of the map | sides |
| 24.2 | Because of this triangle | all else goes quiet, outline runs | "this" |
| 25.8 | ten times bigger | copies of the small area fill the big, 10 x | number |
| 27.8 | a coast on the Red Sea | ship, name of the water | named thing |
| 28.8, 29.2 | Both countries want it | two flags drop | "both" |
| 30.2 | whoever claims the triangle | area turns yellow, one flag stays | verb |
| 32.2 | this little piece | camera slides to the small area, outline | "this" |
| 34.2, 35.8 | it's Sudan's, it's Egypt's | the area is pushed over the line and back, YOURS!, NO, YOURS! | who says it |
| 36.8 | In 2014 | globe, other side | new actor, new time |
| 37.2 to 38.8 | an American even planted | plane and trail, camera falls with it | verb |
| 39.2 to 41.2 | a flag, daughter, princess | violet flag, figure, crown | one thing a word |
| 41.8 | Nobody recognised it | red cross wipes all | turn |
| 42.8 | Two thousand square kilometres | number counts up over the bare area | number |
| 44.8 to 46.2 | still, nobody wants it | unbroken way back to the globe, question | the end answers the start |
The rhythm: about 32 changes in 46.5 s (counted from the table), one every 1.5 s; nearly every one answers a named thing, a number or a verb. Never two sentences on one still picture.
Same all through: the one map, five colours with a meaning, caption place, flat things. Changes: how far the camera is, who owns what.
**Carried object:** the red area, on screen or marked in almost every view; it is dot, tip under a line, green, yellow, unit of measure, pushed thing, stage, size, dot again.
Arrives and leaves: owners' colours come and go; flags fade; the cross removes what it judged; at the end all is as at second 3.
Measured: capitals of the caption about 0.03 of the height at 0.645; year up to 0.11; number 0.06; colours in LOOK.md from the pixels.
True to: real coasts, real sizes, the two real courses, who claims what. Proof each time: the world shelf and the user's source. That ten copies really are the true ratio was not checked by me: `unsure`.

**Badly done there, not kept:** the green line creeps from 13 to 16 s while the camera stands and two unexplained figures wait; the ship runs over the water's name and a flag (28 to 29 s); captions repeat names that already stand on the map (6 s); captions cross the globe's lower edge; the lower third stays empty (kept as a safe area, but the one thing may be larger).
**Not seen:** movement between stills, easing, sound, music, voice, whether 36.2 to 36.8 is a cut or a very fast travel, whether the last picture runs on into the first.

## 2. New?
The picture is made of a drawn map. No list of workflows was given: all of it is designed here. Likely base in words: a workflow for stories on a drawn globe with a moving camera, if the app has one.

## 3. Decisions
Seats: code, rule, choices, leader, eyes. Counts are of this one video, by my reading.
| id | decided | from what | who (carries out) | depends on | count | KEY |
|---|---|---|---|---|---|---|
| 1 | the one thing of the video | whole text | leader | | 1 | |
| 2 | everything wakes except it: absence shown | "every ... not this" | leader (Globe) | 1 | 1 | KEY 1 |
| 3 | open far, end on the same picture with its meaning known | first and last sentence | leader (Travel) | 1 | 2 | KEY 2 |
| 4 | one unbroken camera, no cut | the views | code (map stage) | 3 | 6 | KEY 2 |
| 5 | when to travel, how near | sentence sort | leader | 1 | 8 | |
| 6 | which side has which colour | order of names | rule (leader's head) | 1 | 4 | KEY 3 |
| 7 | colour carried into year, line, flag, tag | 6 | code | 6 | 12 | KEY 3 |
| 8 | outsider gets a colour of his own | new actor | rule | 6 | 1 | |
| 9 | owners shown, dimmed, gone | what the sentence is about | leader | 5 | 6 | |
| 10 | a line is drawn as long as its sentence | words | code | | 2 | |
| 11 | the line follows "down", "up" at those places | verbs | rule (setter, landing words) | 10 | 2 | |
| 12 | the disputed ground is born between two lines | the two courses | leader (Course second) | 10 | 2 | KEY 4 |
| 13 | two versions on the same ground, colours swap | "says" twice | leader (Versions) | 12 | 2 | KEY 5 |
| 14 | what goes quiet before "this" | turn | leader (Stay) | 9 | 2 | |
| 15 | outline runs round "this" | pointing word | rule | | 2 | |
| 16 | the size shown with the thing itself, ten copies | "ten times" | leader (Size), code counts | 12 | 1 | KEY 6 |
| 17 | a coast becomes a ship that uses it | "has a coast" | leader | | 1 | |
| 18 | "want" becomes flags | "both want" | rule (sheet table) | 6 | 2 | |
| 19 | claiming one leaves the other | "has to give up" | leader (Owners change hands) | 12 | 1 | |
| 20 | area pushed to and fro with two short tags | "says it's ..." | leader (Handing over) | 6 | 2 | KEY 7 |
| 21 | words of the tags | meaning of the side | choices (letterer) | 20 | 2 | |
| 22 | he comes from far: globe turns, plane leads the camera | new actor | leader (Globe, Vehicle) | 5 | 2 | |
| 23 | the story on the spot: one thing a word | words | leader | | 3 | KEY 8 |
| 24 | the cross wipes it | "nobody recognised" | leader (Verdict) | 23 | 1 | KEY 8 |
| 25 | bare thing with its number before the end | number | leader | | 1 | |
| 26 | landing word of each act | words | rule (setter) | plan | 32 | |
| 27 | way in, way out | sort of thing | choices (setter) | plan | 40 | |
| 28 | caption cuts | words | rule (letterer) | | 60 | |
| 29 | names and their spelling | plan | rule (letterer) | | 9 | |
| 30 | which names need no label | what is already known | leader | | 3 | |
| 31 | places, courses, true sizes | facts | rule (surveyor), code | 1 | 9 | |
| 32 | does it look good, is the thing big enough | stills | eyes | film | 6 | |
Code rows in one line: view centres and zooms, every size and place, seconds, label places off coast and caption, dimming, tilt and drift, trail points, copy count and packing, glow, shadows: about 150.

| KEY | seat that holds it | check that sees it lost |
|---|---|---|
| 1 all but the one | leader | C9: at the last word of the scene the one thing is the only place asleep |
| 2 one camera, end = start | leader, code | C1 joins; C10 last view equals an earlier one, thing on the same spot |
| 3 colour means owner | leader's head, code | C6 |
| 4 ground born between two lines | leader | C11: area between = the two courses, appears after the second |
| 5 same ground, two versions | leader | C12: same view, only the disputed ids change |
| 6 true copies | leader, code | C7 |
| 7 pushed to and fro | leader, setter | C13: starts in one side, stands in the other at the answer, the hole seen |
| 8 small story wiped | leader | C14: one thing per word, cross last, nothing left |

## 4. Agents and abilities
Leader (opus): all SCENES and TOPS as calls, run by code. Ground surveyor (sonnet, one): what the map must hold. Letterer (haiku): captions, names and tags. Act setter (haiku): landing words, ways. Table reader (haiku): remarks on both. The rest is code. All abilities being drawn by code, there is no agent per ability. The surveyor runs before the letters are placed, side by side with letterer and setter.
The reference written as plan lines is in `reference as plan.txt` (18 scenes, 17 tops, every word in one scene).

## 5. Checks by code, each held against the reference
1. View and paint join at every line; no jump of place or speed. (reference: 36.2 to 36.8 perhaps a cut: a globe turn to another side may be the one exception)
2. Every word in one caption, in order, seconds rising; refuse seconds that are empty or all alike.
3. No letters over letters, over a vehicle, or over the one thing. Exceptions: a Verdict lies on what it judges; a caption lies on the ground or globe. (reference breaks it with the ship: a fault)
4. Capitals at least 0.028 of the height; the one thing at least 0.03 of the frame's area where it is the topic of a close view; a dot when it is too small to read. (reference: about 0.04 at 43 s, reckoned from the still)
5. No act before its landing word. Exceptions: the opening marker; a course spoken in the same sentence; the tip of the area seen at 11.8.
6. Each colour belongs to one side all through. Exception: the one thing wears a side's colour while it is handed over or owned in a version, and is `point` again after.
7. Sizes, ratios and copy counts from outlines on a map that keeps size true; within a tenth of the spoken number, else reported.
8. Every number and year spoken or in the facts. (reference shows 2,060 where the voice says two thousand: allowed only from the facts)
9 to 14: see the KEY table.
15. A visible change at least every 2 s, a line never slower than 2 s, no view over 6 s without a new act. (the reference breaks it at 13 to 16 s: a fault)
16. The second half has at least a third of the tops.
17. Nothing that matters outside the safe areas.
Then eyes on six stills: opening, first landing, biggest change, a size, a story on the spot, the end.

## 6. Assumed (correct me after the first video)
Admired, not yours. English. Scripts of 110 to 160 words. The voice is yours or the app's. The present-day map is the ground even for old stories. Flat colours stay as here, named `one`, `two`, `point`, `guest`. Labels are kept off when the caption says the same name at that moment, except the first time.

## 7. Proof
Step 0 done: the app's builder would take `flow.json`; only plain words of the reference in the planner's files; the reference as plan lines covers all 151 words once. It showed two holes: no scene for moments in which only small things act (now `Stay`), no way for a thing to outlive its scene.
Step 1 done twice, with a Sonnet as leader, $0.43 together. Every word was planned both times.
- `cold` (a town that moves away from a mine): found no damage, no carried load, views named by kilometres, colours for before and after, an end that cannot be seen from the globe. Mended.
- `cold2` (a road without an owner, whose trade leaves): used the mended rules without trouble (Damage, wells that stay, end on an earlier near view); found no dots that go out one by one, no `point` for a course, no column of animals, nothing for "belongs to nobody". Mended, **not tried again**.
- Still open: seasons, "under the ground" (piece not drawn), towns without outlines, and that every old place is `unsure` until the user gives a source. A Sonnet writes long ideas and many fact lines: the splitter must cut them.
Left for the builder: step 2, rebuild words 61 to 101 (about 11 s, from 18.8 to 29.8: KEY 4, 5, 6 and the plain stretch 80 to 84), planned by a cheap leader; step 3, compare row by row; step 4, film the text of `cold2` (a road with no owner); step 5, dollars, seconds, faults.
