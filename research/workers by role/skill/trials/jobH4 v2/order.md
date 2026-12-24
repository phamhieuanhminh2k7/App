# THE JOB
A 60 second upright animation: a made-up football attack of 9 passes replayed on a top-view pitch, ending in a goal and a slow replay of the last pass. Names and numbers are on the shirts, a scoreboard goes from 0-0 to 1-0, the camera follows whoever is spoken of, short words appear on screen.

## Narrator (seconds are fixed)
L1  0.0-4.0   "Nil nil, and Reed has the ball near halfway."
L2  4.5-8.5   "Reed slides it to Costa."
L3  9.0-13.0  "Costa sends it wide left to Mensah."
L4  13.5-17.5 "Mensah checks back and gives it to Reed."
L5  18.0-22.5 "Reed switches play, all the way to Silva on the right."
L6  23.0-27.0 "Silva turns inside and finds Costa."
L7  27.5-31.5 "Costa into the feet of Novak."
L8  32.0-36.0 "Novak holds it and lays it off to Mensah."
L9  36.5-40.5 "Mensah, one touch, back to Costa."
L10 41.0-45.0 "Costa slips it through, and Novak is onside!"
L11 45.5-49.0 "Novak shoots... Goal! One nil!"
L12 49.5-55.5 "Watch that last pass again, slowly."
L13 56.0-60.0 "Nine passes, one goal, and Sorensen never had a chance."

## People (ids)
Attackers: A6 Reed, A7 Silva, A8 Costa, A9 Novak, A11 Mensah. Defenders: D2 Hale, D3 Pike, D4 Brandt, D5 Oduya (D4 and D5 are the centre-backs). Keeper: GK Sorensen. Referee: REF. The ball: ball.

## Pitch
Metres. x = 0 (left) to 68 (right). y = 0 (the attackers' own end) to 105 (the goal line they attack, top of screen). Halfway is y = 52.5. The goal mouth is x 30.34 to 37.66 at y = 105.

# THE FILE TO ANSWER WITH (JSON, nothing else)
{
 "moves": {"A6": [[t, x, y], ...], "A7": [...], "A8": [...], "A9": [...], "A11": [...], "D2": [...], "D3": [...], "D4": [...], "D5": [...], "GK": [...], "REF": [...]},
 "passes": [{"n": 1, "from": "A6", "to": "A8", "start": SS.S, "end": SS.S}, ... nine rows],
 "shot": {"start": SS.S, "end": SS.S, "x": XX.X},
 "camera": [{"start": SS.S, "end": SS.S, "show": ["A6", "A8"]}, ...],
 "words": [{"start": SS.S, "end": SS.S, "text": "XXX"}, ...],
 "replay": {"start": SS.S, "end": SS.S, "speed": N.N}
}
What the fields mean:
- moves: each person's keyframes [second, x, y]. The person goes in a straight line at even speed from one keyframe to the next and stands still after the last one. First keyframe at second 0.
- passes: the ball leaves "from" at "start" and reaches "to" at "end". Code moves the ball: with its holder, then straight to the receiver. A6 holds it at second 0.
- shot: A9 strikes at "start"; the ball reaches the goal line at x at "end" (that moment the score becomes 1-0; code writes the scoreboard).
- camera: code frames the box around the people (or "ball") listed in "show". The frame is w metres wide: w = the largest of (box width + 8), (box height + 8) x 9/16, and 18.
- words: short words shown on screen (not the subtitles; code writes subtitles).
- replay: in this window code shows the last pass and shot again, at "speed" times real speed.

# RULES (code checks every one)
1. All 11 people have keyframes, seconds rising, 0 to 60, inside the pitch.
2. Speed between two keyframes: players at most 9 m/s, REF at most 7 m/s. No jumps.
3. At every moment any two people are at least 2.0 m apart.
4. Exactly nine passes, numbered 1 to 9, the chain the narrator tells (each "from" is the one who received before). Each pass starts and ends inside its narrator line (pass 1 in L2, pass 2 in L3, ... pass 9 in L10), lasts 0.4 to 2.0 s, is at least 5 m long, ball speed at most 30 m/s.
5. Offside, at the START of every pass: the receiver's y is at most the LARGEST of: 52.5, the passer's y, the y of the second-highest defender (of D2 D3 D4 D5 GK, the second largest y).
6. A6 is at y 45 to 60 during L1. Mensah receives pass 2 at x under 18. Silva receives pass 4 at x over 50. Pass 9 is a through ball: when it arrives, A9's y is at least 3 m more than at the start of the pass and more than the y of both D4 and D5.
7. GK stays at y 88 or more.
8. The shot starts after pass 9 has arrived, inside L11, takes 0.3 to 1.5 s, x from 30.5 to 37.5, ends between second 46.5 and 49.0. At that end GK is at least 2 m from the point (x, 105).
9. Everyone keeps playing: each attacker and defender moves at least 8 m in all, REF at least 10 m, GK at least 2 m. No 3 seconds (outside the replay) in which nobody moves 1 m. In L1 some attacker moves at least 3 m; in L13 someone moves at least 3 m.
10. Camera: rows in order, not overlapping, from 0 to 60 with no gap over 0.1 s. For most of each line the row in force lists at least: L1 A6; L2 A6 A8; L3 A8 A11; L4 A11 A6; L5 A6 A7; L6 A7 A8; L7 A8 A9; L8 A9 A11; L9 A11 A8; L10 A8 A9; L11 A9 GK; L12 A8 A9; L13 GK. Then w must be 55 or less during the line.
11. Words: at least 6 rows, not overlapping, each 1.5 s or longer, at most 24 letters. Nothing may be shown before the voice says it: "goal" or a score of 1-0 not before the ball is in; "nine" or "9" not before second 56; "onside" not before 41; "replay" or "slow" not before 49.5. One row with the word REPLAY during L12.
12. Replay: starts at 49.5 or later, ends at 55.5 or earlier, lasts at least 4 s, speed 0.2 to 0.5.
