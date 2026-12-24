# Map story by roles: wave 1 (24 December 2026)
The order: 20 s, "The long way to India" (four stops, 6 narrator lines, facts given; `common/ORDER.md`). Every run got the same order.
The result is the film file the map tool draws. Nothing was rendered, nobody has seen or heard any of it.
The checks (`common/check.mjs`) run the drawing program's own geometry in Node with a canvas that draws nothing: no browser, about 3 s a film.

## The runs
Faults = found by code: at first join -> after faults went back once -> final (after the manager's look, where there is one).

| Run | Roles | Calls | $ making | of it manager | Min. | Faults | $ per min. of video | $ fix | s fix | Change made? | Faults after fix |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | Sonnet alone | 2 | 0.090 | - | 1.0 | 7 -> 3 | 0.27 | 0.030 | 25 | yes | 3 -> 6 |
| B | Haiku alone | 2 | 0.021 | - | 3.2 | 18 -> 15 | 0.06 | 0.001 | 22 | NO | 15 -> 15 |
| C1 | 3 big, chain | 8 | 0.049 | 63% | 3.2 | 10 -> 9 -> 5 | 0.15 | 0.010 | 80 | yes | 5 -> 4 |
| C2 | 3 big, chain | 9 | 0.048 | 51% | 4.5 | 16 -> 8 -> 5 | 0.14 | 0.009 | 95 | yes | 5 -> 6 |
| D1 | 5 small, sheet only | 13 | 0.043 | 61% | 2.4 | 12 -> 9 -> 8 | 0.13 | 0.010 | 86 | yes | 8 -> 6 |
| D2 | 5 small, sheet only | 12 | 0.049 | 61% | 3.8 | 16 -> 17 -> 15 | 0.15 | 0.009 | 110 | NO | 15 -> 20 |
| E1 | by knowledge | 9 | 0.056 | 53% | 4.1 | 17 -> 13 -> 10 | 0.17 | 0.005 | 22 | NO | 10 -> 10 |
| E2 | by knowledge | 9 | 0.044 | 60% | 3.5 | 19 -> 18 -> 11 | 0.13 | 0.011 | 121 | NO | 11 -> 20 |
| C3n | C, no look at the end | 7 | 0.033 | 50% | 3.1 | 14 -> 10 | 0.10 | 0.006 | 85 | yes | 10 -> 10 |
| C4h | C, Haiku manager | 9 | 0.019 | 19% | 3.7 | 12 -> 7 -> 9 | 0.056 | 0.007 | 110 | yes | 9 -> 9 |

Best by faults: A (3). Best team: C (5 and 5). Cheapest usable team: C4h. Worst: B (15) and D2 (15).
Against A: C costs half as much and takes 3 to 5 times as long, with 2 more faults.

## Free code tidy (no model; `common/tidy.py`)
Code tries another side for a town's name, or takes a name away at a sentence's end, and keeps it only if the checker then finds fewer faults:
A 3->2, B 15->12, C1 5->2, C2 5->1, D1 8->5, D2 15->8, E1 10->4, E2 11->7, C3n 10->6, C4h 9->3. **All ten: 91 -> 50, $0.** It took 2 to 9 minutes a film (slow only because each try re-runs the whole film).
This was tried after the runs and is not in the table.

## Who won and why
**C: route, then camera (reads the route), then marks (reads both).** Each role could see what it had to agree with.
The headings of its files (all JSON, nothing else):
- route: `{"things":[{"do":"line","name":"route","points","curve","color","head":"ship","at","by":{point number: word}}]}`
- camera: `{"camera":[{"at","look","wide","take","follow"}]}`
- marks: `{"things":[{"do":"dot|label|measure|paint|icon","place|a,b","text","side","kind","at","until"}]}`

D lost because camera and names were written blind to each other. E lost because two of its four files never reach the film:
the fix went to the "geographer" (the manager chose it), and in E1 nothing downstream knew; in E2 the two film roles re-wrote everything and faults went 11 -> 20.
Two runs a set is little: C1 and C2 agree (5, 5), D (8, 15) and E (10, 11) spread more.

## Haiku: what it does well and wrong (read in the files)
Well: valid JSON every time (no retry was needed); hangs things on words; sea routes with sensible waypoints (C3n route: 14 points round Africa); the four coordinates copied exactly.
Wrong, as types:
1. **Names stay after the camera has left** ("Cape of Good Hope" still on at 17.7 s, at the frame's edge). Two thirds of all faults.
2. **No sense of text width** (dot "Calicut" at x 989 to 1169).
3. **Moves that overlap** ("camera 2 starts at 1.50 s, but camera 1 is still moving until 1.60 s", D2).
4. **Pointing at something not there** (E2 camera: follow "route", no such line in the joined film).
5. **A place name put by feel** (D2 "Atlantic" at [-38,-5], on land by this map).
6. **Alone, it drops things** (B: wrong field names, and the user's change did not happen).
7. **Hidden tokens:** C3n's camera file is 377 characters, billed 4,517 tokens. In a 2-and-2 probe `--effort low` gave 1,692 and 2,777 against 6,544 and 3,650, in half the time (tiny sample).

## The manager
- Read: sheet call about 2,300 tokens in, 1,400 out ($0.018); look about 2,900 in, 300 out ($0.009). A one-line-a-thing summary made by code was enough. It never needed a role's file.
- The Sonnet look lowered faults 6 times of 6 (9->5, 8->5, 9->8, 17->15, 13->10, 18->11). Haiku's look raised them once (7->9).
  Not separated: it is also one more repair round. A second round sent by code alone was not tried.
- Sonnet is half to two thirds of a team's money. A Haiku manager brought that to 19% and the run to $0.019, with 9 faults (one run).
- Routing the fix: Sonnet $0.0025, Haiku $0.0002; both chose "camera" in C.

## The fix
"Show the Cape from much closer (about 2,000 km)." Only the camera role has to change; the names depend on it.
- Code could tell who else had to look: it compared faults before and after and named marks and camera (C, D).
- A narrower view always pushed some names off the frame, so the names role looked again in the C runs.
- The fix measure (Cape near the middle, at most 2,600 km) passed in A, C1, C2, D1, C3n, C4h.
- Old faults come back or move when a file is written anew (A 3->6, D2 15->20). Files should be patched row by row, not re-written.

## What code could check without a picture, and what it could not
Could: parse and run; camera shows the spoken place (projected to pixels); names inside the frame, off subtitles, not on each other; true coordinates; a name on its land or sea; route order, over land, ship's arrival on its word, ship in frame; camera too fast; empty map; something new in each sentence; length.
Could not: whether it is dull or ugly, whether the route looks like a ship's route, colour clashes beyond rules, whether a name hides the line.
Caution: the checks are strict and were not tried on a film a person had approved. A name sliding off an edge may bother a viewer less than it counts here.

## Against the earlier work (`research/kinds by skill/map story`)
Earlier, in the app: 50 s film, Sonnet agents, **1,640 credits ($1.64), 46 min** (25 of them waiting for the PC's lock), film writer alone $1.21; about $1.97 per minute of video.
Here: 20 s, C sets $0.048, 3 to 4.5 min, **$0.14 a minute**.
**Not the same job:** no script, no fact check, no voice, no picture judge, no render, a much smaller film with everything given. Do not read it as 14 times cheaper.

## For a full minute of video
(guesses) 1. Code places names and ends them (the tidy, done properly inside the join). 2. Roles say WHAT ("name the Cape"), code says where and until when.
3. Camera written as one row per sentence, so a fix patches one row. 4. Route stays one role for the whole film; camera and marks take it in pieces of about 20 s, each seeing its last rows.
5. Haiku writes the sheet from a fixed template; Sonnet looks only when code still finds a fault after two rounds. 6. Haiku at low effort, after a bigger test.

## Measured / guessed / not done
Measured: every number in the table (ledgers, API prices; on the subscription nothing is charged per call). Guessed: the whole section above.
Not done: nothing was rendered or watched; no sound; only two runs a set and one each for the Haiku manager and no-look; effort low not run as a whole set; times are with several runs side by side on this PC.
Shared sheet in the system part, one role first: the ledgers show cache reads (12,000 to 24,000 tokens a run). The money it saved is tiny at this size.
