# Words A: the orchestrator cut (24 December 2026, 19:46 to about 20:30)

## For the owner, in plain words
1. Look at `video v2.mp4`: your script and voice, now with pictures that act out the words (sheet, folding sheet, block, hands, column beside a building, space, Moon).
2. `video second.mp4`: another subject (honey), planned by Sonnet from a sheet Opus wrote once. No Opus in it.
3. v2 costs $0.10 a video minute. The second video $0.08. With Haiku as planner $0.03, but weaker. Yesterday's way: $1.14.
4. Yes, Sonnet can direct a video once the sheet of the kind exists. Seen on one second video only, judged by stills.
5. The dear part is Opus writing, mostly thinking you never see. A short table form halved its bill.
6. A note from you costs under a tenth of a cent and about 15 seconds.
7. Your two "thick" words were mine (v1): a 3D effect drew dark copies of the word. A code check now looks at every frame for this.
8. My Haiku reviewers could not see it: they only read a description of the screen, never the picture.
9. Honest: yesterday's is still better as animation. It is one paper that lives through the whole film; mine are separate scenes.
10. Stills only. Nobody has watched it move in full or listened.

## The videos and their price (measured, API prices, `tools/role_run.py`)
| video | who planned | plan | Haiku | total | per video minute | model time |
|---|---|---|---|---|---|---|
| v1, words only, 47.4 s | Opus, sentences | $0.114, 48 s | $0.036 | $0.150 | $0.19 | 70 s for all agents, side by side |
| v2, with pictures, 47.4 s | Opus, tight table | $0.057, 23 s | $0.025 | $0.083 | $0.10 | about 1 min |
| second, words only, 34.4 s | Opus | $0.071 | $0.024 | $0.094 | $0.17 | |
| second, with pictures (`video second.mp4`) | Sonnet + sheet | $0.034, 18 s | $0.013 | $0.047 | $0.08 | 31 s |
| same, not rendered | Haiku + sheet | $0.005, 42 s | $0.011 | $0.016 | $0.03 | 26 s |
Once, not per video: the sheet of the kind, Opus, $0.064. A render takes 65 to 80 s, plus waiting for the PC's one lock.
v2 by seat: orchestrator $0.057; word agents (41 calls) $0.013; reviewers (34) $0.008; picture agents (25) $0.005. One broken build ($0.028, my bug) is not counted.
My own work as lead, not in the prices: about 45 minutes; roughly 90,000 characters of code, most of it the drawing pieces and checks (an estimate of 25,000 output tokens, about $0.25 at Sonnet's price, plus reading).

## The catalogue
Word treatments (`catalogue/`, 27): build_poster slam_huge quiet_line number_hero count_up dot_share bar_grow strike_out versus list_stack stretch_word shake_word fall_away circle_point flood_hit final_hold echo_repeat split_word double_fill pile_up level_rise burst_wall tip_over sheet_fold thick_word sink_small lift_rise.
Pictures (`pics.py`, 22): sheet hairline folding block push column beside space moon figure crowd container icon many travel beat fall parade line_burst grid tiny (+ 20 nameable things: paper, building, house, person, hand, tree, flower, bee, jar, spoon, sun, moon, planet, clock, book, heart, coin, ...).
v1: 18 treatments called, 9 unused. v2: 14 pictures + 13 treatments called, 8 pictures unused. Second (Sonnet): 6 pictures + 10 treatments.
Limit to be honest about: the picture pieces were drawn after I had seen the honey script (bee, jar, spoon are among them). A third, unseen subject is the real test.

## Planning: Opus's bill, and planning without it
| plan | read (tokens) | written, billed | visible answer | hidden thinking | bill |
|---|---|---|---|---|---|
| Opus, sentences (v1) | 3,400 | 5,000 | 5,900 characters, about 1,600 | about 70% | $0.114 |
| Opus, table (v2) | 3,400 | 2,200 | 1,900 characters, about 500 | about 75% | $0.057 |
| Sonnet, table + sheet | 5,100 | 2,400 | 1,150 characters | about 85% | $0.034 |
| Haiku, table + sheet | 5,200 | 9,200 | 1,040 characters | about 97% | $0.005 |
(Hidden share is worked out from visible characters, so "about".) 88% of the v1 Opus bill was what it wrote. The tight form drops the look sheet (made once) and the checkable sentences (code builds them from codes).
Quality on the second script, by code and 8 stills each: Sonnet's plan is good (10 of 15 moments pictured: spoon, bee, flowers, wings, jar, clock). Haiku's is usable but flatter (8 of 14, more bare type, one unknown picture name) and its picture worker copied "0.1 MM" from my example into a honey video. That example is gone and code now refuses a figure nobody said.
Sonnet and the v2 Opus plan did not plan the SAME script, so "as good as Opus" is not measured, only "good enough to film".

## Three notes on v2 (checked by stills; folders `runs/fix1..3`)
| note | who did it | $ | seconds | what changed |
|---|---|---|---|---|
| "BUILDING should be the big word, not TALLER" | Haiku router, then code | 0.00018 | 10 | screen 13 only |
| "I don't like the third moment, make it calmer" | Haiku router + Haiku on settings | 0.00044 | 12 | screen 3 only (its picture was dropped too) |
| "Warmer colours" | Haiku router + Haiku rewrites the colour sheet | 0.00051 | 15 | colours only, no screen redrawn |
No Opus, no agent's drawing again. First tries failed: the router read "third moment" as screen 9 (code reads ordinals now), and re-asking the agent for BUILDING squeezed the other words to 55 points.

## The two "thick" words, and why the reviewers were blind
Cause (v1, 10.5 to 12 s): `thick_word` drew the word's 3D sides in ink, offset down, so a black THICK stood behind the red one. Also, a new word could land on a line that had not yet moved away.
The check (`pipe.py every_frame`): draws every frame small, notes every word laid, and names "the same word twice", "two words on each other" and "a leftover of the screen before". On v1 it finds THICK/THICK on 242 frames. v2: clean. Repairs by code: the other screen is cut away, words pop instead of flying, or the layout stops moving.
It does not see pictures lying on words, only words on words.
Why Haiku missed it: the reviewer reads a text made by code (lines, sizes, colours, actions) of one screen's END. A copy drawn by an effect, and anything between start and end, is not in that text. What can see it: code over every frame (done, free), or a model shown frames (not built; the worker tool sends text only).
What the reviewers did catch: a second word that should be struck, a hero word smaller than its neighbour, "quiet" screens set too loud. Much was noise in v1 ("the ground is paper, not cream", over 20 times, each a wasted retry); giving colours in words stopped it. They earned little for a third of the Haiku money.

## Movement
v1 looked like one stacked type because 18 of 27 treatments are the same poster layout with one small act, and words never move after landing. v2 adds: pictures that move, a rotating way of entering, push and wipe between screens, a slow creep.
Still missing against yesterday: one object carried through many screens with its speed (my column returns but is redrawn each time), the camera travelling into a thing, words and objects touching (the word HANDS falling on the block).

## Joins (handover)
Fixed by the plan before anyone starts: how one screen becomes the next (clear, cut, push, flood, wipe, zoom), and for a continuing number where it starts (`from` = the earlier `to`). Code writes `handover.json` (place, size, colour, speed on both sides) and checks jumps: it found a carried word jumping 216 px (the tool's poster layout overrode the flight) and camera jumps before cuts. Both repaired.
What it does NOT solve: a picture that continues is not yet one motion; each screen starts its own entrance unless the same picture follows.

## Opus worth it?
Worth it: once, for the sheet of the kind, and for the first plan of a new kind (it chose what each phrase MEANS as a picture). Not worth it: every video after that, and any fix.

## Is it as good as yesterday's?
By stills: clearer and fuller than v1, near yesterday's in number of pictures, not in animation. It is also plainer: one type face, flat shapes, much cream. Wrong that I still see: the upside-down hands read as gloves; "7." stands giant for "seven."; the grid for "that is what doubling does" is weak; screen 8 ("hands give up") has no picture though yesterday's best moment was there.

## Files
`pipe.py` (workflow), `plan2.py` (table plan, sheet, cheap planners), `fix.py`, `pics.py`, `catalogue/`, `sheet of words on screen.txt`, `video v1.mp4`, `video v2.mp4`, `video second.mp4`, `runs/<name>/` (plan, agents, checks, ledger).
