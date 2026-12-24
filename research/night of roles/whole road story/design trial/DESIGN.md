# DESIGN: Secret on the map. Designed, not proven.
**What you will get:** a silent upright video of about a minute: a new little mystery on your map, with captions, a vote, and an ending that differs each time.
**What you will not get:** sound, new rooms by themselves, or a proof that it is good: nothing was drawn or filmed yet.
**What you give:** one line for the story (or only "new"); if you have them, your own drawings of the figures and objects.

## What was seen (60 s, 120 stills, one video, the user's own)
Layers, bottom up: night sky (always except the end) / map with rooms and corridors / things and people with names / dimness, light circles, red (sometimes) / list of suspects (22.5 to 40 s) / stripe (21.5 to 22.3) / work bar (whenever the map is) / caption plate (nearly always).
| s | change | what it answers |
|---|---|---|
| 0 | wide map, group at the table, push in | opening |
| 2.5 to 5 | the culprit leaves, camera follows two rooms | "is the impostor", told at once |
| 6, 8.2, 10.4 | next room, somebody works, bar 0 to 67% | each a caption: name, work, thing |
| 12.8 | dark, circles of light | the lights |
| 13 to 14.5 | the culprit walks to the one by himself, face turns | silent, before the caption |
| 15 | burst, red frame; the caption appears ON the hit | the attack |
| 16 to 17 | he walks back, light returns, he stands beside a witness | same caption |
| 17.3 to 19.5 | another walks through and stops at the body | no caption |
| 21.5 | stripe, then all at the table | the report |
| 22.8 to 31.5 | list, nothing moves | two claims |
| 31.6, 33.8, 36, 38 | one token each, count 1, 2, 3, then 1 elsewhere | a name and a colon |
| 40 to 44 | void, turning figure, line typed: not guilty | thrown out |
| 44 to 50 | three left; one walks, the culprit one room behind | he still hides |
| 52 | second burst, now in the light | again |
| 57 | red ground, huge figure, verdict | the end |

Same all through: map, drawings, one colour a person, one letter, one caption plate. Changes: who is where, light, which of four grounds. World state: the viewer knows the culprit from second 1; nobody else ever does. One carried thing: the culprit walks through the whole film and is in sight at every mistake about him.
Counted: people 5, 4 (15 s), 3 (40 s), 2 (52 s); votes 3 and 1, true to the tokens; bar 67% after three works and never again.
**Done badly, not kept:** 8.7 s of a still list (23 to 31.5); 4 s of a still room (53 to 57); the claim "was with him before the dark" was not seen on the map, and it quarrels with the next claim; the voted-out one is not visible at the table at 22.5; one figure covers another at 17.5; captions shrink to about 0.022 of the height; the bar loses its meaning after 13 s.
**Not seen:** easing, walking steps, sound, whether the list trembles, the name of the lower left room (`REACTOR` in `map.json` is a guess), the things in DOCK beyond one crate.

## Is it new?
The picture is made of a drawn world seen as a map, with a list and two full-frame cards. No list of workflows was given, so all of it is designed. Likely base, by its name only: the user's workflow for shorts of this kind of game, or `explainer-2d` for drawn figures.

## The story comes first
`STORY FORM.md` (one table), `STORY CHECKS.md` (S1 to S20 on the table, F1 to F8 on the frames), `check_story.py`, `story example.json`. In the table below `writer` is the leader's first call. The reference itself would NOT pass: its first claim was never seen, its light goes out without a cause, and it shows no clue at all.

## Decision table
| id | decided | from what | who (carried out by) | depends on | count | KEY |
|---|---|---|---|---|---|---|
| D1 | the viewer knows the culprit at once, the others never | story | writer | - | 1 | K1 |
| D2 | who is believed wrongly and why | story | writer | D1 | 1 | |
| D3 | caption lines | story | writer | D2 | 16 | |
| D4 | who is where, who saw what | facts, map | code (replay) | D2 | all | |
| D5 | a line becomes this ability | caption, facts | leader | D3 | 16 | |
| D6 | what is laid on top (walks, light, look back) | gaps between captions | leader | D5 | 5 | |
| D7 | the carried person | whole story | leader | D1 | 1 | |
| D8 | the culprit in sight at the others' mistakes | D7 | leader, writer | D7 | 4 | K9 |
| D9 | dark: only circles round the living | setting | rule in the piece | D5 | 1 | K2 |
| D10 | the face turns half a second before the hit | hit word | rule in the piece | D13 | 2 | K3 |
| D11 | a token per voter, count and yellow row true | votes | code | D4 | 4 | K4 |
| D12 | the lost stay crossed out in the list | world table | code | D4 | 1 | K5 |
| D13 | the word an act falls on | caption | rule (act setter) | D5 | 18 | |
| D14 | caption appears with the hit, not before | hit | code (clock) | D13 | 2 | |
| D15 | "not guilty" typed while the figure turns | truth | rule (letterer), piece | D11 | 1 | K6 |
| D16 | the second attack: trailed one room behind, in the light | D5 | leader | D7 | 1 | K7 |
| D17 | the red ground kept for the last picture, huge true face | ending | leader (piece) | D7 | 1 | K8 |
| D18 | fewer at the table each time, places stay empty | world table | code | D4 | 3 | K10 |
| D19 | reaction, manner, gesture | setting | choices (act setter) | D5 | 8 | |
| D20 | stripe, titles, truth lines, verdict | facts | rule (letterer) | D5 | 6 | |
| D21 | who sees the body first | rooms | writer | D4 | 1 | |
| D22 | order of votes, the lonely one last | story | writer | D2 | 1 | |
| D23 | opening caption high, later ones low | line number | code | - | 2 | |
| D24 | a claim shown again as a small picture (new, repairs the dead stretch) | claims | leader | D4 | 2 | |
| D27 | clues as pictures, each leaving several, together one | story | writer; checked by code | D1 | 2 to 4 | K11 (new) |
| D25 | wide view when two rooms matter | distance | code | D4 | 4 | |
| D26 | do two things cover each other | frame | eyes, turned into code | - | all | |

Code rows in one line: room places, paths, camera, seconds, walks, colours by person, bar, counts, crosses, dimness, plates, line breaks, fades: about 200 single decisions, no model.

**KEY, seat and the check that sees it lost:** K1 writer; plan check (`secret`). K2 piece; `light circle`. K3 piece; prose 3. K4 code; `vote token`, `leading row`, prose 1. K5 code; prose 1. K6 letterer; `typed truth`, reviewer. K7 leader; prose 4. K8 leader; prose 5, eyes. K9 leader and writer; prose 2. K10 code; prose 1. K11 story call; S10 to S14, then F1 to F4 and the blind look F8.

## Agents and abilities
leader, first call -> the story table with captions; leader, second call -> the plan; act setter -> one word and one manner for each call; letterer -> stripe, titles, truths, verdict; reviewer -> yes or no. Every picture is code. The leader's two calls are apart because the story check must refuse an impossible story before a picture is planned.

## Checks
In code form: `design.json`. In prose, because no form holds them (nobody runs them yet):
1. Votes, people left, crosses and tokens equal the replay at every frame.
2. Nobody changes room without a walk; the lost lie where they fell until found.
3. The true face is on for 0.4 to 0.7 s before each shown hit.
4. In `trailed` the second person is seen one room behind before the attack.
5. The end ground appears in the End card only.
6. No culprit red, true face or shown doer before the line that tells the secret.
7. Two people never overlap by more than a fifth.
8. Every Look back marked "seen by all" is an act that was on screen earlier.
Held against the reference: it breaks `change_every 3` in two places and 7 once (faults, no exception), `least_letter` with its name tags (on purpose; no form for it) and its long captions (fault), 8 because it has no Look back.

## Asks and assumptions
Asked: one line for the story; his drawings, if he has them as files. Assumed: the same map every time; new names are allowed, 4 to 6 people; the culprit need not win and need not be known from the start; a mystery need not be a killing; the two still stretches were not wanted; silent. Seen in one video, so perhaps only this text: two attacks, work first, the vote going wrong, the culprit in red. The sheet marks them.

## Proof
0 done: the check passed (form, plan, joins, app takes flow.json). 1 not done: `cold text.txt` is ready (a theft told at the end, a tie, a thing that comes back); it tries the PLAN only, for it has no clues. Also needed: one story call from the brief "new", through `check_story.py`. For the builder: 2. rebuild seconds 12.8 to 22.5 (dark, turning face, burst, light, stripe; plain part: the walk to the body); 3. compare the KEY rows one by one; 4. film the cold text; 5. report dollars, seconds, faults, NOT SEEN.

## Unsure of
Whether Look back is readable small on a phone; whether a story whose secret is told late can be followed without a voice; whether 80 words can be read beside the action; whether a strong model fills the story table within two repairs (tried only on one story of mine); whether a scarf's end is told from a petal on a phone; whether a Haiku chooses `claim_word` well; whether the clock's sums (0.35 s a word, 1 s a room) feel right: they were read from one video at half-second steps.
