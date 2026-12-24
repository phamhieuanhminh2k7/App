# Run o2-C1: his two roles: MAP (where allowed), MOVEMENT, plus STORY and SHOW
Order: the harder one (kit/ORDER2.md)
Making: 10 calls, $0.1528, 972 s on the clock (shared with other runs). Calls: manager:sheet (sonnet, 29s, 3124 out), map (haiku, 53s, 10878 out), story (haiku, 9s, 1102 out), movement (haiku, 418s, 90956 out), show (haiku, 70s, 15520 out), repair:movement (haiku, 29s, 5751 out), repair:movement (haiku, 106s, 22010 out), manager:read (sonnet, 7s, 417 out), manager-asked:movement (haiku, 127s, 26663 out), repair:movement (haiku, 109s, 20966 out)
Fix: 5 calls, $0.0622, 567 s on the clock (shared with other runs). Calls: fix:map (haiku, 49s, 7928 out), fix:story (haiku, 10s, 419 out), fix:movement (haiku, 362s, 79616 out), fix:show (haiku, 50s, 11592 out), fix:movement (haiku, 85s, 17603 out)
Faults first draft: 1
- paths.json: paths.json is not valid JSON: Unexpected non-whitespace character after JSON at position 1455 (line 9 column 1)
Faults made: 1
- paths.json: at the report t=13.2 yellow (350,945) must be in power within 220 of the body (380,1320)
Faults right after the map was moved: 9
- paths.json: red is in or through a wall at t=3.1 at (355,526) (centre closer than 40 to a wall of lab)
- paths.json: blue is in or through a wall at t=3.5 at (355,529) (centre closer than 40 to a wall of lab)
- paths.json: yellow is in or through a wall at t=6.5 at (261,530) (centre closer than 40 to a wall of lab)
- paths.json: purple is in or through a wall at t=12.6 at (350,530) (centre closer than 40 to a wall of lab)
- events.json: the task spot (1600,300) is not inside the lab
- paths.json: at the kill t=9.4 red and blue must both be in power (red (260,1320), blue (380,1320))
- paths.json: red is still in power at the report t=13.2
- paths.json: at the report t=13.2 yellow (350,945) must be in power within 220 of the body (380,1320)
Faults after the fix: 1
- paths.json: at the report t=13.2 yellow (1660,932) must be in power within 220 of the body (1655,1250)
Manager's last look: ROLE movement: Change yellow's keys so that at t=13.2 yellow is already inside power within 220 of the body at (380,1320), for example at (380,1160). Move yellow's earlier keys sooner as needed (at most 500 units/s), and shift purple's keys to match so purple stays 80–300 from yellow from second 4 until the meeting.
Looked again in the fix: map, story, movement, show, movement
