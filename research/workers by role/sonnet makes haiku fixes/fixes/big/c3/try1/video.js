const LOOK_SHEET = {
  "colors": {
    "background": "#f4e3c8",
    "word": "#4a2a1a",
    "plate": "#ffffff",
    "cold": "#2f8fe0",
    "hot": "#ee4b2b",
    "coffee": "#6b3a1f",
    "heat": "#ff8c1a",
    "metal": "#b9c3cc",
    "case": "#c8463d",
    "inside": "#fdf6ea",
    "dark": "#3b3f46",
    "counter": "#9a6a45"
  },
  "sizes": { "word": 110, "label": 52 },
  "places": {
    "zero": [0, 0],
    "title": [540, 130],
    "lens": [295, 625],
    "thermoAt": [890, 320],
    "basketAt": [730, 1000],
    "cupAt": [730, 1230],
    "lReservoir": [245, 285],
    "tankPoint": [245, 430],
    "lPump": [590, 870],
    "pumpPoint": [480, 1070],
    "lBoiler": [600, 325],
    "boilerPoint": [650, 440],
    "lThermo": [610, 300],
    "thermoPoint": [830, 320],
    "lPorta": [875, 870],
    "portaPoint": [900, 1000],
    "lBar": [570, 870],
    "barPoint": [670, 965],
    "lCrema": [930, 1130],
    "cremaPoint": [790, 1180],
    "lTime": [580, 870],
    "timePoint": [420, 750]
  }
}

const TABLE = {
  "rows": [
    { "part": "backdrop", "from": "start", "to": "end" },
    { "part": "machine", "from": "start", "to": "end" },
    { "part": "tank", "from": "start", "to": "end", "state": { "level": 0.8 }, "changes": [
      { "at": "2", "state": { "level": 0.2 }, "over": 0.4 },
      { "at": "2:water", "state": { "level": 0.86 }, "over": 1.8 },
      { "at": "3:pulls", "state": { "level": 0.55 }, "over": 8 },
      { "at": "14", "state": { "level": 0.8 }, "over": 3 }
    ] },
    { "part": "water", "from": "start", "to": "end", "state": { "a": 1, "b": 1, "c": 1, "drip": 1, "flow": 1 }, "changes": [
      { "at": "2", "state": { "a": 0, "b": 0, "c": 0, "drip": 0, "flow": 0 }, "over": 0.4 },
      { "at": "3:pulls", "state": { "a": 1, "flow": 1 }, "over": 0.9 },
      { "at": "3:squeezes", "state": { "b": 1 }, "over": 1.3 },
      { "at": "8:rushes", "state": { "c": 1 }, "over": 1.2 },
      { "at": "11:pulls", "state": { "drip": 0.4 }, "over": 1 },
      { "at": "12", "state": { "drip": 1 }, "over": 0.6 },
      { "at": "14:stops", "state": { "flow": 0, "drip": 0 }, "over": 0.7 },
      { "at": "15", "state": { "flow": 1, "drip": 1 }, "over": 0.6 }
    ] },
    { "part": "boiler", "from": "start", "to": "end", "state": { "fill": 1, "hot": 1 }, "changes": [
      { "at": "2", "state": { "fill": 0, "hot": 0 }, "over": 0.4 },
      { "at": "4:shoves", "state": { "fill": 1 }, "over": 2.4 },
      { "at": "5:water", "state": { "hot": 1 }, "over": 2 }
    ] },
    { "part": "heat", "from": "start", "to": "end", "state": { "glow": 1 }, "changes": [
      { "at": "2", "state": { "glow": 0 }, "over": 0.4 },
      { "at": "5:glows", "state": { "glow": 1 }, "over": 0.6 },
      { "at": "6:off", "state": { "glow": 0 }, "over": 0.3 },
      { "at": "6:on", "state": { "glow": 1 }, "over": 0.3 },
      { "at": "7:hot", "state": { "glow": 0 }, "over": 0.4 },
      { "at": "8", "state": { "glow": 1 }, "over": 0.4 }
    ] },
    { "part": "thermostat", "from": "start", "to": "end", "place": "thermoAt", "state": { "temp": 0.6, "on": 1 }, "changes": [
      { "at": "2", "state": { "temp": 0.1, "on": 0 }, "over": 0.4 },
      { "at": "5:glows", "state": { "temp": 0.6, "on": 1 }, "over": 2 },
      { "at": "6:off", "state": { "on": 0, "temp": 0.5 }, "over": 0.3 },
      { "at": "6:on", "state": { "on": 1, "temp": 0.65 }, "over": 0.3 },
      { "at": "7:hot", "state": { "temp": 0.9, "on": 0 }, "over": 0.5 },
      { "at": "8", "state": { "temp": 0.6, "on": 1 }, "over": 0.6 }
    ] },
    { "part": "pump", "from": "start", "to": "end", "place": "pumpPoint", "size": 1.4, "color": "case", "state": { "on": 1 }, "changes": [
      { "at": "2", "state": { "on": 0 }, "over": 0.4 },
      { "at": "3:pump", "state": { "on": 1 }, "over": 0.3 },
      { "at": "14:stops", "state": { "on": 0 }, "over": 0.5 },
      { "at": "15:hums", "state": { "on": 1 }, "over": 0.3 }
    ] },
    { "part": "basket", "from": "start", "to": "end", "state": { "spray": 1 }, "changes": [
      { "at": "2", "state": { "spray": 0 }, "over": 0.4 },
      { "at": "9:hits", "state": { "spray": 1 }, "over": 0.3 },
      { "at": "14:stops", "state": { "spray": 0 }, "over": 0.5 },
      { "at": "15", "state": { "spray": 1 }, "over": 0.5 }
    ] },
    { "part": "cup", "from": "start", "to": "end", "place": "cupAt", "state": { "fill": 0.45 }, "changes": [
      { "at": "2", "state": { "fill": 0 }, "over": 0.4 },
      { "at": "12:falls", "state": { "fill": 0.45 }, "over": 3 },
      { "at": "13", "state": { "fill": 1 }, "over": 2.6 },
      { "at": "14.end", "state": { "fill": 0.2 }, "over": 0.4 },
      { "at": "15", "state": { "fill": 0.45 }, "over": 3.5 }
    ] },
    { "part": "dial", "as": "thermostat", "from": "6", "to": "7.end", "place": "lens", "state": { "temp": 0.55, "on": 1 }, "changes": [
      { "at": "6:off", "state": { "on": 0, "temp": 0.45 }, "over": 0.4 },
      { "at": "6:on", "state": { "on": 1, "temp": 0.65 }, "over": 0.4 },
      { "at": "7:hot", "state": { "temp": 0.95, "on": 0 }, "over": 0.6 }
    ], "lens": { "target": "thermoAt", "r": 235 } },
    { "part": "puck", "as": "basket", "from": "10", "to": "11.end", "place": "lens", "state": { "through": 0, "oils": 0 }, "changes": [
      { "at": "10:water", "state": { "through": 1 }, "over": 2.2 },
      { "at": "11:pulls", "state": { "oils": 1 }, "over": 0.8 }
    ], "lens": { "target": "basketAt", "r": 235 } },
    { "part": "timer", "from": "13", "to": "13.end", "place": "lens", "lens": { "target": "cupAt", "r": 200 } },
    { "word": "ESPRESSO", "from": "start", "to": "1.end", "place": "title" },
    { "label": "reservoir", "from": "2", "to": "2.end", "place": "lReservoir", "point": "tankPoint" },
    { "label": "pump", "from": "4", "to": "4.end", "place": "lPump", "point": "pumpPoint" },
    { "label": "boiler", "from": "5", "to": "5.end", "place": "lBoiler", "point": "boilerPoint" },
    { "label": "thermostat", "from": "7", "to": "7.end", "place": "lThermo", "point": "thermoPoint" },
    { "label": "portafilter", "from": "9", "to": "9.end", "place": "lPorta", "point": "portaPoint" },
    { "label": "9 bar", "from": "10:packed", "to": "10.end", "place": "lBar", "point": "barPoint" },
    { "label": "crema", "from": "12", "to": "12.end", "place": "lCrema", "point": "cremaPoint" },
    { "label": "30 seconds", "from": "13", "to": "13.end", "place": "lTime", "point": "timePoint" },
    { "label": "bzzz", "from": "15:hums", "to": "15.end", "place": "lPump", "point": "pumpPoint" }
  ]
}

const PARTS = {};
// PART backdrop: kitchen wall and counter, no settings
PARTS.backdrop = (g, s) => {
  g.fill(["#f7e8cf", "#efd9b6"]);
  g.rect(540, 1660, 1140, 640, { fill: s.colors.counter, round: 0 });
  g.rect(540, 1355, 1140, 34, { fill: "#b98a60", round: 0 });
};
// PART machine: the coffee machine cut open, no settings
PARTS.machine = (g, s) => {
  g.rect(540, 780, 1000, 1120, { fill: s.color || s.colors.case, round: 70 });
  g.rect(540, 780, 930, 1050, { fill: s.colors.inside, round: 45 });
  g.rect(540, 1327, 930, 24, { fill: s.colors.dark, round: 8 });
};
// PART tank: the water tank; level 0..1
PARTS.tank = (g, s) => {
  g.rect(245, 635, 280, 540, { fill: "#dcecf5", round: 34 });
  const h = 500 * s.level, top = 885 - h;
  g.rect(245, top + h / 2, 244, h, { fill: s.colors.cold, round: 20, line: 0 });
  const pts = [];
  for (let i = 0; i <= 8; i++) pts.push([130 + i * 28.7, top + 8 + Math.sin(s.t * 3 + i) * 7]);
  g.line(pts, { w: 14, color: "#9fd0f7", soft: true });
  g.rect(245, 355, 310, 40, { fill: s.colors.dark, round: 14 });
};
// PART water: the pipes and what flows; a, b, c fill 0..1, drip 0..1, flow 0..1
PARTS.water = (g, s) => {
  const C = s.colors;
  const A = [[230, 890], [230, 1130], [330, 1130]];
  const B = [[400, 1040], [400, 590], [570, 590]];
  const D = [[730, 740], [730, 960]];
  const at = (p, k) => {
    const L = [];
    let sum = 0;
    for (let i = 1; i < p.length; i++) { const d = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); L.push(d); sum += d; }
    let d = k * sum;
    for (let i = 0; i < L.length; i++) {
      if (d <= L[i] || i === L.length - 1) { const f = d / L[i]; return [p[i][0] + (p[i + 1][0] - p[i][0]) * f, p[i][1] + (p[i + 1][1] - p[i][1]) * f]; }
      d -= L[i];
    }
    return p[0];
  };
  const tube = (p, fill, color, w, n) => {
    g.line(p, { w: w + 22, color: "#7d8791" });
    g.line(p, { w: w, color: "#e4e9ed" });
    if (fill > 0.01) g.line(p, { w: w, color: color, draw: fill });
    if (s.flow > 0.05) for (let i = 0; i < n; i++) {
      const k = (i / n + s.t * 0.6) % 1;
      if (k < fill) { const q = at(p, k); g.at({ x: q[0], y: q[1], a: s.flow }, g => g.circle(0, 0, w * 0.26, { fill: "#ffffff", line: 0 })); }
    }
  };
  tube(A, s.a, C.cold, 44, 4);
  tube(B, s.b, C.cold, 44, 7);
  tube(D, s.c, C.hot, 28, 3);
  if (s.drip > 0.02) {
    g.line([[705, 1055], [705, 1200]], { w: 14 * s.drip, color: C.coffee });
    g.line([[755, 1055], [755, 1200]], { w: 14 * s.drip, color: C.coffee });
    for (let i = 0; i < 4; i++) {
      const k = (s.t * 1.8 + i / 4) % 1;
      g.circle(i % 2 ? 705 : 755, 1065 + k * 120, 13 * s.drip, { fill: C.coffee, line: 0 });
    }
  }
};
// PART boiler: metal pot; fill 0..1, hot 0..1
PARTS.boiler = (g, s) => {
  const C = s.colors;
  g.rect(730, 590, 380, 340, { fill: s.color || C.metal, round: 60 });
  g.rect(730, 590, 330, 290, { fill: "#eef1f3", round: 40 });
  if (s.fill > 0.02) {
    const h = 280 * s.fill;
    g.rect(730, 730 - h / 2, 318, h, { fill: tint(C.cold, C.hot, s.hot), round: Math.min(34, h / 2), line: 0 });
    for (let i = 0; i < 9; i++) {
      const k = (s.t * 0.7 + i * 0.23) % 1;
      if (s.hot > 0.5) g.circle(600 + (i * 97) % 260, 720 - k * h * 0.9, 7 + (i % 3) * 4, { fill: "#ffd9c9", line: 0 });
    }
  }
};
// PART heat: heating coil and heat waves; glow 0..1
PARTS.heat = (g, s) => {
  const C = s.colors;
  const pts = [[575, 690]];
  for (let i = 0; i < 11; i++) pts.push([605 + i * 25, i % 2 ? 715 : 665]);
  pts.push([885, 690]);
  if (s.glow > 0.05) g.at({ a: s.glow }, g => g.glow(730, 690, 210, C.heat));
  g.line(pts, { w: 22, color: tint("#5b6068", "#ffb01f", s.glow) });
  if (s.glow > 0.05) g.at({ a: s.glow }, g => {
    for (let j = 0; j < 4; j++) {
      const w = [];
      const up = (s.t * 40) % 30;
      for (let i = 0; i <= 6; i++) w.push([620 + j * 73 + Math.sin(i * 1.6 + s.t * 5) * 15, 645 - up - i * 22]);
      g.line(w, { w: 14, color: C.heat, soft: true });
    }
  });
};
// PART thermostat: small sensor with wire; temp 0..1, on 0..1
PARTS.thermostat = (g, s) => {
  const C = s.colors;
  g.line([[60, 0], [88, 0], [88, 370], [0, 370]], { w: 12, color: s.on > 0.5 ? C.heat : "#7d8791" });
  g.line([[-20, 50], [-40, 120]], { w: 18, color: "#7d8791" });
  g.circle(0, 0, 72, { fill: "#ffffff" });
  const a = Math.PI * (1 + s.temp);
  g.line([[0, 10], [Math.cos(a) * 52, 10 + Math.sin(a) * 52]], { w: 12, color: C.hot });
  g.circle(0, 36, 16, { fill: s.on > 0.5 ? "#3fbf5f" : "#8a8f96" });
};
// PART pump: the main pump; on 0..1
PARTS.pump = (g, s) => {
  const C = s.colors;
  const shake = Math.sin(s.t * 60) * 4 * s.on;
  g.rect(400, 1275, 250, 50, { fill: C.dark, round: 14 });
  g.at({ x: 400 + shake, y: 1140 }, g => {
    g.circle(0, 0, 130, { fill: s.color || "#4d8f86" });
    g.circle(0, 0, 92, { fill: "#e4f0ee" });
    const turn = s.on > 0.5 ? s.t * 7 : 0.4;
    for (let i = 0; i < 4; i++) {
      const a = turn + i * Math.PI / 2;
      g.line([[0, 0], [Math.cos(a) * 76, Math.sin(a) * 76]], { w: 30, color: "#2f5f59" });
    }
    g.circle(0, 0, 28, { fill: "#ffd34d" });
  });
  if (s.on > 0.05) g.at({ x: 400, y: 1140, a: s.on }, g => {
    const p = 8 * Math.sin(s.t * 18);
    [0, Math.PI].forEach(m => {
      [155, 185].forEach(r => {
        const q = [];
        for (let i = -3; i <= 3; i++) q.push([Math.cos(m + i * 0.13) * (r + p), Math.sin(m + i * 0.13) * (r + p)]);
        g.line(q, { w: 11, color: C.dark, soft: true });
      });
    });
  });
};
// PART basket: basket of ground coffee with handle; spray 0..1
PARTS.basket = (g, s) => {
  const C = s.colors;
  g.rect(925, 990, 130, 46, { fill: C.dark, round: 22 });
  g.shape([[575, 955], [885, 955], [840, 1065], [620, 1065]], { fill: s.color || C.metal });
  g.shape([[598, 968], [862, 968], [828, 1050], [632, 1050]], { fill: C.coffee });
  for (let i = 0; i < 34; i++) g.circle(635 + (i * 53) % 190, 980 + (i * 29) % 62, 6, { fill: "#8d5430", line: 0 });
  if (s.spray > 0.05) g.at({ a: s.spray }, g => {
    for (let i = -3; i <= 3; i++) {
      const k = (s.t * 2 + (i + 3) * 0.17) % 1;
      g.circle(730 + i * 34 * (0.4 + k), 938 + k * 24, 10, { fill: C.hot, line: 0 });
    }
  });
};
// PART cup: the cup, cut open; fill 0..1
PARTS.cup = (g, s) => {
  const C = s.colors;
  g.circle(108, -5, 48, { fill: "#ffffff" });
  g.circle(108, -5, 24, { fill: C.inside });
  g.shape([[-115, -80], [115, -80], [88, 88], [-88, 88]], { fill: "#ffffff" });
  g.shape([[-97, -66], [97, -66], [76, 72], [-76, 72]], { fill: "#e8eef2", line: 0 });
  if (s.fill > 0.02) {
    const y = 72 - 125 * s.fill;
    const wAt = v => 76 + (72 - v) * 21 / 138;
    g.shape([[-wAt(y), y], [wAt(y), y], [76, 72], [-76, 72]], { fill: C.coffee, line: 0 });
    g.line([[-wAt(y) + 8, y], [wAt(y) - 8, y]], { w: 18, color: "#d39a54" });
  }
};
// PART dial: enlarged thermostat with switch; temp 0..1, on 0..1
PARTS.dial = (g, s) => {
  const C = s.colors;
  g.circle(0, 0, 340, { fill: "#ffffff", line: 0 });
  const arc = (from, to, color) => {
    const q = [];
    for (let i = 0; i <= 10; i++) { const a = Math.PI * (1 + from + (to - from) * i / 10); q.push([Math.cos(a) * 175, 20 + Math.sin(a) * 175]); }
    g.line(q, { w: 46, color: color });
  };
  arc(0, 0.4, C.cold);
  arc(0.4, 0.75, "#3fbf5f");
  arc(0.75, 1, C.hot);
  const a = Math.PI * (1 + s.temp);
  g.line([[0, 20], [Math.cos(a) * 140, 20 + Math.sin(a) * 140]], { w: 22, color: C.dark });
  g.circle(0, 20, 30, { fill: C.dark });
  const on = s.on > 0.5;
  g.circle(-90, 130, 18, { fill: C.dark });
  g.circle(90, 130, 18, { fill: C.dark });
  g.line([[-90, 130], on ? [90, 130] : [55, 50]], { w: 20, color: on ? C.heat : "#7d8791" });
  if (s.temp > 0.82) g.cross(105, -35, 45, 1);
};
// PART puck: enlarged packed coffee with water pushing through; through 0..1, oils 0..1
PARTS.puck = (g, s) => {
  const C = s.colors;
  g.circle(0, 0, 340, { fill: "#fdf6ea", line: 0 });
  g.rect(0, -175, 620, 150, { fill: C.hot, round: 0, line: 0 });
  g.rect(0, 0, 620, 200, { fill: C.coffee, round: 0, line: 0 });
  for (let i = 0; i < 48; i++) g.circle(-215 + (i % 8) * 61 + (Math.floor(i / 8) % 2) * 30, -75 + Math.floor(i / 8) * 30, 25, { fill: i % 2 ? "#8d5430" : "#7a4424" });
  for (let j = -1; j <= 1; j++) {
    const x = j * 110;
    g.line([[x, -100], [x + 30, -50], [x - 25, 0], [x + 25, 55], [x, 100]], { w: 17, color: C.hot, draw: s.through });
    const push = 14 * Math.sin(s.t * 8);
    g.arrow([x, -215 + push], [x, -120 + push], { color: "#ffffff", w: 24 });
    if (s.through > 0.9) for (let i = 0; i < 2; i++) {
      const k = (s.t * 1.3 + i * 0.5 + j * 0.2 + 1) % 1;
      g.circle(x, 120 + k * 100, 20, { fill: C.coffee });
      if (s.oils > 0.05) g.at({ a: s.oils }, g => g.circle(x + 40, 120 + ((k + 0.25) % 1) * 100, 14, { fill: "#f2b23a" }));
    }
  }
  g.line([[-250, 108], [250, 108]], { w: 14, color: "#7d8791", dash: [30, 22] });
};
// PART timer: clock face whose hand goes half a turn, no settings
PARTS.timer = (g, s) => {
  const C = s.colors;
  g.circle(0, 0, 340, { fill: "#ffffff", line: 0 });
  g.circle(0, 0, 165, { fill: C.inside });
  for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.line([[Math.cos(a) * 130, Math.sin(a) * 130], [Math.cos(a) * 152, Math.sin(a) * 152]], { w: 10, color: C.dark }); }
  const k = clamp(s.k / 2.4, 0, 1);
  const a = -Math.PI / 2 + Math.PI * k;
  const q = [];
  for (let i = 0; i <= 16; i++) { const b = -Math.PI / 2 + Math.PI * k * i / 16; q.push([Math.cos(b) * 100, Math.sin(b) * 100]); }
  if (k > 0.02) g.line(q, { w: 26, color: C.heat });
  g.line([[0, 0], [Math.cos(a) * 125, Math.sin(a) * 125]], { w: 18, color: C.dark });
  g.circle(0, 0, 20, { fill: C.dark });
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
