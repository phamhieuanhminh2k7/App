# Run G2: set parts, manager sonnet, 5 role(s)

- Making: 11 calls, $0.0606 (manager 68%), 2.2 min on the clock (runs side by side, so waiting is in it). $0.182 per minute of video.
- Faults found by code: 7 at first join, 3 at the end.
- Fix (note: a full tank's water top half-way down): $0.0149 (manager $0.0139), 25.5 s, changed: state. Water top below rim: 0.19 -> 0.43. Done: yes. Faults after: 3.

## Left at the end
- LOOK tap: "tap" changes its size (235 to 314 across) at second 7.5
- ACT bowlwater: line 3 (6-8.4 s, "Water from the tank pours down into the bowl."): the bowl water does not go up (by 20 or more)
- ACT pipewater: line 4 (8.8-11.4 s, "The pipe behind the bowl fills and starts to suck."): no water climbs in the pipe
