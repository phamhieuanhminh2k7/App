// SHARED SHEET: geometry and colours only. Timing functions (S.tankK, S.bowlK, ...) are defined by the state role.
// Coordinates: x right, y DOWN. Everything is above y 1370 and inside x 40..1040.
S.geo = {
  ground: { y: 1360 },
  // Tank: open-top box outline, floor at y1.
  tank: { x0: 200, y0: 240, x1: 680, y1: 600 },
  // Bowl: outline open at the top; the water rim is at rimY.
  bowl: {
    rimY: 880,
    points: [[180, 880], [700, 880], [660, 1040], [580, 1150], [440, 1180], [300, 1150], [220, 1040]]
  },
  // Pipe (trap): centre line starts INSIDE the bowl bottom, runs behind the bowl, bends, ends at the drain.
  pipe: { w: 70, points: [[520, 1130], [520, 1250], [760, 1250], [760, 1340]] },
  // Handle: pivot on the tank's outer right wall; end is where the chain hangs from.
  handle: { pivot: [700, 330], end: [790, 300] },
  // Chain: from the handle's arm end to the flap.
  chain: { from: [790, 300], to: [460, 572] },
  // Flap: closed rubber flap sitting on the tank floor (floor y = 600, so its bottom edge is 600).
  flap: { x: 440, y: 586, w: 120, h: 28, floor: 600 },
  // Float: ball radius 40. Its middle rides on the tank water surface (see surfaceY).
  float: { x: 600, r: 40 },
  // Tap: metal tap at the tank's right wall.
  tap: { x: 668, y: 290 },
  // Person stands right of the toilet; his hand reaches the handle's arm end.
  person: { x: 880 },
  bowlX: 440,
  // Water surface y for tank fill k (0..1). Full (k=1) sits halfway between tank.y0 and tank.y1.
  // bottom + 14 - k * (bottom - mid + 14), with mid = (top + bottom) / 2, top = tank.y0, bottom = tank.y1.
  surfaceY(k) {
    const top = this.tank.y0, bottom = this.tank.y1;
    return bottom + 14 - k * (bottom - (top + bottom) / 2 + 14);
  }
};

S.col = {
  sky: "#dff0f7",
  ground: "#7cc36a",
  water: "#3b9de0",      // the ONE blue for all water (tank, bowl, pipe, tap stream)
  tank: "#e9eef2",
  bowl: "#f4f7f9",
  pipe: "#dfe6ea",
  outline: "#3d4650",
  handle: "#8a94a0",
  chain: "#6b737c",
  flap: "#b5523b",
  float: "#f2c94c",
  tap: "#b8c2cc",
  shirt: "#e8604c",
  skin: "#f1c27d",
  hair: "#3a2a1f",
  label: "#222222"
};
