const C = LOOK_SHEET.colors, Z = LOOK_SHEET.sizes, P = LOOK_SHEET.places, SH = LOOK_SHEET.shapes;

const lineOf = w => Number(String(w).split(":")[0]);
const timeOf = w => String(w).indexOf(":") >= 0 ? at(w) : from(Number(w));
const rowsFor = (test) => TABLE.filter(test).map(r => ({ r, s: timeOf(r.when) })).sort((a, b) => a.s - b.s);
const latest = (list, t) => { let found = null; for (const e of list) if (e.s <= t) found = e; return found; };

function valueAt(part, verb, t, long, start) {
  const list = rowsFor(r => r.part === part && r.do === verb);
  let v = list.length && start === undefined ? list[0].r.state : start;
  for (const e of list) if (t >= e.s) v = mix(v, e.r.state, ease(t, e.s, e.s + long));
  return v;
}
function runState(t) {
  const list = rowsFor(r => r.part === "compressor" && (r.do === "run" || r.do === "stop"));
  let on = true, last = 0, moved = 0, since = 0;
  for (const e of list) {
    if (e.s > t) break;
    if (on) moved += Math.max(0, e.s - last);
    last = Math.max(0, e.s); on = e.r.do === "run"; since = e.s;
  }
  if (on) moved += t - last;
  return { on, moved, since };
}
function cameraAt(t) {
  const list = rowsFor(r => r.part === "camera");
  let cam = LOOK_SHEET.cameras[list[0].r.place];
  for (const e of list) if (t >= e.s) {
    const to = LOOK_SHEET.cameras[e.r.place], k = ease(t, e.s, e.s + Z.cameraMove);
    cam = [mix(cam[0], to[0], k), mix(cam[1], to[1], k), mix(cam[2], to[2], k)];
  }
  return cam;
}

function serpentine(o) {
  const pts = [[o.start, o.rows[0]]];
  const goRightFirst = o.start < (o.left + o.right) / 2;
  o.rows.forEach((y, i) => {
    const right = goRightFirst ? i % 2 === 0 : i % 2 === 1;
    const end = right ? o.right : o.left;
    pts.push([end, y]);
    if (i < o.rows.length - 1) {
      const ry = (o.rows[i + 1] - y) / 2;
      for (let j = 1; j <= 8; j++) {
        const a = -Math.PI / 2 + Math.PI * j / 8;
        pts.push([end + (right ? 1 : -1) * Math.cos(a) * o.bend, y + ry + Math.sin(a) * ry]);
      }
    }
  });
  return pts;
}
function coilPoints(o) {
  const pts = [[o.from, o.y]], n = o.loops * 14;
  for (let i = 0; i <= n; i++) {
    const k = i / n, a = k * o.loops * Math.PI * 2;
    pts.push([mix(o.from, o.to, k) - Math.sin(a) * o.r * 0.7, o.y - (1 - Math.cos(a)) * o.r * 0.8]);
  }
  pts.push([o.to, o.y]);
  return pts;
}
function lengthOf(pts) {
  let n = 0;
  for (let i = 1; i < pts.length; i++) n += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
  return n;
}
function pointOn(pts, d) {
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1], b = pts[i], n = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (d <= n && n > 0) return [mix(a[0], b[0], d / n), mix(a[1], b[1], d / n)];
    d -= n;
  }
  return pts[pts.length - 1];
}
const EVAP = () => serpentine(SH.evaporator);
const COND = () => serpentine(SH.condenser);
const VALVE = () => SH.valveIn.concat(coilPoints(SH.valveCoil), SH.valveOut);

// PART fridge: the cut-open cabinet, shelf, machine room and floor. Setting: cold 0..1 (colour of the inside, snowflakes).
function drawFridge(g, cold) {
  g.rect(540, 1860, 2400, 1000, { fill: C.floor, line: 0 });
  g.at({ id: "fridge" }, g => {
    g.rect(350, 785, 600, 1150, { fill: C.cabinet, round: 40 });
    g.rect(350, 650, 544, 824, { fill: tint(C.insideWarm, C.insideCold, cold), round: 24 });
    g.rect(358, 1228, 560, 236, { fill: C.machineRoom, round: 18 });
    g.rect(350, 1005, 540, 18, { fill: C.shelf, round: 8 });
    if (cold > 0.7) for (let i = 0; i < 7; i++) g.flake(190 + i * 58, 600 + rnd(i + 3) * 200, 16 * clamp((cold - 0.7) * 4, 0, 1));
  });
}
// PART food: the bowl of soup. Settings: place, size, warm 0..1 (steam), colour name.
function drawFood(g, t, place, size, warm, color) {
  g.at({ id: "food", x: place[0], y: place[1], s: size * Z.foodW / 280 }, g => {
    if (warm > 0.05) for (let i = -1; i <= 1; i++) {
      const pts = [];
      for (let j = 0; j < 8; j++) pts.push([i * 60 + Math.sin(j * 1.1 - t * 4 + i) * 15, -40 - j * 18 * warm]);
      g.line(pts, { w: 14, color: C.steam, soft: true });
    }
    g.shape([[-140, -15], [140, -15], [112, 45], [65, 72], [-65, 72], [-112, 45]], { fill: C.bowl, soft: false });
    g.oval(0, -15, 280, 54, { fill: C[color] });
  });
}
// PART evaporator: the cold coil inside the fridge (silver with blue liquid).
function drawEvaporator(g) {
  g.at({ id: "evaporator" }, g => {
    const p = EVAP();
    g.line(p, { w: Z.coilOuter, color: C.coilInside });
    g.line(p, { w: Z.coilInner, color: C.tubeDark });
  });
}
// PART pipes: the two thick pipes to and from the compressor (cool one blue, hot one orange-red).
function drawPipes(g) {
  [[SH.suction, C.coldLight], [SH.discharge, C.hotLight]].forEach(([p, col]) => {
    g.line(p, { w: Z.pipeOuter, color: C.pipe });
    g.line(p, { w: Z.pipeInner, color: col });
  });
}
// PART valve: the very narrow coiled tube, warm going in and blue coming out. Settings: spray 0..1 (the outlet swells, turns deep blue and squirts a freezing spray), t.
function drawValve(g, t, spray) {
  g.at({ id: "valve" }, g => {
    const a = SH.valveIn.concat(coilPoints(SH.valveCoil));
    g.line(a, { w: Z.tubeOuter, color: C.pipe });
    g.line(a, { w: Z.tubeInner, color: C.hotLight });
    const swell = spray * (Z.pulse + 0.4 * Z.pulse * Math.sin(t * 10));
    g.line(SH.valveOut, { w: Z.tubeOuter + swell, color: C.pipe });
    g.line(SH.valveOut, { w: Z.tubeInner + swell, color: tint(C.coldLight, C.cold, spray) });
    if (spray > 0.02) {
      const len = lengthOf(SH.valveOut);
      for (let i = 0; i < 14; i++) {
        const q = pointOn(SH.valveOut, (i * len / 14 + t * Z.flowSpeed * 2) % len);
        g.circle(q[0], q[1], Z.dot * spray, { fill: C.white, line: 0 });
      }
      const mouth = SH.valveOut[SH.valveOut.length - 1], reach = Z.coilOuter * 4 * spray;
      for (let i = 0; i < 24; i++) {
        const k = (t * 1.8 + rnd(i + 5)) % 1, side = (rnd(i + 61) - 0.5) * 1.5;
        const x = mouth[0] + Math.cos(side) * reach * k, y = mouth[1] + Math.sin(side) * reach * k;
        g.circle(x, y, Z.dot * (0.6 + k) * spray, { fill: i % 2 ? C.cold : C.coldLight, line: 0 });
      }
      for (let i = 0; i < 3; i++) g.flake(mouth[0] + reach * (0.6 + 0.2 * i), mouth[1] + (i - 1) * Z.coilOuter * 1.3 + wave(t + i * 0.3, 0.8, 10), Z.coilOuter * 0.5 * spray);
    }
  });
}
// PART condenser: the black hot coil on the back, hot inside. Settings: hot (true while it gives off heat: it throbs and glows), t.
function drawCondenser(g, t, hot) {
  const beat = hot ? 0.5 + 0.5 * Math.sin(t * 7) : 0;
  g.at({ id: "condenser" }, g => {
    const p = COND();
    g.line(p, { w: Z.coilOuter + Z.pulse * beat, color: C.coilBlack });
    g.line(p, { w: Z.coilInner + Z.pulse * beat, color: tint(C.hotLight, C.hot, beat) });
  });
}
// PART coolant: the drops and gas bubbles that travel round the pipes. Setting: moved (seconds of running).
function drawCoolant(g, moved) {
  const shift = moved * Z.flowSpeed, r = Z.dot;
  const flow = (pts, gap, speed, one) => {
    const len = lengthOf(pts), n = Math.floor(len / gap), step = len / n;
    for (let i = 0; i < n; i++) {
      const d = (i * step + shift * speed) % len, q = pointOn(pts, d);
      one(q[0], q[1], d / len, i);
    }
  };
  g.at({ id: "coolant" }, g => {
    flow(EVAP(), 34, 1, (x, y, k, i) => {
      if (k < 0.55) {
        for (let j = 0; j < 3; j++) g.circle(x + (rnd(i * 3 + j) - 0.5) * 18, y + (rnd(i * 5 + j + 40) - 0.5) * 18, r * 0.55, { fill: C.cold, line: 0 });
      } else g.circle(x, y, r * (0.8 + k * 0.5), { fill: C.white });
    });
    flow(SH.suction, 46, 1, (x, y) => g.circle(x, y, r * 0.85, { fill: C.white }));
    flow(SH.discharge, 24, 1, (x, y) => g.circle(x, y, r * 0.8, { fill: C.hot, line: 0 }));
    flow(COND(), 30, 0.8, (x, y, k) => {
      if (k < 0.5) g.circle(x, y, r * (1.15 - k), { fill: C.white });
      g.circle(x, y, r * (k < 0.5 ? 0.65 : 1.1), { fill: C.hot, line: 0 });
    });
    flow(VALVE(), 26, 1.7, (x, y) => g.circle(x, y, r * 0.55, { fill: x < 130 ? C.cold : C.hot, line: 0 }));
  });
}
// PART compressor: the humming machine, cut open to show the piston. Settings: place, moved, on, squeeze 0..1, t.
function drawCompressor(g, t, place, moved, on, squeeze) {
  const shake = on ? Math.sin(t * 45) * 2.5 : 0, w = Z.compW, h = Z.compH;
  g.at({ id: "compressor", x: place[0] + shake, y: place[1] }, g => {
    g.rect(-100, h / 2, 70, 24, { fill: C.coilBlack, round: 8 });
    g.rect(100, h / 2, 70, 24, { fill: C.coilBlack, round: 8 });
    g.rect(0, 0, w, h, { fill: C.compBody, round: 95 });
    g.rect(0, 0, 250, 130, { fill: C.compWindow, round: 18 });
    const phase = (moved * 1.3) % 1;
    const push = phase < 0.7 ? phase / 0.7 : 1 - (phase - 0.7) / 0.3;
    const face = mix(-70, 55, push);
    g.rect((face - 125) / 2, 0, 16, 16, { fill: C.piston, line: 0 });
    g.line([[-118, 0], [face, 0]], { w: 18, color: C.piston });
    g.rect(face, 0, 26, 112, { fill: C.piston, round: 6 });
    for (let i = 0; i < 12; i++) {
      const x = mix(face + 24, 112, rnd(i + 11)), y = (rnd(i + 31) - 0.5) * 96;
      g.circle(x, y, 8, { fill: tint(C.coldLight, C.hot, push), line: 0 });
    }
    if (squeeze > 0.05) g.arrow([-100, -40], [face - 20, -40], { color: C.hot, w: 16 * squeeze });
    if (on) for (let i = 0; i < 2; i++) {
      const d = 20 + i * 26 + wave(t, 0.5, 6);
      g.line([[-w / 2 - d, -45], [-w / 2 - d - 14, 0], [-w / 2 - d, 45]], { w: 9, color: C.ink, soft: true });
    }
  });
}
// PART thermostat: a box with a switch and a small thermometer. Settings: place, on (switch closed), cold 0..1, and the wire to the compressor.
function drawThermostat(g, place, on, cold) {
  g.at({ id: "thermostat" }, g => {
    g.line(SH.wire, { w: 9, color: on ? C.on : C.off, soft: false, dash: [18, 12] });
  });
  g.at({ id: "thermostat", x: place[0], y: place[1] }, g => {
    g.rect(0, 0, Z.statW, Z.statH, { fill: C.box, round: 20 });
    g.rect(-25, -15, 18, 90, { fill: C.compWindow, round: 9 });
    const high = 12 + 68 * (1 - cold);
    g.rect(-25, 28 - high / 2, 12, high, { fill: tint(C.hot, C.cold, cold), line: 0, round: 6 });
    g.circle(22, -35, 18, { fill: on ? C.on : C.off });
    g.circle(8, 40, 8, { fill: C.ink });
    g.circle(42, 40, 8, { fill: C.ink });
    g.line([[8, 40], on ? [42, 40] : [34, 10]], { w: 9, color: C.ink });
  });
}
// PART heat: wavy moving arrows of one set. Settings: set of [x1, y1, x2, y2], colour name, size, k 0..1 (appearing), t.
function drawHeat(g, t, set, color, size, k) {
  g.at({ id: "heat" }, g => {
    set.forEach((a, n) => {
      const dx = a[2] - a[0], dy = a[3] - a[1], len = Math.hypot(dx, dy), ux = dx / len, uy = dy / len;
      const pts = [];
      for (let i = 0; i <= 14; i++) {
        const q = i / 14 * clamp(k, 0, 1), side = Math.sin(q * 11 - t * 8 + n) * 14 * size;
        pts.push([a[0] + dx * q - uy * side, a[1] + dy * q + ux * side]);
      }
      g.line(pts, { w: Z.heatWidth * size, color: C[color], soft: true });
      const e = pts[pts.length - 1], h = Z.heatHead * size * clamp(k, 0, 1);
      g.shape([[e[0] + ux * h, e[1] + uy * h], [e[0] - uy * h * 0.7, e[1] + ux * h * 0.7], [e[0] + uy * h * 0.7, e[1] - ux * h * 0.7]], { fill: C[color], line: 0 });
    });
  });
}
// PART compare: a card with two thermometers, the hot gas (full) and the room (small house). Settings: place, room 0..1, k.
function drawCompare(g, place, room, k) {
  g.at({ x: place[0], y: place[1], s: k }, g => {
    g.rect(0, 0, 420, 470, { fill: C.plate, round: 36 });
    [[-100, 0.95 * k, C.hot], [100, room, C.heat]].forEach(([x, lv, col]) => {
      g.rect(x, -55, 54, 260, { fill: C.compWindow, round: 27 });
      g.rect(x, 70 - 240 * lv / 2, 34, 240 * lv, { fill: col, line: 0, round: 12 });
      g.circle(x, 92, 42, { fill: col });
    });
    thing(g, "house", 100, 215, 80);
    g.circle(-100, 185, 34, { fill: C.compBody });
    g.circle(-100, 185, 14, { fill: C.hot, line: 0 });
  });
}
// PART label: words on a plate with a line to the thing. Settings: text, spot on screen, pin on screen, k.
function drawLabel(g, text, spot, pin, k) {
  g.line([pin, spot], { w: 8, color: C.ink });
  g.circle(pin[0], pin[1], 13, { fill: C.ink, line: 0 });
  g.at({ x: spot[0], y: spot[1], s: k }, g => {
    g.text(text, 0, 0, { size: Z.labelText, color: C.ink, plate: C.plate });
  });
}

function drawVideo(g, t) {
  const cam = cameraAt(t), mid = P.screenMiddle;
  const toScreen = p => [mid[0] + (p[0] - cam[0]) * cam[2], mid[1] + (p[1] - cam[1]) * cam[2]];
  const run = runState(t);
  const cold = valueAt("inside", "temp", t, Z.tempMove);
  const squeeze = valueAt("compressor", "squeeze", t, 0.4, 0);
  const spray = valueAt("valve", "spray", t, 0.5, 0);
  const food = latest(rowsFor(r => r.part === "food"), t) || rowsFor(r => r.part === "food")[0];
  const back = latest(rowsFor(r => r.part === "heat" && r.place === "outBack"), t);
  const shot = latest(rowsFor(r => r.part === "camera"), t);
  g.fill([C.wallTop, C.wallBottom]);
  g.at({ x: mid[0] - cam[0] * cam[2], y: mid[1] - cam[1] * cam[2], s: cam[2] }, g => {
    drawFridge(g, cold);
    drawFood(g, t, P.food, food.r.size, valueAt("food", "warm", t, 1), food.r.color);
    drawEvaporator(g);
    drawPipes(g);
    drawValve(g, t, spray);
    drawCondenser(g, t, !!back && back.r.do === "on");
    drawCoolant(g, run.moved);
    drawThermostat(g, P.thermostat, run.on, cold);
    drawCompressor(g, t, P.compressor, run.moved, run.on, squeeze);
    Object.keys(LOOK_SHEET.heatSets).forEach(name => {
      const e = latest(rowsFor(r => r.part === "heat" && r.place === name), t);
      if (e && e.r.do === "on") drawHeat(g, t, LOOK_SHEET.heatSets[name], e.r.color, e.r.size, e.s <= 0.3 ? 1 : ease(t, e.s, e.s + 0.5));
    });
    const ring = shot && LOOK_SHEET.rings[shot.r.place];
    if (ring) g.ring(ring[0], ring[1], ring[2], ring[3], ease(t, shot.s + 0.2, shot.s + 0.8));
  });
  const cmp = latest(rowsFor(r => r.part === "compare"), t);
  if (cmp && cmp.r.do === "on") drawCompare(g, P[cmp.r.place], cmp.r.state, pop(t, cmp.s));
  const lab = latest(rowsFor(r => r.part === "label"), t);
  if (lab && t < line(lineOf(lab.r.when)).e + 0.3) drawLabel(g, lab.r.text, P[lab.r.place], toScreen(P[lab.r.pin]), pop(t, lab.s));
}

const SHOTS = rowsFor(r => r.part === "camera");
SHOTS.forEach((e, i) => {
  scene(i === 0 ? 0 : e.s, i === SHOTS.length - 1 ? TIMES.length : SHOTS[i + 1].s, (g, t) => drawVideo(g, t));
});
