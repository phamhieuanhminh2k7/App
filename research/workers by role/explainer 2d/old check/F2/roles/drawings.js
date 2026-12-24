// ART. How each part LOOKS. Each function draws its part inside its own named group.
// Uses S.geo, S.pts, S.col and the clock values S.tankK, S.bowlK, S.pipeK, S.handleTurn, S.tapOpen.
// Pass k = S.handleTurn(t) to handle, chain and flap, so the parts stay joined.
// Draw order (scene's job): ground, tank, tankwater, bowl, pipe, bowlwater, pipewater, chain, handle, flap, float, tap, tapflow, person.

S.art = S.art || {};

// Water: one colour (S.col.water) for every water part. level() keeps it inside its shape.
S.art.water = (g, points, k, id) =>
  g.at({ id: id }, g => {
    level(g, points, { k: k, color: S.col.water, glass: "rgba(255,255,255,.3)" });
  });

// Tank: the glass box, drawn first so the water sits inside it.
S.art.tank = g =>
  g.at({ id: "tank" }, g => {
    const b = S.geo.tank;
    g.rect((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2, b.x1 - b.x0, b.y1 - b.y0, {
      fill: S.col.tank,
      round: 10,
    });
  });

// Tank water: the glass box filled to the level of the clock.
S.art.tankwater = (g, t) =>
  S.art.water(g, S.pts.tankWater, S.tankK(t), "tankwater");

// Bowl: the bowl outline.
S.art.bowl = g =>
  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.bowl, soft: true });
  });

// Bowl water: filled to the bowl level of the clock.
S.art.bowlwater = (g, t) =>
  S.art.water(g, S.pts.bowlWater, S.bowlK(t), "bowlwater");

// Pipe (trap): the empty body. Drawn behind the bowl, starting inside it.
S.art.pipe = g =>
  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe.pts, { w: S.pts.pipeWidth, color: S.col.pipe, soft: true });
  });

// Pipe water: fills the trap to the pipe level of the clock.
S.art.pipewater = (g, t) =>
  g.at({ id: "pipewater" }, g => {
    pipe(g, S.pts.pipeWater, {
      w: S.pts.pipeWidth,
      full: S.pipeK(t),
      moved: 0,
      color: S.col.water,
    });
  });

// Handle: the outside arm on the tank wall, pivoting at the pivot.
S.art.handle = (g, k) =>
  g.at({ id: "handle" }, g => {
    const P = S.pts.pivot;
    g.line(S.pts.handleLine(k), { w: 22, color: S.col.handle, soft: true });
    g.circle(P[0], P[1], 16, { fill: S.col.handle });
  });

// Chain: from the lever end down to the top of the flap, always 170 long.
S.art.chain = (g, k) =>
  g.at({ id: "chain" }, g => {
    const c = S.pts.chain(k);
    g.line([c.top, c.bottom], { w: 8, color: S.col.chain });
  });

// Flap: the rubber flap on the tank floor, lifted by the chain.
// up = S.handleTurn(t), so the flap rises exactly with the chain.
S.art.flap = (g, up) =>
  g.at({ id: "flap" }, g => {
    const f = S.pts.flap(up);
    g.rect(f.x, f.y, f.w, f.h, { fill: S.col.flap, round: 6 });
  });

// Float: a ball riding on the tank water surface.
S.art.float = (g, t) =>
  g.at({ id: "float" }, g => {
    const p = S.pts.float(S.tankK(t));
    g.circle(p[0], p[1], S.pts.floatR, { fill: S.col.float });
  });

// Tap: body outside the left wall, nozzle inside the tank.
S.art.tap = g =>
  g.at({ id: "tap" }, g => {
    const b = S.pts.tapBody;
    g.rect(b.x, b.y, b.w, b.h, { fill: S.col.tap, round: 6 });
    // Connector across the wall at the body height, then down into the spout.
    g.line([[b.x + b.w / 2, b.y], [132, b.y], S.pts.tapSpout], {
      w: 12,
      color: S.col.tap,
      soft: true,
    });
  });

// Tap flow: only while the tap is open (14.0 to 19.9).
S.art.tapflow = (g, t) => {
  if (t < 14.0 || t > 19.9 || S.tapOpen(t) <= 0) return;
  g.at({ id: "tapflow" }, g => {
    g.line(S.pts.tapflow(S.tankK(t)), { w: 10, color: S.col.water, soft: true });
  });
};

// Person: stands on the ground, facing the tank, pushing the handle.
// The hand follows S.handleTurn(t) through push(). Its reach is the open note in S.pts.check.
S.art.person = (g, t) => {
  man(g, {
    id: "person",
    x: S.pts.person.x,
    y: S.pts.person.feetY,
    h: S.geo.person.h,
    turn: -1,
    shirt: S.col.shirt,
    skin: S.col.skin,
    hair: S.col.hair,
    trousers: S.col.trousers,
    style: "long",
    face: { mood: "calm" },
    do: [push(S.handleTurn(t), t)],
  });
};
