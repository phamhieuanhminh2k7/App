# Run o2-C2: his two roles: MAP (where allowed), MOVEMENT, plus STORY and SHOW
Order: the harder one (kit/ORDER2.md)
Making: 6 calls, $0.0910, 651 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 24s, 2801 out), map (haiku, 26s, 5379 out), story (haiku, 8s, 280 out), movement (haiku, 278s, 63152 out), show (haiku, 67s, 14626 out), manager:read (sonnet, 6s, 362 out)
Fix: 3 calls, $0.0420, 367 s on the clock (shared with other runs). Calls: fix:map (haiku, 35s, 6812 out), fix:movement (haiku, 282s, 65175 out), fix:show (haiku, 33s, 7679 out)
Faults first draft: 0
Faults made: 0
Faults right after the map was moved: 7
- paths.json: red is in or through a wall at t=1.3 at (818,355) (centre closer than 40 to a wall of mess)
- paths.json: blue is in or through a wall at t=1.6 at (830,355) (centre closer than 40 to a wall of mess)
- paths.json: yellow is in or through a wall at t=2.3 at (830,355) (centre closer than 40 to a wall of mess)
- paths.json: purple is in or through a wall at t=2.8 at (820,355) (centre closer than 40 to a wall of mess)
- paths.json: at the kill t=10 red and blue must both be in power (red (240,380), blue (180,460))
- paths.json: at the report t=14 yellow (300,540) must be in power within 220 of the body (180,460)
- paths.json: red must walk to the power vent (1300,1050) and after the kill, before the report, have a key with jump:true at the engine vent (1600,850)
Faults after the fix: 0
Manager's last look: OK
Looked again in the fix: map, movement, show
