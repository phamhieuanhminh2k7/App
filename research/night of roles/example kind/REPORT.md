# The example kind: a talk with a picture for every named thing (night of 24 December 2026)

For the owner, in 12 lines:
1. Built and run: 22 small agents (scene pieces), one Opus plan, Haiku fills and checks, code places, times and checks.
2. Watch `video v1.mp4` (49 s, landscape, silent). The speaker is a grey STAND-IN until your own footage comes.
3. Price: $0.14 per video minute (your goal: $2). The Opus plan is 94% of it, all the Haiku work 6%.
4. Clock for one making: plan 34 s, agents 36 s, drawing 2 minutes.
5. Of 22 agents 12 worked in this video, 10 cost nothing.
6. New or changing kind: Opus plans, always (your rule). This kind is new tonight, so v1 is Opus's plan. The rest of this is a test.
7. Your two ways of sharing: "Opus takes its kinds first, Sonnet does the rest" beat "Sonnet first and passes up": it got back 11 of 35 of Opus's better choices against 5 (router) and 2 (passes up as it goes).
8. But no mix was clearly cheaper than Opus alone ($0.08 to $0.12 a plan against $0.10), because Sonnet's own plan already costs $0.06.
9. Sonnet alone is as good as Opus at the idea of a picture. It is worse at the slanted word of a sentence with a number or a "not", and it stays on the speaker when a thing was named.
10. Fixes by a note: see the table; the slanted word costs next to nothing, a new idea about two cents.
11. Against your example: the grey pages and the rhythm are close; the footage half is far (no real person, no cut-out, flat room).
12. Judged from still pictures only. Nobody watched it move; nothing is heard. The fonts are Windows' own (a product needs free ones).

## The catalogue (one line each in `catalogue.py`)
footage: talk*, punch_in*, words_beside*, word_behind, face_brackets, pop_tags, counting_card, head_labels, speaker_crowd, speaker_army, still_place
page: big_word, tick_list, name_badges, flow_drawing, speaker_page, one_object, object_row, giant_tiny, shape_of_many, tangle_arrow, phone_playing
between moments: cut, flash, blur, whip. (* = code only, no model.) All are built (`engine.js`); settings have ONE fixed form per piece.
In v1: called (Haiku + reviewer) counting_card, face_brackets, head_labels, object_row, one_object, shape_of_many, speaker_page, still_place, word_behind; code only talk, punch_in, words_beside; not called 10.

## What the speaker pieces need when real footage comes
`engine.js` has one stand-in: `room()`, `person()` and `faceBox()`. Replace them by: the footage frame, the see-through frame, the face box.
| piece | from `face.py` | from `cutout.py` |
|---|---|---|
| talk, punch_in, words_beside | face box every 0.5 s (zoom centre, free side for the words) | nothing |
| face_brackets, pop_tags, counting_card | face box (corners, spots, side of the card) | nothing |
| head_labels | face box (where the curves start) | only if the curves must run behind him |
| word_behind | face box (how high the word sits) | see-through frames for those seconds |
| speaker_page | face box | see-through frames (shown black and white) |
| speaker_crowd, speaker_army | face box (where he stands) | see-through frames (crowd: copies of him, tinted) |
| phone_playing | face box (framing inside the phone) | nothing |
Still missing: code that reads those two files into the engine (not written), and a `head_labels` that avoids a face not in the middle (only tried on the stand-in).

## Price (API prices; my own work as lead is not in it)
| seat | calls | dollars | per video minute |
|---|---|---|---|
| orchestrator (Opus, one plan) | 1 | $0.104 | $0.127 |
| the 9 agents (Haiku) | 14 | $0.0042 | $0.005 |
| their reviewers (Haiku) | 12 | $0.0030 | $0.004 |
| code (join, places, checks, drawing) | 0 | 0 | 0 |
| total | 27 | $0.111 | $0.136 |
Written once, not per video: the sheet of the kind (Opus, $0.097); the engine and pieces (my work, many times a video's price). All model calls of this night's tests: 145, $2.68.

## The idea test (four scripts, 78 moments; judged by ME, on shuffled sides)
Plans, per script of 49 s: (a) Opus + skill $0.104, 34 s; (b) Sonnet + skill $0.054, 26 s; (c) Sonnet + skill + sheet $0.065, 33 s; (d) Haiku + sheet $0.010, 86 s.
Main script, idea by idea (my marks: C clever, L literal or plain, W wrong, - stays on the speaker):
| words | a Opus | b Sonnet | c Sonnet+sheet | d Haiku |
|---|---|---|---|---|
| only one | giant "only" behind L | brackets "only one" L | - | - |
| every question came to me | brackets "me" L | jobs join his head C | labels hang on him C | brackets, no label W |
| invoice / charge / customer | labels to his head C | same C | same C | list of questions L |
| made me important | cut-out, "important" C | - | - | - |
| bottleneck | giant word behind L | huge word L | cut-out + word L | giant word L |
| couldn't take a holiday | room of desks, empty C | words beside L | - | - |
| something boring | words beside L | - | words beside L | - |
| somebody asked a question | figures make "?" C | words beside L | - | figures make "?" C |
| wrote it once | giant "once" L | a desk L | one sheet lands C | - |
| two hundred pages | two piles, "200" L | pile rises L | same pile, now high C | huge pile, tiny man W |
| phone went quiet | phone, screen dark L | dark still place L | - | phone under "quiet" L |
| three weeks, four days | card falls C | badge, then card L | card falls C | woman under "four" W |
| memory does not grow | - | - | words beside L | huge "memory" W |
| your company | office tower L | - | (words go on) - | words beside L |
| a page does | giant "page" L | huge "page" L | paper pile grows C | huge "page" L |
| write it down once | - | desk again W | - | paper pile, "once" L |
| while you sleep | the empty desks return C | - | room of paper piles W | - |
Count of C / W: a 6 / 0, b 3 / 1, c 6 / 1, d 2 / 4. (d's sheet-only plan is the only one with many wrong ones.)
`ideas.png`: five moments, Opus against the cheapest plan I would accept (c). c leaves two pictures' places to the speaker and puts words on an object twice.

### Where Opus did better than Sonnet (c), by kind -> `abilities.md`
| kind of decision | differ | Opus better | Sonnet better | same |
|---|---|---|---|---|
| the idea of a picture | 21 | 7 | 8 | 6 |
| picture or stay on the speaker | 17 | 6 | 5 | 6 |
| slanted word | 38 | 17 (13 of them: a number or "not") | 12 | 9 |
| huge word | 12 | 5 | 4 | 3 |
| way in (cut, flash, blur, whip) | 17 | 0 | 3 | 14 |
| rhythm (code counts, 78 moments) | - | Opus 54 pictures, held over 6 | Sonnet 49 pictures, held over 13 | no piece twice in a row in either |
| handover of movement | not measured: this kind cuts | | | |
A second Opus run repeats 27 of Opus's 35 better choices, so most of the difference is Opus's own and not chance. 27 is the fair ceiling.

### Who plans what (per plan of one script; 35 = Opus's better choices, 29 = Sonnet's better ones)
| design | $ a plan (of it Opus) | model seconds | decisions Opus got | Opus's better got | Sonnet's better lost |
|---|---|---|---|---|---|
| Opus alone | $0.102 (0.100) | 57 | all | 35 | 29 |
| Sonnet+sheet alone | $0.061 (0) | 28 | 0 | 0 | 0 |
| e: Sonnet plans, Opus says keep or rewrite | $0.106 (0.045) | 40 | 78 looked at all | 3 | 10 |
| f: Opus takes its kinds first, Sonnet the rest | $0.082 (0.024) | 39 | 10 | 11 | 21 |
| g: Sonnet router with the abilities sheet | $0.116 (0.042) | 43 | 15 | 5 | 4 |
| g2: router, own judgement | $0.092 (0.024) | 35 | 2 | 0 | 0 |
| h: Sonnet straight through, passes up, with sheet | $0.082 (0.034) | 31 | 7 | 2 | 19 |
| h2: same, no sheet | $0.055 (0.006) | 27 | 0.2 | 1 | 22 |
(Seconds add the calls up; on the clock f is Opus 7 s then Sonnet 33 s.)
- **His two choices:** the first one (f) won over Sonnet first: 11 against 5 (g) and 2 (h), and f is cheaper than g. It is not what he preferred.
- **Why passing up did so badly:** asked for one decision with Sonnet's plan in front of it, Opus mostly agrees with Sonnet (g: 19 of Opus's better spots were put before it, 5 came out its way; e: it saw everything and got 3).
- **Sonnet does not know what it cannot do:** without the sheet it passed up almost nothing (g2: 2, h2: 0.2 a video). What it kept and should have passed up: nearly all.
- f, h and h2 ran Sonnet anew, and a new Sonnet run answers differently by itself: their "lost" column is mostly that, not the passing up.
- Cheap flags without Opus, of 35: a number or "not" in the sentence finds 13 (slanted word); two Sonnet runs disagreeing finds 17 (but they disagree on 65 of 78 moments, so it flags nearly all); "Sonnet stayed on the speaker" finds 6; all three 29. "A reviewer refused twice" found none: reviewers only refused settings, never an idea.
- Limits: one judge (me), shuffled but I had seen script 1; the abilities sheet was tested on the same scripts it was counted from, so f, g and h are flattered.

## Three fixes by a note (stills: `fixes.png`)
Each on a copy of v1. A Haiku reads the note and says who is needed; only that one is called; code redraws (a whole new video: 2 minutes).
| note | who was called | dollars | model seconds | result by stills |
|---|---|---|---|---|
| "another idea for 'I couldn't take a holiday'" | Haiku router, Opus (that one moment), phone_playing agent + reviewer | $0.052 | 29 | changed only that moment, to a phone with him playing in it; a WEAK idea; it first printed two words twice (engine repaired; the small line now reads broken: "I take a") |
| "less pictures, it is too busy" | Haiku router, Haiku editor, code | $0.0006 | 6 | four pictures went back to the speaker |
| "the slanted word in line 3 should be 'me'" | Haiku router, code | $0.0002 | 2 | done, nothing else changed |
The new idea is dear because Opus got the whole skill and catalogue again for one moment; a short prompt would be about a third (guess).

## The honest gap to the example, and what closes it
| gap | closes with |
|---|---|
| no real face, hands, camera views; the room is flat | your footage |
| no cut-out yet in the engine (word behind him, crowd, black-and-white page are on the stand-in) | wire `cutout.py` and `face.py` in; heavy for this PC, only for the seconds used |
| objects smooth and few (13), no place pictures | more objects (about 40, a guess), finer ones |
| his moves are richer: pages build in 3 steps, a tower woven through a name, a phone zooming | more pieces, a better hand on each (a day of a strong model, guess) |
| pictures hold up to 7 s in places; 24 changes a minute against his 35 | shorter moments in the cutting code, more punch-ins |
| where a word is giant behind him the small line reads broken ("A does.") | keep the word in the small line too, smaller |
| "21 days" for "three weeks" on the card | a card that counts in two units |
| stills only; movement, easing, sound not judged | you watch it |
My guess: the pages are about two thirds of the way, the footage parts a third.

## A "package for others to test" would have to hold
1. The engine with free-licence fonts (a narrow bold and a serif); today it uses Windows' Bahnschrift and Georgia.
2. The object library, made by our own code, and the way to add one.
3. Their video in: transcript with word seconds (the app has it), the face place and cut-out tools with their models and licences, run on their PC.
4. The catalogue, the orchestrator's skill, the sheet of the kind, and the checks; their own colour and name mark.
5. A page to watch it, leave a note, and see the price; a ceiling on spending; their own Claude key or account.
6. Tried first on three strangers' clips: none has been tried on a single real one.

Files: `talk.py` (scripts), `catalogue.py`, `engine.js`, `render.mjs`, `pipeline.py`, `shoot.py`, `fix.py`, `experiment.py`, `judged.py`, `designs.py`, `noise.py`, `runs/` (every prompt, answer and ledger). `pieces.png`: the pieces v1 did not use.
