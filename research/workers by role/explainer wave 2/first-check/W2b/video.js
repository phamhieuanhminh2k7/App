const P = {};

P.cabinet = (g, s) => {
  g.oval(0, 488, 570, 26, { fill: "rgba(40,30,20,.18)", line: 0 });
  [-215, 215].forEach(x => g.rect(x, 478, 66, 40, { fill: "#4b5563", round: 8 }));
  g.rect(0, -16, 556, 960, { fill: ["#f8fafc", "#cfd8e3"], round: 46 });
  g.rect(-18, -68, 470, 812, { fill: "#b9c7d6", round: 30, line: 0 });
  g.rect(-18, -68, 438, 782, { fill: ["#e9f6fd", "#cfe6f5"], round: 22 });
  g.line([[-205, -445], [-205, 305]], { w: 6, color: "#ffffff" });
  [-200, 110].forEach(y => {
    g.rect(-18, y + 140, 438, 16, { fill: "#a9d3ea", round: 6 });
    g.line([[-228, y + 135], [192, y + 135]], { w: 4, color: "#ffffff" });
  });
  g.rect(246, -68, 34, 812, { fill: ["#e5e9ef", "#b4bfcc"], round: 12 });
  g.rect(232, -68, 10, 780, { fill: "#64748b", round: 4, line: 0 });
  g.rect(260, -230, 14, 190, { fill: "#64748b", round: 7 });
  g.rect(0, 400, 510, 112, { fill: "#5b6676", round: 18 });
  for (let i = 0; i < 9; i++) g.line([[-220 + i * 55, 368], [-220 + i * 55, 434]], { w: 10, color: "#404a59" });
};

P.food = (g, s) => {
  const hot = s.hot || 0, t = s.t || 0, main = s.color || "#e9edf3";
  if (hot > .3) g.glow(0, 0, 195, "rgba(255,140,40," + (.4 * hot).toFixed(2) + ")");
  if (hot > .25) [-85, 0, 85].forEach((x, i) => {
    const pts = [];
    for (let j = 0; j <= 8; j++) pts.push([x + Math.sin(j * 1.1 - t * 3 + i * 2) * 22, -20 - j * (i === 1 ? 22 : 18)]);
    g.line(pts, { w: 34 * hot, color: "rgba(255,255,255,.75)", soft: true });
    g.line(pts, { w: 12 * hot, color: "#f59e5b", soft: true });
  });
  g.oval(0, 170, 340, 52, { fill: "#d5dbe5" });
  g.rect(0, 156, 160, 34, { fill: dark(main), round: 8 });
  g.shape([[-180, 30], [-164, 92], [-115, 145], [-55, 165], [55, 165], [115, 145], [164, 92], [180, 30]], { fill: [main, tint(main, "#8796ad", .45)], soft: false });
  g.line([[-160, 78], [-80, 98], [0, 104], [80, 98], [160, 78]], { w: 18, color: "#e8604c", soft: true });
  g.oval(0, 30, 366, 100, { fill: light(main) });
  g.oval(0, 32, 320, 74, { fill: tint("#e0b45c", "#f28c28", hot) });
  [[-90, 25], [50, 45], [105, 22]].forEach(p => g.circle(p[0], p[1], 19, { fill: "#f26a1b" }));
  [[-35, 48], [10, 18], [-118, 45]].forEach(p => g.oval(p[0], p[1], 38, 20, { fill: "#5fa84a" }));
  g.line([[-70, 18], [-40, 30], [-5, 40], [30, 25], [75, 30]], { w: 8, color: "#ffe9a8", soft: true });
};

P.thermostat = (g, s) => {
  const on = (s.on || 0) > .5, hot = s.hot || 0, main = s.color || "#f4f1ea";
  g.rect(0, 0, 310, 390, { fill: main, round: 60 });
  g.circle(0, -45, 132, { fill: "#ffffff" });
  for (let i = 0; i < 24; i++) {
    const a = Math.PI * (.8 + 1.4 * i / 23);
    g.line([[Math.cos(a) * 88, -45 + Math.sin(a) * 88], [Math.cos(a) * 118, -45 + Math.sin(a) * 118]], { w: 14, color: tint("#2f86e8", "#f2542d", i / 23) });
  }
  g.at({ x: -63, y: 22 }, g => {
    for (let i = 0; i < 3; i++) g.line([[Math.cos(i * 1.047) * -20, Math.sin(i * 1.047) * -20], [Math.cos(i * 1.047) * 20, Math.sin(i * 1.047) * 20]], { w: 7, color: "#2f86e8" });
  });
  g.circle(63, 22, 15, { fill: "#f2542d" });
  const a = Math.PI * (.9 + 1.2 * hot);
  g.line([[0, -45], [Math.cos(a) * 100, -45 + Math.sin(a) * 100]], { w: 16, color: "#1f2937" });
  g.circle(0, -45, 22, { fill: "#475569" });
  g.rect(0, 135, 260, 82, { fill: "#334155", round: 24 });
  if (on) g.glow(80, 135, 62, "rgba(70,240,110,.9)");
  g.circle(80, 135, 25, { fill: on ? "#3ee06a" : "#64748b" });
  g.line([[-105, 145], [-70, 145]], { w: 12, color: "#e2a33b" });
  g.line([[-70, 145], on ? [0, 145] : [-15, 107]], { w: 13, color: "#f8d27a" });
  g.line([[0, 145], [35, 145]], { w: 12, color: "#e2a33b" });
  g.circle(-70, 145, 11, { fill: "#ffffff" });
  g.circle(0, 145, 11, { fill: "#ffffff" });
};

P.evaporator = (g, s) => {
  const hot = s.hot || 0, cold = 1 - hot, t = s.t || 0;
  const main = s.color || tint("#3b9cf0", "#f2643a", hot);
  if (cold > .4) g.glow(0, 0, 200, "rgba(120,200,255," + (.45 * cold).toFixed(2) + ")");
  g.rect(0, 0, 374, 338, { fill: s.color || "#dbe7f0", round: 24 });
  for (let i = 0; i < 12; i++) g.rect(-165 + i * 30, 0, 11, 312, { fill: s.color ? light(s.color) : tint("#a7b8c9", "#e8f6ff", cold), round: 4, line: 0 });
  const pts = [[-186, -130]];
  [-130, -44, 42, 128].forEach((y, i) => {
    const d = i % 2 ? -1 : 1;
    pts.push([-135 * d, y], [135 * d, y]);
    if (i < 3) pts.push([164 * d, y + 14], [174 * d, y + 43], [164 * d, y + 72]);
  });
  pts.push([-186, 128]);
  g.line(pts, { w: 48, color: dark(main) });
  g.line(pts, { w: 34, color: main });
  g.line(pts, { w: 9, color: light(main) });
  if (cold > .45) {
    for (let i = 0; i < 16; i++) {
      const x = -140 + (i % 4) * 92 + (i % 3) * 8, y = -148 + Math.floor(i / 4) * 86;
      g.oval(x, y, 54 * cold, 20 * cold, { fill: "#ffffff", line: 0 });
      if (i % 3 === 0) g.line([[x, y + 36], [x, y + 36 + 24 * cold]], { w: 9, color: "#eefaff" });
    }
    [[-100, -87], [95, 0], [-50, 85]].forEach((p, i) => {
      const r = 20 * cold * (.8 + .25 * Math.sin(t * 4 + i * 2));
      for (let k = 0; k < 3; k++) {
        const a = k * 1.047;
        g.line([[p[0] - Math.cos(a) * r, p[1] - Math.sin(a) * r], [p[0] + Math.cos(a) * r, p[1] + Math.sin(a) * r]], { w: 6, color: "#3b82c4" });
      }
    });
  }
};

P.compressor = (g, s) => {
  const on = (s.on || 0) > .5, t = s.t || 0, hot = s.hot || 0;
  const main = s.color || tint("#2f6fb8", "#e4522b", hot);
  const ph = on ? t * 7 : 2.2, shake = on ? Math.sin(t * 45) * 3 : 0;
  [-120, 120].forEach(x => g.rect(x, 174, 74, 34, { fill: "#111827", round: 10 }));
  g.at({ x: shake }, g => {
    g.rect(-176, -70, 48, 46, { fill: "#3b9cf0" });
    g.rect(176, -70, 48, 46, { fill: "#f2542d" });
    g.shape([[-172, 30], [-160, -90], [-100, -155], [0, -170], [100, -155], [160, -90], [172, 30], [160, 125], [110, 165], [-110, 165], [-160, 125]], { fill: main, soft: true });
    g.rect(0, -5, 286, 260, { fill: "#e5e7eb", round: 40 });
    const cx = 0, cy = 68, px = cx + Math.sin(ph) * 35, py = cy - Math.cos(ph) * 35;
    const top = -58 - Math.cos(ph) * 35, k = (1 + Math.cos(ph)) / 2;
    g.rect(0, -54, 176, 124, { fill: "#9aa5b5", round: 8 });
    g.rect(0, -54, 148, 112, { fill: "#f8fafc", round: 4 });
    const gasH = top - 16 + 110;
    g.rect(0, -110 + gasH / 2, 144, gasH, { fill: tint("#9bd0fb", "#f4512c", k), line: 0 });
    for (let i = 0; i < 10; i++) g.circle(-56 + (i % 5) * 28, -110 + gasH * (i < 5 ? .3 : .72), 9, { fill: tint("#2479d4", "#b91c1c", k) });
    g.circle(cx, cy, 58, { fill: "#64748b" });
    g.line([[0, top], [px, py]], { w: 24, color: "#475569" });
    g.line([[cx, cy], [px, py]], { w: 22, color: "#cbd5e1" });
    g.circle(cx, cy, 16, { fill: "#1f2937" });
    g.circle(px, py, 15, { fill: "#f8d27a" });
    g.rect(0, top, 144, 34, { fill: "#64748b", round: 6 });
    g.line([[-64, top], [64, top]], { w: 6, color: "#e2e8f0" });
    g.rect(0, -122, 182, 22, { fill: "#475569", round: 6 });
  });
  if (on) [-1, 1].forEach(d => [0, 1].forEach(i => {
    const x = d * (176 + i * 14 + Math.sin(t * 12) * 3);
    g.line([[x, 30], [x + d * 12, 65], [x, 100]], { w: 10, color: "#64748b", soft: true });
  }));
};

P.condenser = (g, s) => {
  const hot = s.hot || 0, t = s.t || 0, on = (s.on || 0) > .5;
  const main = s.color || tint("#20252e", "#f2542d", hot);
  if (hot > .2) g.glow(0, 0, 200 + 8 * Math.sin(t * 4), "rgba(255,90,30," + (.6 * hot).toFixed(2) + ")");
  if (s.color) g.rect(0, 0, 370, 370, { fill: s.color, round: 24 });
  [-150, 150].forEach(x => g.rect(x, 0, 18, 390, { fill: "#4b5563", round: 6 }));
  for (let i = 0; i < 15; i++) g.line([[-161 + i * 23, -178], [-161 + i * 23, 178]], { w: 7, color: s.color ? dark(s.color) : tint("#374151", "#fb8a4c", hot) });
  const pts = [[-195, -165]];
  [-165, -99, -33, 33, 99, 165].forEach((y, i) => {
    const d = i % 2 ? -1 : 1;
    pts.push([-145 * d, y], [145 * d, y]);
    if (i < 5) pts.push([168 * d, y + 11], [178 * d, y + 33], [168 * d, y + 55]);
  });
  pts.push([-195, 165]);
  g.line(pts, { w: 31, color: "#0b0f16" });
  g.line(pts, { w: 21, color: main });
  g.line(pts, { w: 5, color: tint("#6b7280", "#ffd08a", hot) });
  if (on) {
    const lens = [];
    let total = 0;
    for (let i = 1; i < pts.length; i++) {
      const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
      lens.push(l);
      total += l;
    }
    for (let n = 0; n < 18; n++) {
      let d = (n / 18 * total + t * 180) % total, i = 0;
      while (i < lens.length - 1 && d > lens[i]) { d -= lens[i]; i++; }
      const k = lens[i] ? d / lens[i] : 0, a = pts[i], b = pts[i + 1];
      g.circle(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, 9, { fill: tint("#7cc4ff", "#ffe08a", hot), line: 0 });
    }
  }
};

P.valve = (g, s) => {
  const t = s.t || 0, on = s.on === undefined ? 1 : s.on, main = s.color || "#b87333";
  g.shape([[-200, -82], [-105, -82], [-55, -20], [70, -20], [70, 20], [-55, 20], [-105, 82], [-200, 82]], { fill: [light(main), dark(main)] });
  g.shape([[-200, -55], [-112, -55], [-62, -7], [70, -7], [70, 7], [-62, 7], [-112, 55], [-200, 55]], { fill: "#f7925a", line: 0 });
  for (let i = 0; i < 9; i++) {
    const k = (i / 9 + (on > .5 ? t * .5 : 0)) % 1;
    g.circle(-188 + k * 84, ((i % 3) - 1) * 30 * (1 - k * .5), 13, { fill: "#d9391f" });
  }
  if (on > .5) for (let i = 0; i < 4; i++) g.circle(-55 + ((i / 4 + t * 2.2) % 1) * 120, 0, 6, { fill: "#ffe0c2", line: 0 });
  g.rect(73, 0, 22, 62, { fill: dark(main), round: 6 });
  if (on > .5) {
    g.shape([[84, -8], [200, -135], [200, 135], [84, 8]], { fill: "rgba(140,205,255,.45)", line: 0 });
    for (let i = 0; i < 24; i++) {
      const k = (i * .137 + t * 1.4) % 1, spread = ((i * 7) % 11 - 5) / 5;
      g.circle(90 + k * 103, spread * (8 + k * 120), 6 + k * 9, { fill: i % 3 ? "#3b9cf0" : "#ffffff" });
    }
  }
  [[-20, -48], [20, -48]].forEach(p => g.line([[p[0], -95], [p[0], p[1]]], { w: 9, color: "#475569" }));
  g.shape([[-40, -62], [0, -32], [-20, -68]], { fill: "#475569" });
  g.shape([[40, -62], [0, -32], [20, -68]], { fill: "#475569" });
};

P.blob = (g, s) => {
  const c = tint("#2f8ff0", "#f4572c", s.hot || 0);
  if ((s.gas || 0) > .5) {
    g.circle(0, 0, 25, { fill: light(c) });
    g.circle(0, 0, 15, { fill: tint(c, "#ffffff", .7), line: 0 });
    g.circle(-9, -9, 6, { fill: "#ffffff", line: 0 });
  } else {
    g.shape([[0, -27], [11, -10], [20, 5], [16, 20], [0, 27], [-16, 20], [-20, 5], [-11, -10]], { fill: c, soft: true });
    g.oval(-7, 7, 8, 14, { fill: "#ffffff", line: 0 });
  }
};

P.heat = (g, s) => {
  const t = s.t || 0;
  [-34, 0, 34].forEach((x, i) => {
    const top = i === 1 ? -44 : -30, pts = [];
    for (let j = 0; j <= 8; j++) pts.push([x + Math.sin(j * .95 - t * 6) * 9, 50 + (top - 50) * j / 8]);
    const e = pts[8];
    const head = [[e[0] - 16, top + 3], [e[0], top - 15], [e[0] + 16, top + 3]];
    g.line(pts, { w: 17, color: "#b8430f", soft: true });
    g.line(pts, { w: 10, color: "#ff9a1f", soft: true });
    g.shape(head, { fill: "#ff9a1f" });
  });
};

P.background = (g, s) => {
  g.fill(["#f3e6cf", "#ead7b8"]);
  for (let x = -480; x <= 480; x += 160) g.line([[x, -960], [x, 640]], { w: 4, color: "rgba(255,255,255,.35)" });
  g.rect(0, 660, 1100, 40, { fill: "#c9a57b", line: 0 });
  g.rect(0, 830, 1100, 300, { fill: ["#b98b62", "#a3754f"], line: 0 });
  for (let y = 760; y < 960; y += 90) g.line([[-545, y], [545, y]], { w: 4, color: "rgba(80,45,20,.25)" });
};

const TABLE = [{"line": 1, "view": "loop", "parts": ["fridge"], "focus": "fridge", "on": {"compressor": 0}, "hot": {"condenser": 0}, "heat": "out", "flow": false, "word": "HEAT PUMP"}, {"line": 2, "view": "big", "parts": ["food"], "focus": "food", "on": {"compressor": 0}, "hot": {"food": 1}, "heat": "in", "flow": false, "word": "HEAT FLOWS"}, {"line": 3, "view": "loop", "parts": ["fridge"], "focus": "coolant", "on": {"compressor": 0}, "hot": {"food": 1}, "heat": "in", "flow": true, "word": "PIPE LOOP"}, {"line": 4, "view": "pair", "parts": ["valve", "evaporator"], "focus": "empty", "on": {"compressor": 0}, "hot": {"food": 0}, "heat": "in", "flow": true, "word": "ICE SPRAY"}, {"line": 5, "view": "big", "parts": ["evaporator"], "focus": "evaporator", "on": {"compressor": 0}, "hot": {"food": 0}, "heat": "in", "flow": true, "word": "ABSORBS"}, {"line": 6, "view": "big", "parts": ["compressor"], "focus": "compressor", "on": {"compressor": 1}, "hot": {"compressor": 0}, "heat": "none", "flow": true, "word": "SQUEEZE"}, {"line": 7, "view": "pair", "parts": ["compressor", "condenser"], "focus": "empty", "on": {"compressor": 1}, "hot": {"compressor": 1, "condenser": 1}, "heat": "none", "flow": true, "word": ""}, {"line": 8, "view": "big", "parts": ["condenser"], "focus": "condenser", "on": {"compressor": 1}, "hot": {"compressor": 1, "condenser": 1}, "heat": "out", "flow": true, "word": "HEAT ESCAPES"}, {"line": 9, "view": "pair", "parts": ["condenser", "valve"], "focus": "empty", "on": {"compressor": 1}, "hot": {"compressor": 1, "condenser": 1}, "heat": "out", "flow": true, "word": "TURNS LIQUID"}, {"line": 10, "view": "big", "parts": ["valve"], "focus": "valve", "on": {"compressor": 1}, "hot": {"compressor": 1, "condenser": 0}, "heat": "out", "flow": true, "word": "TINY TUBE"}, {"line": 11, "view": "loop", "parts": ["valve"], "focus": "valve", "on": {"compressor": 1}, "hot": {"compressor": 1, "condenser": 0}, "heat": "in", "flow": true, "word": ""}, {"line": 12, "view": "loop", "parts": ["fridge"], "focus": "empty", "on": {"compressor": 1}, "hot": {"compressor": 1, "condenser": 1}, "heat": "both", "flow": true, "word": "ROUND TRIP"}, {"line": 13, "view": "loop", "parts": ["thermostat", "compressor"], "focus": "thermostat", "on": {"compressor": 0}, "hot": {"compressor": 0, "condenser": 0}, "heat": "none", "flow": false, "word": ""}, {"line": 14, "view": "loop", "parts": ["thermostat", "compressor"], "focus": "thermostat", "on": {"compressor": 1}, "hot": {"compressor": 0, "condenser": 0}, "heat": "none", "flow": true, "word": ""}, {"line": 15, "view": "big", "parts": ["condenser"], "focus": "condenser", "on": {"compressor": 1}, "hot": {"compressor": 1, "condenser": 1}, "heat": "out", "flow": true, "word": ""}];
const TWEAK = {};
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
