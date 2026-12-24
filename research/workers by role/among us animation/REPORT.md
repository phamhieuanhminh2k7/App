# Among Us animation: workers by role, wave 1 (24 December 2026)

Order: 20 s, five crew, five rooms, task, kill, report, vote (`kit/ORDER.md`). Every run of it was also the base for a
harder one, `kit/ORDER2.md` (runs `o2-`: a shut door, a vent, two who stay together, camera follows the impostor, no
label ever on anyone). The fix note, same for all: "move the POWER room to the right half". All judged by code only
(`kit/check.js`, `check2.js`); nobody has seen any of it move. 27 runs, all on `claude-haiku-5-5` / `claude-sonnet-5-6`.

| run | roles | calls | $ making | manager's share | min | faults first>made | $ fix | s fix | faults after fix | $ per video minute |
|---|---|---|---|---|---|---|---|---|---|---|
| A | Sonnet alone | 1 | 0.108 | 0% | 1.1 | 0>0 | 0.065 | 32 | 0 | 0.32 |
| B | Haiku alone | 1 | 0.025 | 0% | 3.6 | 0>0 | 0.033 | 279 | 0 | 0.07 |
| L1 | Haiku alone+checks | 1 | 0.033 | 0% | 4.9 | 0>0 | 0.010 | 81 | 0 | 0.10 |
| C1 | his two +story, show | 6 | 0.058 | 65% | 3.0 | 0>0 | 0.034 | 286 | 0 | 0.17 |
| C2 | his two +story, show | 6 | 0.076 | 55% | 6.1 | 0>0 | 0.029 | 263 | 0 | 0.23 |
| C3 | his two +story, show | 9 | 0.082 | 55% | 6.0 | 15>0 | 0.038 | 331 | 0 | 0.25 |
| D1 | six, in order | 11 | 0.075 | 56% | 6.8 | 1>0 | 0.024 | 211 | 0 | 0.23 |
| E1 | six, sheet only | 8 | 0.094 | 68% | 4.8 | 0>0 | 0.009 | 89 | 1 | 0.28 |
| F1 | by kind of knowledge | 10 | 0.082 | 56% | 7.4 | 4>0 | 0.017 | 146 | 0 | 0.25 |
| G1 | meaning; code geometry | 10 | 0.053 | 86% | 2.5 | 6>0 | 0.009 | 121 | 1 | 0.16 |
| G2 | meaning; code geometry | 9 | 0.064 | 69% | 4.1 | 1>0 | 0.005 | 65 | 0 | 0.19 |
| G3 | meaning; code geometry | 9 | 0.057 | 86% | 1.7 | 4>0 | 0.003 | 32 | 0 | 0.17 |
| H1 | C, Haiku manager | 8 | 0.044 | 13% | 6.9 | 1>0 | 0.024 | 218 | 0 | 0.13 |
| N1 | C, no last look* | 5 | 0.056 | 53% | 4.2 | 0>0 | 0.020 | 189 | 0 | 0.17 |
| o2-A | Sonnet alone | 1 | 0.172 | 0% | 1.9 | 0>0 | 0.112 | 65 | 0 | 0.52 |
| o2-B | Haiku alone | 1 | 0.057 | 0% | 8.3 | 0>0 | 0.039 | 330 | 1 | 0.17 |
| o2-L | Haiku alone+checks | 1 | 0.051 | 0% | 7.3 | 0>0 | 0.047 | 416 | 0 | 0.15 |
| o2-C1 | his two +story, show | 10 | 0.153 | 43% | 16.2 | 1>1 | 0.062 | 567 | 1 | 0.46 |
| o2-C2 | his two +story, show | 6 | 0.091 | 52% | 10.8 | 0>0 | 0.042 | 367 | 0 | 0.27 |
| o2-D1 | six, in order | 8 | 0.104 | 63% | 8.3 | 0>0 | 0.034 | 320 | 0 | 0.31 |
| o2-E1 | six, sheet only | 8 | 0.140 | 84% | 5.0 | 0>0 | 0.023 | 251 | 1 | 0.42 |
| o2-F1 | by kind of knowledge | 6 | 0.093 | 53% | 7.7 | 0>0 | 0.046 | 438 | 0 | 0.28 |
| o2-G1 | meaning; code geometry | 13 | 0.088 | 77% | 5.0 | 2>0 | 0.024 | 237 | 1 | 0.26 |
| o2-G2 | meaning; code geometry | 12 | 0.094 | 67% | 10.8 | 8>0 | 0.028 | 291 | 1 | 0.28 |
| o2-H1 | C, Haiku manager | 10 | 0.086 | 11% | 14.5 | 1>1 | 0.057 | 490 | 1 | 0.26 |
| o2-N1 | C, no last look* | 5 | 0.077 | 50% | 6.4 | 0>0 | 0.051 | 465 | 0 | 0.23 |
| o2-CL1 | C, effort low | 11 | 0.137 | 44% | 14.7 | 7>0 | 0.034 | 291 | 0 | 0.41 |

*N: the look happens only if code still finds a fault. In o2-N1 and N1 none happened.
Minutes are clock time with other runs going at once (up to about 18 calls together), so they are worse than alone.

## What won
- **Among the role sets: G** (roles write meaning, code computes walking and camera). Three runs of the first order:
  $0.052 to 0.064, 1.7 to 4.1 min, fix $0.004 to 0.009 in 32 to 121 s. C (his two roles plus story and show): $0.058
  to 0.082, 3.0 to 6.1 min, fix $0.029 to 0.038 in 263 to 331 s. In G a moved room mostly needs only the map role:
  code walks the paths again (G3: one call, $0.0035, 32 s). G's price: 1 fault left after the fix in G1, o2-G1, o2-G2.
- **But the roles did not beat one Haiku on faults.** B and L ended at 0 code faults on both orders (1 left in o2-B
  after the fix), for $0.025 to 0.057 making. The order, even the harder one, was too easy to separate them on quality.
  Roles separated on the fix price (G) and on nothing else that code measures.
- Sonnet alone: 0 faults everywhere, about 1 to 2 minutes, the dearest ($0.11 and 0.17; fix $0.065 and 0.11).
- His two example roles (MAP, MOVEMENT) work as written: C ended at 0 faults in 3 of 3 (first order), 1 of 2 harder.
- Manager on Haiku (H): cheaper ($0.044 vs C's 0.058 to 0.082; harder 0.086 vs 0.091), slower, its share 11 to 13%
  against 43 to 86% for Sonnet. No last look (N): saves one call of about $0.012; same faults.
- Effort low (CL, one run): no saving (152,888 tokens out, $0.137).

## The role files in G (the exact headings; `kit/F_*.txt`, `F_G` in `kit/run.py`)
- MAP `map.json`: `world`, `rooms[id,name,x,y,w,h]`, `corridors[id,x,y,w,h]`
- STORY `events.json`: `impostor`, `tasks[who,t0,t1]`, `kill[t,killer,victim]`, `report[t,by]`, `meeting[t,room]`,
  `votes[t,who,for]`, `eject[t,who]`
- ROUTE `route.json`: `crew[id, moves[leave,arrive,room,dx,dy]]` (harder: `vent:true`, `at:"vent"`)
- CAMERA `shots.json`: `shots[t, look: "all" or ids, zoom]`
- WORDS `words.json`: `labels[t0,t1,text,y,size]`
- LOOK `look.js`: seven fixed functions `drawRoom ... drawLabel`
What made a file readable for another cheap worker (all sets): JSON with fixed names, no prose, one example line, units
and origin said once ("x,y is the CENTRE"), ids instead of descriptions. In all 27 runs one file was not parseable once.
Better still: names another role can use without arithmetic ("room": "power" instead of x,y).

## Haiku: what it does well
- Keeps a given format. Small roles (story, words, map, camera shots) answer in 7 to 22 s for about $0.001 to 0.003.
- Repairs when code names the place, second and number: in the runs with repairs almost all reached 0 in 1 or 2 rounds.

## Haiku: what goes wrong, as types
1. **Touching is not joined.** C3 map: `mess` ends at x=1300 and corridor `c1` starts at x=1300. The commonest first-draft
   fault (20 of the fault lines, in C3, F1, G1, o2-G2 and others).
2. **Cuts a corner through the wall.** "yellow is in or through a wall at t=1.9 at (734,1360), closer than 40 to mess".
3. **Keeps old numbers after another file changed.** After the map moved: red and blue no longer in power at the kill,
   green standing in the new power room as a witness, the task spot outside the lab. In C, D, E, F the code flagged
   these and the next role repaired them; this is where the fix money goes.
4. **Forgets the other people on screen.** o2-G2: "BODY FOUND" at y=150 covers green at t=14.9.
5. **Broken file.** o2-C1 `paths.json`: extra text after the JSON.
6. **Silent long working on coordinates.** MOVEMENT writes 47,000 billed tokens (average) and takes 212 s for a file of
   a few thousand; ROUTE (rooms only) 9,300 and 47 s. Thinking off and effort low did not stop it.

## The manager (Sonnet): what it read and cost
- Sheet: order plus formats in (about 3,500 tokens), about 3,500 out, about $0.042, 30 s. Last look: the code summary and
  fault list, about 400 out, about $0.012.
- The sheet is where much of the work happened: it fixed every second and who goes where (see `runs/C1/sheet.md`). So the
  role results are partly Sonnet's choreography. This was not tested without a sheet.
- Last look: asked for a change in 5 of 17 Sonnet reads. Two repeated a fault code had already listed (F1, o2-C1; the
  o2-C1 one stayed unrepaired); three were matters of taste nobody can check here. It found no new provable fault.

## What code could check without a picture
Parse; all files present and shaped; rooms inside the world, not overlapping, joined; every crew circle inside rooms and
corridors every 0.05 s; speed; two standing on each other; kill distance, room, witnesses, body still; report distance;
meeting presence and votes; door, vent, company; camera: everyone concerned on screen, zoom, speed; labels: length, time,
frame, overlap, covering a crew member; drawing code loads, each function paints, uses the colour, writes the text, and
the whole 20 s plays in Node on a stand-in canvas. Every fault names one file, so code can send it to one role.
**Could not:** whether it looks like anything; size and shape of the drawn figures; whether the story is understandable;
dull stretches; labels over votes, task bar or room names; a jerky camera. The wall test uses radius 36, not 40.

## For a full minute (a guess)
- Keep roles by thing, not by time. Let MOVEMENT never write coordinates: routes by room name, code finds the way.
- Same for camera. Give code every number two roles share (spots, seats), so there is nothing to disagree about.
- One Haiku with code checks as the first try; split into roles when the fix price matters, which is where G paid.
- Drop the last manager look unless code finds a fault; try a Haiku sheet first.
- Add a check by eye at the end (stills of the winner only), because code is now passing everything it can see.
- MOVEMENT written as coordinates would be about 3 times longer at 60 s and near the point where it times out (600 s).
## Measured and guessed
Measured: every number in the table and in the types (from `runs/*/ledger.jsonl`, `result.json`). Guess: everything under
"a full minute"; that the hidden tokens are thinking; that $ per minute grows in a straight line. Not done: no render, no
stills, the `page.html` of each run was never opened in a browser; the harder order was not run for G3 or C3; o2 sets
ran once each except C and G (twice).

Prices coordinator's three points: manager's share is in the table; H and N are the two extra runs; no call passed
10,000 tokens in. All calls together: 263, $3.17. The sheet sat in the system part and one role went first, **but nothing was read from cache** (the tool's
cache switch is off by default and `run.py` did not turn it on; measured: 0 cache tokens in all 27 ledgers).
## Where things are
`kit/` order, formats, `player.js` (the one player), checks, `run.py` (`HARD=1` for the harder order), `table.py`.
`runs/<run>/` `RUN.md`, `sheet.md`, `draft/`, `made/`, the files after the fix, `page.html`, `io/` (every prompt and answer).
