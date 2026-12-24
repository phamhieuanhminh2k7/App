const BOXES = { fridge: [30,225,755,1372], food: [110,725,430,998], thermostat: [450,610,690,860], evaporator: [95,300,695,540], compressor: [365,1075,705,1338], condenser: [793,307,973,1019], valve: [95,1110,345,1330] };

function STAGE(g, s) {
  const COLD = "#3d9be9", HOT = "#ee5a2c", INK = "#27313f", ORANGE = "#ff8a1f";
  const t = s.t;
  const R = (g, x0, y0, x1, y1, o) => g.rect((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, o);
  const L = (g, pts, w, color, soft) => g.line(pts, { w, color, soft: !!soft });
  const part = (name, draw) => g.at({ id: name }, g => {
    const p = s[name], b = BOXES[name], cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2;
    g.at({ x: cx, y: cy, s: p.scale || 1 }, g => g.at({ x: -cx, y: -cy }, g => draw(g, p)));
  });

  // serpentine coils
  const coil = (xa, xb, y0, gap, rows) => {
    const pts = [];
    for (let i = 0; i < rows; i++) {
      const y = y0 + i * gap, a = i % 2 ? xb : xa, b = i % 2 ? xa : xb;
      pts.push([a, y], [b, y]);
      if (i < rows - 1) {
        const d = i % 2 ? -1 : 1;
        pts.push([b + d * 16, y + gap * 0.2], [b + d * 22, y + gap * 0.5], [b + d * 16, y + gap * 0.8]);
      }
    }
    return pts;
  };
  const evap = coil(140, 650, 340, 80, 3);
  const cond = coil(815, 930, 330, 74, 10);
  const cap = [];
  for (let i = 0; i <= 80; i++) {
    const k = i / 80, a = k * Math.PI * 10;
    cap.push([285 - 150 * k + 30 * Math.sin(a), 1210 + 65 * Math.cos(a)]);
  }
  const spray = [[135, 1275], [68, 1245], [68, 340], [140, 340]];
  const suction = [[650, 500], [725, 500], [725, 1035], [650, 1065], [650, 1110]];
  const discharge = [[690, 1200], [765, 1200], [765, 330], [815, 330]];
  const liquid = [[815, 996], [805, 1020], [805, 1355], [320, 1355], [320, 1310], [285, 1275]];

  // kitchen
  g.fill(["#f6ead6", "#ecdcc2"]);
  for (let y = 300; y < 1370; y += 180) L(g, [[0, y], [1080, y]], 4, "#e6d4b6");
  R(g, -20, 1372, 1100, 1940, { fill: "#b98d63", line: 0 });
  for (let x = 60; x < 1080; x += 210) L(g, [[x, 1376], [x - 90, 1920]], 5, "#a67a52");

  part("fridge", (g, p) => {
    R(g, 34, 228, 750, 1368, { fill: p.color || "#f4f7fa", round: 40 });
    R(g, 46, 245, 740, 1038, { fill: tint("#cfeaff", "#ffe3cc", p.hot), round: 24 });
    R(g, 46, 1056, 740, 1360, { fill: "#aab6c3", round: 16 });
    R(g, 46, 1000, 450, 1018, { fill: "#8fa9c2", round: 8 });
    L(g, [[80, 265], [360, 265]], 8, "#ffffff");
    if (p.on > 0) g.glow(400, 275, 55 * p.on, "#fff6b0");
  });

  // pipes
  const tube = (pts, inner) => { L(g, pts, 36, INK); L(g, pts, 26, inner); };
  tube(spray, "#d4edff");
  tube(suction, "#dbe8f4");
  tube(discharge, tint("#e9dcd6", "#ffc2a8", s.compressor.on));
  tube(liquid, "#ffdcc0");

  // control wire
  const live = s.thermostat.on > 0.5;
  L(g, [[570, 855], [570, 950], [520, 1000], [520, 1085]], 12, INK);
  L(g, [[570, 855], [570, 950], [520, 1000], [520, 1085]], 6, live ? "#ffd92e" : "#77828f");
  if (live) for (let i = 0; i < 4; i++) {
    const k = (t * 0.8 + i / 4) % 1;
    g.circle(k < 0.45 ? 570 : k < 0.65 ? 570 - 250 * (k - 0.45) : 520,
      k < 0.45 ? 855 + k * 211 : k < 0.65 ? 950 + 250 * (k - 0.45) : 1000 + (k - 0.65) * 243, 8, { fill: "#fff27a" });
  }

  part("evaporator", (g, p) => {
    const c = p.color || tint("#2f8fe0", HOT, p.hot);
    if (p.on > 0) for (const x of [235, 395, 555]) g.glow(x, 420, 112, "rgba(120,200,255," + 0.6 * p.on + ")");
    R(g, 108, 305, 682, 535, { fill: "#e3f2fc", round: 24 });
    for (let x = 160; x <= 640; x += 40) L(g, [[x, 312], [x, 528]], 7, "#b5d3ea");
    L(g, evap, 46, INK); L(g, evap, 36, c); L(g, evap, 24, tint(c, "#ffffff", 0.7));
    if (p.on > 0.5) for (let i = 0; i < 7; i++)
      g.flake(150 + i * 82, i % 2 ? 380 : 460, 15 + 3 * Math.sin(t * 3 + i));
  });

  part("food", (g, p) => {
    const soup = p.color || tint("#8fb7c9", "#f08a24", p.hot);
    if (p.hot > 0.2) for (let i = 0; i < 3; i++) {
      const x = 190 + i * 80, pts = [];
      for (let j = 0; j <= 8; j++) pts.push([x + 16 * Math.sin(j * 0.9 - t * 4 + i), 828 - j * 13 * p.hot]);
      L(g, pts, 12, "#ffffff", true);
    }
    L(g, [[340, 850], [425, 765]], 20, "#a9b4bf");
    g.shape([[115, 860], [425, 860], [408, 930], [350, 980], [270, 992], [190, 980], [132, 930]], { fill: "#e8604c", soft: true });
    R(g, 205, 974, 335, 1000, { fill: "#c94a38", round: 10 });
    g.oval(270, 858, 318, 72, { fill: "#fff3e6" });
    g.oval(270, 860, 276, 48, { fill: soup });
    g.circle(215, 858, 16, { fill: "#ff6a2a" }); g.circle(290, 866, 14, { fill: "#6cb84a" }); g.circle(345, 855, 13, { fill: "#ffd34d" });
    L(g, [[150, 918], [210, 938], [270, 944], [330, 938], [390, 918]], 12, "#ffd9c9", true);
  });

  part("thermostat", (g, p) => {
    R(g, 450, 610, 690, 860, { fill: p.color || "#ffffff", round: 28 });
    const arc = (a0, a1) => { const q = []; for (let i = 0; i <= 10; i++) { const a = (a0 + (a1 - a0) * i / 10) * Math.PI / 180; q.push([570 + 76 * Math.cos(a), 718 + 76 * Math.sin(a)]); } return q; };
    L(g, arc(195, 270), 24, COLD); L(g, arc(270, 345), 24, HOT);
    const a = (205 + 130 * p.hot) * Math.PI / 180;
    L(g, [[570, 718], [570 + 72 * Math.cos(a), 718 + 72 * Math.sin(a)]], 13, INK);
    g.circle(570, 718, 17, { fill: INK });
    const on = p.on > 0.5;
    L(g, [[476, 815], [515, 815]], 10, INK); L(g, [[610, 815], [650, 815]], 10, INK);
    L(g, [[515, 815], on ? [610, 815] : [598, 760]], 14, on ? "#e8a800" : "#7a8694");
    g.circle(515, 815, 13, { fill: INK }); g.circle(610, 815, 13, { fill: INK });
    if (on) g.glow(650, 755, 32, "#7dff8a");
    g.circle(650, 755, 17, { fill: on ? "#35c759" : "#9aa5b1" });
  });

  part("compressor", (g, p) => {
    const on = p.on > 0.5, a = on ? t * 9 : Math.PI / 2;
    const dx = on ? 3 * Math.sin(t * 47) : 0;
    const body = p.color || tint("#3b4757", "#9c4a3c", p.hot);
    R(g, 420, 1312, 485, 1336, { fill: INK, round: 6 }); R(g, 615, 1312, 680, 1336, { fill: INK, round: 6 });
    if (p.hot > 0.4) g.glow(550, 1200, 130, "rgba(255,110,50," + 0.55 * p.hot + ")");
    g.at({ x: dx }, g => {
      R(g, 400, 1075, 700, 1322, { fill: body, round: 90 });
      R(g, 428, 1100, 672, 1305, { fill: "#dfe6ee", round: 54 });
      const py = 1170 + 24 * Math.sin(a), squeeze = on ? Math.max(0, -Math.sin(a)) : 0;
      R(g, 482, 1112, 618, py - 14, { fill: tint("#9fd3ff", "#ff6a3a", squeeze), line: 0 });
      for (let i = 0; i < 8; i++) {
        const h = py - 14 - 1112;
        g.circle(496 + (i % 4) * 36, 1112 + h * (i < 4 ? 0.3 : 0.72), 7, { fill: "#ffffff" });
      }
      L(g, [[476, 1215], [476, 1108], [624, 1108], [624, 1215]], 14, INK);
      g.circle(550, 1256, 40, { fill: "#7d8a9a" });
      const pin = [550 + 24 * Math.cos(a), 1256 + 24 * Math.sin(a)];
      L(g, [[550, py], pin], 18, "#566273");
      R(g, 484, py - 14, 616, py + 16, { fill: "#8d99a8", round: 8 });
      g.circle(550, py, 9, { fill: INK }); g.circle(550, 1256, 10, { fill: INK }); g.circle(pin[0], pin[1], 11, { fill: "#ffc93c" });
    });
    if (on) for (let i = 0; i < 3; i++) {
      const y = 1130 + i * 70, o = 5 * Math.sin(t * 20 + i);
      L(g, [[388 + o, y], [374 + o, y + 20], [388 + o, y + 40]], 9, INK, true);
    }
  });

  part("condenser", (g, p) => {
    const c = p.color || tint("#20242b", HOT, p.hot);
    if (p.hot > 0.3) for (let y = 420; y <= 920; y += 100) g.glow(883, y, 88, "rgba(255,120,40," + 0.6 * p.hot + ")");
    for (let x = 828; x <= 918; x += 30) L(g, [[x, 312], [x, 1012]], 7, "#4a515c");
    L(g, cond, 40, "#14171c"); L(g, cond, 32, c); L(g, cond, 20, tint(c, "#ffffff", 0.35));
  });

  part("valve", (g, p) => {
    if (p.on > 0) g.glow(215, 1210, 105, "rgba(120,200,255," + 0.6 * p.on + ")");
    L(g, cap, 17, INK); L(g, cap, 9, p.color || tint("#d99a4e", HOT, p.hot * 0.6));
    R(g, 258, 1260, 312, 1294, { fill: "#c98a3c", round: 8 });
    R(g, 108, 1258, 162, 1294, { fill: "#c98a3c", round: 8 });
    if (p.on > 0.5) for (let i = 0; i < 6; i++) {
      const k = (t * 1.6 + i / 6) % 1;
      g.circle(112 - 10 * k, 1258 - 75 * k + (i % 3) * 8, 7 - 3 * k, { fill: "#8fd0ff" });
    }
  });

  g.at({ id: "coolant" }, g => {
    if (!s.flow) return;
    const run = (pts, gap, speed, look) => {
      const len = [0];
      for (let i = 1; i < pts.length; i++) len.push(len[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
      const total = len[len.length - 1];
      let j = 1;
      for (let d = (t * speed) % gap, n = 0; d < total; d += gap, n++) {
        while (len[j] < d) j++;
        const q = (d - len[j - 1]) / (len[j] - len[j - 1] || 1);
        look(pts[j - 1][0] + (pts[j][0] - pts[j - 1][0]) * q, pts[j - 1][1] + (pts[j][1] - pts[j - 1][1]) * q, d / total, n);
      }
    };
    const dot = (x, y, r, color) => g.circle(x, y, r, { fill: color });
    const bubble = (x, y, r, color) => { g.circle(x, y, r, { fill: color }); g.circle(x - r * 0.3, y - r * 0.3, r * 0.3, { fill: "#ffffff", line: 0 }); };
    run(spray, 34, 120, (x, y, k, n) => dot(x + (n % 2 ? 5 : -5), y, 7, "#1e86e5"));
    run(evap, 50, 110, (x, y, k) => k < 0.55 ? dot(x, y, 9 - 3 * k, "#1e86e5") : bubble(x, y, 7 + 6 * k, "#8fcaf5"));
    run(suction, 52, 120, (x, y) => bubble(x, y, 12, "#8fcaf5"));
    run(discharge, 30, 130, (x, y) => bubble(x, y, 10, "#ee4a22"));
    run(cond, 42, 120, (x, y, k) => k < 0.6 ? bubble(x, y, 11, "#ff5a2a") : g.drop(x, y, 10));
    run(liquid, 36, 110, (x, y) => dot(x, y, 10, "#e8742c"));
    run(cap, 34, 160, (x, y, k) => dot(x, y, 6, tint("#e8742c", "#1e86e5", k)));
  });

  g.at({ id: "heat" }, g => {
    const wavy = (x0, y0, x1, y1, ph) => {
      const d = Math.hypot(x1 - x0, y1 - y0), ux = (x1 - x0) / d, uy = (y1 - y0) / d, pts = [];
      const push = 8 * ((t * 1.5 + ph * 0.17) % 1);
      for (let i = 0; i <= 12; i++) {
        const k = i / 12, w = 11 * Math.sin(k * 9 - t * 8 + ph);
        pts.push([x0 + ux * (d * k + push) - uy * w, y0 + uy * (d * k + push) + ux * w]);
      }
      const e = pts[12], tip = [e[0] + ux * 28, e[1] + uy * 28];
      L(g, pts, 17, ORANGE, true);
      g.shape([tip, [e[0] - uy * 22, e[1] + ux * 22], [e[0] + uy * 22, e[1] - ux * 22]], { fill: ORANGE });
    };
    if (s.heat === "in" || s.heat === "both") {
      wavy(160, 735, 145, 580, 0); wavy(270, 720, 270, 578, 2); wavy(380, 735, 400, 580, 4);
      wavy(425, 640, 470, 565, 1);
    }
    if (s.heat === "out" || s.heat === "both") {
      for (let i = 0; i < 4; i++) wavy(968, 420 + i * 175, 1032, 390 + i * 175, i * 1.7);
      wavy(845, 310, 845, 260, 1); wavy(920, 310, 940, 260, 3);
    }
  });
}

const TABLE = [{"line": 1, "focus": "all", "on": {"compressor": 0}, "hot": {"fridge": 0}, "heat": "out", "flow": 0, "word": ""}, {"line": 2, "focus": "food", "on": {"compressor": 0}, "hot": {"food": 1}, "heat": "out", "flow": 0, "word": "HEAT FLOWS"}, {"line": 3, "focus": "all", "on": {"compressor": 0}, "hot": {"food": 1}, "heat": "out", "flow": 1, "word": "HEAT CARRIER"}, {"line": 4, "focus": "valve", "on": {"compressor": 0}, "hot": {"food": 1}, "heat": "in", "flow": 1, "word": ""}, {"line": 5, "focus": "evaporator", "on": {"compressor": 0}, "hot": {"evaporator": 0}, "heat": "in", "flow": 1, "word": "ABSORBS HEAT"}, {"line": 6, "focus": "compressor", "on": {"compressor": 1}, "hot": {"compressor": 1}, "heat": "in", "flow": 1, "word": "PRESSURE UP"}, {"line": 7, "focus": "compressor", "on": {"compressor": 1}, "hot": {"compressor": 1}, "heat": "none", "flow": 1, "word": ""}, {"line": 8, "focus": "condenser", "on": {"compressor": 1}, "hot": {"condenser": 1}, "heat": "out", "flow": 1, "word": ""}, {"line": 9, "focus": "condenser", "on": {"compressor": 1}, "hot": {"condenser": 1}, "heat": "out", "flow": 1, "word": "CONDENSES"}, {"line": 10, "focus": "valve", "on": {"compressor": 1}, "hot": {"condenser": 0}, "heat": "none", "flow": 1, "word": "THROTTLE"}, {"line": 11, "focus": "valve", "on": {"compressor": 1}, "hot": {"valve": 0}, "heat": "none", "flow": 1, "word": "PRESSURE DROP"}, {"line": 12, "focus": "all", "on": {"compressor": 1}, "hot": {"condenser": 1}, "heat": "both", "flow": 1, "word": "LOOP"}, {"line": 13, "focus": "thermostat", "on": {"compressor": 1}, "hot": {"thermostat": 0}, "heat": "in", "flow": 1, "word": ""}, {"line": 14, "focus": "thermostat", "on": {"compressor": 0}, "hot": {"thermostat": 0}, "heat": "none", "flow": 0, "word": ""}, {"line": 15, "focus": "condenser", "on": {"compressor": 0}, "hot": {"condenser": 1}, "heat": "out", "flow": 0, "word": "HEAT OUTSIDE"}];
const TWEAK = {"compressor": {"scale": 1.5, "color": "#ff0000"}};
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
