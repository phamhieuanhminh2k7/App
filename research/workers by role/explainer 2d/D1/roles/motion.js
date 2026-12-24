// ===== MOTION: put the parts together for second t =====

// Helper used by the drawing file's arc-length code. Defined only if no other file has it.
if (typeof dist === "undefined") {
  globalThis.dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
}

// pour: the stream from the tank into the bowl runs during line 3 (6.0-8.6)
const pourK = t => ease(t, 6.0, 6.4) * (1 - ease(t, 8.0, 8.6));

// Person walks a little during line 1 (0.3-2.6): 0 at the start and end, peak in the middle
const personMove = t => {
  const u = Math.max(0, Math.min(1, (t - 0.3) / 2.3));
  return Math.sin(Math.PI * u);
};

// Trap centre line cut at the ground line (y 1340), so the pipe stroke stays above y 1385.
const PIPE_CUT = G.pipe.slice(0, 5).concat([[860, 1340]]);

const cutLen = pts => {
  let a = 0;
  for (let i = 1; i < pts.length; i++) a += dist(pts[i - 1], pts[i]);
  return a;
};

// the part of the cut centre line from its start to fraction k (k 0..1)
const cutFill = k => {
  const total = cutLen(PIPE_CUT);
  let d = Math.max(0, Math.min(1, k)) * total;
  const out = [PIPE_CUT[0]];
  for (let i = 1; i < PIPE_CUT.length; i++) {
    const L = dist(PIPE_CUT[i - 1], PIPE_CUT[i]);
    if (d >= L) {
      out.push(PIPE_CUT[i]);
      d -= L;
    } else {
      const f = L ? d / L : 0;
      const a = PIPE_CUT[i - 1], b = PIPE_CUT[i];
      out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
      break;
    }
  }
  return out;
};

// Tank water: level() is a top-level kit function, called with the group g
S.art.tankwater = (g, k) => {
  g.at({ id: "tankwater" }, g => {
    level(g, S.pts.tankWater, { k: k, color: S.col.water });
  });
};

// Bowl water: level() plus the pour stream
S.art.bowlwater = (g, k, pour, t) => {
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: k, color: S.col.water });
    if (pour > 0) {
      const top = [470, 952];
      const surfY = S.pts.bowl.surfAt(k);
      const bot = [470, Math.max(top[1] + 4, surfY)];
      g.line([top, bot], { w: 22 * pour, color: S.col.water, soft: true, draw: pour });
    }
  });
};

// Pipe: empty trap, cut at the ground line so it stays above y 1385
S.art.pipe = g => {
  g.at({ id: "pipe" }, g => {
    g.line(PIPE_CUT, { w: S.pts.pipe.w + 8, color: S.col.line, soft: false });
    g.line(PIPE_CUT, { w: S.pts.pipe.w, color: S.col.china, soft: false });
  });
};

// Pipe water: fills the cut centre line from its start to fraction k
S.art.pipewater = (g, k, t) => {
  g.at({ id: "pipewater" }, g => {
    const kk = Math.max(0.01, Math.min(1, k));
    const run = cutFill(kk);
    if (run.length < 2) return;
    g.line(run, { w: S.pts.pipe.waterW, color: S.col.water, soft: true });
  });
};

// Person: walks a little in line 1, then pushes the handle in line 2 (k = handle turn)
S.art.person = (g, t, k) => {
  g.at({ id: "person" }, g => {
    const Q = S.pts.person;
    man(g, {
      x: Q.x + 40 * personMove(t), y: Q.y, h: Q.h,
      shirt: S.col.shirt, hair: S.col.hair, skin: S.col.skin,
      style: "long", turn: .3,
      do: [push(k, t)],
    });
  });
};

function draw(g, t) {
  const tk = S.tankK(t);
  const bk = S.bowlK(t);
  const pk = S.pipeK(t);
  const up = S.flapUp(t);
  const turn = S.handleTurn(t);
  const open = S.tapOpen(t);
  const surf = S.pts.tankSurf(tk);

  // backdrop
  S.art.room(g);

  // pipe (empty trap), drawn every second
  g.at({ id: "pipe" }, g => {
    g.line(PIPE_CUT, { w: S.pts.pipe.w + 8, color: S.col.line, soft: false });
    g.line(PIPE_CUT, { w: S.pts.pipe.w, color: S.col.china, soft: false });
  });

  // pipewater, drawn every second (rest level 0.25 or more)
  g.at({ id: "pipewater" }, g => {
    const run = cutFill(Math.max(0.01, Math.min(1, pk)));
    if (run.length >= 2) g.line(run, { w: S.pts.pipe.waterW, color: S.col.water, soft: true });
  });

  // bowl (china bowl with inside and drain channel), drawn every second
  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowlOuter, { fill: S.col.china, line: 6, color: S.col.line });
    g.shape(S.geo.bowl, { fill: S.col.inside, line: 0 });
    const n = S.pts.neck;
    g.rect((n.x0 + n.x1) / 2, (n.y0 + n.y1) / 2, n.x1 - n.x0, n.y1 - n.y0, { fill: S.col.china, line: 0 });
  });

  S.art.bowlwater(g, bk, pourK(t), t);
  S.art.tank(g);
  S.art.tankwater(g, tk);
  S.art.tap(g, open);
  S.art.tapflow(g, open, surf, t);
  S.art.float(g, S.floatY(t));
  S.art.flap(g, up);
  S.art.chain(g, turn, up);
  S.art.handle(g, turn);
  S.art.person(g, t, turn);
}

function drawTop(g, t) {
  g.label("Cistern", [560, 760], [-120, -330], { at: 0.5 });
  g.label("Lever", [290, 650], [-150, -170], { at: 3.0 });
  g.label("Trap", t2 => S.pts.pipe.at(0.62), [110, -120], { at: 8.8 });
  g.label("Ball", t2 => [S.geo.floatX, S.floatY(t2)], [130, -200], { at: 14.3 });
}
