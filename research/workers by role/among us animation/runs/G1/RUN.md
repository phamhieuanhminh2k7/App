# Run G1: roles write meaning (rooms, times, who goes where), code does the geometry
Order: the first one (kit/ORDER.md)
Making: 10 calls, $0.0525, 152 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 26s, 2491 out), map (haiku, 9s, 417 out), look (haiku, 15s, 1971 out), story (haiku, 5s, 249 out), route (haiku, 6s, 414 out), camera (haiku, 9s, 258 out), words (haiku, 9s, 144 out), repair:map (haiku, 14s, 1921 out), repair:route (haiku, 17s, 2069 out), manager:read (sonnet, 7s, 619 out)
Fix: 4 calls, $0.0094, 121 s on the clock (shared with other runs). Calls: fix:map (haiku, 24s, 3916 out), fix:route (haiku, 38s, 6542 out), fix:camera (haiku, 15s, 1542 out), fix:route (haiku, 21s, 2180 out)
Faults first draft: 6
- map.json: room power is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room lab is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room engine is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- map.json: room store is not joined to mess by overlapping corridors (two rectangles must share an area at least 90 across and more than 0 deep; only touching edges is not enough)
- route.json: red moves 960 units/s between t=8.9 and t=9.53 (max 500)
- route.json: green is in or through a wall at t=2.2 at (1373,578) (outside every room and corridor)
Faults made: 0
Faults right after the map was moved: 3
- route.json: blue is in or through a wall at t=1.5 at (1224,579) (centre closer than 40 to a wall of mess)
- route.json: yellow is in or through a wall at t=2.0 at (1224,579) (centre closer than 40 to a wall of mess)
- shots.json: the view centre moves faster than 1500 units/s between t=7.2 and 8
Faults after the fix: 1
- route.json: yellow is in or through a wall at t=2.1 at (1231,601) (outside every room and corridor)
Manager's last look: OK
Looked again in the fix: map, route, camera, route
