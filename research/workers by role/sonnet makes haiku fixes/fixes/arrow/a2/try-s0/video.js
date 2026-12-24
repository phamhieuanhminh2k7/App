const LOOK_SHEET = {
  "colors": {
    "wallTop": "#f6ead2", "wallBottom": "#ead7b4", "floor": "#b98a5e",
    "fridge": "#e9eef2", "fridgeEdge": "#8d9aa6", "inside": "#d8effb", "insideWarm": "#f3ead9", "bay": "#59636e", "shelf": "#8fa9bb",
    "pipeEdge": "#2d3640", "condenser": "#15181c", "spray": "#3aa6ee", "coldGas": "#9fd4f7", "hotGas": "#e8432a", "warmLiquid": "#ef7b32", "coldLiquid": "#1d66cf",
    "heat": "#ff8a1f", "cold": "#2f86e0", "hot": "#e8502c",
    "bowl": "#f7f3ea", "soup": "#e85a24", "soupCool": "#d99a4e",
    "compressor": "#343c46", "compressorTop": "#4b5663", "window": "#eaf6ff", "piston": "#aab4bf",
    "thermostat": "#ffffff", "lampOn": "#3fbf5a", "lampOff": "#9aa0a6", "needle": "#d93a2b",
    "skin": "#f0b98d", "sleeve": "#4a7fc4", "card": "#ffffff", "ink": "#22303c", "mark": "#d93a2b", "flake": "#2f86e0"
  },
  "sizes": { "pipe": 30, "pipeInner": 17, "tube": 17, "tubeInner": 7, "dot": 8, "heatLine": 14, "label": 56, "sign": 76, "flake": 24 },
  "views": {
    "whole": { "focus": [540, 960], "at": [540, 960], "zoom": 1 },
    "inside": { "focus": [340, 720], "at": [540, 820], "zoom": 1.55 },
    "coil": { "focus": [500, 540], "at": [540, 820], "zoom": 1.8 },
    "pump": { "focus": [520, 1180], "at": [540, 850], "zoom": 2.1 },
    "hotpipe": { "focus": [640, 1100], "at": [540, 850], "zoom": 1.7 },
    "back": { "focus": [840, 640], "at": [540, 820], "zoom": 2 },
    "narrow": { "focus": [800, 1000], "at": [540, 850], "zoom": 2.2 }
  },
  "places": {
    "food": [250, 930], "thermostat": [175, 500], "compressor": [520, 1220], "shelfY": 1000,
    "evaporator": [[600, 400], [300, 400], [300, 485], [600, 485], [600, 570], [300, 570], [300, 655], [600, 655]],
    "suction": [[600, 655], [630, 655], [630, 1100], [485, 1100], [485, 1150]],
    "discharge": [[660, 1210], [730, 1210], [730, 400], [770, 400]],
    "condenser": [[770, 400], [910, 400], [910, 480], [770, 480], [770, 560], [910, 560], [910, 640], [770, 640], [770, 720], [910, 720], [910, 800], [770, 800], [770, 880], [910, 880]],
    "liquid": [[910, 880], [910, 1000], [900, 1040]],
    "valveStart": [900, 1040], "valveEnd": [780, 1040],
    "feed": [[780, 1040], [675, 1040], [675, 400], [600, 400]],
    "wire": [[175, 610], [175, 690], [62, 690], [62, 1200], [375, 1200]],
    "coolantPoint": [730, 600], "evaporatorPoint": [350, 655], "outletPoint": [660, 1210], "condenserPoint": [770, 560], "valvePoint": [840, 1040], "feedPoint": [720, 1040],
    "labelTopRight": [830, 300], "labelUnderCoil": [330, 1215], "labelAbovePump": [720, 520], "labelLeftBack": [210, 520], "labelAboveTube": [760, 620], "labelAboveFeed": [300, 620], "signBay": [225, 1270],
    "flakeSign": [200, 160], "gauge": [540, 420], "cardMiddle": [285, 565], "thermoRoom": [185, 680], "thermoPipe": [385, 680], "hand": [985, 640]
  },
  "heatSets": {
    "move": [[[380, 180], [920, 180]]],
    "soup": [[[170, 820], [170, 690]], [[260, 810], [280, 650]], [[345, 820], [420, 700]]],
    "intoCoil": [[[190, 640], [300, 590]], [[420, 800], [420, 680]], [[540, 800], [520, 680]], [[210, 370], [295, 420]]],
    "outBack": [[[930, 420], [1055, 385]], [[930, 530], [1060, 515]], [[930, 640], [1060, 640]], [[930, 750], [1060, 765]], [[930, 860], [1055, 895]]]
  }
};

// One row per narrator line, in order. All places, colours and sizes are names from LOOK_SHEET.
// when: the line number as text ("1".."15"); the row's picture lasts for that line.
// Inner "when": "LINE:word" (the moment that word is said) or "LINE" (start of the line).
// view: camera: "whole", "inside", "coil", "pump", "hotpipe", "back", "narrow".
// compressor: state "run" (hums, flow moves), "stop" (flow freezes, from "when" on), "squeeze" (opens to show the piston pressing, from "when"); mood: a face ("happy","calm","sleepy","proud") or "" for none. "stop" and "run" stay until changed.
// food: "warm" or "cool". thermostat: needle goes from "from" to "to" (0 cold .. 1 warm) starting at "when".
// evaporator: "frost", "spray" (spray bursts in at "when"), "boil" (bubbles of gas from "when").
// condenser: state "liquefy" (from "when", liquid fills the black coil from the bottom up). Leave out for the usual look.
// valve: state "chill" (from "when", the narrow tube turns cold blue from its outlet end and frost appears). Leave out for the usual look.
// heat: list of {set, when}; set: "move", "soup", "intoCoil", "outBack", "ride" (heat carried inside the pipes).
// extras: list of {what, when, place}; what: "noCold" (crossed snowflake), "ring" (circle round a place, size = radius), "thermos" (room and pipe thermometers, words = their two names, levels = their heights 0..1), "gauge" (pressure needle falls), "hand" (touches the back).
// labels: list of {text, when, on (thing pointed at: a place name), place (where the word stands)}. 1 to 3 words.
// signs: list of {text, when, place, color}. leave: {view, before} = travel to that view, this many seconds before the video ends.
const TABLE = [{"when": "1", "view": "whole", "compressor": {"state": "run", "mood": "happy"}, "food": "warm", "thermostat": {"from": 0.5, "to": 0.5, "when": "1"}, "heat": [{"set": "move", "when": "1:moves"}, {"set": "outBack", "when": "1:heat"}], "extras": [{"what": "noCold", "when": "1:not", "place": "flakeSign"}]}, {"when": "2", "view": "inside", "food": "warm", "heat": [{"set": "soup", "when": "2:gives"}]}, {"when": "3", "view": "whole", "compressor": {"state": "run", "mood": "calm"}, "food": "warm", "heat": [{"set": "soup", "when": "3"}, {"set": "ride", "when": "3:carries"}], "labels": [{"text": "refrigerant", "when": "3:coolant", "on": "coolantPoint", "place": "labelTopRight"}]}, {"when": "4", "view": "coil", "food": "warm", "evaporator": {"state": "spray", "when": "4:enters"}, "labels": [{"text": "evaporator", "when": "4:coil", "on": "evaporatorPoint", "place": "labelUnderCoil"}]}, {"when": "5", "view": "coil", "food": "warm", "evaporator": {"state": "boil", "when": "5:boils"}, "heat": [{"set": "intoCoil", "when": "5:drinks"}]}, {"when": "6", "view": "pump", "compressor": {"state": "squeeze", "when": "6:squeezes", "mood": ""}, "labels": [{"text": "high pressure", "when": "6:hard", "on": "outletPoint", "place": "labelAbovePump"}]}, {"when": "7", "view": "hotpipe", "compressor": {"state": "squeeze", "when": "7", "mood": ""}, "heat": [{"set": "ride", "when": "7:hot"}], "extras": [{"what": "thermos", "when": "7:hot", "place": "cardMiddle", "words": ["room", "pipe"], "levels": [0.35, 0.92]}]}, {"when": "8", "view": "back", "heat": [{"set": "outBack", "when": "8:leaks"}], "labels": [{"text": "condenser", "when": "8:coil", "on": "condenserPoint", "place": "labelLeftBack"}]}, {"when": "9", "view": "back", "condenser": {"state": "liquefy", "when": "9"}, "heat": [{"set": "outBack", "when": "9"}]}, {"when": "10", "view": "narrow", "extras": [{"what": "ring", "when": "10:narrow", "place": "valvePoint", "size": 90}], "labels": [{"text": "capillary", "when": "10:narrow", "on": "valvePoint", "place": "labelAboveTube"}]}, {"when": "11", "view": "narrow", "valve": {"state": "chill", "when": "11:drops"}, "extras": [{"what": "gauge", "when": "11:drops", "place": "gauge"}], "labels": [{"text": "low pressure", "when": "11:drops", "on": "feedPoint", "place": "labelAboveFeed"}]}, {"when": "12", "view": "whole", "compressor": {"state": "run", "mood": "happy"}, "food": "cool", "heat": [{"set": "intoCoil", "when": "12"}, {"set": "ride", "when": "12:carrying"}, {"set": "outBack", "when": "12:outside"}]}, {"when": "13", "view": "whole", "compressor": {"state": "stop", "when": "13:stops", "mood": "sleepy"}, "food": "cool", "thermostat": {"from": 0.6, "to": 0.12, "when": "13:cold"}, "extras": [{"what": "ring", "when": "13:thermostat", "place": "thermostat", "size": 130}], "signs": [{"text": "OFF", "when": "13:stops", "place": "signBay", "color": "lampOff"}]}, {"when": "14", "view": "whole", "compressor": {"state": "run", "when": "14:starts", "mood": "happy"}, "food": "cool", "thermostat": {"from": 0.12, "to": 0.85, "when": "14:warms"}, "heat": [{"set": "outBack", "when": "14:starts"}], "extras": [{"what": "ring", "when": "14:thermostat", "place": "thermostat", "size": 130}], "signs": [{"text": "ON", "when": "14:starts", "place": "signBay", "color": "lampOn"}]}, {"when": "15", "view": "back", "heat": [{"set": "outBack", "when": "15"}], "extras": [{"what": "hand", "when": "15:back", "place": "hand"}], "leave": {"view": "whole", "before": 0.9}}, {"when": "12", "start": "12", "arrows": [{"from": "arrowPumpLeft", "to": "arrowToEvaporator"}, {"from": "arrowPumpRight", "to": "arrowToCondenser"}]}];

const C = LOOK_SHEET.colors, Z = LOOK_SHEET.sizes, P = LOOK_SHEET.places, V = LOOK_SHEET.views;
const sec = w => String(w).indexOf(":") >= 0 ? at(String(w)) : line(Number(w)).s;
let cam = V.whole;

function switches() {
  return TABLE.filter(r => r.compressor && (r.compressor.state === "stop" || r.compressor.state === "run"))
    .map(r => ({ t: sec(r.compressor.when || r.when), on: r.compressor.state === "run" })).sort((a, b) => a.t - b.t);
}
function running(t) { let on = true; switches().forEach(e => { if (t >= e.t) on = e.on; }); return on; }
function runTime(t) {
  let on = true, last = 0, sum = 0;
  switches().forEach(e => { if (e.t < t) { if (on) sum += e.t - last; last = e.t; on = e.on; } });
  return sum + (on ? t - last : 0);
}
function lengthOf(p) { let s = 0; for (let i = 1; i < p.length; i++) s += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return s; }
function spot(p, d) {
  for (let i = 1; i < p.length; i++) {
    const l = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    if (d <= l) { const k = l ? d / l : 0; return [p[i - 1][0] + (p[i][0] - p[i - 1][0]) * k, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * k]; }
    d -= l;
  }
  return p[p.length - 1];
}
function boxOf(p, pad) {
  const xs = p.map(q => q[0]), ys = p.map(q => q[1]);
  return [Math.min(...xs) - pad, Math.min(...ys) - pad, Math.max(...xs) + pad, Math.max(...ys) + pad];
}
// a part carries its name when the camera shows it well; otherwise it is only background that keeps the machine connected
function part(g, id, box, fn) {
  const x0 = cam.at[0] + cam.zoom * (box[0] - cam.focus[0]), x1 = cam.at[0] + cam.zoom * (box[2] - cam.focus[0]);
  const y0 = cam.at[1] + cam.zoom * (box[1] - cam.focus[1]), y1 = cam.at[1] + cam.zoom * (box[3] - cam.focus[1]);
  const seen = Math.max(0, Math.min(x1, 1080) - Math.max(x0, 0)) * Math.max(0, Math.min(y1, 1920) - Math.max(y0, 0));
  const named = seen / ((x1 - x0) * (y1 - y0)) >= 0.75 && y1 <= 1380;
  g.at(named ? { id: id } : {}, g => fn(g, named));
}
function valvePoints() {
  const a = P.valveStart, b = P.valveEnd, out = [a];
  for (let i = 0; i <= 80; i++) { const k = i / 80, q = k * Math.PI * 10; out.push([a[0] + (b[0] - a[0]) * k + Math.sin(q) * 13, a[1] + (1 - Math.cos(q)) * 22 * (i < 80 ? 1 : 0)]); }
  out.push(b);
  return out;
}
function tube(g, p, color, w, inner) {
  g.line(p, { w: w, color: C.pipeEdge });
  g.line(p, { w: inner, color: color });
}

// PART room: wall and floor behind everything; no settings
function floorPart(g) {
  g.rect(540, 1640, 2600, 600, { fill: C.floor, line: 0 });
}
// PART fridge: the cabinet cut open, with shelf and machine bay; colour of the inside
function fridge(g) {
  g.at({ id: "fridge" }, g => {
    g.rect(370, 805, 660, 1070, { fill: C.fridge, round: 40 });
    g.rect(365, 700, 570, 780, { fill: C.inside, round: 24 });
    g.rect(365, 1215, 610, 210, { fill: C.bay, round: 16 });
    g.rect(345, P.shelfY + 8, 520, 18, { fill: C.shelf, round: 8 });
    g.rect(110, 1350, 60, 26, { fill: C.fridgeEdge });
    g.rect(630, 1350, 60, 26, { fill: C.fridgeEdge });
  });
}
// PART food: the bowl of soup; state "warm" or "cool"
function food(g, t, state) {
  const p = P.food, color = state === "cool" ? C.soupCool : C.soup;
  part(g, "food", [p[0] - 145, p[1] - 76, p[0] + 145, p[1] + 65], g => {
    g.shape([[p[0] - 145, p[1] - 45], [p[0] + 145, p[1] - 45], [p[0] + 105, p[1] + 45], [p[0] + 60, p[1] + 65], [p[0] - 60, p[1] + 65], [p[0] - 105, p[1] + 45]], { fill: C.bowl });
    g.oval(p[0], p[1] - 45, 290, 62, { fill: C.bowl });
    g.oval(p[0], p[1] - 45, 250, 44, { fill: color });
    g.circle(p[0] - 50 + wave(t, 3, 8), p[1] - 47, 12, { fill: C.heat, line: 0 });
    g.circle(p[0] + 55 - wave(t, 4, 8), p[1] - 42, 9, { fill: C.heat, line: 0 });
  });
}
// PART thermostat: dial box with needle and lamp, and its wire to the compressor; settings reading 0..1, on
function thermostat(g, level, on) {
  const p = P.thermostat;
  wire(g, P.wire, { on: on ? 1 : 0 });
  part(g, "thermostat", [p[0] - 85, p[1] - 115, p[0] + 85, p[1] + 115], g => {
    g.rect(p[0], p[1], 170, 230, { fill: C.thermostat, round: 26 });
    g.circle(p[0], p[1] - 35, 66, { fill: C.window });
    g.line([[p[0] - 44, p[1] - 12], [p[0] - 54, p[1] - 45], [p[0] - 30, p[1] - 80]], { w: 12, color: C.cold, soft: true });
    g.line([[p[0] + 30, p[1] - 80], [p[0] + 54, p[1] - 45], [p[0] + 44, p[1] - 12]], { w: 12, color: C.hot, soft: true });
    const a = -2.3 + level * 4.6;
    g.line([[p[0], p[1] - 35], [p[0] + Math.sin(a) * 52, p[1] - 35 - Math.cos(a) * 52]], { w: 10, color: C.needle });
    g.circle(p[0], p[1] - 35, 10, { fill: C.ink });
    g.circle(p[0], p[1] + 72, 25, { fill: on ? C.lampOn : C.lampOff });
  });
}
// PART evaporator: the cold coil inside, with frost flakes
function evaporator(g) {
  part(g, "evaporator", boxOf(P.evaporator, 30), g => {
    tube(g, P.evaporator, C.coldGas, Z.pipe + 6, Z.pipeInner + 4);
    [[282, 442], [618, 527], [282, 612], [455, 357]].forEach(q => g.flake(q[0], q[1], Z.flake));
  });
}
// PART condenser: the black hot coil on the back, with its holding rails; state "liquefy" (liquid rises from the bottom) from a start time
function condenser(g, t, state, start) {
  part(g, "condenser", boxOf(P.condenser, 30), g => {
    [800, 880].forEach(x => g.line([[x, 370], [x, 920]], { w: 10, color: C.condenser }));
    tube(g, P.condenser, C.hotGas, Z.pipe + 10, Z.pipeInner);
    if (state === "liquefy") {
      const k = ease(t, start, start + 2.6);
      if (k > 0) g.line(P.condenser.slice(2).reverse(), { w: Z.pipeInner + 4, color: C.warmLiquid, draw: k });
      for (let i = 0; i < 9; i++) {
        const u = (t * 0.9 + rnd(i)) % 1, y = 480 + (i % 5) * 80;
        g.oval(790 + rnd(i + 20) * 100, y + u * 50, 16, 24, { fill: C.warmLiquid });
      }
    } else g.line(P.condenser.slice(8), { w: Z.pipeInner, color: C.warmLiquid });
  });
}
// PART pipes: the connecting pipes between the parts
function pipes(g) {
  tube(g, P.suction, C.coldGas, Z.pipe, Z.pipeInner);
  tube(g, P.discharge, C.hotGas, Z.pipe, Z.pipeInner);
  tube(g, P.liquid, C.warmLiquid, Z.pipe, Z.pipeInner);
  tube(g, P.feed, C.coldLiquid, Z.pipe, Z.pipeInner);
}
// PART valve: the very narrow coiled tube; state "chill" (turns cold from the outlet, frost appears) from a start time
function valve(g, t, state, start) {
  const pts = valvePoints();
  part(g, "valve", boxOf(pts, 12), g => {
    tube(g, pts, C.warmLiquid, Z.tube, Z.tubeInner);
    if (state === "chill" && t >= start) {
      const k = ease(t, start, start + 1.8);
      g.line(pts.slice().reverse(), { w: Z.tubeInner + 6, color: C.coldLiquid, draw: k });
      [0, 1, 2].forEach(i => {
        const s = pop(t, start + 0.4 + i * 0.5);
        if (s > 0) g.at({ x: P.valveEnd[0] + i * 45, y: P.valveEnd[1] - 35, s: s }, g => g.flake(0, 0, Z.flake * 0.8));
      });
    }
  });
}
// PART coolant: the drops and bubbles moving in the pipes; state of the evaporator ("spray","boil") and its start time
function coolant(g, t, state, start) {
  const run = runTime(t);
  g.at({ id: "coolant" }, g => {
    const flow = (path, gap, speed, fn) => { const L = lengthOf(path); for (let d = (run * speed) % gap; d < L; d += gap) { const q = spot(path, d); fn(q[0], q[1], d / L, Math.floor(d / gap)); } };
    flow(P.evaporator, 46, 130, (x, y, u) => {
      if (u < 0.45) { g.circle(x, y - 5, 5, { fill: C.spray, line: 0 }); g.circle(x + 12, y + 5, 4, { fill: C.coldLiquid, line: 0 }); g.circle(x - 11, y + 2, 3, { fill: C.spray, line: 0 }); }
      else g.circle(x, y, 8 + u * 5, { fill: C.window });
    });
    flow(P.suction, 60, 130, (x, y) => g.circle(x, y, Z.dot + 1, { fill: C.window }));
    flow(P.discharge, 24, 130, (x, y) => g.circle(x, y, Z.dot, { fill: C.heat, line: 0 }));
    flow(P.condenser, 34, 120, (x, y, u) => { if (u < 0.6) g.circle(x, y, Z.dot + 2 - u * 6, { fill: C.heat, line: 0 }); else g.oval(x, y, 24, 14, { fill: C.hot, line: 0 }); });
    flow(P.liquid, 26, 100, (x, y) => g.oval(x, y, 14, 18, { fill: C.hot, line: 0 }));
    flow(valvePoints(), 30, 170, (x, y) => g.circle(x, y, 5, { fill: C.window, line: 0 }));
    flow(P.feed, 28, 130, (x, y) => g.circle(x, y, Z.dot, { fill: C.coldGas, line: 0 }));
    if (state === "spray" && t >= start) {
      const q = P.evaporator[0];
      for (let i = 0; i < 26; i++) { const k = (t * 1.4 + rnd(i)) % 1; g.circle(q[0] - k * 130, q[1] + (rnd(i + 40) - 0.5) * 110 * k, 4 + rnd(i + 80) * 5, { fill: i % 2 ? C.spray : C.window, line: 0 }); }
    }
    if (state === "boil" && t >= start) {
      for (let i = 0; i < 18; i++) { const k = (t * 0.8 + rnd(i)) % 1, q = spot(P.evaporator, lengthOf(P.evaporator) * (0.35 + 0.65 * rnd(i + 7))); g.circle(q[0] + wave(t + i, 1, 5), q[1] - k * 36, 6 + k * 9, { fill: C.window }); }
    }
  });
}
// PART compressor: the main humming machine; settings on, squeezing (opens a window with a piston), mood of its face
function compressor(g, t, on, squeezing, since, mood) {
  const p = P.compressor, shake = on ? wave(t, 0.14, 3) : 0;
  part(g, "compressor", [p[0] - 215, p[1] - 108, p[0] + 215, p[1] + 105], (g, named) => {
    g.at({ x: p[0] + shake, y: p[1] }, g => {
      g.rect(-90, 92, 60, 24, { fill: C.condenser });
      g.rect(90, 92, 60, 24, { fill: C.condenser });
      g.rect(0, 5, 300, 180, { fill: C.compressor, round: 80, shade: true });
      g.oval(0, -70, 220, 56, { fill: C.compressorTop });
      g.rect(-35, -90, 36, 34, { fill: C.compressorTop });
      g.rect(148, -10, 34, 36, { fill: C.compressorTop });
      if (squeezing) {
        const k = t < since ? 0 : (1 - Math.cos((t - since) * 4.2)) / 2;
        const face = -95 + k * 125;
        g.rect(0, 12, 230, 112, { fill: C.window, round: 14 });
        g.rect((face - 112) / 2, 12, face + 112, 22, { fill: C.piston });
        g.rect(face, 12, 24, 106, { fill: C.piston, round: 6 });
        for (let i = 0; i < 18; i++) g.circle(face + 22 + rnd(i) * (108 - face - 30) + wave(t + i, 0.5, 2), -30 + rnd(i + 30) * 84, 9, { fill: tint(C.cold, C.hot, k), line: 0 });
      } else if (mood && named) g.face(0, 12, 150, { mood: mood });
    });
    if (on) [-1, 1].forEach(s => [0, 1].forEach(i => { const x = p[0] + s * (172 + i * 22) + wave(t, 0.3, 4); g.line([[x, p[1] - 45], [x + s * 14, p[1]], [x, p[1] + 45]], { w: 8, color: C.window, soft: true }); }));
  });
}
function heatArrow(g, t, a, b, k) {
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L, pts = [];
  for (let i = 0; i <= 16; i++) { const u = i / 16 * k, w = Math.sin(u * L / 14 - t * 9) * 11; pts.push([a[0] + dx * u - uy * w, a[1] + dy * u + ux * w]); }
  g.line(pts, { w: Z.heatLine, color: C.heat, soft: true });
  const e = pts[pts.length - 1];
  g.shape([[e[0] + ux * 30, e[1] + uy * 30], [e[0] - uy * 22, e[1] + ux * 22], [e[0] + uy * 22, e[1] - ux * 22]], { fill: C.heat, line: 0 });
}
// PART heat: orange wavy arrows of the named sets, and "ride" = heat carried in the pipes; each with a start time
function heatPart(g, t, list) {
  g.at({ id: "heat" }, g => {
    list.forEach(h => {
      const a = sec(h.when);
      if (t < a) return;
      if (h.set === "ride") {
        const path = P.suction.concat(P.discharge, P.condenser), L = lengthOf(path);
        for (let d = (runTime(t) * 170) % 190; d < L; d += 190) { const q = spot(path, d); g.circle(q[0], q[1], 24, { fill: C.heat }); g.line([[q[0] - 11, q[1] + 3], [q[0] - 4, q[1] - 6], [q[0] + 4, q[1] + 5], [q[0] + 11, q[1] - 3]], { w: 6, color: C.window, soft: true }); }
        return;
      }
      if (h.set === "outBack" && !running(t)) return;
      LOOK_SHEET.heatSets[h.set].forEach((s, i) => heatArrow(g, t + i * 0.3, s[0], s[1], clamp((t - a) / 0.7, 0.15, 1)));
    });
  });
}
// PART extras: crossed snowflake, ring, thermometers, pressure gauge, touching hand; settings place, size, words, levels, start time
function extra(g, t, e) {
  const a = sec(e.when), p = P[e.place];
  if (t < a) return;
  if (e.what === "noCold") {
    g.at({ x: p[0], y: p[1], s: pop(t, a) }, g => { g.circle(0, 0, 105, { fill: C.card }); g.flake(0, 0, 80); });
    g.cross(p[0], p[1], 90, ease(t, a + 0.25, a + 0.7));
  }
  if (e.what === "ring") g.ring(p[0], p[1], e.size, e.size, ease(t, a, a + 0.5));
  if (e.what === "thermos") {
    g.rect(p[0], p[1], 390, 540, { fill: C.card, round: 36 });
    [P.thermoRoom, P.thermoPipe].forEach((q, i) => {
      g.thermo(q[0], q[1], 330, mix(0.15, e.levels[i], ease(t, a, a + 1.6)));
      g.text(e.words[i], q[0], q[1] + 100, { size: Z.label, color: C.ink });
    });
  }
  if (e.what === "gauge") {
    const k = ease(t, a, a + 1.1), an = mix(1.9, -1.9, k);
    g.circle(p[0], p[1], 150, { fill: C.card });
    g.line([[p[0] - 110, p[1] + 40], [p[0] - 100, p[1] - 60], [p[0] - 30, p[1] - 115]], { w: 24, color: C.cold, soft: true });
    g.line([[p[0] + 30, p[1] - 115], [p[0] + 100, p[1] - 60], [p[0] + 110, p[1] + 40]], { w: 24, color: C.hot, soft: true });
    g.line([p, [p[0] + Math.sin(an) * 110, p[1] - Math.cos(an) * 110]], { w: 18, color: C.needle });
    g.circle(p[0], p[1], 24, { fill: C.ink });
  }
}
function hand(g, t, e) {
  const a = sec(e.when), p = P[e.place], x = mix(p[0] + 320, p[0], out(t, a - 0.5, a + 0.3));
  g.rect(x + 160, p[1] + 20, 190, 90, { fill: C.sleeve, round: 30 });
  g.rect(x + 20, p[1] + 12, 100, 130, { fill: C.skin, round: 40 });
  [-38, -8, 22, 52].forEach(dy => g.rect(x - 30, p[1] + dy, 90, 30, { fill: C.skin, round: 15 }));
}
function viewAt(t, i) {
  const row = TABLE[i], start = from(Number(row.when));
  let a = V[TABLE[Math.max(0, i - 1)].view], b = V[row.view], k = ease(t, start, start + 0.7);
  if (row.leave && t > TIMES.length - row.leave.before) { a = V[row.view]; b = V[row.leave.view]; k = ease(t, TIMES.length - row.leave.before, TIMES.length - 0.05); }
  return { focus: mix(a.focus, b.focus, k), at: mix(a.at, b.at, k), zoom: mix(a.zoom, b.zoom, k) };
}
function draw(g, t, i) {
  const row = TABLE[i], v = viewAt(t, i), on = running(t);
  cam = v;
  const leaving = row.leave && t > TIMES.length - row.leave.before;
  const screen = q => [v.at[0] + v.zoom * (q[0] - v.focus[0]), v.at[1] + v.zoom * (q[1] - v.focus[1])];
  const comp = row.compressor || { state: "run", mood: "" }, ev = row.evaporator || { state: "frost", when: row.when };
  const cd = row.condenser || { state: "", when: row.when }, va = row.valve || { state: "", when: row.when };
  const th = row.thermostat || { from: 0.4, to: 0.4, when: row.when };
  const squeezing = comp.state === "squeeze";
  g.fill([C.wallTop, C.wallBottom]);
  g.at({ x: v.at[0] - v.zoom * v.focus[0], y: v.at[1] - v.zoom * v.focus[1], s: v.zoom }, g => {
    floorPart(g);
    fridge(g);
    thermostat(g, mix(th.from, th.to, ease(t, sec(th.when), sec(th.when) + 1.2)), on);
    food(g, t, row.food || "warm");
    pipes(g);
    evaporator(g);
    condenser(g, t, cd.state, sec(cd.when));
    valve(g, t, va.state, sec(va.when));
    coolant(g, t, ev.state, sec(ev.when || row.when));
    compressor(g, t, on, squeezing, squeezing ? sec(comp.when || row.when) : 0, comp.state === "stop" && on ? "happy" : comp.mood);
    if (!leaving) {
      heatPart(g, t, row.heat || []);
      (row.extras || []).forEach(e => {
        if (e.what === "ring") extra(g, t, e);
        if (e.what === "hand") hand(g, t, e);
      });
    }
  });
  if (leaving) return;
  (row.extras || []).forEach(e => { if (e.what !== "ring" && e.what !== "hand") extra(g, t, e); });
  (row.labels || []).forEach(l => {
    const a = sec(l.when);
    if (t < a || t < from(Number(row.when)) + 0.6) return;
    const q = screen(P[l.on]), w = P[l.place];
    g.label(l.text, q, [w[0] - q[0], w[1] - q[1]], { at: a, size: Z.label });
  });
  (row.signs || []).forEach(s => {
    const a = sec(s.when), p = P[s.place];
    if (t >= a) g.at({ x: p[0], y: p[1], s: pop(t, a) }, g => g.text(s.text, 0, 0, { size: Z.sign, color: C.ink, plate: C[s.color] }));
  });
}
TABLE.forEach((row, i) => {
  const n = Number(row.when);
  scene(from(n), i === TABLE.length - 1 ? TIMES.length : to(n), (g, t) => draw(g, t, i));
});

// PART pumpArrows: plain arrows from the compressor to the two coils; settings: list of {from, to} place names, start time
Object.assign(P, { arrowPumpLeft: [468, 1100], arrowToEvaporator: [468, 692], arrowPumpRight: [610, 1112], arrowToCondenser: [786, 926] });
function pumpArrows(g, t, row) {
  const a = sec(row.start) + 0.7;
  if (t < a) return;
  const i = TABLE.findIndex(r => !r.arrows && r.when === row.when), v = viewAt(t, i);
  g.at({ x: v.at[0] - v.zoom * v.focus[0], y: v.at[1] - v.zoom * v.focus[1], s: v.zoom }, g => {
    g.at({ id: "pumpArrows" }, g => {
      row.arrows.forEach(q => g.arrow(P[q.from], P[q.to], { bend: 0, draw: ease(t, a, a + 0.8), color: C.ink, w: 16 }));
    });
  });
}
const drawWithoutArrows = draw;
draw = function (g, t, i) {
  let k = i;
  // an arrow row has no picture of its own: it shows the picture of the line being spoken
  if (TABLE[i].arrows) TABLE.forEach((r, j) => { if (!r.arrows && from(Number(r.when)) <= t) k = j; });
  drawWithoutArrows(g, t, k);
  TABLE.forEach(r => { if (r.arrows && t >= from(Number(r.when)) && t < to(Number(r.when))) pumpArrows(g, t, r); });
};
