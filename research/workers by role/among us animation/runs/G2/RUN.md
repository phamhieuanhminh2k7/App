# Run G2: roles write meaning (rooms, times, who goes where), code does the geometry
Order: the first one (kit/ORDER.md)
Making: 9 calls, $0.0644, 244 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 24s, 2785 out), map (haiku, 98s, 20284 out), look (haiku, 12s, 2085 out), story (haiku, 6s, 249 out), route (haiku, 41s, 7374 out), camera (haiku, 5s, 340 out), words (haiku, 4s, 144 out), repair:route (haiku, 17s, 2375 out), manager:read (sonnet, 10s, 280 out)
Fix: 2 calls, $0.0054, 65 s on the clock (shared with other runs). Calls: fix:map (haiku, 39s, 6761 out), fix:camera (haiku, 16s, 1817 out)
Faults first draft: 1
- route.json: red is in or through a wall at t=2.9 at (635,895) (outside every room and corridor)
Faults made: 0
Faults right after the map was moved: 1
- shots.json: the view centre moves faster than 1500 units/s between t=13.3 and 14
Faults after the fix: 0
Manager's last look: OK
Looked again in the fix: map, camera
