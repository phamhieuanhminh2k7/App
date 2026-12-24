# Run o2-G1: roles write meaning (rooms, times, who goes where), code does the geometry
Order: the harder one (kit/ORDER2.md)
Making: 13 calls, $0.0881, 299 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 39s, 4238 out), map (haiku, 26s, 4866 out), look (haiku, 13s, 1884 out), story (haiku, 9s, 770 out), route (haiku, 43s, 8334 out), camera (haiku, 25s, 4173 out), words (haiku, 11s, 144 out), repair:route (haiku, 20s, 2273 out), repair:camera (haiku, 16s, 1571 out), repair:route (haiku, 20s, 2958 out), repair:camera (haiku, 15s, 1930 out), manager:read (sonnet, 15s, 850 out), manager-asked:camera (haiku, 10s, 762 out)
Fix: 3 calls, $0.0241, 237 s on the clock (shared with other runs). Calls: fix:map (haiku, 40s, 6948 out), fix:route (haiku, 148s, 30082 out), fix:route (haiku, 36s, 7243 out)
Faults first draft: 2
- route.json: purple is 314 from yellow at t=4.0 (80 to 300 from second 4 to the meeting at 14.5; yellow is at (334,958))
- shots.json: at t=9.7 red at (375,230) is not followed (view (837,324) zoom 1.10; from 7 to 10.6 red on screen, zoom 0.8 or more)
Faults made: 0
Faults right after the map was moved: 3
- route.json: blue is in or through a wall at t=2.0 at (1377,507) (centre closer than 40 to a wall of mess)
- route.json: yellow is in or through a wall at t=1.5 at (1224,519) (centre closer than 40 to a wall of mess)
- route.json: purple is in or through a wall at t=1.7 at (1401,516) (centre closer than 40 to a wall of mess)
Faults after the fix: 1
- route.json: yellow is in or through a wall at t=3.7 at (1404,1209) (centre closer than 40 to a wall of store)
Manager's last look: ROLE camera: delete the t=10.6 shot that moves to red in engine (about (1730,330)), so the view glides straight from the t=10.1 shot on red at the power vent to the t=12.2 shot, which keeps red on screen until the jump and removes the too-fast move.
Looked again in the fix: map, route, route
