const LOOK_SHEET = {"colors": {"background": "#f3e7d3", "word": "#23344d", "plate": "#ffffff", "cold": "#2f86e0", "coldLight": "#a9d8ff", "hot": "#e8502a", "heat": "#ff8a1f", "body": "#dfe8ee", "inside": "#eef8ff", "black": "#2b2d33", "metal": "#8d9aa8", "dark": "#3d4654"}, "sizes": {"word": 110, "label": 52}, "places": {"comp": [540, 1225], "food": [260, 940], "thermo": [170, 310], "sign": [360, 790], "lensLow": [380, 930], "lensTop": [400, 640], "lensMid": [380, 760], "lensValve": [390, 700], "lensTh": [500, 700], "evapT": [520, 510], "condT": [855, 670], "valveT": [855, 1090], "onoff": [190, 1225], "lEvap": [220, 510], "pEvap": [410, 520], "lCond": [880, 240], "pCond": [860, 400], "lValve": [890, 1220], "pValve": [855, 1100], "lCool": [300, 780], "pCool": [630, 780]}}

const TABLE = {"rows": [{"part": "bg"}, {"part": "fridge"}, {"part": "evaporator"}, {"part": "lines"}, {"part": "condenser"}, {"part": "valve"}, {"part": "coolant", "state": {"run": 1, "big": 1}, "changes": [{"at": "3", "state": {"big": 1.5}, "over": 0.5}, {"at": "3.end", "state": {"big": 1}, "over": 0.5}, {"at": "13:stops", "state": {"run": 0}, "over": 0.2}, {"at": "14:starts", "state": {"run": 1}, "over": 0.2}]}, {"part": "compressor", "place": "comp", "state": {"run": 1}, "changes": [{"at": "6:humming", "state": {"run": 1.8}, "over": 0.3}, {"at": "6.end", "state": {"run": 1}, "over": 0.3}, {"at": "13:stops", "state": {"run": 0}, "over": 0.2}, {"at": "14:starts", "state": {"run": 1.5}, "over": 0.2}, {"at": "15", "state": {"run": 1}, "over": 0.4}]}, {"part": "thermostat", "place": "thermo", "state": {"warm": 0.5, "on": 1}, "changes": [{"at": "13", "state": {"warm": 0.1}, "over": 1.5}, {"at": "13:stops", "state": {"on": 0}, "over": 0.2}, {"at": "14", "state": {"warm": 0.9}, "over": 1.2}, {"at": "14:starts", "state": {"on": 1}, "over": 0.2}]}, {"part": "food", "place": "food", "changes": [{"at": "2", "size": 1.55, "over": 0.6}, {"at": "2.end", "size": 1, "over": 0.5}]}, {"part": "heat", "state": {"out": 0, "soup": 0, "inside": 0}, "changes": [{"at": "1:moves", "state": {"out": 1}, "over": 0.4}, {"at": "2", "state": {"out": 0}, "over": 0.4}, {"at": "2:gives", "state": {"soup": 1}, "over": 0.4}, {"at": "3:carries", "state": {"soup": 0.5, "out": 0.7}, "over": 0.5}, {"at": "4", "state": {"soup": 0, "out": 0}, "over": 0.4}, {"at": "5", "state": {"inside": 1}, "over": 0.5}, {"at": "6", "state": {"inside": 0}, "over": 0.4}, {"at": "8:heat", "state": {"out": 1}, "over": 0.5}, {"at": "12", "state": {"inside": 1, "soup": 1}, "over": 0.6}, {"at": "13:stops", "state": {"inside": 0, "soup": 0, "out": 0.2}, "over": 0.5}, {"at": "14", "state": {"soup": 0.8}, "over": 0.8}, {"at": "14:starts", "state": {"out": 0.8, "inside": 0.8}, "over": 0.4}, {"at": "15", "state": {"soup": 0, "inside": 0, "out": 1}, "over": 0.5}]}, {"part": "sign", "place": "sign", "from": "1", "to": "1:moves+0.3", "state": {"x": 0}, "changes": [{"at": "1:not", "state": {"x": 1}, "over": 0.35}]}, {"part": "sprayLens", "as": "evaporator", "from": "4:coil", "to": "5.end", "place": "lensLow", "state": {"boil": 0}, "changes": [{"at": "5:drinks", "state": {"boil": 1}, "over": 2.2}], "lens": {"target": "evapT", "r": 310}}, {"part": "compLens", "as": "compressor", "from": "6:box+0.5", "to": "7.end", "place": "lensTop", "state": {"squeeze": 0, "hot": 0}, "changes": [{"at": "6:squeezes", "state": {"squeeze": 1}, "over": 1.2}, {"at": "6:squeezes+0.6", "state": {"hot": 0.4}, "over": 0.8}, {"at": "7:hot", "state": {"hot": 1}, "over": 1.4}], "lens": {"target": "comp", "r": 310}}, {"part": "condLens", "as": "condenser", "from": "8", "to": "9.end", "place": "lensMid", "state": {"leak": 0, "liq": 0}, "changes": [{"at": "8:heat", "state": {"leak": 1}, "over": 0.5}, {"at": "9:gas", "state": {"liq": 1}, "over": 1.8}], "lens": {"target": "condT", "r": 310}}, {"part": "valveLens", "as": "valve", "from": "10", "to": "11.end", "place": "lensValve", "state": {"drop": 0}, "changes": [{"at": "11:drops", "state": {"drop": 1}, "over": 1.3}], "lens": {"target": "valveT", "r": 310}}, {"part": "thermoLens", "as": "thermostat", "from": "13", "to": "14.end", "place": "lensTh", "state": {"warm": 0.6, "on": 1}, "changes": [{"at": "13", "state": {"warm": 0.1}, "over": 1.8}, {"at": "13:stops", "state": {"on": 0}, "over": 0.3}, {"at": "14", "state": {"warm": 0.9}, "over": 1.3}, {"at": "14:starts", "state": {"on": 1}, "over": 0.3}], "lens": {"target": "thermo", "r": 300}}, {"part": "condLens", "as": "condenser", "from": "15", "to": "end", "place": "lensMid", "state": {"leak": 0.3, "liq": 0}, "changes": [{"at": "15:back", "state": {"leak": 1}, "over": 0.6}, {"at": "15:feels", "state": {"liq": 0.6}, "over": 1.2}], "lens": {"target": "condT", "r": 310}}, {"label": "evaporator", "from": "4:cold", "to": "5.end", "place": "lEvap", "point": "pEvap"}, {"label": "condenser", "from": "8:coil", "to": "9.end", "place": "lCond", "point": "pCond"}, {"label": "valve", "from": "10:narrow", "to": "11.end", "place": "lValve", "point": "pValve"}, {"label": "coolant", "from": "12", "to": "12.end", "place": "lCool", "point": "pCool"}, {"word": "OFF", "from": "13:stops", "to": "13.end+0.2", "place": "onoff"}, {"word": "ON", "from": "14:starts", "to": "14.end+0.2", "place": "onoff"}, {"part": "pumpArrow", "from": "12", "to": "12.end"}]};

const PARTS = {};
const FR_EVAP = [[640,380],[400,380],[400,470],[630,470],[630,560],[400,560],[400,650],[630,650]];
const FR_SUC = [[630,650],[630,1130],[560,1160]];
const FR_DIS = [[690,1240],[740,1240],[740,320],[790,320]];
const FR_COND = [[790,320],[790,400],[930,400],[930,490],[780,490],[780,580],[930,580],[930,670],[780,670],[780,760],[930,760],[930,850],[780,850],[780,940],[930,940],[930,1040]];
const FR_VALVE = [[930,1040],[930,1090],[900,1090],[885,1065],[870,1115],[855,1065],[840,1115],[825,1065],[810,1115],[795,1090],[685,1090],[685,380],[640,380]];
const FR_c = v => Math.max(0, Math.min(1, v));
const FR_len = p => p.slice(1).reduce((n, q, i) => n + Math.hypot(q[0] - p[i][0], q[1] - p[i][1]), 0);
const FR_at = (p, d) => {
  for (let i = 1; i < p.length; i++) {
    const a = p[i - 1], b = p[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (d <= l) return [a[0] + (b[0] - a[0]) * d / l, a[1] + (b[1] - a[1]) * d / l];
    d -= l;
  }
  return p[p.length - 1];
};
const FR_flow = (g, p, moved, gap, draw) => {
  const L = FR_len(p);
  for (let d = moved % gap; d < L; d += gap) { const q = FR_at(p, d); draw(q[0], q[1], d / L); }
};
const FR_tube = (g, p, w, color, inner) => {
  g.line(p, { w: w, color: color });
  g.line(p, { w: w * 0.6, color: inner });
};
const FR_heat = (g, x1, y1, x2, y2, t, k, w) => {
  if (k < 0.02) return;
  for (let i = 0; i < 2; i++) {
    const f = (t * 0.7 + i * 0.5) % 1;
    const dx = x2 - x1, dy = y2 - y1;
    const x = x1 + dx * f * 0.5, y = y1 + dy * f * 0.5;
    g.at({ a: FR_c(k * Math.sin(f * Math.PI) * 1.6) }, g => {
      g.arrow([x, y], [x + dx * 0.5, y + dy * 0.5], { bend: 25, color: "#ff8a1f", w: w });
    });
  }
};
// PART bg: kitchen wall and floor
PARTS.bg = (g, s) => {
  g.rect(540, 960, 1100, 1940, { fill: ["#f7ecd9", "#ecdcc0"], line: 0 });
  g.rect(540, 1630, 1100, 590, { fill: "#c9a57b", line: 0 });
  for (let i = 0; i < 6; i++) g.line([[0, 1400 + i * 100], [1080, 1400 + i * 100]], { w: 5, color: "#b58f66" });
};
// PART fridge: cabinet cut open, shelf and machine niche
PARTS.fridge = (g, s) => {
  g.rect(380, 770, 660, 1140, { fill: "#c5d3de", round: 40 });
  g.rect(380, 675, 580, 870, { fill: ["#e2f3ff", "#f6fbff"], round: 24 });
  g.rect(510, 1227, 380, 205, { fill: "#4b5565", round: 18 });
  g.rect(350, 1010, 520, 18, { fill: "#9fc4dd", round: 8 });
  g.rect(75, 700, 18, 380, { fill: "#8d9aa8", round: 8 });
};
// PART evaporator: cold coil inside
PARTS.evaporator = (g, s) => {
  g.rect(515, 515, 290, 330, { fill: "#cfeaff", round: 24, line: 0 });
  FR_tube(g, FR_EVAP, 46, "#2f86e0", "#d8efff");
  for (let i = 0; i < 3; i++) g.flake(440 + i * 75, 700 + 8 * Math.sin(s.t * 2 + i), 16);
};
// PART lines: connecting pipes into and out of the compressor
PARTS.lines = (g, s) => {
  FR_tube(g, FR_SUC, 32, "#5c7fa6", "#dcebf7");
  FR_tube(g, FR_DIS, 32, "#a8432c", "#ffd9cc");
};
// PART condenser: black hot coil on the back
PARTS.condenser = (g, s) => {
  for (let i = 0; i < 3; i++) g.line([[800 + i * 55, 370], [800 + i * 55, 970]], { w: 7, color: "#555a66" });
  FR_tube(g, FR_COND, 46, "#2b2d33", "#f6c3b3");
};
// PART valve: very narrow tube
PARTS.valve = (g, s) => {
  g.line(FR_VALVE, { w: 18, color: "#b5793a" });
  g.line(FR_VALVE, { w: 7, color: "#ffe9cf" });
};
// PART coolant: what flows in the pipes; run (0 stopped), big (dot size)
PARTS.coolant = (g, s) => {
  const m = s.run > 0.5 ? s.t * 140 : 0, b = s.big;
  FR_flow(g, FR_EVAP, m, 48, (x, y, f) => g.circle(x, y, (8 + f * 6) * b, { fill: f < 0.5 ? "#1f6fd0" : "#7fc0f5", line: f < 0.5 ? 0 : 3 }));
  FR_flow(g, FR_SUC, m, 56, (x, y) => g.circle(x, y, 9 * b, { fill: "#79b8ee", line: 3 }));
  FR_flow(g, FR_DIS, m, 40, (x, y) => g.circle(x, y, 10 * b, { fill: "#e8502a", line: 3 }));
  FR_flow(g, FR_COND, m, 46, (x, y, f) => g.circle(x, y, (f < 0.6 ? 12 : 10) * b, { fill: f < 0.6 ? "#e8502a" : "#c9361c", line: f < 0.6 ? 3 : 0 }));
  FR_flow(g, FR_VALVE, m * 1.6, 34, (x, y, f) => g.circle(x, y, 5 * b, { fill: f < 0.25 ? "#c9361c" : "#1f6fd0", line: 0 }));
};
// PART compressor: humming machine; run (0 stopped)
PARTS.compressor = (g, s) => {
  const j = s.run > 0.1 ? Math.sin(s.t * 55) * 3 * s.run : 0;
  g.rect(0, 92, 270, 24, { fill: "#232833", round: 8 });
  g.at({ x: j, y: 0 }, g => {
    g.oval(0, 5, 300, 180, { fill: ["#697487", "#323a48"], shade: true });
    g.oval(-50, -35, 100, 35, { fill: "#8c98ac", line: 0 });
    g.circle(70, 15, 24, { fill: s.run > 0.5 ? "#59d46b" : "#6b6f77" });
  });
  if (s.run > 0.5) for (let i = 0; i < 2; i++) {
    const r = 170 + i * 25 + 8 * Math.sin(s.t * 14);
    g.line([[-r, -45], [-r - 18, 0], [-r, 45]], { w: 8, color: "#6c7789", soft: true });
  }
};
// PART thermostat: small dial; warm 0..1, on 0..1
PARTS.thermostat = (g, s) => {
  g.rect(0, 0, 130, 110, { fill: "#ffffff", round: 20 });
  g.circle(-15, 0, 38, { fill: tint("#a9d8ff", "#ffb08a", FR_c(s.warm)) });
  const a = -2.4 + 1.7 * s.warm;
  g.line([[-15, 0], [-15 + Math.cos(a) * 32, Math.sin(a) * 32]], { w: 8, color: "#23344d" });
  g.circle(44, -25, 11, { fill: s.on > 0.5 ? "#3fce58" : "#9a9da5" });
};
// PART food: warm bowl of soup with steam
PARTS.food = (g, s) => {
  for (let i = -1; i <= 1; i++) {
    const w = Math.sin(s.t * 4 + i) * 14;
    g.line([[i * 50, -30], [i * 50 + w, -65], [i * 50 - w, -105]], { w: 10, color: "#ff9d5c", soft: true });
  }
  g.shape([[-120, -10], [120, -10], [85, 50], [40, 65], [-40, 65], [-85, 50]], { fill: "#e8604c", soft: true });
  g.oval(0, -10, 240, 50, { fill: "#ffb23e" });
  g.circle(-40, -12, 12, { fill: "#6fae4a" });
  g.circle(30, -6, 14, { fill: "#f07b2d" });
};
// PART heat: orange arrows; soup, inside, out 0..1
PARTS.heat = (g, s) => {
  FR_heat(g, 180, 870, 90, 700, s.t, s.soup, 18);
  FR_heat(g, 260, 850, 270, 660, s.t + 0.2, s.soup, 18);
  FR_heat(g, 350, 870, 470, 720, s.t + 0.4, s.soup, 18);
  FR_heat(g, 180, 430, 385, 460, s.t, s.inside, 18);
  FR_heat(g, 220, 640, 390, 590, s.t + 0.3, s.inside, 18);
  FR_heat(g, 480, 820, 500, 675, s.t + 0.6, s.inside, 18);
  for (let i = 0; i < 4; i++) FR_heat(g, 930, 450 + i * 170, 1065, 400 + i * 170, s.t + i * 0.23, s.out, 22);
  FR_heat(g, 830, 360, 830, 130, s.t, s.out, 22);
  FR_heat(g, 920, 370, 990, 150, s.t + 0.4, s.out, 22);
};
// PART sign: snowflake being crossed out; x 0..1
PARTS.sign = (g, s) => {
  g.circle(0, 0, 115, { fill: "#ffffff" });
  g.flake(0, 0, 80);
  if (s.x > 0.01) g.cross(0, 0, 100, s.x);
};
// PART sprayLens: inside the cold coil; boil 0..1
PARTS.sprayLens = (g, s) => {
  g.circle(0, 0, 320, { fill: "#eaf6ff", line: 0 });
  g.rect(80, 0, 460, 250, { fill: "#d2ecff", round: 40 });
  g.rect(-240, 0, 190, 60, { fill: "#b5793a", round: 10 });
  g.rect(-240, 0, 190, 24, { fill: "#1f6fd0", line: 0 });
  for (let i = 0; i < 36; i++) {
    const f = (s.t * 0.55 + i / 36) % 1;
    const x = -145 + f * 420, y = (rnd(i) - 0.5) * 200 * Math.min(1, f * 2.5 + 0.1);
    if (f > 1 - s.boil * 0.7) g.circle(x, y, 16 + f * 12, { fill: "#ffffff" });
    else g.circle(x, y, 11, { fill: "#2f86e0", line: 0 });
  }
  for (let i = 0; i < 3; i++) {
    FR_heat(g, -60 + i * 120, -290, -60 + i * 120, -90, s.t + i * 0.2, s.boil, 24);
    FR_heat(g, -60 + i * 120, 290, -60 + i * 120, 90, s.t + i * 0.3, s.boil, 24);
  }
};
// PART compLens: piston squeezing gas; squeeze 0..1, hot 0..1
PARTS.compLens = (g, s) => {
  g.circle(0, 0, 320, { fill: "#f1f3f6", line: 0 });
  const top = -200, floor = 210 - 220 * s.squeeze;
  g.rect(-60, 5, 290, 430, { fill: "#ffffff", round: 12 });
  const col = tint("#6ab4f2", "#e8502a", FR_c(s.hot));
  for (let i = 0; i < 18; i++) {
    const x = -175 + (i % 4) * 75 + Math.sin(s.t * (6 + 10 * s.hot) + i) * 12;
    const y = top + 30 + (Math.floor(i / 4) + 0.3) / 5 * (floor - top - 40) + Math.cos(s.t * 8 + i * 2) * 8;
    g.circle(x, y, 22, { fill: col });
  }
  g.rect(-60, floor + 20, 280, 40, { fill: "#8d9aa8", round: 8 });
  g.rect(-60, (floor + 260) / 2 + 15, 46, Math.max(10, 250 - floor), { fill: "#697487" });
  g.thermo(190, 140, 300, 0.2 + 0.75 * s.hot);
};
// PART condLens: black coil losing heat; leak 0..1, liq 0..1
PARTS.condLens = (g, s) => {
  g.circle(0, 0, 320, { fill: "#fff1e6", line: 0 });
  g.rect(0, 0, 610, 230, { fill: "#2b2d33", round: 30 });
  g.rect(0, 0, 610, 170, { fill: "#ffd3c4", line: 0 });
  const lvl = 150 * s.liq;
  if (lvl > 4) g.rect(0, 85 - lvl / 2, 600, lvl, { fill: "#c9361c", line: 0 });
  for (let i = 0; i < 16; i++) {
    const x = -270 + (s.t * 90 + i * 36) % 540, y = (rnd(i + 7) - 0.5) * 120;
    const r = 24 * (1 - s.liq);
    if (r > 3) g.circle(x, y, r, { fill: "#e8502a" });
  }
  for (let i = 0; i < 3; i++) {
    FR_heat(g, -160 + i * 160, -110, -190 + i * 190, -310, s.t + i * 0.2, s.leak, 30);
    FR_heat(g, -160 + i * 160, 110, -190 + i * 190, 310, s.t + i * 0.3, s.leak, 30);
  }
};
// PART valveLens: narrow tube and pressure gauge; drop 0..1
PARTS.valveLens = (g, s) => {
  g.circle(0, 0, 320, { fill: "#f4f0ea", line: 0 });
  g.rect(-220, 90, 180, 190, { fill: "#c9361c", round: 20 });
  g.rect(-30, 90, 220, 54, { fill: "#b5793a", round: 8 });
  g.rect(-30, 90, 220, 22, { fill: tint("#c9361c", "#2f86e0", FR_c(s.drop)), line: 0 });
  g.rect(190, 90, 230, 190, { fill: tint("#f4f0ea", "#cfeaff", FR_c(s.drop)), round: 20 });
  for (let i = 0; i < 6; i++) g.circle(-295 + (s.t * 60 + i * 30) % 170, 40 + (i % 3) * 50, 15, { fill: "#e8704a", line: 0 });
  for (let i = 0; i < 18; i++) {
    const f = (s.t * 1.1 + i / 18) % 1;
    g.circle(85 + f * 200, 90 + (rnd(i) - 0.5) * 170 * f, 12, { fill: "#2f86e0", line: 0 });
  }
  if (s.drop > 0.5) for (let i = 0; i < 3; i++) g.flake(120 + i * 70, 230 - (i % 2) * 20, 24);
  g.circle(0, -150, 120, { fill: "#ffffff" });
  g.line([[-85, -130], [-65, -205], [0, -240], [65, -205], [85, -130]], { w: 16, color: "#8d9aa8", soft: true });
  const a = -0.35 - 2.45 * s.drop;
  g.line([[0, -150], [Math.cos(a) * 90, -150 + Math.sin(a) * 90]], { w: 14, color: "#23344d" });
  g.circle(0, -150, 16, { fill: "#23344d" });
};
// PART thermoLens: thermostat dial and switch; warm 0..1, on 0..1
PARTS.thermoLens = (g, s) => {
  g.circle(0, 0, 310, { fill: "#ffffff", line: 0 });
  g.thermo(-160, 90, 310, 0.1 + 0.85 * s.warm);
  g.circle(70, -80, 130, { fill: tint("#a9d8ff", "#ffb08a", FR_c(s.warm)) });
  const a = -2.6 + 2.1 * s.warm;
  g.line([[70, -80], [70 + Math.cos(a) * 100, -80 + Math.sin(a) * 100]], { w: 18, color: "#23344d" });
  g.circle(70, -80, 18, { fill: "#23344d" });
  const lift = (1 - s.on) * 1;
  g.line([[-50, 150], [20, 150]], { w: 16, color: "#b5793a" });
  g.line([[20, 150], [150, 150 - 80 * lift]], { w: 16, color: "#23344d" });
  g.line([[160, 150], [230, 150]], { w: 16, color: "#b5793a" });
  g.circle(20, 150, 16, { fill: "#23344d" });
  g.circle(160, 150, 16, { fill: "#23344d" });
  g.circle(90, 225, 28, { fill: s.on > 0.5 ? "#3fce58" : "#9a9da5" });
};

// PART pumpArrow: directional arrow from the compressor to the black coil, then on to the cold coil
PARTS.pumpArrow = (g, s) => {
  const go = (a, b, bend, k) => {
    if (k < 0.02) return;
    g.arrow(a, b, { bend: bend, draw: k, color: "#ffffff", w: 34 });
    g.arrow(a, b, { bend: bend, draw: k, color: "#23344d", w: 18 });
  };
  go([580, 1130], [765, 870], 40, ease(s.k, 0, 0.8));
  go([765, 640], [650, 470], 40, ease(s.k, 0.8, 1.5));
};

// THE APP'S OWN PLAYER (fixed template, variant c). It reads LOOK_SHEET, TABLE and PARTS. The same file for every video.
const ROWS = TABLE.rows;
const P_ = p => p === undefined || p === null ? [0, 0] : Array.isArray(p) ? p : (LOOK_SHEET.places || {})[p] || (() => { throw Error(`there is no place named "${p}"`); })();
const C_ = c => c === undefined || c === null ? undefined : (LOOK_SHEET.colors || {})[c] || (String(c)[0] === "#" ? c : (() => { throw Error(`there is no colour named "${c}"`); })());
function T_(x) {
  if (x === "start") return 0; if (x === "end") return TIMES.length;
  const m = /^(\d+)(\.end)?(?::([^+]+?))?([+-]\d+(?:\.\d+)?)?$/.exec(String(x).trim());
  if (!m) throw Error(`"${x}" is not a time (write "6", "6.end", "6:word" or "6:word+0.5")`);
  const [, n, isEnd, word, off] = m, base = word ? at(`${n}:${word}`) : isEnd ? line(+n).e : from(+n);
  return base + (off ? +off : 0);
}
const R_ = ROWS.map((r, i) => {
  try {
    if (r.part && !PARTS[r.part]) throw Error(`there is no part "${r.part}"`);
    const a = T_(r.from ?? "start"), b = T_(r.to ?? "end");
    const first = { place: P_(r.place), size: r.size ?? 1, color: C_(r.color), state: { ...(r.state || {}) } };
    const steps = (r.changes || []).map(c => ({ at: T_(c.at), c })).sort((x, y) => x.at - y.at);
    return { r, i, a, b, first, steps, lens: r.lens ? { to: P_(r.lens.target), r: r.lens.r || 240 } : null, point: r.point === undefined ? null : P_(r.point) };
  } catch (e) { throw Error(`row ${i + 1} of the TABLE: ${e.message}`); }
});
function now_(R, t) {
  let v = { place: R.first.place.slice(), size: R.first.size, color: R.first.color, state: { ...R.first.state } };
  for (const { at: a, c } of R.steps) {
    if (t < a) break;
    const k = ease(t, a, a + (c.over ?? .4));
    if (c.place !== undefined) v.place = mix(v.place, P_(c.place), k);
    if (c.size !== undefined) v.size = mix(v.size, c.size, k);
    if (c.color !== undefined) v.color = v.color ? tint(v.color, C_(c.color), k) : C_(c.color);
    for (const [key, val] of Object.entries(c.state || {})) v.state[key] = typeof val === "number" && typeof v.state[key] === "number" ? mix(v.state[key], val, k) : val;
  }
  return v;
}
scene(0, TIMES.length, (g, t) => {
  g.fill((LOOK_SHEET.colors || {}).background || "#e9e2d4");
  for (const R of R_) {
    if (t < R.a || t >= R.b) continue;
    const r = R.r, v = now_(R, t), fade = clamp(lin(t, R.a, R.a + .2), 0, 1), L = LOOK_SHEET.sizes || {}, col = LOOK_SHEET.colors || {};
    if (r.word !== undefined) { const k = pop(t, R.a); if (r.word && k > .02) g.at({ x: v.place[0], y: v.place[1], s: k }, g => g.text(r.word, 0, 0, { size: (L.word || 110) * v.size, color: v.color || col.word || "#24303c", plate: col.plate || "#ffffff" })); continue; }
    if (r.label !== undefined) { const p = R.point || v.place; g.label(r.label, p, [v.place[0] - p[0], v.place[1] - p[1]], { at: R.a, size: (L.label || 52) * v.size }); continue; }
    const s = { ...v.state, t, k: t - R.a, color: v.color, colors: col }, id = r.as || r.part;
    if (R.lens) { const k = pop(t, R.a + .1); if (k > .02) g.lens(v.place[0], v.place[1], R.lens.r * k * v.size, g => g.at({ id }, g => PARTS[r.part](g, s)), { to: R.lens.to }); }
    else g.at({ x: v.place[0], y: v.place[1], s: v.size, a: fade, id }, g => PARTS[r.part](g, s));
  }
});
