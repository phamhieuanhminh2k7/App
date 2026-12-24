// ===== CLOCK: what happens when (seconds from the narrator's lines) =====
// clk: smooth 0..1 step between seconds a and b (smoothstep); 0 before a, 1 after b
const clk = (t, a, b) => {
  if (t <= a) return 0;
  if (t >= b) return 1;
  const u = (t - a) / (b - a);
  return u * u * (3 - 2 * u);
};

// tank: full 0.75 at rest; drains to low 0.2 in line 6 (14.3-15.3) as the float drops; refills to full (15.5-19.4)
// line 3 (6.0-8.3): the tank drains part of the way to 0.45, so the float visibly drops in line 3 too
S.tankK = t => 0.75 - 0.3 * clk(t, 6.0, 8.3) - 0.25 * clk(t, 14.3, 15.3) + 0.55 * clk(t, 15.5, 19.4);

// bowl: rest 0.59; rises to high 0.8 within line 3 (6.0-8.3); drains to low 0.15 (line 5, 11.8-13.9); refills to rest (line 7)
S.bowlK = t => 0.59 + 0.21 * clk(t, 6.0, 8.3) - 0.65 * clk(t, 11.8, 13.9) + 0.44 * clk(t, 16.8, 19.6);

// pipe: rest 0.25; fills to 1 over line 4 (8.8-11.4); held full; empties back to rest as it is pulled away (12.4-13.9)
S.pipeK = t => 0.25 + 0.75 * clk(t, 8.8, 11.4) - 0.75 * clk(t, 12.4, 13.9);

// flap: closed 0; lifted by the handle across line 2 (3.2-5.0); stays up while water flows; closed again in line 6 (14.2-15.0)
S.flapUp = t => clk(t, 3.2, 5.0) - clk(t, 14.2, 15.0);

// handle: rest 0; pushed at the start of line 2 (3.0-3.5), held, returns to rest at the end of line 2 (5.1-5.6)
S.handleTurn = t => clk(t, 3.0, 3.5) - clk(t, 5.1, 5.6);

// tap: closed until the float drops; opens at 14.0-14.6 (pours from 14.0), closes when the tank is full again (18.9-19.4)
S.tapOpen = t => clk(t, 14.0, 14.6) - clk(t, 18.9, 19.4);

// float: the y of the ball's middle = the tank water's surface for the current tank level, as level() computes it
S.floatY = t => S.geo.surf(S.geo.tankWater, S.tankK(t));
