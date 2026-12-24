// CLOCK. What happens when. Every function gives 0..1 (y for floatY) and follows the narrator's seconds.

// Tank: full (1) until the drain starts at 6.0, down to .25 by 8.4, held low until the refill at 17.2, full (1) at 19.6.
S.tankK = t => 1 - 0.75 * ease(t, 6.0, 8.4) + 0.75 * ease(t, 17.2, 19.6);

// Bowl: starts at .70, rises to .95 while the tank pours in (6.0-8.4), held while the pipe fills, drains to .05 (11.8-13.9).
S.bowlK = t => 0.7 + 0.25 * ease(t, 6.0, 8.4) - 0.9 * ease(t, 11.8, 13.9);

// Pipe: .30 at rest (the trap holds water), fills to 1 (8.8-11.4), stays full until 12.0, then drains to 0 (12.0-13.9).
S.pipeK = t => (0.3 + 0.7 * ease(t, 8.8, 11.4)) * (1 - ease(t, 12.0, 13.9));

// Flap: closed (0) at rest, lifted by the chain (3.4-5.2), closed again as the handle releases (14.0-15.6).
S.flapUp = t => ease(t, 3.4, 5.2) - ease(t, 14.0, 15.6);

// Handle: pressed (3.0-4.0), held, released (14.0-15.2).
S.handleTurn = t => ease(t, 3.0, 4.0) - ease(t, 14.0, 15.2);

// Tap: opens 14.2-14.6, closes 19.2-19.7. Zero before 14.0 and after 19.7.
S.tapOpen = t => ease(t, 14.2, 14.6) * (1 - ease(t, 19.2, 19.7));

// Float: centre y on the tank water surface, computed from tankK exactly as level() does.
S.floatY = t => S.tankSurfaceY(S.tankK(t));
