const BOXES = {
  fridge: [40, 220, 700, 1100],
  food: [105, 720, 425, 1045],
  thermostat: [430, 650, 650, 880],
  evaporator: [105, 260, 645, 540],
  compressor: [730, 1100, 1040, 1370],
  condenser: [740, 305, 930, 955],
  valve: [150, 1105, 505, 1335]
};

const COLD = "#3d9be9", HOT = "#f0582f", INK = "#263445", HEAT = "#ff8c1a";

const rows = (x0, x1, y0, gap, n, fromRight) => {
  const p = [];
  for (let i = 0; i < n; i++) {
    const right = (i % 2 === 0) !== fromRight, y = y0 + i * gap;
    const a = right ? x0 : x1, b = right ? x1 : x0;
    p.push([a, y], [b, y]);
    if (i < n - 1) {
      const d = right ? 1 : -1;
      p.push([b + d * 18, y + gap * .25], [b + d * 18, y + gap * .75]);
    }
  }
  return p;
};
const capillary = () => {
  const p = [[470, 1070], [470, 1150]];
  for (let i = 0; i <= 96; i++) {
    const k = i / 96, a = k * Math.PI * 12;
    p.push([460 - 300 * k + 34 * Math.sin(a), 1235 - 80 * Math.cos(a)]);
  }
  return p;
};
const LOOP = [
  { kind: "evap", part: "evaporator", pts: rows(130, 620, 310, 90, 3, false) },
  { kind: "suction", pts: [[620, 490], [715, 490], [715, 1200], [760, 1200]] },
  { kind: "discharge", pts: [[945, 1160], [945, 330], [915, 330]] },
  { kind: "cond", part: "condenser", pts: rows(755, 915, 330, 100, 7, true) },
  { kind: "liquid", pts: [[755, 930], [732, 930], [732, 1070], [470, 1070]] },
  { kind: "valve", part: "valve", pts: capillary() },
  { kind: "spray", pts: [[160, 1155], [75, 1155], [75, 310], [130, 310]] }
];

function measure(pts) {
  const d = [0];
  for (let i = 1; i < pts.length; i++) d.push(d[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return d;
}
function pointAt(pts, d, x) {
  let i = 1;
  while (i < pts.length - 1 && d[i] < x) i++;
  const k = Math.max(0, Math.min(1, (x - d[i - 1]) / ((d[i] - d[i - 1]) || 1)));
  return [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k];
}
function tube(g, pts, w, color) {
  g.line(pts, { w: w + 10, color: INK });
  g.line(pts, { w, color });
  g.at({ a: .45 }, g => g.line(pts, { w: Math.max(3, w * .3), color: "#ffffff" }));
}
function partState(s, name) {
  return Object.assign({ on: 0, hot: name === "condenser" ? 1 : name === "food" ? .8 : name === "compressor" ? .4 : 0, scale: 1 }, s[name]);
}
function mainColor(p, cold, hot) {
  return p.color || tint(cold || COLD, hot || HOT, p.hot);
}
function part(g, s, name, draw) {
  const b = BOXES[name], cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2, p = partState(s, name);
  g.at({ id: name, x: cx, y: cy, s: p.scale || 1 }, g => {
    g.at({ x: -cx, y: -cy }, g => { draw(g, p); });
  });
}
function wavy(g, a, b, t, i) {
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L, p = [];
  for (let j = 0; j <= 16; j++) {
    const k = j / 16, w = Math.sin(k * 11 - t * 8 + i) * 13 * Math.sin(Math.PI * k);
    p.push([a[0] + dx * k - uy * w, a[1] + dy * k + ux * w]);
  }
  const head = [[b[0] + ux * 30, b[1] + uy * 30], [b[0] - uy * 24, b[1] + ux * 24], [b[0] + uy * 24, b[1] - ux * 24]];
  g.at({ a: .75 + .25 * Math.sin(t * 6 + i * 2) }, g => {
    g.line(p, { w: 16, color: HEAT });
    g.shape(head, { fill: HEAT, line: 0 });
  });
}

function drawFridge(g, p) {
  g.rect(370, 660, 660, 880, { fill: p.color || "#e9eef3", round: 46 });
  g.rect(355, 660, 590, 830, { fill: [tint("#cfeafb", "#f6e7d6", p.hot), "#eef8fd"], round: 26 });
  g.rect(678, 660, 30, 840, { fill: "#b9c6d2", round: 8 });
  for (let y = 270; y < 1060; y += 46) g.line([[666, y], [690, y + 24]], { w: 5, color: "#8fa0b0" });
  g.rect(355, 1048, 580, 18, { fill: "#a9d3e8", round: 8 });
  g.rect(315, 626, 350, 12, { fill: "#a9d3e8", round: 6 });
  g.rect(100, 1330, 50, 40, { fill: INK, round: 8 });
  g.rect(640, 1115, 50, 40, { fill: INK, round: 8 });
  g.circle(180, 590, 30, { fill: "#e8604c" });
  g.rect(255, 582, 46, 76, { fill: "#8ccf73", round: 14 });
  g.rect(255, 540, 24, 16, { fill: INK, round: 4 });
}
function drawEvaporator(g, p) {
  g.rect(375, 400, 540, 250, { fill: "#d5e2ec", round: 24 });
  for (let x = 160; x <= 600; x += 34) g.line([[x, 290], [x, 510]], { w: 7, color: "#a7bccd" });
  tube(g, LOOP[0].pts, 34, mainColor(p, "#66bdf5", "#f39a6b"));
  const cold = 1 - p.hot;
  for (let i = 0; i < 9; i++) {
    const x = 140 + i * 60, y = 525 + (i % 2) * 8;
    g.at({ a: cold * (.5 + .5 * p.on) }, g => { g.flake(x, y, 13); });
  }
}
function drawCondenser(g, p) {
  for (let x = 765; x <= 915; x += 25) g.line([[x, 312], [x, 950]], { w: 5, color: "#3b4350" });
  tube(g, LOOP[3].pts, 30, p.color || tint("#3a3f4a", HOT, p.hot));
  g.rect(728, 420, 32, 18, { fill: INK });
  g.rect(728, 820, 32, 18, { fill: INK });
}
function drawValve(g, p) {
  g.rect(315, 1225, 370, 215, { fill: "#f3e7c9", round: 30 });
  tube(g, LOOP[5].pts, 13, p.color || tint("#c98a45", HOT, p.hot * .7));
  g.circle(470, 1100, 20, { fill: "#d9a441" });
  g.circle(160, 1155, 20, { fill: "#d9a441" });
}
function drawCompressor(g, p, t) {
  const on = p.on, shake = Math.sin(t * 50) * 3 * on, a = on ? t * 11 : .8;
  g.rect(885, 1352, 270, 30, { fill: INK, round: 10 });
  g.at({ x: shake }, g => {
    g.rect(885, 1232, 290, 230, { fill: p.color || tint("#465568", "#a9503d", p.hot), round: 100 });
    g.rect(885, 1235, 244, 176, { fill: "#dfe6ec", round: 60 });
    const cx = 830, cy = 1240, px = cx + Math.cos(a) * 30, py = cy + Math.sin(a) * 30;
    const head = 917 + Math.cos(a) * 32;
    g.rect(935, 1240, 130, 104, { fill: "#8796a6", round: 12 });
    g.rect((head + 992) / 2, 1240, Math.max(8, 992 - head), 80, { fill: tint(COLD, HOT, (head - 885) / 64), round: 6 });
    g.circle(cx, cy, 52, { fill: "#f2b544" });
    g.line([[cx, cy], [px, py]], { w: 16, color: INK });
    g.line([[px, py], [head, 1240]], { w: 16, color: "#566477" });
    g.rect(head, 1240, 30, 90, { fill: "#3c4859", round: 6 });
    g.circle(px, py, 12, { fill: "#fff" });
    g.circle(cx, cy, 11, { fill: INK });
    g.rect(945, 1128, 54, 34, { fill: "#d9a441", round: 8 });
    g.rect(747, 1200, 34, 54, { fill: "#d9a441", round: 8 });
  });
  if (on > 0) for (let i = 0; i < 3; i++) {
    const r = 18 + i * 15;
    g.at({ a: on * (.5 + .5 * Math.sin(t * 12 - i)) }, g => { g.line([[1040 + i * 9, 1240 - r], [1052 + i * 11, 1240], [1040 + i * 9, 1240 + r]], { w: 7, color: INK, soft: true }); });
  }
}
function drawFood(g, p, t) {
  g.oval(265, 1028, 250, 34, { fill: "#c9d6e0" });
  g.shape([[115, 900], [415, 900], [390, 975], [335, 1028], [195, 1028], [140, 975]], { fill: p.color || "#e8604c" });
  g.line([[135, 945], [395, 945]], { w: 14, color: "#fff" });
  g.oval(265, 900, 306, 74, { fill: "#fff3e2" });
  g.oval(265, 902, 268, 52, { fill: tint("#c9a06a", "#f5a023", p.hot) });
  g.circle(215, 900, 15, { fill: "#e8604c" });
  g.circle(300, 908, 17, { fill: "#6fbf5a" });
  g.circle(345, 896, 11, { fill: "#e8604c" });
  for (let i = 0; i < 3; i++) {
    const pts = [];
    for (let j = 0; j <= 10; j++) pts.push([195 + i * 70 + Math.sin(j * .9 - t * 4 + i) * 16, 860 - j * 13]);
    g.at({ a: p.hot * .8 }, g => { g.line(pts, { w: 13, color: "#e79a78", soft: true }); });
  }
}
function drawThermostat(g, p) {
  g.rect(540, 765, 220, 230, { fill: p.color || "#ffffff", round: 30 });
  g.rect(478, 750, 30, 140, { fill: "#dbe4ec", round: 15 });
  const h = 30 + 90 * p.hot;
  g.rect(478, 815 - h / 2, 14, h, { fill: tint(COLD, HOT, p.hot), round: 7 });
  g.circle(478, 825, 24, { fill: tint(COLD, HOT, p.hot) });
  g.circle(575, 718, 50, { fill: "#e6edf3" });
  const a = -2.4 + 1.7 * p.hot;
  g.line([[575, 718], [575 + Math.cos(a) * 40, 718 + Math.sin(a) * 40]], { w: 9, color: INK });
  g.circle(575, 718, 9, { fill: INK });
  const on = p.on;
  g.line([[526, 835], [550, 835]], { w: 10, color: INK });
  g.line([[550, 835], [604, 835 - 42 * (1 - on)]], { w: 12, color: on > .5 ? "#38b25a" : "#8a96a3" });
  g.line([[608, 835], [632, 835]], { w: 10, color: INK });
  g.circle(550, 835, 10, { fill: INK });
  g.circle(608, 835, 10, { fill: INK });
  g.circle(620, 785, 13, { fill: on > .5 ? "#4cd964" : "#b6bec6" });
}
function drawPipes(g) {
  [1, 2, 4, 6].forEach(i => {
    const col = i === 1 ? "#a9d8f7" : i === 2 ? "#f47a4f" : i === 4 ? "#f2a15f" : "#7cc7f7";
    tube(g, LOOP[i].pts, i === 4 ? 24 : 28, col);
  });
}
function drawCoolant(g, s) {
  const t = s.t || 0;
  LOOP.forEach(seg => {
    const d = measure(seg.pts), L = d[d.length - 1];
    const gap = seg.kind === "valve" ? 70 : 58, n = Math.max(1, Math.round(L / gap)), step = L / n;
    let cx = 0, cy = 0, sc = 1;
    if (seg.part) {
      const b = BOXES[seg.part];
      cx = (b[0] + b[2]) / 2; cy = (b[1] + b[3]) / 2; sc = partState(s, seg.part).scale || 1;
    }
    for (let i = 0; i < n; i++) {
      const u = (i * step + t * 120) % L, k = u / L;
      let [x, y] = pointAt(seg.pts, d, u);
      x = cx + (x - cx) * sc; y = cy + (y - cy) * sc;
      const bubble = (r, c) => {
        g.circle(x, y, r * sc, { fill: c });
        g.circle(x - r * .3, y - r * .3, r * .3 * sc, { fill: "#fff", line: 0 });
      };
      if (seg.kind === "evap") {
        if (k < .5) for (let j = 0; j < 3; j++) g.circle(x + (j - 1) * 11 * sc, y + Math.sin(t * 9 + i + j * 2) * 8 * sc, 6 * sc, { fill: "#1668c4", line: 0 });
        else bubble(9 + 5 * k, "#e3f4ff");
      } else if (seg.kind === "suction") bubble(12, "#e3f4ff");
      else if (seg.kind === "discharge") bubble(9, "#ffd0b8");
      else if (seg.kind === "cond") {
        if (k < .55) bubble(9, "#ffd0b8");
        else g.drop(x, y, 11 * sc);
      } else if (seg.kind === "liquid") g.drop(x, y, 10);
      else if (seg.kind === "valve") g.circle(x, y, 6 * sc, { fill: tint("#ffb347", "#1668c4", k), line: 0 });
      else for (let j = 0; j < 3; j++) g.circle(x + Math.sin(t * 10 + i * 3 + j * 2) * 8, y + (j - 1) * 11, 5, { fill: "#1668c4", line: 0 });
    }
  });
}
function drawHeat(g, s) {
  const t = s.t || 0;
  if (s.heat === "in" || s.heat === "both") {
    [[[180, 710], [180, 575]], [[290, 730], [300, 575]], [[390, 710], [410, 575]], [[560, 625], [525, 560]]]
      .forEach((a, i) => wavy(g, a[0], a[1], t, i));
  }
  if (s.heat === "out" || s.heat === "both") {
    [390, 530, 670, 810].forEach((y, i) => wavy(g, [928, y + 30], [1042, y - 15], t, i));
    wavy(g, [790, 300], [790, 235], t, 4);
    wavy(g, [870, 300], [870, 235], t, 5);
  }
}

function STAGE(g, s) {
  const t = s.t || 0;
  g.fill(["#f7ecd9", "#efdcc0"]);
  g.rect(540, 1650, 1200, 540, { fill: "#cda77a", line: 0 });
  g.line([[-20, 1380], [1100, 1380]], { w: 8, color: "#a8835a" });
  part(g, s, "fridge", drawFridge);
  drawPipes(g);
  part(g, s, "evaporator", drawEvaporator);
  part(g, s, "condenser", drawCondenser);
  part(g, s, "valve", drawValve);
  part(g, s, "compressor", (g, p) => { drawCompressor(g, p, t); });
  g.at({ id: "coolant" }, g => { if (s.flow) drawCoolant(g, s); });
  part(g, s, "food", (g, p) => { drawFood(g, p, t); });
  part(g, s, "thermostat", drawThermostat);
  g.at({ id: "heat" }, g => { drawHeat(g, s); });
}

const TABLE = [{"line": 1, "focus": "all", "on": {"compressor": 0}, "hot": {"fridge": 0}, "heat": "out", "flow": 0, "word": ""}, {"line": 2, "focus": "food", "on": {"compressor": 0}, "hot": {"food": 1}, "heat": "out", "flow": 0, "word": "HOT SOUP"}, {"line": 3, "focus": "all", "on": {"compressor": 0}, "hot": {"food": 1}, "heat": "out", "flow": 1, "word": "HEAT CARRIER"}, {"line": 4, "focus": "valve", "on": {"compressor": 0}, "hot": {"food": 1}, "heat": "out", "flow": 1, "word": "FREEZING SPRAY"}, {"line": 5, "focus": "evaporator", "on": {"compressor": 0}, "hot": {"food": 1}, "heat": "in", "flow": 1, "word": "BOILS TO GAS"}, {"line": 6, "focus": "compressor", "on": {"compressor": 1}, "hot": {"food": 1}, "heat": "in", "flow": 1, "word": "PUMP"}, {"line": 7, "focus": "compressor", "on": {"compressor": 1}, "hot": {"food": 1, "condenser": 1}, "heat": "in", "flow": 1, "word": "PEAK HEAT"}, {"line": 8, "focus": "condenser", "on": {"compressor": 1}, "hot": {"food": 1, "condenser": 1}, "heat": "out", "flow": 1, "word": "HEAT LEAKS"}, {"line": 9, "focus": "condenser", "on": {"compressor": 1}, "hot": {"food": 1, "condenser": 1}, "heat": "out", "flow": 1, "word": ""}, {"line": 10, "focus": "valve", "on": {"compressor": 1}, "hot": {"food": 1, "condenser": 1}, "heat": "out", "flow": 1, "word": "TINY TUBE"}, {"line": 11, "focus": "evaporator", "on": {"compressor": 1}, "hot": {"food": 1, "condenser": 1}, "heat": "in", "flow": 1, "word": "COLD AGAIN"}, {"line": 12, "focus": "all", "on": {"compressor": 1}, "hot": {"food": 1, "condenser": 1}, "heat": "both", "flow": 1, "word": "CIRCUIT"}, {"line": 13, "focus": "thermostat", "on": {"compressor": 1}, "hot": {"food": 0, "condenser": 1}, "heat": "none", "flow": 0, "word": ""}, {"line": 14, "focus": "thermostat", "on": {"compressor": 0}, "hot": {"food": 1, "condenser": 0}, "heat": "none", "flow": 0, "word": ""}, {"line": 15, "focus": "condenser", "on": {"compressor": 0}, "hot": {"food": 1, "condenser": 1}, "heat": "out", "flow": 0, "word": ""}];
const TWEAK = {};
// CODE's part for way 5: one big world drawn by STAGE (Sonnet); code moves the camera and sets the states from TABLE.
globalThis.CAMERA = true;
const C_LINES = TIMES.lines, C_TWEAK = (typeof TWEAK === "object" && TWEAK) || {}, C_PARTS = ["fridge", "food", "thermostat", "evaporator", "compressor", "condenser", "valve"];
const rowAt = i => TABLE[i] || {};
function camOf(i) { const f = rowAt(i).focus; const b = BOXES[f]; if (!b || f === "fridge") return [540, 800, 1];
  const z = Math.max(1, Math.min(2.2, 760 / Math.max(b[2] - b[0], b[3] - b[1]))), cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2;
  return [Math.max(540 / z, Math.min(1080 - 540 / z, cx)), Math.max(960 / z - 120, Math.min(1920 - 960 / z, cy + 160 / z)), z]; }
function stateAt(i) { const s = {}; for (const p of C_PARTS) s[p] = { on: p === "compressor" ? 0 : 1, hot: p === "condenser" ? 1 : p === "food" ? .8 : 0 };
  for (let k = 0; k <= i; k++) { const r = rowAt(k); for (const key of ["on", "hot"]) for (const [p, v] of Object.entries(r[key] || {})) if (s[p]) s[p][key] = +v; } return s; }
function view(g, i, t) {
  const r = rowAt(i), L = C_LINES[i], start = i ? L.s - .3 : 0, k = ease(t, start, start + .8), S0 = stateAt(Math.max(0, i - 1)), S1 = stateAt(i);
  const st = { t }; for (const p in S1) { const tw = C_TWEAK[p] || {}; st[p] = { on: S0[p].on + (S1[p].on - S0[p].on) * k, hot: S0[p].hot + (S1[p].hot - S0[p].hot) * k, color: tw.color, scale: tw.scale || 1 }; }
  st.flow = r.flow !== undefined ? +r.flow : st.compressor.on; st.heat = r.heat || "none";
  const a = camOf(Math.max(0, i - 1)), b = camOf(i), drift = 1 + .03 * Math.min(1, (t - start) / 4);
  g.cam({ x: a[0] + (b[0] - a[0]) * k, y: a[1] + (b[1] - a[1]) * k, zoom: (a[2] + (b[2] - a[2]) * k) * drift }, g => STAGE(g, st));
  if (r.word) g.at({ x: 540, y: 150, s: Math.min(1.06, pop(t, start + .15)) }, g => g.text(String(r.word).toUpperCase(), 0, 0, { size: Math.min(100, 1500 / Math.max(8, String(r.word).length)), color: "#ffffff", plate: "#22304a" }));
}
C_LINES.forEach((L, i) => scene(i ? L.s - .3 : 0, i + 1 < C_LINES.length ? C_LINES[i + 1].s - .3 : TIMES.length, (g, t) => view(g, i, t)));
