// ===== DRAWINGS: how each part LOOKS. Each S.art.X draws inside its own named group. =====
// Colours from S.col; places from S.pts / S.geo. No timing here.

S.art = S.art || {};

// ---------- ROOM (backdrop, not a named part) ----------
S.art.room = g => {
  g.fill([S.col.wall[0], S.col.wall[1]]);
  g.ground(S.geo.groundY, S.col.floor, { hill: 0 });
};

// ---------- TANK (open cut-view shell, 12 thick) ----------
S.art.tank = g => {
  g.at({ id: "tank" }, g => {
    const t = S.pts.tank;
    // inner air space (behind the water)
    g.rect((t.innerX0 + t.innerX1) / 2, (t.innerY0 + t.floorY) / 2,
      t.innerX1 - t.innerX0, t.floorY - t.innerY0, { fill: S.col.inside, line: 0 });
    // left, right and floor walls (open at the top, cut view)
    g.shape([[t.x0, t.y0], [t.x0 + t.shell, t.y0], [t.x0 + t.shell, t.y1], [t.x0, t.y1]], { fill: S.col.wall[1], line: 0 });
    g.shape([[t.x1 - t.shell, t.y0], [t.x1, t.y0], [t.x1, t.y1], [t.x1 - t.shell, t.y1]], { fill: S.col.wall[1], line: 0 });
    g.shape([[t.x0, t.y1 - t.shell], [t.x1, t.y1 - t.shell], [t.x1, t.y1], [t.x0, t.y1]], { fill: S.col.wall[1], line: 0 });
    // outline of the shell
    g.line([[t.x0, t.y0], [t.x0, t.y1], [t.x1, t.y1], [t.x1, t.y0]], { w: 6, color: S.col.line });
  });
};

// ---------- TANK WATER (level polygon, k 0..1) ----------
// Note: S.art.tankwater is called with k; it is the water level inside the tank.
S.art.tankwater = (g, k) => {
  g.at({ id: "tankwater" }, g => {
    g.level(S.pts.tankWater, { k: k, color: S.col.water });
  });
};

// ---------- BOWL (china bowl, outer shape with inside drawn over it) ----------
S.art.bowl = g => {
  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowlOuter, { fill: S.col.china, line: 6, color: S.col.line });
    g.shape(S.geo.bowl, { fill: S.col.inside, line: 0 });
    // drain channel from tank floor to bowl top
    const n = S.pts.neck;
    g.rect((n.x0 + n.x1) / 2, (n.y0 + n.y1) / 2, n.x1 - n.x0, n.y1 - n.y0, { fill: S.col.china, line: 0 });
  });
};

// ---------- BOWL WATER (level polygon; optional pour stream from the tank) ----------
S.art.bowlwater = (g, k, pour, t) => {
  g.at({ id: "bowlwater" }, g => {
    g.level(S.geo.bowl, { k: k, color: S.col.water });
    if (pour > 0) {
      // stream from the neck exit down onto the bowl surface
      const top = [470, 952], bot = [470, S.pts.bowl.surfAt(k)];
      const yEnd = Math.max(top[1], bot[1]) * 1 + 0;
      g.line([top, [470, Math.max(top[1] + 4, Math.min(bot[1], yEnd))]], {
        w: 22 * pour, color: S.col.water, soft: true, draw: pour
      });
    }
  });
};

// ---------- PIPE (empty trap, the bent pipe behind the bowl) ----------
S.art.pipe = g => {
  g.at({ id: "pipe" }, g => {
    g.line(S.pts.pipe.line, { w: S.pts.pipe.w, color: S.col.china, soft: false });
    g.line(S.pts.pipe.line, { w: S.pts.pipe.w + 8, color: S.col.line, line: 0 });
  });
};

// ---------- PIPE WATER (fill the centre line from its start to fraction k) ----------
S.art.pipewater = (g, k, t) => {
  g.at({ id: "pipewater" }, g => {
    const kk = Math.max(0, Math.min(1, k));
    if (kk <= 0) return;
    const end = S.pts.pipe.at(kk);
    const run = S.pts.pipe.line.filter((p, i) => {
      // keep the points of the centre line that lie before the fill front
      return pathLenUpTo(S.pts.pipe.line, p) <= kk * S.pts.pipe.len;
    });
    run.push(end);
    g.line(run, { w: S.pts.pipe.waterW, color: S.col.water, soft: true });
  });
};

// helper: arc length from the start of the centre line to point p (nearest vertex)
function pathLenUpTo(line, p) {
  let acc = 0;
  for (let i = 0; i < line.length; i++) {
    if (line[i] === p) return acc;
    if (i > 0) acc += dist(line[i - 1], line[i]);
  }
  return acc;
}

// ---------- FLOAT (ball plus rod to the tap body) ----------
// up: no argument; y = the ball's middle (sits on the water surface)
S.art.float = (g, y) => {
  g.at({ id: "float" }, g => {
    const cx = S.pts.float.x;
    g.line([S.pts.floatRod(S.geo.levels.tankFull)[0], [cx, y]], { w: 8, color: S.col.metal, soft: true });
    g.circle(cx, y, S.pts.float.r, { fill: S.col.float, line: 4, color: S.col.line });
  });
};

// ---------- TAP (body on the tank's right wall, with a mouth) ----------
S.art.tap = (g, open) => {
  g.at({ id: "tap" }, g => {
    const b = S.pts.tap.body, m = S.pts.tap.mouth;
    g.circle(b[0], b[1], 22, { fill: S.col.metal, line: 4, color: S.col.line });
    g.rect(m[0] - 6, (b[1] + m[1]) / 2, 14, m[1] - b[1] + 10, { fill: S.col.metal, line: 0 });
    g.circle(m[0], m[1], 9, { fill: S.col.chain, line: 0 });
  });
};

// ---------- TAP FLOW (water from the mouth down to the surface; only while open) ----------
S.art.tapflow = (g, open, surfaceY, t) => {
  g.at({ id: "tapflow" }, g => {
    if (open <= 0) return;
    const m = S.pts.tap.mouth;
    const len = Math.max(0, surfaceY - m[1]);
    g.line([m, [m[0], m[1] + len]], { w: 12 * open, color: S.col.water, soft: true });
  });
};

// ---------- FLAP (rubber flap on the neck, hinged at the right) ----------
S.art.flap = (g, up) => {
  g.at({ id: "flap" }, g => {
    const hinge = S.pts.flap.hinge;
    const end = S.pts.flap.endAt(up);
    const h = S.pts.flap.h;
    const mid = [(hinge[0] + end[0]) / 2, (hinge[1] + end[1]) / 2];
    const ang = Math.atan2(end[1] - hinge[1], end[0] - hinge[0]);
    g.line([hinge, end], { w: h, color: S.col.flap, soft: true });
    g.circle(hinge[0], hinge[1], h / 2, { fill: S.col.flap, line: 0 });
  });
};

// ---------- CHAIN (from the lever end to the flap ring) ----------
S.art.chain = (g, turn, up) => {
  g.at({ id: "chain" }, g => {
    const a = S.pts.chain.from(turn), b = S.pts.chain.to(up);
    const L = dist(a, b);
    const sag = L < S.pts.chain.tautLen ? (S.pts.chain.tautLen - L) * 0.5 : 0;
    const mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag];
    g.line([a, mid, b], { w: 6, color: S.col.chain, soft: true });
    const n = 9;
    for (let i = 1; i < n; i++) {
      const f = i / n;
      const x = (1 - f) * (1 - f) * a[0] + 2 * (1 - f) * f * mid[0] + f * f * b[0];
      const y = (1 - f) * (1 - f) * a[1] + 2 * (1 - f) * f * mid[1] + f * f * b[1];
      g.circle(x, y, 5, { fill: S.col.chain, line: 0 });
    }
  });
};

// ---------- HANDLE (pivot lever with tip outside and lever end inside) ----------
S.art.handle = (g, turn) => {
  g.at({ id: "handle" }, g => {
    const p = S.pts.handle.pivot;
    const tip = S.pts.handle.tipAt(turn);
    const lev = S.pts.handle.leverAt(turn);
    g.line([tip, p, lev], { w: 16, color: S.col.metal, soft: true });
    g.circle(p[0], p[1], 14, { fill: S.col.chain, line: 0 });
    g.circle(tip[0], tip[1], 12, { fill: S.col.metal, line: 0 });
  });
};

// ---------- PERSON (drawn figure, faces right; hand reaches the handle tip at push) ----------
S.art.person = (g, t, push) => {
  g.at({ id: "person" }, g => {
    const P_ = S.pts.person;
    g.man({
      x: P_.x, y: P_.y, h: P_.h, shirt: S.col.shirt, hair: S.col.hair, skin: S.col.skin,
      style: "long", turn: .3,
      do: [push > 0 ? push(push, t) : push(0, t)],
    });
  });
};
