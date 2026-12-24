globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Coordinates are the picture's own (no g.at offsets). Side view: tank top left, bowl under it, trap behind (LEFT of) bowl, person on the RIGHT facing left.
// Draw order far to near: shell(wall, floor, tank, bowl, pipe), tankwater, bowlwater, pipewater, flap, chain/handle, float/tap/tapflow, person, labels.
S.col = { bg:["#f6ecd9","#efe0c4"], floor:"#b98a62", porcelain:"#ffffff", inside:"#e4eef2", edge:"#4a5560", water:"#4aa8ea",
  pipe:"#c9d3da", flap:"#d9534a", float:"#f29b38", arm:"#7d8790", tap:"#5f6b75", chain:"#444c55", handle:"#aab4bd",
  shirt:"#6fae5a", skin:"#e8b48f", hair:"#4a3226", text:"#243038", plate:"#ffffff" };
S.geo = {
  groundY:1320,
  tank:{ x0:150, y0:500, x1:650, y1:860 }, // INNER space; walls (18 thick) are drawn outside it; open cut face, lid above y0
  // water polygons for level(): tank = the 4 corners of geo.tank; bowl = geo.bowl
  bowl:[[360,950],[720,950],[705,1045],[645,1120],[540,1150],[430,1140],[375,1095]], // inner shape; porcelain wall and foot go outside it
  neck:{ x0:420, x1:510, y0:860, y1:950 }, // outlet channel tank->bowl, under the flap; shell draws it inside "bowl"; bowlwater pours through it
  pipe:{ pts:[[405,1105],[340,1120],[290,1080],[250,1000],[200,975],[160,1010],[145,1100],[145,1320]], w:70, inner:52 }, // starts at bowl; crest at [200,975]
  handle:{ pivot:[625,570], inLen:155, outLen:85, deg:25 }, // on the right wall; lever inside goes left, knob outside goes right
  flap:{ hinge:[405,854], len:110, th:14, attach:65, deg:55 }, // closed: lies flat on tank floor, x 405..515; attach = distance from hinge to chain
  float:{ x:300, r:55 }, // arm from tap.armFrom to the float's middle
  tap:{ x:150, y:530, armFrom:[195,535], nozzle:[205,550] }, // on the left wall; tapflow falls from nozzle to the water surface
  person:{ x:885, y:1320, h:840, turn:-1 }
};
(function(){
  const cl = v => Math.max(0, Math.min(1, v));
  const sm = (t,a,b) => { const k = cl((t-a)/(b-a)); return k*k*(3-2*k); };
  const run = (t, v0, steps) => steps.reduce((v,[a,b,to]) => v + (to - v) * sm(t,a,b), v0); // steps do not overlap
  S.tankK = t => run(t, .5, [[5.9,8.4,.2],[14.6,17.2,.26],[17.2,19.3,.5]]);
  S.bowlK = t => run(t, .5, [[6.1,8.4,.8],[11.8,13.6,.08],[14.8,18.8,.5]]);
  S.pipeK = t => run(t, .25, [[8.8,10.7,.7],[10.7,11.5,1],[12.9,13.9,.25]]); // share of pipe.pts length filled, counted from the bowl end
  S.handleTurn = t => run(t, 0, [[3.5,4.3,1],[5.8,6.5,0]]);
  S.flapUp = t => run(t, 0, [[4.0,4.9,1],[13.1,13.9,0]]);
  S.tapOpen = t => run(t, 0, [[14.2,14.7,1],[19.0,19.6,0]]);
  S.surfaceY = (k, top, bottom) => bottom + 14 - k * (bottom - top + 28); // same as level()
  S.floatY = t => S.surfaceY(S.tankK(t), S.geo.tank.y0, S.geo.tank.y1);
  const rad = d => d * Math.PI / 180;
  // inner lever end (chain top), rises when pushed
  S.chainTop = t => { const h = S.geo.handle, a = rad(h.deg*S.handleTurn(t)); return [h.pivot[0]-h.inLen*Math.cos(a), h.pivot[1]-h.inLen*Math.sin(a)]; };
  // outer knob: the person's hand is here while pushing (3.5 to 5.8)
  S.knob = t => { const h = S.geo.handle, a = rad(h.deg*S.handleTurn(t)); return [h.pivot[0]+h.outLen*Math.cos(a), h.pivot[1]+h.outLen*Math.sin(a)]; };
  // chain bottom, on the flap
  S.chainEnd = t => { const f = S.geo.flap, a = rad(f.deg*S.flapUp(t)); return [f.hinge[0]+f.attach*Math.cos(a), f.hinge[1]-f.attach*Math.sin(a)-f.th/2]; };
})();

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
function draw(g, t) {
  const C = S.col, G = S.geo;
  g.fill(C.bg);
  g.ground(G.groundY, C.floor);

  // pipe: behind the bowl, so drawn first
  g.at({ id: "pipe" }, g => {
    const P = G.pipe.pts;
    g.line(P, { w: G.pipe.w, color: C.pipe });
    g.line(P, { w: G.pipe.inner, color: C.inside });
  });

  // tank: inner space, left wall, right wall, floor with the gap for the neck
  g.at({ id: "tank" }, g => {
    g.rect(400, 680, 500, 360, { fill: C.inside, line: 0 });
    g.rect(141, 689, 18, 378, { fill: C.porcelain });
    g.rect(659, 689, 18, 378, { fill: C.porcelain });
    g.rect(276, 869, 288, 18, { fill: C.porcelain });
    g.rect(589, 869, 158, 18, { fill: C.porcelain });
  });

  // bowl: porcelain wall outside the inner shape, neck under the flap
  g.at({ id: "bowl" }, g => {
    const B = G.bowl;
    let cx = 0, cy = 0;
    B.forEach(p => { cx += p[0]; cy += p[1]; });
    cx /= B.length; cy /= B.length;
    const outer = B.map(([x, y]) => {
      const dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy);
      return [x + dx / d * 18, y + dy / d * 18];
    });
    g.shape(outer, { fill: C.porcelain });
    g.rect(465, 905, 108, 90, { fill: C.porcelain });
    g.shape(B, { fill: C.inside });
    g.rect(465, 905, 90, 90, { fill: C.inside });
  });
}

if (typeof draw === 'function') __d["shell"] = draw; if (typeof drawTop === 'function') __top["shell"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["shell"] = e.message; }
try { (() => {
function draw(g, t) {
  const T = S.geo.tank;
  const pts = [[T.x0, T.y0], [T.x1, T.y0], [T.x1, T.y1], [T.x0, T.y1]];
  g.at({ id: "tankwater" }, g => {
    level(g, pts, { k: S.tankK(t), color: S.col.water });
  });
}

if (typeof draw === 'function') __d["tankwater"] = draw; if (typeof drawTop === 'function') __top["tankwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["tankwater"] = e.message; }
try { (() => {
function draw(g, t) {
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: S.col.water });
  });
}

if (typeof draw === 'function') __d["bowlwater"] = draw; if (typeof drawTop === 'function') __top["bowlwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bowlwater"] = e.message; }
try { (() => {
function draw(g, t) {
  const pts = S.geo.pipe.pts;
  const k = Math.max(0, Math.min(1, S.pipeK(t)));

  // length of each pipe segment, from the bowl end
  const segs = [];
  let total = 0;
  for (let i = 1; i < pts.length; i++) {
    const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    segs.push(d);
    total += d;
  }

  // walk along the pipe centre line up to the share k of its length
  const target = k * total;
  const out = [pts[0]];
  let done = 0;
  for (let i = 1; i < pts.length; i++) {
    const d = segs[i - 1];
    if (done + d <= target) {
      out.push(pts[i]);
      done += d;
    } else {
      const f = d > 0 ? (target - done) / d : 0;
      out.push([
        pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f,
        pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f
      ]);
      break;
    }
  }

  if (out.length < 2) return;

  // water inside the pipe: the pipe's inner width, same blue all the time
  g.at({ id: "pipewater" }, g => {
    g.line(out, { w: S.geo.pipe.inner, color: S.col.water, line: 0 });
  });
}

if (typeof draw === 'function') __d["pipewater"] = draw; if (typeof drawTop === 'function') __top["pipewater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["pipewater"] = e.message; }
try { (() => {
function draw(g, t) {
  const fx = S.geo.float.x;          // 300
  const r = S.geo.float.r;           // 55
  const ax = S.geo.tap.armFrom;      // [195, 535], where the arm meets the tap

  // float height: rides on the tank water, sinks while the tap runs, then rides up again
  const tank = S.geo.tank;
  const lowY = S.surfaceY(0.2, tank.y0, tank.y1);           // low-water surface
  const sunk = lowY + 8 * ease(t, 14.3, 15.2);               // float drops a little as the tap opens
  let fy = S.floatY(t);
  if (t >= 14.3 && t < 16.8) fy = sunk;
  if (t >= 16.8) fy = mix(sunk, S.floatY(t), ease(t, 16.8, 17.6));

  // tap, on the left wall of the tank
  g.at({ id: "tap" }, g => {
    g.line([[168, 530], [196, 530], [206, 550]], { w: 14, color: S.col.tap, soft: true });
    g.rect(150, 528, 44, 30, { fill: S.col.tap, round: 8 });
  });

  // water coming out of the tap, only while the tap is open
  if (t >= 14.0 && t <= 19.9 && S.tapOpen(t) > 0.02) {
    const nx = S.geo.tap.nozzle[0];  // 205
    const ny = S.geo.tap.nozzle[1];  // 550
    const sy = S.surfaceY(S.tankK(t), tank.y0, tank.y1);
    const L = sy - ny;
    g.at({ id: "tapflow" }, g => {
      g.line([[nx, ny], [nx, sy]], { w: 12, color: S.col.water, soft: true });
      for (let i = 0; i < 4; i++) {
        const k = ((t * 1.4) + i / 4) % 1;
        g.circle(nx, ny + k * L, 7, { fill: S.col.water });
      }
    });
  }

  // float with its arm
  g.at({ x: fx, y: fy, id: "float" }, g => {
    g.line([[ax[0] - fx, ax[1] - fy], [0, 0]], { w: 12, color: S.col.arm, soft: true });
    g.circle(0, 0, r, { fill: S.col.float });
  });
}

if (typeof draw === 'function') __d["float"] = draw; if (typeof drawTop === 'function') __top["float"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["float"] = e.message; }
try { (() => {
function draw(g, t) {
  const k = S.flapUp(t);
  const a = k * 55 * Math.PI / 180;
  const h = S.geo.flap.hinge;
  const L = S.geo.flap.len;
  const th = S.geo.flap.th / 2;
  const u = [Math.cos(a), -Math.sin(a)];
  const n = [Math.sin(a), Math.cos(a)];
  const P = (s, o) => [h[0] + u[0] * s + n[0] * o, h[1] + u[1] * s + n[1] * o];

  g.at({ id: "flap" }, g => {
    g.shape([P(0, th), P(0, -th), P(L, -th), P(L, th)], { fill: S.col.flap, line: 0 });
    g.circle(h[0], h[1], 9, { fill: S.col.edge, line: 0 });
  });
}

if (typeof draw === 'function') __d["flap"] = draw; if (typeof drawTop === 'function') __top["flap"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["flap"] = e.message; }
try { (() => {
function draw(g, t) {
  const H = S.geo.handle;
  const turn = S.handleTurn(t);
  const a = H.deg * turn * Math.PI / 180;
  const top = [H.pivot[0] - H.inLen * Math.cos(a), H.pivot[1] - H.inLen * Math.sin(a)];
  const knob = [H.pivot[0] + H.outLen * Math.cos(a), H.pivot[1] + H.outLen * Math.sin(a)];
  const end = S.chainEnd(t);

  g.at({ id: "chain" }, g => {
    g.line([top, end], { w: 9, color: S.col.chain, soft: true });
    g.circle(end[0], end[1], 8, { fill: S.col.chain });
  });

  g.at({ id: "handle" }, g => {
    g.line([top, H.pivot, knob], { w: 18, color: S.col.handle, soft: true });
    g.circle(H.pivot[0], H.pivot[1], 14, { fill: S.col.edge });
    g.circle(knob[0], knob[1], 16, { fill: S.col.handle });
  });
}

if (typeof draw === 'function') __d["chain"] = draw; if (typeof drawTop === 'function') __top["chain"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["chain"] = e.message; }
try { (() => {
function draw(g, t) {
  const P = S.geo.person;
  // hand on the handle from 3.0 s until the handle is let go after 5.6 s
  const k = ease(t, 3.0, 3.6) * (1 - ease(t, 5.6, 6.2));

  g.at({ id: "person", x: -70 }, g => {
    man(g, {
      x: P.x,
      y: P.y,
      h: P.h,
      turn: P.turn,
      shirt: S.col.shirt,
      skin: S.col.skin,
      hair: S.col.hair,
      style: "long",
      face: { mood: ["calm", "happy", ease(t, 17.0, 19.0)] },
      do: [push(k, t)]
    });
  });
}

if (typeof draw === 'function') __d["person"] = draw; if (typeof drawTop === 'function') __top["person"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["person"] = e.message; }
try { (() => {
function draw(g, t) {}

function drawTop(g, t) {
  const on = n => t >= line(n).s && t <= line(n).e;
  if (on(2)) g.label("Flap lifts up", [470, 847], [0, -430], { at: line(2).s });
  if (on(3)) g.label("Tank water", [400, 680], [-200, -280], { at: line(3).s });
  if (on(4)) g.label("The trap", [200, 975], [20, -55], { at: line(4).s });
  if (on(5)) g.label("Pulled away", [145, 1240], [160, 0], { at: line(5).s });
  if (on(6)) g.label("Float drops", t => [300, S.floatY(t)], [-40, -330], { at: line(6).s });
  if (on(7)) g.label("Tap closes", [150, 530], [0, -130], { at: line(7).s });
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]], [__top, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
