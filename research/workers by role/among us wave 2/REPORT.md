# Among Us, wave 2: a full minute (24 December 2026)

1. All five ways made a full 60 s video you can follow: map, names, task bar, lights out, kill, body, vote table, wrong one thrown out, second kill, ending.
2. The big step up from wave 1: **one Sonnet draws the look** (figures, furniture, table, cards) and every row looks finished.
3. **Best to look at: one Sonnet alone** (row 1), narrowly: its words say WHY ("REX votes OTTO too. Sneaky!"). The pictures are the same quality in all rows.
4. Its price: **$0.27 and $0.41 a minute**, 2 to 3 minutes of model work. Under your $1.
5. The cheap ways: **$0.19 to $0.21 the first time** (of that $0.18 is the drawing), then **$0.01 to $0.03 for every further minute** in the same look.
6. One Haiku alone did about as well as six Haiku roles here. Roles gave no visible gain at this size.
7. The Sonnet look at the end (row 3) cost $0.013 and only changed words; one run got a clearly better story from it.
8. Fixing: Haiku ways **$0.001 to $0.019**, 6 s to 2.5 min. Sonnet alone **$0.02 to $0.08**, 6 to 37 s.
9. "Kill in another room" and "impostor green" worked in all 10 runs. "Slower before the vote" went wrong in 3 of 10 (the time was added in the wrong place).
10. Video: `best.mp4` in this folder, 60 s, silent (Sonnet alone, run 2). Stills: `../pictures/among us wave 2.png`.
11. Still weak: wide shots are tiny, the dark part is nearly black, the thrown-out sentence stands twice.
12. Nobody has watched it move; I judged stills only. Opus has not looked at it.

## The table (two runs of each; "a / b" = run 1 / run 2)
Fixes: a = kill in another room, b = impostor green, c = slower before the vote (dollars, seconds; average of the two runs).

| way | calls | $ per minute of video | without the drawing | minutes of model work | faults by code, first > left | fix a | fix b | fix c |
|---|---|---|---|---|---|---|---|---|
| 1 Sonnet alone | 2 / 3 | 0.27 / 0.41 | (it draws each time) | 2.3 / 3.2 | 1>0 / 1>0 | $0.067, 32 s | $0.021, 7 s | $0.047, 20 s |
| 2 kit + 6 Haiku roles | 7 / 7 | 0.19 / 0.20 | 0.014 / 0.014 | 3.2 / 3.1 | 0>0 / 0>0 | $0.009, 64 s | $0.0015, 12 s | $0.008, 62 s |
| 3 = 2 + Sonnet look | 9 / 9 | 0.21 / 0.21 | 0.027 / 0.028 | 3.4 / 3.5 | 0>0 / 0>0 | $0.016, 120 s | $0.0017, 13 s | $0.008, 65 s |
| 4 kit + one Haiku | 3 / 2 | 0.20 / 0.20 | 0.017 / 0.015 | 3.7 / 3.7 | 2>0 / 0>0 | $0.003, 22 s | $0.0013, 7 s | $0.007, 51 s |
| 5 kit + Haiku script, code keeps time | 5 / 5 | 0.19 / 0.20 | 0.011 / 0.009 | 2.9 / 2.7 | 1>1 / 0>0 | $0.003, 17 s | $0.0024, 15 s | $0.005, 35 s |

- "Without the drawing" = the Sonnet kit left out ($0.179 / $0.186, 94 / 100 s, one call). Way 1 to 4 ran on the same orders and code.
- "0 faults" means code found none of what it looks for. It did not decide the winner.
- Minutes are model time as written in the ledgers, other runs going at once. Stills and the render come on top (render: 64 s).
- Way 3 is way 2's own files plus the look, so rows 2 and 3 differ only by the look.

## What the stills show
| way | good | wrong |
|---|---|---|
| 1 | words explain the story; close shots at tasks, kill, body; ends with a punch line | whole-map shots tiny (run 2 at 14 s); words on a faint strip |
| 2 | clear events; names and room names readable | words are bare ("Lights out!", "Emergency meeting!"); gaps with no words; names jam together in the meeting room |
| 3 | run 1: "ALEX lies: 'BEN did it!'", "ALEX is still free..." tell the story | run 2: almost the same as 2 |
| 4 | a normal, complete film | run 1: camera on a room where nothing happens, words as filler ("Watch who walks where."); run 2: long dark or whole-map stretches |
| 5 | the camera is always on the right thing (code aims it) | words plain; the same skeleton in every video; end card long |

Can the story be followed with no sound? Yes in all ten, from: the red flash and body, "… finds the body", the table with one row lit, "… was not the impostor", the end card. Weakest link everywhere: WHY the crew votes the wrong one (only Sonnet and one look told it).
Nothing is piled except 8 people in the meeting room; nothing bare. Tiny: whole-map views (a figure is about 35 px on a phone).

## The fixes: who looked, what broke silently
- Way 2 and 3: a Haiku "router" ($0.0001) named the first role. It named the right one 12 times of 12 (story, cast, story). Then code named the others by its checks and by searching for the old room name and the word "red".
- a: story, then moves; words or camera only when they named the room. All 10 met the wish. One fault left (3.1: the finder passed the room early).
- b: cast, then words. Moves, camera and votes followed by themselves, **because people are ids by NAME and colour is only a field**. No "red" left in any words file. All 10 met.
- c: story, moves, words, camera. **3 of 10 missed** (2.1, 3.2, 5.1): the seconds were added before the body was found, or elsewhere, so the time from the body to the first vote did not grow.
- Broke silently: 3.2's "IVAN has the most votes (3)" stayed on screen before anyone had voted; no check saw it, a still did. In 2.1 and 2.2 the second kill did not move with the rest (allowed by the rules, but "every second after it" was not done). Both are checks to write: a line about a result only after it; after c everything later moves by the same amount.
- Way 5's promise (code keeps every second, so c is one number) half held: one run of two missed it.
- Code bug found on the way: in a Haiku plan with good moves, the walk "tidying" made things worse (2.2 c). Code now tidies only if that leaves fewer faults.

## Where Sonnet is needed
- **Needed:** the drawing (one call, $0.18, then reused). Both kits passed the code test at the first try and looked right in stills.
- **Helpful, not needed:** words that carry the story (Sonnet alone, or the look: $0.013).
- **Not needed:** rooms, cast, events, walking, camera, fixes. Haiku did them; code did every coordinate.
- Roles: not needed for one minute with this code. Their gain (a fix touches one file) was not cheaper here: one Haiku fixed for $0.001 to $0.007.

## What the files hold (same six in every way)
| file | holds | reads (roles) |
|---|---|---|
| map.json | 8 to 11 rooms on a 3x4 grid, which are joined, furniture names, the meeting room | nothing |
| cast.json | 8 names with colours, who is the impostor | nothing |
| story.json | tasks (who, room, from, to), lights off/on, both kills, body found, meeting, each vote, thrown out, end | map, cast |
| moves.json | who sets off at which second to which room | map, cast, story |
| camera.json | at which second to look at which person, room or the whole map, wide / mid / close | the four above |
| words.json | the lines with from and to | cast, story |
Code (`kit/world.py`, `kit/player.js`): corridors, seats, walking paths, keeping the kill room empty, camera framing and glide, task bar, dark, vote table, cards, all checks.
Code repaired nothing in the walking of the final makes except in way 5, where it writes all task and kill walks itself.

## Measured and guessed
- Measured: dollars, calls, seconds, faults (ledgers and result.json in `runs/`). All calls together: 107, $1.55 (Sonnet $1.33, Haiku $0.21).
- Judged by me from stills: the look, the winner, "can be followed". No movement seen. No Opus.
- Guess: $0.01 to $0.03 for a further video assumes the same kit fits the next order.
- Not counted: my own work, about 84,000 characters of code and orders (about $0.21 at Sonnet's output price, reading not counted). It is reusable.
- Code wrote much of the quality (camera glide, seats, meeting card timing). A worker chooses names, rooms, seconds, shots and lines.
- Room names like MEDBAY or CAFETERIA come from the workers and echo the real game; the drawing and the map are our own.
- Way 5's first runs had a fault from my own code (task length); it was repaired and not counted against Haiku.
- Differences from the order: fix c's check is "from the body to the first vote grows"; the stills of the moments in way 1 use its own drawing.

## Still wrong in the video (`best.mp4`)
- Whole-map shots make the figures tiny; 8 people overlap a little in the meeting room and cross each other there at the start.
- The dark stretch is very dark: rooms nearly vanish.
- "OTTO was not the impostor" is written twice (card and line). "It was RED all along" repeats the end card.
- The end card stands about 7 s. The first 6 s have an empty task bar.
- No movement check by eye; no sound by design.

Where: `kit/` (ORDER.md, run.py, world.py, player.js, stills.py, film.py), `runs/<way>.<run>/` (files, result.json, ledgers, stills, fix_a|b|c).
