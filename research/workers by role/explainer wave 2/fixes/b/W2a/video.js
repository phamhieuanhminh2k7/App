const P = {};

const nz = (v, d) => (v === undefined || v === null ? d : v);
const st = (s) => ({ t: nz(s && s.t, 0), on: nz(s && s.on, 0), hot: nz(s && s.hot, 0), gas: nz(s && s.gas, 0), color: s && s.color });
const INK = "#24313f";

// a fat tube with dark rim and a shine
function tube(g, pts, w, color) {
  g.line(pts, { w: w + 10, color: INK });
  g.line(pts, { w: w, color: color });
  g.line(pts.map(p => [p[0] - w * 0.08, p[1] - w * 0.2]), { w: w * 0.18, color: light(color) });
}
// serpentine from top to bottom: rows of straight runs joined by half circles
function serp(x0, x1, y0, gap, rows) {
  const pts = [], r = gap / 2;
  for (let i = 0; i < rows; i++) {
    const y = y0 + i * gap, right = i % 2 === 0;
    pts.push([right ? x0 : x1, y], [right ? x1 : x0, y]);
    if (i < rows - 1) for (let k = 1; k < 10; k++) {
      const a = Math.PI * k / 10;
      pts.push([(right ? x1 : x0) + (right ? 1 : -1) * Math.sin(a) * r, y + r - Math.cos(a) * r]);
    }
  }
  return pts;
}
function wavy(x, y0, y1, amp, phase) {
  const pts = [];
  for (let i = 0; i <= 16; i++) {
    const k = i / 16;
    pts.push([x + Math.sin(k * 7 + phase) * amp, y0 + (y1 - y0) * k]);
  }
  return pts;
}
// point at fraction k of the length of a polyline
function spot(pts, k) {
  const len = [];
  let all = 0;
  for (let i = 1; i < pts.length; i++) {
    len.push(Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    all += len[i - 1];
  }
  let d = k * all;
  for (let i = 0; i < len.length; i++) {
    if (d <= len[i] && len[i] > 0) {
      const f = d / len[i];
      return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f];
    }
    d -= len[i];
  }
  return pts[pts.length - 1];
}

P.background = (g, s) => {
  g.fill(["#f3ead8", "#e9dcc3"]);
  for (let x = -540; x <= 540; x += 180) g.line([[x, -960], [x, 620]], { w: 4, color: "#e2d5ba" });
  for (let y = -900; y <= 600; y += 180) g.line([[-540, y], [540, y]], { w: 4, color: "#e2d5ba" });
  g.rect(0, 800, 1100, 360, { fill: ["#c9a178", "#a97f58"], line: 0 });
  g.rect(0, 620, 1100, 22, { fill: "#8d6a4b", line: 0 });
  for (let x = -450; x <= 450; x += 225) g.line([[x, 632], [x * 1.25, 970]], { w: 4, color: "#9a744f" });
};

P.cabinet = (g, s) => {
  // feet
  for (const x of [-210, 210]) g.rect(x, 482, 80, 36, { fill: "#4a5562", round: 10 });
  // outer body
  g.rect(0, -10, 556, 964, { fill: ["#eef3f7", "#c3ced9"], round: 44 });
  // cut wall with insulation
  g.rect(-4, -74, 504, 788, { fill: "#f1dfa6", round: 26 });
  for (let y = -440; y <= 290; y += 45) {
    g.circle(-243, y, 4, { fill: "#d6bd73", line: 0 });
    g.circle(235, y + 20, 4, { fill: "#d6bd73", line: 0 });
  }
  // inner room
  g.rect(-4, -74, 452, 738, { fill: ["#dceffa", "#f4fbff"], round: 20 });
  g.line([[-190, -415], [-190, 260]], { w: 8, color: "#cfe4f1" });
  g.line([[182, -415], [182, 260]], { w: 8, color: "#cfe4f1" });
  // glass shelf
  g.rect(-4, 70, 448, 18, { fill: "#a9d6ee", round: 6 });
  g.rect(-4, 62, 440, 5, { fill: "#ffffff", line: 0 });
  // drawer
  g.rect(-4, 235, 420, 100, { fill: "#cbe6f5", round: 18 });
  g.rect(-4, 205, 140, 16, { fill: "#8fbdd9", round: 8 });
  // machine bay at the bottom
  g.rect(0, 392, 500, 130, { fill: ["#647283", "#465362"], round: 18 });
  for (let x = -200; x <= 200; x += 50) g.line([[x, 440], [x + 20, 440]], { w: 8, color: "#2f3a46" });
  // door edge, swung open
  g.shape([[248, -470], [280, -495], [280, 320], [248, 300]], { fill: ["#f7fafc", "#aebccb"] });
  g.line([[260, -455], [260, 290]], { w: 8, color: "#6f8194" });
  g.rect(268, -130, 16, 190, { fill: "#8494a6", round: 8 });
};

P.food = (g, s) => {
  s = st(s);
  const c = s.color || "#e8604c";
  g.oval(0, 160, 350, 60, { fill: "#d5dde6" });
  g.shape([[-180, 15], [-165, 80], [-112, 140], [-55, 168], [55, 168], [112, 140], [165, 80], [180, 15]], { fill: c, soft: true });
  g.oval(0, 20, 365, 95, { fill: light(c) });
  g.oval(0, 25, 320, 68, { fill: tint("#d99a45", "#f28a22", s.hot) });
  g.circle(-70, 25, 22, { fill: "#f26a2e" });
  g.circle(62, 34, 18, { fill: "#f26a2e" });
  g.oval(5, 20, 50, 24, { fill: "#6fae45" });
  g.oval(105, 14, 34, 16, { fill: "#f7dc7a" });
  g.line([[-125, 80], [-60, 105], [0, 110], [60, 105], [125, 80]], { w: 16, color: "#fff3df", soft: true });
  if (s.hot > 0.15) {
    g.glow(0, 0, 190, "rgba(255,130,40," + 0.35 * s.hot + ")");
    [-90, 0, 90].forEach((x, i) => {
      const up = Math.sin(s.t * 2 + i * 2) * 10;
      g.line(wavy(x, -25, -35 - 150 * s.hot + up, 22, -s.t * 4 + i * 2), { w: 24, color: "#f59a4a", soft: true });
      g.line(wavy(x, -28, -32 - 150 * s.hot + up, 22, -s.t * 4 + i * 2), { w: 9, color: "#ffe2bd", soft: true });
    });
  }
};

P.thermostat = (g, s) => {
  s = st(s);
  const c = s.color || "#f4f6f8", on = s.on > 0.5;
  g.rect(0, 0, 340, 396, { fill: c, round: 60 });
  g.circle(0, -45, 138, { fill: "#ffffff" });
  const pos = (deg, r) => [Math.sin(deg * Math.PI / 180) * r, -45 - Math.cos(deg * Math.PI / 180) * r];
  for (let i = 0; i < 24; i++) {
    const a = -120 + i * 10;
    g.line([pos(a, 110), pos(a + 10, 110)], { w: 30, color: tint("#2f8fe0", "#f2602c", i / 23) });
  }
  for (let a = -120; a <= 120; a += 30) g.line([pos(a, 75), pos(a, 90)], { w: 7, color: INK });
  g.flake(-48, 30, 22);
  g.circle(48, 30, 15, { fill: "#f2602c" });
  const a = -90 + 180 * s.hot;
  g.line([pos(a + 180, 22), pos(a, 102)], { w: 18, color: INK });
  g.circle(0, -45, 22, { fill: "#d9534a" });
  // switch contact: closed when on, open when off
  g.rect(-22, 142, 220, 78, { fill: "#dfe5ec", round: 22 });
  const end = on ? [28, 142] : [15, 108];
  g.line([[-105, 142], [-65, 142]], { w: 12, color: INK });
  g.line([[28, 142], [65, 142]], { w: 12, color: INK });
  g.line([[-65, 142], end], { w: 14, color: on ? "#2fae55" : "#8a94a0" });
  g.circle(-65, 142, 13, { fill: INK });
  g.circle(28, 142, 13, { fill: INK });
  if (on) g.glow(128, 142, 60, "rgba(80,230,110,.8)");
  g.circle(128, 142, 24, { fill: on ? "#43d96b" : "#7c8692" });
};

P.evaporator = (g, s) => {
  s = st(s);
  const c = s.color || tint("#3b9fe8", "#f2702c", s.hot);
  g.rect(0, 0, 344, 360, { fill: s.color || tint("#d3ebfb", "#fbe0d0", s.hot), round: 30 });
  for (let x = -130; x <= 130; x += 26) g.line([[x, -165], [x, 165]], { w: 8, color: "#a3b6c8" });
  tube(g, [[-180, -135]].concat(serp(-140, 140, -135, 90, 4), [[-180, 135]]), 36, c);
  // moving liquid glints when working
  if (s.on > 0.5) {
    const pts = serp(-140, 140, -135, 90, 4);
    for (let i = 0; i < 12; i++) {
      const p = spot(pts, (i / 12 + s.t * 0.12) % 1);
      g.circle(p[0], p[1], 8, { fill: "#ffffff", line: 0 });
    }
  }
  if (s.hot < 0.45) {
    for (let i = 0; i < 4; i++) {
      const y = -135 + i * 90;
      for (let x = -120; x <= 120; x += 48) g.circle(x + (i % 2) * 18, y - 19, 11, { fill: "#f4fcff", line: 0 });
    }
    [[-170, -60], [170, -88], [165, 92], [-165, 55], [0, -172]].forEach((p, i) => g.flake(p[0], p[1], 21 + Math.sin(s.t * 3 + i) * 3));
  }
};

P.compressor = (g, s) => {
  s = st(s);
  const on = s.on > 0.5, c = s.color || tint("#3776bd", "#e4572e", s.hot);
  const j = on ? Math.sin(s.t * 40) * 3 : 0;
  tube(g, [[-180, -40], [-120, -40]], 36, "#3b9fe8");
  tube(g, [[120, -80], [180, -80]], 30, "#f2602c");
  g.rect(-100, 172, 80, 34, { fill: "#20272f", round: 10 });
  g.rect(100, 172, 80, 34, { fill: "#20272f", round: 10 });
  g.at({ x: j, y: 0 }, g => {
    g.shape([[-165, 150], [-170, 0], [-135, -115], [-55, -165], [55, -165], [135, -115], [170, 0], [165, 150], [0, 170]], { fill: c, soft: true });
    g.line([[-132, -60], [-112, -108], [-62, -140]], { w: 14, color: light(c), soft: true });
    g.at({ x: 0, y: 14, s: 0.84 }, g => {
      // cut window
      g.rect(0, 5, 270, 236, { fill: "#e7edf3", round: 40 });
      const ph = on ? (s.t * 1.6) % 1 : 0.15;
      const up = 0.5 - 0.5 * Math.cos(ph * Math.PI * 2);
      const top = -25 - up * 50;
      // cylinder
      g.rect(0, -45, 150, 120, { fill: "#c4ced9", line: 0 });
      g.rect(0, (-105 + top) / 2, 148, top + 105, { fill: tint("#a9d8fa", "#ff8a4a", up), line: 0 });
      for (let i = 0; i < 10; i++) {
        const col = i % 5, row = Math.floor(i / 5);
        g.circle(-52 + col * 26, -105 + (top + 105) * (0.3 + row * 0.42), 9, { fill: tint("#2f8fe0", "#e8431f", up), line: 0 });
      }
      g.line([[-82, 15], [-82, -108], [82, -108], [82, 15]], { w: 16, color: INK });
      // crank and piston
      const a = ph * Math.PI * 2, pin = [Math.sin(a) * 28, 75 + Math.cos(a) * 28];
      g.line([[0, top + 20], pin], { w: 20, color: "#6b7888" });
      g.rect(0, top + 15, 142, 34, { fill: "#8b99aa", round: 6 });
      g.circle(0, 75, 45, { fill: "#f0b73e" });
      g.line([[0, 75], pin], { w: 18, color: "#a8751c" });
      g.circle(pin[0], pin[1], 13, { fill: INK });
      g.circle(0, 75, 9, { fill: INK });
    });
  });
  if (on) for (const d of [-1, 1]) for (let i = 0; i < 2; i++) {
    const r = 180 + i * 14 + Math.sin(s.t * 12 + i) * 4;
    g.line([[d * (r - 14), 50], [d * r, 90], [d * (r - 14), 130]], { w: 9, color: "#7c8794", soft: true });
  }
};

P.condenser = (g, s) => {
  s = st(s);
  const c = s.color || tint("#252b33", "#f2561f", s.hot * 0.85);
  if (s.hot > 0.3) g.glow(0, 0, 210, "rgba(255,110,30," + 0.55 * s.hot + ")");
  g.rect(0, 0, 330, 380, { fill: s.color || tint("#d5dde6", "#ffd2b0", s.hot), round: 24 });
  for (let x = -144; x <= 144; x += 24) g.line([[x, -178], [x, 178]], { w: 7, color: "#333b45" });
  for (const y of [-180, 180]) g.line([[-160, y], [160, y]], { w: 14, color: "#1d232a" });
  const pts = [[-185, -150]].concat(serp(-145, 145, -150, 60, 6), [[-185, 150]]);
  tube(g, pts, 28, c);
  if (s.on > 0.5) {
    for (let i = 0; i < 18; i++) {
      const p = spot(pts, (i / 18 + s.t * 0.1) % 1);
      g.circle(p[0], p[1], 9, { fill: tint("#8fd0ff", "#ffe08a", s.hot), line: 0 });
    }
  }
  if (s.hot > 0.5) [-96, 0, 96].forEach((x, i) =>
    g.line(wavy(x, 135, -135, 10, s.t * 5 + i * 2), { w: 7, color: "#ffd08a", soft: true }));
};

P.valve = (g, s) => {
  s = st(s);
  const c = s.color || "#c9793c";
  // wide pipe with liquid
  tube(g, [[-150, 0], [-105, 0]], 100, c);
  g.line([[-160, 0], [-108, 0]], { w: 56, color: "#f29a45" });
  g.shape([[-108, -56], [-55, -12], [-55, 12], [-108, 56]], { fill: c });
  // hair-thin tube with one coil
  const pts = [[-60, 0], [-40, 0]];
  for (let i = 0; i <= 40; i++) {
    const a = i / 40 * Math.PI * 4;
    pts.push([-40 + i * 2 - Math.sin(a) * 18, -(1 - Math.cos(a)) * 34]);
  }
  pts.push([65, 0]);
  g.line(pts, { w: 22, color: INK });
  g.line(pts, { w: 10, color: "#f7b267" });
  g.rect(68, 0, 24, 44, { fill: c, round: 6 });
  // cold spray
  g.shape([[82, -8], [198, -130], [198, 130], [82, 8]], { fill: "rgba(120,195,250,.4)", line: 0, soft: false });
  for (let i = 0; i < 24; i++) {
    const k = (i * 0.137 + s.t * 1.4) % 1, v = ((i * 7) % 11) / 5 - 1;
    g.circle(86 + k * 108, v * k * 115, 6 + k * 9, { fill: i % 3 ? "#3b9fe8" : "#a9dcff", line: 0 });
  }
  g.flake(125, -135, 24);
  g.flake(125, 135, 24);
};

P.blob = (g, s) => {
  s = st(s);
  const c = tint("#2f8fe8", "#f25a24", s.hot);
  if (s.gas > 0.5) {
    const r = 24 + Math.sin(s.t * 6) * 2;
    g.circle(0, 0, r, { fill: tint(c, "#ffffff", 0.5) });
    g.circle(0, 0, r - 7, { fill: tint(c, "#ffffff", 0.7), line: 0 });
    g.circle(-8, -9, 6, { fill: "#ffffff", line: 0 });
  } else {
    g.shape([[0, -27], [13, -9], [21, 6], [15, 21], [0, 27], [-15, 21], [-21, 6], [-13, -9]], { fill: c, soft: true });
    g.oval(-8, 6, 8, 14, { fill: light(c), line: 0 });
  }
};

P.heat = (g, s) => {
  s = st(s);
  [-34, 0, 34].forEach((x, i) => {
    const top = i === 1 ? -55 : -40;
    const pts = wavy(x, 50, top + 16, 9, -s.t * 6 + i);
    const tip = pts[pts.length - 1];
    g.line(pts, { w: 19, color: "#b8480f", soft: true });
    g.shape([[tip[0] - 18, tip[1] + 6], [tip[0], top - 4], [tip[0] + 18, tip[1] + 6]], { fill: "#ff8c1a" });
    g.line(pts, { w: 12, color: "#ff8c1a", soft: true });
  });
};

const TABLE = [{"line": 1, "view": "loop", "parts": ["fridge", "food", "thermostat", "evaporator", "compressor", "condenser", "valve"], "focus": "fridge", "on": {"compressor": 0}, "hot": {"condenser": 0}, "heat": "out", "flow": false, "word": ""}, {"line": 2, "view": "big", "parts": ["food"], "focus": "food", "on": {"compressor": 0}, "hot": {"food": 1}, "heat": "in", "flow": false, "word": "OUTWARD"}, {"line": 3, "view": "pair", "parts": ["evaporator", "condenser"], "focus": "empty", "on": {"compressor": 0}, "hot": {"food": 1}, "heat": "out", "flow": true, "word": "PIPE LOOP"}, {"line": 4, "view": "big", "parts": ["evaporator"], "focus": "evaporator", "on": {"compressor": 0}, "hot": {"food": 1}, "heat": "in", "flow": true, "word": ""}, {"line": 5, "view": "pair", "parts": ["evaporator", "compressor"], "focus": "empty", "on": {"compressor": 0}, "hot": {"food": 1}, "heat": "in", "flow": true, "word": ""}, {"line": 6, "view": "loop", "parts": ["fridge", "food", "thermostat", "evaporator", "compressor", "condenser", "valve"], "focus": "compressor", "on": {"compressor": 1}, "hot": {"condenser": 0}, "heat": "none", "flow": true, "word": "HIGH PRESSURE"}, {"line": 7, "view": "pair", "parts": ["compressor", "condenser"], "focus": "empty", "on": {"compressor": 1}, "hot": {"compressor": 1}, "heat": "none", "flow": true, "word": "BURNING"}, {"line": 8, "view": "big", "parts": ["condenser"], "focus": "condenser", "on": {"compressor": 1}, "hot": {"condenser": 1}, "heat": "out", "flow": true, "word": "OUTSIDE"}, {"line": 9, "view": "pair", "parts": ["condenser", "valve"], "focus": "empty", "on": {"compressor": 1}, "hot": {"condenser": 0}, "heat": "out", "flow": true, "word": "CONDENSES"}, {"line": 10, "view": "big", "parts": ["valve"], "focus": "valve", "on": {"compressor": 1}, "hot": {"condenser": 0}, "heat": "none", "flow": true, "word": "TINY GAP"}, {"line": 11, "view": "pair", "parts": ["valve", "evaporator"], "focus": "empty", "on": {"compressor": 1}, "hot": {"condenser": 0}, "heat": "none", "flow": true, "word": "SUDDEN CHILL"}, {"line": 12, "view": "loop", "parts": ["fridge", "food", "thermostat", "evaporator", "compressor", "condenser", "valve"], "focus": "empty", "on": {"compressor": 1}, "hot": {"condenser": 1}, "heat": "both", "flow": true, "word": ""}, {"line": 13, "view": "pair", "parts": ["thermostat", "compressor"], "focus": "empty", "on": {"compressor": 0}, "hot": {"condenser": 0}, "heat": "none", "flow": false, "word": "SWITCH OFF"}, {"line": 14, "view": "loop", "parts": ["fridge", "food", "thermostat", "evaporator", "compressor", "condenser", "valve"], "focus": "thermostat", "on": {"compressor": 1}, "hot": {"condenser": 0}, "heat": "none", "flow": true, "word": "SWITCH ON"}, {"line": 15, "view": "big", "parts": ["condenser"], "focus": "condenser", "on": {"compressor": 1}, "hot": {"condenser": 1}, "heat": "out", "flow": true, "word": ""}];
const TWEAK = {"compressor": {"scale": 1.5, "color": "#ff0000"}};
// CODE's part for ways 2 and 4: works out every position and second from TABLE (rows the workers wrote) and the kit P.
const C_LINES = TIMES.lines, C_TWEAK = (typeof TWEAK === "object" && TWEAK) || {};
const C_PARTS = ["food", "thermostat", "evaporator", "compressor", "condenser", "valve"];
const rowAt = i => TABLE[i] || {};
function stateAt(i) { const s = {}; for (const p of C_PARTS.concat("fridge")) s[p] = { on: p === "compressor" ? 0 : 1, hot: p === "condenser" ? 1 : p === "food" ? .8 : 0 };
  for (let k = 0; k <= i; k++) { const r = rowAt(k); for (const key of ["on", "hot"]) for (const [p, v] of Object.entries(r[key] || {})) if (s[p]) s[p][key] = +v; } return s; }
const C_HOME = { food: [345, 930, .72], thermostat: [430, 640, .52], evaporator: [320, 390, .8], compressor: [770, 1170, .85], condenser: [870, 640, 1.0], valve: [300, 1270, .5] };
const C_SEG = [["evaporator", "compressor", 0, 1], ["compressor", "condenser", 1, 1], ["condenser", "valve", .6, 0], ["valve", "evaporator", 0, 0]];   // from, to, hot, gas
function draw1(g, name, x, y, s, st, t, pop_) {
  const tw = C_TWEAK[name === "cabinet" ? "fridge" : name] || {}, id = name === "cabinet" ? "fridge" : name;
  g.at({ x, y, s: s * (tw.scale || 1) * pop_, id }, g => P[name](g, { t, on: st.on, hot: st.hot, color: tw.color }));
}
function flowLine(g, pts, hot, gas, t, moving, sc) {
  g.at({ id: "coolant" }, g => { g.line(pts, { w: 34 * sc, color: "#22304a" }); g.line(pts, { w: 22 * sc, color: hot > .5 ? "#f6b08a" : "#bfe0f7" });
    const L = []; let z = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push([z, d, pts[i - 1], pts[i]]); z += d; }
    const gap = 110 * sc; for (let d = (moving ? (t * 170) % gap : 20); d < z; d += gap) { const q = L.find(q => d >= q[0] && d <= q[0] + q[1]); if (!q) continue; const k = (d - q[0]) / q[1]; g.at({ x: q[2][0] + (q[3][0] - q[2][0]) * k, y: q[2][1] + (q[3][1] - q[2][1]) * k, s: sc * .9 }, g => P.blob(g, { t, hot, gas })); } });
}
function heatFlow(g, from, to, t, sc) { g.at({ id: "heat" }, g => { for (let i = 0; i < 4; i++) { const k = (t * .55 + i / 4) % 1; g.at({ x: from[0] + (to[0] - from[0]) * k, y: from[1] + (to[1] - from[1]) * k + 30 * Math.sin(k * 9 + i), s: sc * (.7 + .4 * Math.sin(k * 3.14)), a: Math.min(1, 4 * k, 4 * (1 - k)) }, g => P.heat(g, { t })); } }); }
function view(g, i, t) {
  const r = rowAt(i), L = C_LINES[i], start = i ? L.s - .3 : 0, k = Math.min(1, Math.max(0, (t - start) / .5)), S0 = stateAt(Math.max(0, i - 1)), S1 = stateAt(i);
  const st = {}; for (const p in S1) st[p] = { on: S0[p].on + (S1[p].on - S0[p].on) * k, hot: S0[p].hot + (S1[p].hot - S0[p].hot) * k };
  const prev = i ? rowAt(i - 1) : null, same = prev && prev.view === r.view && JSON.stringify(prev.parts) === JSON.stringify(r.parts), pp = same ? 1 : .9 + .1 * Math.min(1.08, pop(t, start, .45));
  const flow = r.flow !== false && st.compressor.on > .5 || r.flow === true, heat = r.heat || "none", parts = (r.parts || []).filter(p => C_PARTS.includes(p) || p === "fridge");
  const nm = p => p === "fridge" ? "cabinet" : p, segOf = p => C_SEG.find(s => s[1] === p) || C_SEG[3];
  g.at({}, g => P.background(g, { t }));
  if (r.view === "big" && parts.length) {
    const p = parts[0], into = segOf(p), out = C_SEG.find(s => s[0] === p) || C_SEG[0], s = p === "fridge" ? 1.0 : 1.75;
    if (p !== "fridge" && p !== "thermostat" && p !== "food") { flowLine(g, [[-20, 300], [220, 330], [420, 640]], into[2], into[3], t, flow, 1.3); flowLine(g, [[660, 840], [860, 1180], [1100, 1220]], out[2], out[3], t, flow, 1.3); }
    draw1(g, nm(p), 540, 760, s, st[p], t, pp);
    if (heat === "out" || heat === "both") heatFlow(g, [720, 650], [990, 330], t, 1.6);
    if (heat === "in" || (heat === "both" && p !== "condenser")) heatFlow(g, [110, 1130], [380, 860], t, 1.6);
  } else if (r.view === "pair" && parts.length > 1) {
    const [a, b] = parts, seg = segOf(b);
    flowLine(g, [[800, 520], [930, 600], [930, 900], [780, 1010]], seg[2], seg[3], t, flow, 1.4);
    draw1(g, nm(a), 480, 510, a === "fridge" ? .56 : 1.25, st[a], t, pp); draw1(g, nm(b), 480, 1080, b === "fridge" ? .5 : 1.25, st[b], t, pp);
    if (heat === "out" || heat === "both") heatFlow(g, b === "condenser" ? [700, 1080] : [650, 500], b === "condenser" ? [1000, 760] : [1000, 250], t, 1.3);
    if (heat === "in") heatFlow(g, a === "food" ? [480, 640] : [480, 950], a === "food" ? [480, 960] : [480, 660], t, 1.3);
  } else {                                                                    // the whole loop
    draw1(g, "cabinet", 340, 750, 1.0, st.fridge, t, 1);
    for (const [a, b, hot, gas] of C_SEG) { const A = C_HOME[a], B = C_HOME[b]; const pts = a === "evaporator" ? [[A[0], A[1]], [650, 390], [650, 1170], [B[0], B[1]]] : a === "compressor" ? [[A[0], A[1]], [970, 1170], [970, 700], [B[0], B[1]]] : a === "condenser" ? [[A[0], A[1]], [870, 360], [1030, 360], [1030, 1340], [520, 1340], [B[0], B[1]]] : [[A[0], A[1]], [80, 1270], [80, 390], [B[0], B[1]]]; flowLine(g, pts, hot, gas, t, flow, .8); }
    for (const p of C_PARTS) { const [x, y, s] = C_HOME[p]; draw1(g, p, x, y, s * (r.focus === p ? 1.25 : 1), st[p], t, r.focus === p ? 1 + .04 * Math.sin(t * 7) : 1); }
    if (heat === "out" || heat === "both") heatFlow(g, [880, 560], [1000, 160], t, 1.1);
    if (heat === "in" || heat === "both") heatFlow(g, [345, 850], [320, 480], t, 1.1);
  }
  if (r.word) g.at({ x: 540, y: 150, s: Math.min(1.06, pop(t, start + .15)) }, g => g.text(String(r.word).toUpperCase(), 0, 0, { size: Math.min(100, 1500 / Math.max(8, String(r.word).length)), color: "#ffffff", plate: "#22304a" }));
}
C_LINES.forEach((L, i) => scene(i ? L.s - .3 : 0, i + 1 < C_LINES.length ? C_LINES[i + 1].s - .3 : TIMES.length, (g, t) => view(g, i, t)));
