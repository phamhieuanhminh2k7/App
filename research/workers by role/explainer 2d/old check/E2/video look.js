globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Order back to front: shell, tankwater, bowlwater, pipewater, flap, float/tap/tapflow, chain/handle, person, labels
S.col = { water:"#4aa8ea", sky:["#fdf1dc","#f7e2c4"], floor:"#c99a6b", china:"#ffffff", inside:"#e8eef2", line:"#34404a",
  metal:"#9aa7b2", handle:"#c9d1d8", float:"#f28c38", flap:"#d9534a", chain:"#6b7680", shirt:"#6fbf73", skin:"#f2c29b", hair:"#5a3a28", label:"#ffffff" };
S.geo = {
  ground:1340,   // shell paints the whole background and floor
  tank:{ x0:360, y0:360, x1:900, y1:760 },   // INNER water space; walls go outside it, 18 thick; open top
  outlet:{ x0:455, x1:545, y:760 },   // hole in tank floor
  flushDuct:[[500,760],[500,830],[430,890],[420,940]],   // shell: duct width 54, tank hole into bowl; water in it only while pouring (bowlwater draws it)
  bowl:[[380,880],[700,880],[690,1010],[660,1075],[660,1140],[570,1150],[470,1110],[405,1020]],   // INNER shape, also the level() points; open at right between y 1075 and 1140 into the pipe
  pedestal:[[470,1140],[650,1170],[680,1340],[450,1340]],
  pipe:{ pts:[[655,1108],[725,1105],[770,1040],[800,950],[840,930],[880,955],[900,1050],[905,1200],[905,1340]], w:76 },   // centre line, starts at bowl; shell draws it hollow (outer w 100)
  handle:{ pivot:[360,420], outer:[280,420], inner:[500,430] },   // one lever through the left wall
  flap:{ hinge:[455,752], len:95, h:18 },   // closed: lies flat from hinge to the right, on the floor; opens by turning up to -70 degrees about hinge
  float:{ x:720, r:48, armFrom:[862,392] },   // float arm: straight from armFrom to the ball's middle
  tap:{ x:900, y:385, spout:[845,400] },   // on the right wall; tapflow falls straight from spout to the tank water surface (S.floatY(t))
  person:{ x:165, y:1340, h:820 },   // faces right; hand on S.handEnd(t) from about 2.9 to 5.4
  labels:{ note:"place labels in free space: top y 180..300, right of bowl above pipe x 730..1030 y 800..870, lower left of pipe" }
};
(() => {
  const sm = (t,a,b) => { const u = Math.max(0, Math.min(1, (t-a)/(b-a))); return u*u*(3-2*u); };
  const track = (t, v0, steps) => steps.reduce((v,[a,b,to]) => v + (to-v)*sm(t,a,b), v0);   // steps must not overlap
  const lerp = (p,q,k) => [p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k];
  S.handleTurn = t => track(t, 0, [[3.2,3.8,1],[5.2,5.8,0]]);
  S.flapUp = t => track(t, 0, [[3.7,4.7,1],[8.4,9.1,0]]);
  S.tankK = t => track(t, .72, [[6.0,8.6,.18],[14.8,17.2,.25],[17.2,19.3,.72]]);   // level() k with the tank rectangle
  S.bowlK = t => track(t, .5, [[6.1,8.6,.8],[8.8,11.4,.7],[11.8,13.7,.08],[14.8,19.0,.5]]);   // level() k with S.geo.bowl
  S.pipeK = t => track(t, .25, [[8.8,11.2,1],[13.2,14.2,.25]]);   // fraction of pipe length filled, from the bowl end; .25 = resting water before the bend
  S.flowing = t => sm(t,10.6,11.2) * (1 - sm(t,13.4,13.9));   // 0..1, moving streaks in bowlwater and pipewater
  S.pouring = t => sm(t,6.0,6.4) * (1 - sm(t,8.3,8.7));   // water through outlet and duct
  S.tapOpen = t => track(t, 0, [[14.4,15.0,1],[18.9,19.4,0]]);
  S.floatY = t => { const T = S.geo.tank; return T.y1 + 14 - S.tankK(t) * (T.y1 - T.y0 + 28); };
  S.handEnd = t => lerp(S.geo.handle.outer, [286,465], S.handleTurn(t));
  S.chainTop = t => lerp(S.geo.handle.inner, [495,382], S.handleTurn(t));   // handle's inner end = chain's top
  S.flapTip = t => { const F = S.geo.flap, a = -70*S.flapUp(t)*Math.PI/180; return [F.hinge[0]+F.len*Math.cos(a), F.hinge[1]+F.len*Math.sin(a)]; };   // chain's bottom; let the chain sag when slack
})();

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
function draw(g, t) {
  const C = S.col, G = S.geo;
  const T = G.tank;

  // Background and floor
  g.fill(C.sky);
  g.ground(G.ground, C.floor, { hill: 0 });

  // Flush duct: tank outlet down into the bowl (water is drawn later by bowlwater)
  g.line(G.flushDuct, { w: 62, color: C.line });
  g.line(G.flushDuct, { w: 54, color: C.china });

  // Tank: open-top walls, floor with the outlet hole left open
  g.at({ id: "tank" }, g => {
    const top = T.y0 - 18, bottom = T.y1 + 18;
    const cy = (top + bottom) / 2, h = bottom - top;
    // empty inner space
    g.rect((T.x0 + T.x1) / 2, (T.y0 + T.y1) / 2, T.x1 - T.x0, T.y1 - T.y0, { fill: C.inside, line: 0 });
    // left and right walls, 18 thick
    g.rect(T.x0 - 9, cy, 18, h, { fill: C.china, line: 0 });
    g.rect(T.x1 + 9, cy, 18, h, { fill: C.china, line: 0 });
    // floor, split around the outlet hole
    const fy = T.y1 + 9;
    const o = G.outlet;
    g.rect((T.x0 - 18 + o.x0) / 2, fy, o.x0 - (T.x0 - 18), 18, { fill: C.china, line: 0 });
    g.rect((o.x1 + T.x1 + 18) / 2, fy, (T.x1 + 18) - o.x1, 18, { fill: C.china, line: 0 });
  });

  // Pipe (the bent trap): hollow tube starting at the bowl.
  // Its lower end stops at y 1300 so the rounded ends stay above the subtitle zone (y 1385).
  const pipePts = G.pipe.pts.slice(0, -1).concat([[905, 1300]]);
  g.at({ id: "pipe" }, g => {
    g.line(pipePts, { w: G.pipe.w + 24, color: C.china });
    g.line(pipePts, { w: G.pipe.w, color: C.inside });
  });

  // Bowl: pedestal, china wall, empty inner bowl
  g.at({ id: "bowl" }, g => {
    const c = [540, 1010], k = 1.08;
    // outer wall: scale the inner outline outward, keep the pipe opening exact
    const O = G.bowl.map(p => (p[0] === 660)
      ? p
      : [c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k]);
    g.shape(G.pedestal, { fill: C.china, line: 0 });
    g.shape(O, { fill: C.china, line: 0 });
    g.shape(G.bowl, { fill: C.inside, line: 0 });
  });
}

if (typeof draw === 'function') __d["shell"] = draw; if (typeof drawTop === 'function') __top["shell"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["shell"] = e.message; }
try { (() => {
function draw(g, t) {
  const T = S.geo.tank;
  const ys = S.floatY(t);
  const pts = [[T.x0, ys], [T.x1, ys], [T.x1, T.y1], [T.x0, T.y1]];
  g.at({ id: "tankwater" }, g => {
    g.shape(pts, { fill: S.col.water, line: 0 });
  });
}

if (typeof draw === 'function') __d["tankwater"] = draw; if (typeof drawTop === 'function') __top["tankwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["tankwater"] = e.message; }
try { (() => {
function draw(g, t) {
  g.at({ id: "bowlwater" }, g => {
    const B = S.geo.bowl;
    const top = 880, bottom = 1150;
    const clipBelow = (poly, ys) => {
      const out = [];
      for (let i = 0; i < poly.length; i++) {
        const a = poly[i], b = poly[(i + 1) % poly.length];
        const ain = a[1] >= ys, bin = b[1] >= ys;
        if (ain) out.push(a);
        if (ain !== bin) {
          const k = (ys - a[1]) / (b[1] - a[1]);
          out.push([a[0] + (b[0] - a[0]) * k, ys]);
        }
      }
      return out;
    };

    // Water surface from the same rule as level(): y = bottom + 14 - k * (bottom - top + 28)
    const k = S.bowlK(t);
    const ys = bottom + 14 - k * (bottom - top + 28);
    const water = clipBelow(B, ys);
    if (water.length >= 3) {
      g.shape(water, { fill: S.col.water, line: 0, soft: false, shade: false });
    }

    const p = S.pouring(t);
    if (p > 0) {
      // Only the part of the duct that lies inside the bowl, so no water stands outside it.
      g.line([[430, 905], [420, 940]], { w: 54, color: S.col.water, line: 0, soft: false, draw: p });
    }

    const f = S.flowing(t);
    if (f > 0) {
      const off = (t * 220) % 170;
      for (let i = 0; i < 3; i++) {
        const x = 430 + ((off + i * 60) % 170);
        const y = 960 + i * 60;
        g.line([[x, y], [x + 60, y]], { w: 10, color: S.col.water, line: 0, soft: true, draw: f });
      }
    }
  });
}

if (typeof draw === 'function') __d["bowlwater"] = draw; if (typeof drawTop === 'function') __top["bowlwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bowlwater"] = e.message; }
try { (() => {
function draw(g, t) {
  g.at({ id: "pipewater" }, g => {
    // Water only inside the pipe, never below y 1240 (subtitles start at y 1385).
    const P = S.geo.pipe.pts.slice(0, 7); // bowl end up to [905,1200]
    const segs = [];
    let L = 0;
    for (let i = 1; i < P.length; i++) {
      const d = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
      segs.push(d);
      L += d;
    }
    const k = Math.max(0, Math.min(1, S.pipeK(t)));
    const target = k * L;
    const sub = [P[0]];
    let acc = 0;
    for (let i = 1; i < P.length; i++) {
      const d = segs[i - 1];
      if (acc + d <= target) {
        sub.push(P[i]);
        acc += d;
      } else {
        const u = d > 0 ? (target - acc) / d : 0;
        sub.push([
          P[i - 1][0] + (P[i][0] - P[i - 1][0]) * u,
          P[i - 1][1] + (P[i][1] - P[i - 1][1]) * u
        ]);
        break;
      }
    }
    if (sub.length < 2) sub.push([P[1][0], P[1][1]]);
    pipe(g, sub, {
      w: S.geo.pipe.w,
      full: 1,
      moved: t * 200 * S.flowing(t),
      color: S.col.water
    });
  });
}

if (typeof draw === 'function') __d["pipewater"] = draw; if (typeof drawTop === 'function') __top["pipewater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["pipewater"] = e.message; }
try { (() => {
function draw(g, t) {
  const F = S.geo.float, T = S.geo.tap;
  const y = S.floatY(t);

  g.at({ id: "float" }, g => {
    g.line([F.armFrom, [F.x, y]], { w: 12, color: S.col.metal, soft: true });
    g.circle(F.x, y, F.r, { fill: S.col.float });
    g.circle(F.x - 16, y - 16, 12, { fill: light(S.col.float) });
  });

  g.at({ id: "tap" }, g => {
    g.line([[T.x, T.y], T.spout], { w: 26, color: S.col.metal, soft: true });
    g.circle(T.x + 18, T.y, 22, { fill: S.col.metal });
  });

  if (t >= 14.0 && t <= 19.9) {
    g.at({ id: "tapflow", a: S.tapOpen(t) }, g => {
      g.line([T.spout, [T.spout[0], y]], { w: 14, color: S.col.water, soft: true });
    });
  }
}

if (typeof draw === 'function') __d["float"] = draw; if (typeof drawTop === 'function') __top["float"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["float"] = e.message; }
try { (() => {
function draw(g, t) {
  const H = S.geo.flap.hinge;
  const tip = S.flapTip(t);
  g.at({ id: "flap" }, g => {
    g.line([H, tip], { w: 18, color: S.col.flap, soft: true });
    g.circle(H[0], H[1], 11, { fill: S.col.flap });
  });
}

if (typeof draw === 'function') __d["flap"] = draw; if (typeof drawTop === 'function') __top["flap"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["flap"] = e.message; }
try { (() => {
function draw(g, t) {
  const pivot = [360, 420];
  const outer = S.handEnd(t);
  const top = S.chainTop(t);
  const tip = S.flapTip(t);

  g.at({ id: "handle" }, g => {
    g.line([outer, pivot, top], { w: 18, color: S.col.metal });
    g.circle(pivot[0], pivot[1], 16, { fill: S.col.metal });
  });

  g.at({ id: "chain" }, g => {
    const L = 330;
    const d = Math.hypot(tip[0] - top[0], tip[1] - top[1]);
    const h = Math.sqrt(Math.max(0, 3 * d * (L - d) / 8));
    const pts = [];
    for (let i = 0; i < 9; i++) {
      const u = i / 8;
      pts.push([
        top[0] + (tip[0] - top[0]) * u,
        top[1] + (tip[1] - top[1]) * u + 4 * h * u * (1 - u)
      ]);
    }
    g.line(pts, { w: 8, color: S.col.chain });
    pts.forEach(p => g.circle(p[0], p[1], 9, { fill: S.col.chain }));
  });
}

if (typeof draw === 'function') __d["chain"] = draw; if (typeof drawTop === 'function') __top["chain"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["chain"] = e.message; }
try { (() => {
function draw(g, t) {
  const pk = ease(t, 2.9, 3.1) * (1 - ease(t, 5.4, 5.6));
  const hand = S.handEnd(t);
  g.at({ id: "person" }, g => {
    man(g, {
      x: 165, y: 1340, h: 820,
      arm: 420,
      shirt: S.col.shirt, skin: S.col.skin, hair: S.col.hair,
      face: { mood: ["calm", "happy", ease(t, 13.8, 14.6)] },
      do: [point(pk, hand)]
    });
  });
}

if (typeof draw === 'function') __d["person"] = draw; if (typeof drawTop === 'function') __top["person"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["person"] = e.message; }
try { (() => {
function draw(g, t) {
  // labels only; no parts drawn here
}

function drawTop(g, t) {
  g.label("Water tank", [630, 360], [0, -110], { at: at("tank") });
  g.label("Handle", [280, 420], [-120, -150], { at: at("handle") });
  g.label("Rubber flap", [455, 752], [-190, -30], { at: at("flap") });
  g.label("Bowl", [600, 880], [0, -50], { at: at("bowl") });
  g.label("Bent pipe", [840, 930], [100, -80], { at: at("pipe") });
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]], [__top, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
