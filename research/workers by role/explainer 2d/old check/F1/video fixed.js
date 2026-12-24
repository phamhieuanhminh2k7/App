globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// SHARED SHEET. Assign only to S. Heights: y DOWN; everything above y 1370; x 40..1040.
S.col = {
  water: "#2f9fd8",            // the one blue for ALL water
  tankWall: "#dfe6ec",
  bowl: "#f4f7f9",
  pipe: "#c9d1d8",
  handle: "#8a939b",
  chain: "#6b737b",
  flap: "#3c4a57",
  float: "#f2a33a",
  tap: "#9aa4ad",
  ground: "#7cc36a",
  skin: "#f1c6a0",
  hair: "#3a2a20",
  shirt: "#e8604c",
  label: "#1d2b36",
  skyTop: "#8cc6ea",
  skyBottom: "#dff0f7"
};

S.geo = {
  ground: 1340,
  // tank: open box, glass points run clockwise from top-left
  tank: { x0: 140, y0: 400, x1: 500, y1: 660 },
  tankPts: [[140, 400], [500, 400], [500, 660], [140, 660]],
  // bowl: outline shape, top at y 780
  bowl: [[110, 780], [530, 780], [500, 930], [470, 1000], [170, 1000], [140, 930]],
  // trap: centre line starts inside the bowl's bottom and goes over a bend
  pipe: { w: 70, pts: [[400, 990], [400, 1120], [560, 1120], [560, 1010], [720, 1010], [720, 1250]] },
  // handle pivot on the tank's right side and arm end
  handle: { px: 520, py: 470, ex: 585, ey: 440 },
  // chain runs from the handle arm end to the flap
  chain: { from: [585, 440], to: [330, 640] },
  // flap lies on the tank floor (bottom edge = tank y1 = 660)
  flap: { x: 320, y: 650, w: 130, h: 20 },
  float: { x: 430, r: 26 },
  tap: { x: 180, y: 372 },          // on the tank's wall, above the top edge
  person: { x: 880 }
};

// STATE: fullness and positions by second t (narrator's seconds)
S.tankK = t => 1 - 0.65 * ease(t, 6.0, 8.4) + 0.55 * ease(t, 14.3, 19.2);
S.bowlK = t => 0.7 + 0.25 * ease(t, 6.0, 8.4) - 0.85 * ease(t, 11.8, 13.9);
S.pipeK = t => ease(t, 8.8, 11.4) * (1 - ease(t, 12.2, 13.9));
S.flapUp = t => ease(t, 3.6, 4.4) * (1 - ease(t, 14.2, 15.6));
S.handleTurn = t => ease(t, 3.0, 3.8) * (1 - ease(t, 5.4, 6.4));
S.tapOpen = t => ease(t, 14.0, 14.6) * (1 - ease(t, 19.0, 19.6));

// float centre sits ON the tank water surface, same formula as level()
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// STATE: what happens when (narrator's seconds)
// Full tank = 0.5 on the level() scale, so its water top sits halfway down from the rim (y 530).

S.tankK = t => 0.5 - 0.325 * ease(t, 6.0, 8.4) + 0.275 * ease(t, 14.3, 19.2);

S.bowlK = t => 0.7 + 0.25 * ease(t, 6.0, 8.4) - 0.85 * ease(t, 11.8, 13.9);

S.pipeK = t => ease(t, 8.8, 11.4) * (1 - ease(t, 12.2, 13.9));

S.flapUp = t => ease(t, 3.6, 4.4) * (1 - ease(t, 14.2, 15.6));

S.handleTurn = t => ease(t, 3.0, 3.8) * (1 - ease(t, 5.4, 6.4));

S.tapOpen = t => ease(t, 14.0, 14.6) * (1 - ease(t, 19.0, 19.6));

// float centre sits ON the tank water surface, same formula as level()
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  // ground first: sky and grass, painted to every edge
  g.fill([S.col.skyTop, S.col.skyBottom]);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  // tank: open box outline with a floor, empty
  g.at({ id: "tank" }, g => {
    const box = [[140, 400], [140, 660], [500, 660], [500, 400]];
    g.line(box, { w: 24, color: dark(S.col.tankWall), soft: true });
    g.line(box, { w: 12, color: S.col.tankWall, soft: true });
  });

  // bowl: outline basin, empty
  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.bowl, line: 12 });
  });

  // trap: the bent pipe as an empty outlined channel starting in the bowl
  g.at({ id: "pipe" }, g => {
    const pts = S.geo.pipe.pts;
    g.line(pts, { w: S.geo.pipe.w + 14, color: dark(S.col.pipe), soft: true });
    g.line(pts, { w: S.geo.pipe.w - 14, color: S.col.skyBottom, soft: true });
  });
}

function drawTop(g, t) {
  // labels lie over everybody, kept above y 1370 and inside x 40..1040
  g.label("Water tank", [140, 400], [-40, -70]);
  g.label("Bowl", [530, 880], [110, -30]);
  g.label("Bent pipe", [400, 1100], [-150, 60]);
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
// ===== the water role: tank, bowl, pipe and the tap stream =====

// The tank refills during 17.2-19.4 s so the water visibly rises in line 7.
// S.floatY reads S.tankK at call time, so the float rides on this same surface.
S.tankK = t => 0.5 - 0.325 * ease(t, 6.0, 8.4) + 0.325 * ease(t, 17.2, 19.4);

// Clip a polygon to the half-plane y >= c (Sutherland-Hodgman, one edge).
function clipBelowY(poly, c) {
  const out = [];
  const n = poly.length;
  for (let i = 0; i < n; i++) {
    const a = poly[i];
    const b = poly[(i + 1) % n];
    const aIn = a[1] >= c;
    const bIn = b[1] >= c;
    if (aIn) out.push(a);
    if (aIn !== bIn) {
      const k = (c - a[1]) / (b[1] - a[1]);
      out.push([a[0] + (b[0] - a[0]) * k, c]);
    }
  }
  return out;
}

// Clip a polygon to one axis-aligned edge. axis 0 = x, 1 = y.
// keepGE true keeps coordinate >= c, false keeps coordinate <= c.
function clipAxis(poly, axis, c, keepGE) {
  const ins = p => (keepGE ? p[axis] >= c : p[axis] <= c);
  const out = [];
  const n = poly.length;
  for (let i = 0; i < n; i++) {
    const a = poly[i];
    const b = poly[(i + 1) % n];
    const aIn = ins(a);
    const bIn = ins(b);
    if (aIn) out.push(a);
    if (aIn !== bIn) {
      const k = (c - a[axis]) / (b[axis] - a[axis]);
      const o = 1 - axis;
      const p = [0, 0];
      p[axis] = c;
      p[o] = a[o] + (b[o] - a[o]) * k;
      out.push(p);
    }
  }
  return out;
}

// Part of a polyline between fractions f0 and f1 of its total length.
function partOfPath(pts, f0, f1) {
  const segs = [];
  let L = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i];
    const b = pts[i + 1];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    segs.push({ a, b, len, s: L });
    L += len;
  }
  const A = f0 * L;
  const B = f1 * L;
  if (B <= A) return [];
  const pointAt = d => {
    for (const sg of segs) {
      if (d <= sg.s + sg.len) {
        const k = sg.len ? (d - sg.s) / sg.len : 0;
        return [sg.a[0] + (sg.b[0] - sg.a[0]) * k, sg.a[1] + (sg.b[1] - sg.a[1]) * k];
      }
    }
    return pts[pts.length - 1];
  };
  const out = [pointAt(A)];
  for (const sg of segs) {
    if (sg.s > A && sg.s < B) out.push(sg.b);
  }
  out.push(pointAt(B));
  return out;
}

// Unit normal of the segment a->b.
function segNormal(a, b) {
  const dx = b[0] - a[0];
  const dy = b[1] - a[1];
  const len = Math.hypot(dx, dy);
  if (!len) return [0, 1];
  return [-dy / len, dx / len];
}

// Turn a polyline into a filled tube of half-width hw (mitred corners),
// so the water is a solid shape exactly like the tank and bowl water.
function tubePoly(pts, hw) {
  const L = [];
  const R = [];
  const n = pts.length;
  for (let i = 0; i < n; i++) {
    let nrm;
    if (i === 0) {
      nrm = segNormal(pts[0], pts[1]);
    } else if (i === n - 1) {
      nrm = segNormal(pts[n - 2], pts[n - 1]);
    } else {
      const a = segNormal(pts[i - 1], pts[i]);
      const b = segNormal(pts[i], pts[i + 1]);
      let m = [a[0] + b[0], a[1] + b[1]];
      const ml = Math.hypot(m[0], m[1]);
      if (ml < 1e-6) {
        nrm = a;
      } else {
        m = [m[0] / ml, m[1] / ml];
        const d = Math.max(0.3, m[0] * a[0] + m[1] * a[1]);
        nrm = [m[0] / d, m[1] / d];
      }
    }
    L.push([pts[i][0] + nrm[0] * hw, pts[i][1] + nrm[1] * hw]);
    R.push([pts[i][0] - nrm[0] * hw, pts[i][1] - nrm[1] * hw]);
  }
  return L.concat(R.reverse());
}

function draw(g, t) {
  const C = S.col.water;
  const G = S.geo;

  // TANK WATER: same surface formula as the shared sheet, drawn as a plain fill
  const T = G.tank;
  const tankSurf = T.y1 + 14 - S.tankK(t) * (T.y1 - T.y0 + 28);
  const tankPoly = clipBelowY(G.tankPts, tankSurf);
  g.at({ id: "tankwater" }, g => {
    if (tankPoly.length > 2) {
      g.shape(tankPoly, { fill: C, line: 0, shade: false });
    }
  });

  // BOWL WATER: same surface formula, clipped to the bowl outline
  const bTop = Math.min(...G.bowl.map(p => p[1]));
  const bBot = Math.max(...G.bowl.map(p => p[1]));
  const bowlSurf = bBot + 14 - S.bowlK(t) * (bBot - bTop + 28);
  const bowlPoly = clipBelowY(G.bowl, bowlSurf);
  g.at({ id: "bowlwater" }, g => {
    if (bowlPoly.length > 2) {
      g.shape(bowlPoly, { fill: C, line: 0, shade: false });
    }
  });

  // PIPE WATER: fills the trap from the bowl end, climbs the rising leg,
  // spills over the top of the bend, then drains out of the far end.
  // The water is clipped to a box that grows upward from y 1250 to y 963
  // between 8.8s and 11.4s, so the water visibly climbs over the pipe top.
  const fill = ease(t, 8.8, 11.4);
  const drain = ease(t, 12.2, 13.9);
  const pipeSeg = partOfPath(G.pipe.pts, drain, fill);
  const hw = G.pipe.w / 2;
  const boxTop = 1250 + (963 - 1250) * fill;
  g.at({ id: "pipewater" }, g => {
    if (pipeSeg.length > 1) {
      let poly = tubePoly(pipeSeg, hw);
      poly = clipAxis(poly, 0, 378, true);
      poly = clipAxis(poly, 0, 755, false);
      poly = clipAxis(poly, 1, boxTop, true);
      poly = clipAxis(poly, 1, 1250, false);
      if (poly.length > 2) {
        g.shape(poly, { fill: C, line: 0, shade: false });
      }
    }
  });

  // TAP STREAM: same blue, drawn only while the tap is open
  if (t >= 14.0 && t < 19.9) {
    const surf = T.y1 + 14 - S.tankK(t) * (T.y1 - T.y0 + 28);
    const pts = [[G.tap.x, G.tap.y + 16], [G.tap.x, surf]];
    g.at({ id: "tapflow" }, g => {
      stream(g, pts, {
        n: 9,
        moved: t * 300,
        draw: (g, i, k) => g.circle(0, 0, 9, { fill: C, line: 0, shade: false })
      });
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function draw(g, t) {
  const hp = S.geo.handle;
  const base = Math.atan2(hp.ey - hp.py, hp.ex - hp.px);
  const len = Math.hypot(hp.ex - hp.px, hp.ey - hp.py);
  const ang = base - S.handleTurn(t) * 0.7;
  const ax = hp.px + len * Math.cos(ang);
  const ay = hp.py + len * Math.sin(ang);

  const u = S.flapUp(t);
  const fy = 650 - 70 * u;
  const ftop = fy - 10;

  // float: sits on the tank water surface, drawn in absolute coordinates
  const fx = S.geo.float.x;
  const fr = S.geo.float.r;
  const surf = S.floatY(t);
  const hingeX = 430;
  const hingeY = 340;

  g.at({ id: "handle" }, g => {
    g.line([[hp.px, hp.py], [ax, ay]], { w: 16, color: S.col.handle });
    g.circle(hp.px, hp.py, 18, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    const n = 12;
    const bx = 330, by = ftop;
    g.line([[ax, ay], [bx, by]], { w: 6, color: S.col.chain });
    for (let i = 0; i <= n; i++) {
      const x = ax + (bx - ax) * i / n;
      const y = ay + (by - ay) * i / n;
      g.circle(x, y, 7, { fill: S.col.chain });
    }
  });

  g.at({ id: "flap" }, g => {
    g.rect(320, fy, 130, 20, { fill: S.col.flap, round: 8 });
  });

  g.at({ id: "float" }, g => {
    g.line([[hingeX, hingeY], [fx, surf]], { w: 6, color: S.col.float });
    g.circle(fx, surf, fr, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.rect(180, 372, 36, 56, { fill: S.col.tap, round: 6 });
    g.rect(205, 380, 20, 12, { fill: S.col.tap, round: 4 });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  const k = S.handleTurn(t);
  const mood = t < 8.8 ? "calm" : t < 14.3 ? "worried" : "happy";
  g.at({ id: "person" }, g => {
    man(g, {
      x: 860,
      y: 1340,
      h: 720,
      arm: 460,
      shirt: S.col.shirt,
      hair: S.col.hair,
      skin: S.col.skin,
      style: "long",
      turn: -1,
      face: { mood },
      do: [point(k, [585, 440])]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
