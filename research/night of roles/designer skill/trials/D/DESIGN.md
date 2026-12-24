# Designed, not proven
**He gets**: an upright video of about 40 s that teaches one thing on a screen: big captions, one clean window, a pointer that does each step, a trouble shown as a question and answered on the same spot, a ground whose colour says "not yet" or "done".
**He does not get**: sound (the reference came silent), his program's exact look unless he gives its address, a real hand on a phone.
**He gives**: the text (70 to 110 words) and what the screen is (address, pictures, or its button names).

## What was seen (84 stills, 42 s, all three sheets)
Layers from the bottom: ground, window (its lines, fixed bars, menu), dimmer, box, tag, pointer with glow and click ring, step bar, caption, title pill. Always: ground, window, step bar, caption, title. Pointer from 5.2 s on.
The file says "no spoken words", yet captions light word by word: 112 caption words, read off the stills into `caption words.txt`. The captions are the spine.

| s | words | picture |
|---|---|---|
| 0 | In a long list ... in view. Here's how. | YES ground, end state first: view runs down by itself, top line stays; box "paid!" at 2.8 |
| 5.2 | Normally, when you scroll down, the headers are gone | jump to NO ground, pointer; the view runs after the words (6.5) |
| 8.8 | Is this number paid, or open? | dimmed, red box on one number, tag "paid? open?" |
| 11.5 | scroll right ... whose number it is | view runs right, red box in the SAME line, "whose?" |
| 14.5 | go back to the start | view returns both ways |
| 17.2 | first cell below the headers, right of the names | red box on the landmark, press, box slides to the second landmark |
| 20.2 | Open the View menu, choose Freeze panes | press, menu, entry lit, press |
| 22.8 | (after the press) | ground becomes YES, ring blue |
| 24.2 | Everything above, everything left, now stays | blue box, then a second |
| 27.5 | Scroll down: still there. Scroll right: so are the names | same movements as in the trouble; answers "paid!" and the name on the SAME line |
| 33.8 | To undo it ... Unfreeze panes | same menu, ground returns to NO as a circle from the click (36.8) |
| 39.5 | Your list itself has not changed at all | view goes home; last picture nearly the first of the trouble |

Same all through: one window, bands, letters, meaning of colours. Changes on: a named act, a named thing, a question, a state. Step bar: 11 parts, one filled per step.
**Weak in it**: window letters about 1.3% of the height, too small for a phone; the tag "paid!" covers a menu name; at 32 s the pointer lies on the box's edge and tag; 1.5 s of nothing at 38 s.
**Not seen**: easing, movement between stills, whether the ground also spreads as a circle at 22.5 (only the end was caught), sound, whether the window is a real page or drawn.

## Is it new
The picture is made of A SCREEN. No list of workflows was given, so all is designed here; the likely base is a "screen tutorial" workflow, if there is one. New to look for in it: the ground with a meaning, ask and answer on the same thing, the step bar.

## Decisions
| id | what | from | who (carried out by) | depends | count | KEY |
|---|---|---|---|---|---|---|
| 1 | the yes/no question of the ground | whole text | leader (build) | - | 1 | K1 |
| 2 | which act flips it | text, program | leader (replay checks) | 1 | 3 | K1 |
| 3 | flip spreads from the click | 2 | code | 2 | 2 | K1 |
| 4 | mark and ring colour | ground | code | 1 | 9 | K1 |
| 5 | the trouble as a question on one thing | text | leader (marker) | - | 2 | K2 |
| 6 | its answer on the same thing | 5 | leader (marker) | 5 | 2 | K2 |
| 7 | the same movement repeated before the answer | 5 | leader (hand) | 5 | 2 | K2 |
| 8 | the carried line / value | text | leader (screen maker) | 5 | 1 | K3 |
| 9 | its value readable and unlike its neighbours | 8 | rule: screen maker | 8 | 1 | K3 |
| 10 | end state shown first | text order | leader | 1 | 1 | K4 |
| 11 | what the view must have out of sight | 5 | leader (screen maker) | 5 | 1 | K2 |
| 12 | sort of window | source | leader | - | 1 | |
| 13 | entries, names, values | 12 | rule: screen maker | 12 | 40 | |
| 14 | menus and their entries | source | rule: screen maker | 12 | 2 | |
| 15 | what is different after the act | program | leader (screen maker) | 2 | 2 | K1 |
| 16 | order of the steps | text | rule | - | 11 | |
| 17 | which words are an act | text | leader | 16 | 13 | |
| 18 | which act | 17 | choices: hand | 17 | 13 | |
| 19 | target of each act | 17 | leader | 12 | 13 | |
| 20 | word an act hangs on | 17 | rule: hand | 17 | 13 | K5 |
| 21 | how long after the word | 20 | code | 20 | 13 | K5 |
| 22 | pointer path, resting place | 19 | code | 19 | 13 | |
| 23 | far or short movement | text | choices: hand | 18 | 6 | |
| 24 | answer of the window | program | leader (hand) | 19 | 6 | |
| 25 | no pointer in the opening | 10 | rule | 10 | 1 | |
| 26 | landmark boxed before the press | "where" words | leader (marker) | 19 | 2 | K6 |
| 27 | box slides to the second landmark | 26 | leader (marker) | 26 | 2 | K6 |
| 28 | which sentence gets a mark | text | leader | 17 | 8 | |
| 29 | tag or none | 28 | leader | 28 | 8 | |
| 30 | tag's words | 28 | rule: marker | 29 | 5 | K2 |
| 31 | side of the tag | 28 | choices: marker, corrected by code | 28 | 5 | |
| 32 | dimmed or bare | 28 | choices: marker | 28 | 8 | |
| 33 | when a mark goes | next call | code | 28 | 8 | |
| 34 | caption cuts | words | rule: captioner | - | 23 | |
| 35 | break into two lines | 34 | rule: captioner | 34 | 13 | |
| 36 | name plate round a button's name | screen sheet | rule: captioner, code matches | 14 | 4 | K7 |
| 37 | second of each word | words | code | - | 112 | |
| 38 | waiting ink, then lit | 37 | code | 37 | 112 | |
| 39 | title | text | leader | - | 1 | |
| 40 | parts of the step bar, when filled | sentences | code | 16 | 11 | |
| 41 | bands, sizes, places | LOOK | code | - | 1 | |
| 42 | end where it began | "nothing changed" | leader | 10 | 1 | K4 |
| 43 | the undo and its flip | text | leader | 2 | 1 | K1 |
| 44 | bare second after a change | 2 | rule | 2 | 3 | |
| 45 | is the tag readable, nothing important covered | picture | eyes, turned to code | 31 | 5 | |
| 46 | is every step true in the program | source | leader marks unsure; a filmed page proves it | 14 | 6 | |

**KEY, by device: seat, and the check that sees it lost**
K1 ground answers one question and flips on the act: leader; replay refuses a FLIP without a change and a change of the answer without FLIP.
K2 a question on a thing, answered later on the same thing after the same movement: leader and marker; check: ask and answer have one target, the same act before each.
K3 one line carried from trouble to solution: leader, screen maker; check: target in both states, legible.
K4 the end state first, and going home at the end: leader; check: only named in the head lines, eyes on the sheet.
K5 the act lands just after its word: hand, code; check: 0.3 to 0.9 s.
K6 a place found by two boxed landmarks: leader, marker; check: every "where" sentence has a mark before its press.
K7 the caption's plate is the very name on the button: captioner; check: letter for letter.

Agents and abilities: leader (plan) | screen maker (the window as data) | hand (hand-press, hand-move, hand-write, window-change, window-wouldbe, jump) | marker (mark-ask, mark-answer, mark-show, mark-off) | caption cutter (never called) | two reviewers | six tools (clock, split, replay, build, film; the voice only if he records). No facts table: numbers in the window are invented and harmless; a number said about the program must be in the text.

## The reference written as plan lines
TITLE: Freeze rows and columns | TRUTH: do the headers stay?; starts YES | CARRIED: line 30, its Paid number | PAIR: ask 6 and 8, answer 20 and 22 | START: end state, chosen cell set
```
1 hand-move 1 9 | the list | view down, far, by itself
2 mark-show 10 16 | Paid column with its header | tag "paid!", not dimmed
3 jump 17 17 | state before | | | FLIP
4 hand-move 18 25 | the list | view down, far, by hand
6 mark-ask 26 31 | Paid number of line 30 | tag "paid? open?"
7 hand-move 32 36 | the list | view right, far
8 mark-ask 37 43 | Open number of line 30 | tag "whose?"
9 hand-move 44 49 | the list | back to start
10 mark-show 50 56 | header line | not dimmed, stays through the next press
11 hand-press 57 57 | first cell under the headers, right of the names | press once, chosen
12 mark-show 58 62 | header line, slides to names | dimmed
13 hand-press 63 66 | View | opens
14 hand-press 67 70 | Freeze panes | closes | FLIP
15 mark-show 71 81 | header line, then names | two targets
19 hand-move 82 83 | the list | view down, far
20 mark-answer 84 88 | Paid number of line 30, with its header | tag "paid!"
21 hand-move 89 90 | the list | view right, far
22 mark-answer 91 94 | line 30's name with its Open number | tag: the name
23 rest 95 97
24 hand-press 98 100 | View | opens
25 hand-press 101 104 | Unfreeze panes | closes | FLIP
26 rest 105 108
27 hand-move 109 112 | the list | back to start
```
Every word 1 to 112 lies in one call; every state joins (a mark is taken off by code before the hand). Lost on purpose: nothing. Found by doing this: a view that moves by itself, a box that is not dimmed and stays through a press. Both were added. An answer may box a larger block that holds the asked thing: the check must allow it.

## Checks on every frame, tested against the reference
1. Every word shown once, in order, in one caption; lit in order. A tag may repeat a word.
2. Nothing outside the frame. Bottom 17% empty.
3. No tag, menu or pointer covers the caption, the boxed thing, or the entry about to be pressed. Exception (the reference does it): a tag may cover quiet dimmed or menu-line words; an open menu covers the list.
4. Window letters the point rests on at least 1.7% of the height, tags 1.6%, captions 2.8%. The reference fails the first (1.3%): its fault, not kept.
5. An act 0.3 to 0.9 s after its word; no result before its word, except the opening end state, a wouldbe, and a tag that gathers both halves of a question (reference 8.8 s: the tag says "open?" before the caption).
6. Every press lands on a thing in view and pressable; every menu entry with its menu open.
7. Ground = the answer to TRUTH at every frame. Box, tag and ring wear its colour; a ring on the flipping press wears the NEW colour (as at 22.8 and 36.8).
8. Answer target equals ask target or holds it.
9. At most one box set at a time, one colour; two marks in a row only if they slide or ask then answer.
10. No stillness over 2 s; last picture held 1 to 2 s.
11. A caption stays at least 1.2 s and at least 0.25 s a word.
12. Step bar full at the last sentence, never going back.
13. What leaves is gone in every later frame, unless a jump brings it back; what only would happen leaves no trace.
14. Last third as many changes per second as the first, at least 70%.
Then one look at six stills: opening, ask, press in a menu, flip, answer, end.

## Assumed, corrected by a note after the first video
Admired, not his own. No voice: a reading clock (0.3 s a word, longer where an act needs it). Drawn window unless an address is given. English. The two ground colours are kept as measured; a user's own two colours may replace them.

## Proof
0. `check_design.py`: the app takes flow.json. Hits are plain words (open, menu, list, view, right); no word of the subject.
1. Cold text (`cold text.txt`: a deleted photo; things leave, a warning, order act first), one Sonnet, $0.09, 58 s, answer in `cold run/answer.txt`. It planned all 62 words. It found, and these were mended: no way to show what WOULD happen (new window-wouldbe); a press whose result has its own word (`answer on`); no column for settings and tags; no answer "goes to another page"; a denial and a loss clashing; a number tag against rule 18. The mended sheets were NOT tried again.
2. To do: rebuild 5.2 to 24 s of the reference (K1, K2, K5, K6, plain: "go back to the start") with a Sonnet leader.
3. To do: compare K1 to K7 one by one, stills side by side.
4. To do: film the cold photo text, nothing changed.
5. To do: dollars, seconds, NOT SEEN.

## Unsure
Whether a drawn window convinces for a program people know. Whether 1.7% letters leave enough lines to make a list feel long. Whether TRUTH fits texts with no before and after (a tour of buttons). Whether one Haiku holds 13 acts in one table.
