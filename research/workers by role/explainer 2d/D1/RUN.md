# Run D1: set pipeline, manager sonnet, 4 role(s)

- Making: 11 calls, $0.1086 (manager 64%), 4.5 min on the clock (runs side by side, so waiting is in it). $0.326 per minute of video.
- Faults found by code: 28 at first join, 27 at the end.
- Fix (note: a full tank's water top half-way down): $0.0229 (manager $0.0157), 47.0 s, changed: clock, then motion. Water top below rim: none -> none. Done: no, file broken. Faults after: 28.

## Left at the end
- RUN role:motion: the file of "motion" throws: g.level is not a function
- MISSING tank: the part "tank" is never drawn
- MISSING tankwater: the part "tankwater" is never drawn
- MISSING bowlwater: the part "bowlwater" is never drawn
- MISSING handle: the part "handle" is never drawn
- MISSING chain: the part "chain" is never drawn
- MISSING flap: the part "flap" is never drawn
- MISSING float: the part "float" is never drawn
