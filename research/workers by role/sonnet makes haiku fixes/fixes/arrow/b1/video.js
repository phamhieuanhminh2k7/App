const LOOK_SHEET = {
  "colors": {
    "ink": "#2b2f3a", "hot": "#f0502e", "cold": "#2f8fe8", "heat": "#ff8a1e", "white": "#ffffff", "plate": "#fff",
    "wallTop": "#f6e7cf", "wallBottom": "#f1dcbc", "floor": "#b98a62",
    "metal": "#8b95a5", "fridgeBody": "#dfe6ee", "insideTop": "#cfeaff", "insideBottom": "#eef8ff", "shelf": "#9fb6c9",
    "bowl": "#e8604c", "bowlWarm": "#ff3b1f", "soup": "#f2a23c", "soupWarm": "#ffc04a", "pea": "#6cab4a", "corn": "#f6d36b", "steam": "#f08a5a",
    "suctionPipe": "#d5e6f5", "dischargePipe": "#f6d3c4", "liquidPipe": "#f7ddc4", "backPipe": "#cfe4fa",
    "evapEdge": "#1f62ab", "evapFill": "#bfe0ff", "evapIcy": "#5fb4ff",
    "rail": "#555b66", "condEdge": "#15161a", "condFill": "#4a4648", "condGlow": "#ff5a2a", "warmLiquid": "#ff8a45",
    "valveEdge": "#7a4a22", "valveFill": "#f1c99a", "valveIcy": "#5fc0ff",
    "evapGas": "#c8ecff", "suctionGas": "#a9dcff", "condEnd": "#ff9a55",
    "wireOn": "#f2b92c", "gaugeBack": "#e3e8ee", "lampOn": "#4ac26b", "lampOff": "#d9534a",
    "compressorBody": "#4b566b", "compressorTop": "#8591a8",
    "lensBack": "#4b566b", "cylinderCool": "#eaf5ff", "cylinderHot": "#ffd8c8", "molecule": "#8fd0ff", "piston": "#c3cad6",
    "narrowBack": "#f6e7cf", "wideTube": "#f7ddc4", "thinTube": "#f1c99a"
  },
  "letters": { "label": 52 },
  "sizes": {
    "flowSpeed": 140, "shake": 2.5, "dotGap": 56,
    "suctionPipe": 34, "dischargePipe": 34, "liquidPipe": 28, "backPipe": 24,
    "evapTube": 50, "evapFrostExtra": 12, "condTube": 48, "condGlowExtra": 12, "valveTube": 17, "valveExtra": 8,
    "evapFlake": 30, "valveFlake": 30, "condDrop": 22,
    "heatArrow": 18, "noColdFlake": 110, "noColdCross": 130,
    "squeezeLens": 340, "narrowLens": 320,
    "labelLine": 7, "labelDot": 11
  },
  "places": {
    "camera": [550, 920], "floor": [540, 1930],
    "duct": [88, 1185], "cabinet": [395, 600], "shelf": [390, 1005],
    "soup": [330, 900], "soupSwell": [330, 990], "evaporatorSwell": [385, 390], "condenserSwell": [880, 560], "valveSwell": [350, 1138],
    "thermostat": [545, 790], "compressor": [805, 1215],
    "evapFlakes": [190, 260], "evapFlakesLow": [235, 520], "valveFlakes": [190, 1045], "condDrops": [815, 860],
    "spray": [180, 290], "noCold": [390, 700],
    "squeezeLens": [400, 610], "squeezeTarget": [795, 1250], "narrowLens": [400, 610], "narrowTarget": [310, 1170],
    "card": [540, 430],
    "labelShift": [-10, 40],
    "textLow": [300, 1335], "textTopLeft": [360, 110], "textTopRight": [800, 110],
    "onCompressor": [660, 1215], "onColdCoil": [380, 290], "onHotCoil": [850, 260], "onCapillary": [320, 1120], "onCoolant": [500, 1180], "onThermostat": [545, 790], "onMotor": [700, 1200]
  },
  "pipes": {
    "evap": { "x0": 170, "x1": 600, "y": 290, "gap": 100, "rows": 3, "startLeft": true },
    "cond": { "x0": 790, "x1": 970, "y": 260, "gap": 100, "rows": 7, "startLeft": false },
    "valve": { "x": 500, "run": 300, "y": 1190, "loop": 52, "wobble": 30, "turns": 10 },
    "suction": [[600, 490], [650, 500], [650, 1090], [690, 1165]],
    "comp": [[690, 1200], [950, 1200]],
    "disch": [[950, 1200], [1030, 1180], [1030, 260], [970, 260]],
    "liq": [[790, 860], [745, 900], [745, 1075], [560, 1095], [500, 1190]],
    "back": [[200, 1190], [125, 1190], [125, 290], [170, 290]],
    "wire": [[545, 790], [545, 1035], [700, 1150]],
    "rails": { "xs": [820, 940], "top": 235, "bottom": 885 }
  },
  "dots": {
    "evap": { "r": [10, 15], "color": ["cold", "evapGas"] },
    "suction": { "r": 13, "color": "suctionGas" },
    "disch": { "r": 12, "color": "hot" },
    "cond": { "r": [15, 12], "color": ["hot", "condEnd"] },
    "liq": { "r": 10, "color": "warmLiquid" },
    "valve": { "r": 6, "color": ["warmLiquid", "cold"] },
    "back": { "r": 9, "color": "cold" }
  },
  "heatStreams": {
    "start": { "count": 3, "at": [520, 420], "step": [0, 200], "move": [320, -30], "moveStep": [0, 0] },
    "soup": { "count": 3, "at": [250, 830], "step": [90, 0], "move": [-100, -220], "moveStep": [100, 0] },
    "drink": { "count": 4, "at": [220, 700], "step": [115, 0], "move": [0, -170], "moveStep": [0, 0] },
    "back": { "count": 5, "at": [850, 300], "step": [0, 130], "move": [170, -50], "moveStep": [0, 0] },
    "inner": { "count": 3, "at": [230, 760], "step": [120, 0], "move": [0, -190], "moveStep": [0, 0] }
  }
};

// Each row is one thing that happens. "part" = which part, "do" = what it does.
// WHEN (every time value): "6" = start of narrator line 6; "6.end" = end of line 6; "6:squeezes" = the moment that word begins in line 6;
//   "start" = second zero; "end" = end of the video; [WHEN, n] = n seconds after WHEN (negative = before).
// "in": [WHEN a, WHEN b] the effect grows from nothing to full between a and b. "out": [WHEN a, WHEN b] it fades away between a and b (leave out = stays).
// "dim": [a, b] with "dimBy": 0..1 = the effect loses that share between a and b.
// "spans": [[from, to], ...] the times in which it happens. "amount": how much a part grows while it pulses (0.06 = 6 %).
// "color": a colour name from LOOK_SHEET.colors. "place"/"point"/"text": a place name from LOOK_SHEET.places. "size": a size name from LOOK_SHEET.sizes.
// do "scene": the whole picture runs from line "from" to line "to" (line numbers).
// do "stop": the machine rests from "from" to "to": coolant stands still, compressor does not shake, thermostat lamp is red.
// do "swell": the part pulses in size during "spans".
// do "warm" (food): bowl and soup turn to their warm colours, grow by "grow", steam rises higher.
// do "frost" (evaporator): icy colour, thicker tube, snowflakes. do "glow" (condenser): hot colour, thicker tube; several glow rows: the strongest counts.
// do "liquid" (condenser): drops collect at the bottom. do "jet" (valve): warm colour, thicker. do "chill" (valve): icy colour, thicker, snowflakes.
// do "spray" (coolant): cold spray in the coil from "from" to "to", popping up at "popAt".
// do "needle" (thermostat): "keys" = [[WHEN, temperature 0..1], ...]; above 0.45 it shows hot, below cold.
// do "heat": heat arrows from "from" to "to" (to = null: until the end), fading in over "fadeIn" s and out over "fadeOut" s.
//   "streams": which arrow groups: "start" (out of the fridge at the start), "soup" (up from the soup), "drink" (into the cold coil), "back" (off the black coil), "inner" (into the cold coil while cycling).
// do "noCold": a snowflake pops at "popAt", is crossed out during "cross", leaves during "out"; only before "until".
// do "zoomSqueeze": round close-up of the piston; pops at "popAt", leaves during "out", piston pushes during "press", gas turns hot during "warm".
// do "zoomNarrow": round close-up of the narrow tube; pops at "popAt", leaves during "out", liquid squirts through during "squirt".
// do "label": a "word" shown from "from" until "to", written at "text", pointing to "point".
// do "card": hot gas against the kitchen; pops at "popAt", leaves during "out"; "gasRise" and "houseRise" = when the two thermometers climb to "gasLevel" [from, to] and "houseLevel" (0..1).
const TABLE = [{"part": "video", "do": "scene", "from": 1, "to": 15}, {"part": "compressor", "do": "stop", "from": "13:stops", "to": "14:starts"}, {"part": "food", "do": "warm", "in": [["2:warm", -0.3], ["2:warm", 0.3]], "out": ["2.end", ["2.end", 0.5]], "grow": 0.16, "color": "bowlWarm"}, {"part": "food", "do": "swell", "spans": [["2", "2.end"]], "amount": 0.06}, {"part": "evaporator", "do": "frost", "in": [["4:cold", -0.2], ["4:spray", 0.3]], "out": ["6", ["6", 0.8]], "color": "evapIcy"}, {"part": "evaporator", "do": "swell", "spans": [["4", "4.end"]], "amount": 0.07}, {"part": "condenser", "do": "glow", "in": ["8", ["8:leaks", 0.4]], "dim": ["9:turns", "9.end"], "dimBy": 0.6, "out": ["10", ["10", 0.6]]}, {"part": "condenser", "do": "glow", "in": ["15", "15:warm"]}, {"part": "condenser", "do": "swell", "spans": [["8", "8.end"], ["9", "9.end"], ["15", "end"]], "amount": 0.06}, {"part": "condenser", "do": "liquid", "in": [["9:turns", -0.4], "9.end"], "out": ["10", ["10", 0.6]], "color": "warmLiquid"}, {"part": "valve", "do": "jet", "in": [["10:squirts", -0.3], ["10:squirts", 0.2]], "out": ["11", ["11", 0.5]], "color": "warmLiquid"}, {"part": "valve", "do": "chill", "in": ["11:drops", ["11:freezing", 0.3]], "out": ["12", ["12", 0.8]], "color": "valveIcy"}, {"part": "valve", "do": "swell", "spans": [["10", "10.end"], ["11", "11.end"]], "amount": 0.12}, {"part": "coolant", "do": "spray", "from": "4", "to": "6", "popAt": "4:spray", "color": "cold"}, {"part": "coolant", "do": "spray", "from": "11", "to": "12", "popAt": "11:freezing", "color": "cold"}, {"part": "thermostat", "do": "needle", "keys": [["start", 0.7], ["12", 0.7], ["13:cold", 0.2], ["14", 0.2], ["14:starts", 0.8]]}, {"part": "heat", "do": "heat", "streams": ["start"], "from": "1:heat", "to": "2", "fadeIn": 0.4, "fadeOut": 0.3, "color": "heat"}, {"part": "heat", "do": "heat", "streams": ["soup"], "from": ["2:heat", -0.5], "to": "4", "fadeIn": 0.4, "fadeOut": 0.3, "color": "heat"}, {"part": "heat", "do": "heat", "streams": ["drink"], "from": "5:drinks", "to": "6", "fadeIn": 0.4, "fadeOut": 0.3, "color": "heat"}, {"part": "heat", "do": "heat", "streams": ["back"], "from": "8:leaks", "to": "10", "fadeIn": 0.4, "fadeOut": 0.3, "color": "heat"}, {"part": "heat", "do": "heat", "streams": ["back", "inner"], "from": ["12", 0.4], "to": "13:stops", "fadeIn": 0.4, "fadeOut": 0.3, "color": "heat"}, {"part": "heat", "do": "heat", "streams": ["back", "inner"], "from": "14:starts", "to": "15", "fadeIn": 0.4, "fadeOut": 0.3, "color": "heat"}, {"part": "heat", "do": "heat", "streams": ["back"], "from": "15", "to": null, "fadeIn": 0.5, "fadeOut": 0, "color": "heat"}, {"part": "sign", "do": "noCold", "until": "2", "popAt": "1:make", "out": ["1:moves", ["1:moves", 0.3]], "cross": ["1:cold", ["1:cold", 0.4]], "place": "noCold"}, {"part": "compressor", "do": "zoomSqueeze", "popAt": ["6", 0.2], "out": [["7:hot", -0.3], "7:hot"], "press": ["6:squeezes", ["6:squeezes", 1.1]], "warm": ["7", "7:hot"], "place": "squeezeLens", "point": "squeezeTarget", "size": "squeezeLens"}, {"part": "valve", "do": "zoomNarrow", "popAt": ["10", 0.2], "out": [["11", -0.3], "11"], "squirt": [["10:squirts", -0.3], "10:squirts"], "place": "narrowLens", "point": "narrowTarget", "size": "narrowLens"}, {"part": "compressor", "do": "label", "word": "compressor", "point": "onCompressor", "text": "textLow", "from": "3:carries", "to": ["4", -0.2]}, {"part": "evaporator", "do": "label", "word": "cold coil", "point": "onColdCoil", "text": "textTopLeft", "from": ["5", 0.6], "to": ["6", -0.3]}, {"part": "condenser", "do": "label", "word": "hot coil", "point": "onHotCoil", "text": "textTopRight", "from": ["9", 0.6], "to": ["10", -0.3]}, {"part": "valve", "do": "label", "word": "capillary", "point": "onCapillary", "text": "textLow", "from": "10:squirts", "to": ["11", -0.3]}, {"part": "coolant", "do": "label", "word": "coolant", "point": "onCoolant", "text": "textLow", "from": ["12", 0.5], "to": "12:carrying"}, {"part": "thermostat", "do": "label", "word": "thermostat", "point": "onThermostat", "text": "textLow", "from": "12:carrying", "to": ["13", -0.3]}, {"part": "compressor", "do": "label", "word": "resting", "point": "onMotor", "text": "textLow", "from": ["13:stops", 0.2], "to": "14"}, {"part": "compressor", "do": "label", "word": "running", "point": "onMotor", "text": "textLow", "from": "14:starts", "to": ["15", -0.2]}, {"part": "sign", "do": "card", "popAt": "7:hot", "out": [["8", -0.4], ["8", -0.1]], "gasRise": ["7:hot", ["7:hotter", 0.6]], "gasLevel": [0.35, 0.95], "houseRise": [["7:kitchen", -0.6], "7:kitchen"], "houseLevel": 0.38, "place": "card"}, {"part": "arrow", "do": "pumpArrow", "from": "12", "to": "13:stops", "arrows": [[[870, 1100], [880, 905]], [[705, 1105], [560, 535]]], "color": "ink", "width": 18}];

const L_ = LOOK_SHEET, P = L_.places, S_ = L_.sizes, PI_ = L_.pipes;
const C = n => L_.colors[n];

function T(w) {
  if (Array.isArray(w)) return T(w[0]) + w[1];
  if (w === "start") return 0;
  if (w === "end") return TIMES.length;
  if (w.indexOf(":") >= 0) return at(w);
  if (w.slice(-4) === ".end") return line(Number(w.slice(0, -4))).e;
  return line(Number(w)).s;
}
const rowsOf = (part, act) => TABLE.filter(r => r.do === act && (!part || r.part === part));
const span = (t, pair) => ease(t, T(pair[0]), T(pair[1]));
function env(t, r) {
  let v = span(t, r.in);
  if (r.dim) v = v * (1 - r.dimBy * span(t, r.dim));
  if (r.out) v = v * (1 - span(t, r.out));
  return v;
}
const strength = (t, part, act) => rowsOf(part, act).reduce((m, r) => Math.max(m, env(t, r)), 0);
const colorOf = (part, act) => C(rowsOf(part, act)[0].color);

function serp(o) {
  const p = [];
  let left = o.startLeft;
  for (let r = 0; r < o.rows; r++) {
    const y = o.y + r * o.gap, a = left ? o.x0 : o.x1, b = left ? o.x1 : o.x0;
    p.push([a, y], [b, y]);
    if (r < o.rows - 1) {
      const side = b === o.x1 ? 1 : -1;
      for (let i = 1; i < 8; i++) {
        const an = -Math.PI / 2 + Math.PI * i / 8;
        p.push([b + side * Math.cos(an) * o.gap * 0.45, y + o.gap / 2 + Math.sin(an) * o.gap / 2]);
      }
    }
    left = !left;
  }
  return p;
}
function coilPoints(o) {
  const p = [];
  for (let i = 0; i <= 120; i++) {
    const k = i / 120, a = k * Math.PI * o.turns;
    p.push([o.x - o.run * k + o.wobble * Math.sin(a), o.y + o.loop * (Math.cos(a) - 1)]);
  }
  return p;
}
const EVAP = serp(PI_.evap), COND = serp(PI_.cond), COIL = coilPoints(PI_.valve);

const PTS = [], MARK = {}, NAMES = [];
function addSeg(name, pts) {
  MARK[name] = PTS.length;
  NAMES.push(name);
  pts.forEach(p => PTS.push(p));
}
addSeg("evap", EVAP);
addSeg("suction", PI_.suction);
addSeg("comp", PI_.comp);
addSeg("disch", PI_.disch);
addSeg("cond", COND);
addSeg("liq", PI_.liq);
addSeg("valve", COIL);
addSeg("back", PI_.back);
const CUM = [0];
for (let i = 1; i < PTS.length; i++) CUM.push(CUM[i - 1] + Math.hypot(PTS[i][0] - PTS[i - 1][0], PTS[i][1] - PTS[i - 1][1]));
const TOTAL = CUM[CUM.length - 1];

function placeOn(d) {
  let i = 1;
  while (i < PTS.length - 1 && CUM[i] < d) i++;
  const len = CUM[i] - CUM[i - 1];
  const k = len > 0 ? clamp((d - CUM[i - 1]) / len, 0, 1) : 0;
  let name = "evap";
  for (const n of NAMES) if (i - 1 >= MARK[n]) name = n;
  const n2 = NAMES[NAMES.indexOf(name) + 1];
  const a = CUM[MARK[name]], b = n2 ? CUM[MARK[n2]] : TOTAL;
  return { x: mix(PTS[i - 1][0], PTS[i][0], k), y: mix(PTS[i - 1][1], PTS[i][1], k), name, f: clamp((d - a) / (b - a || 1), 0, 1) };
}

function tube(g, pts, w, out, inn) {
  g.line(pts, { w: w, color: out });
  g.line(pts, { w: w * 0.66, color: inn });
}
function part(g, id, c, s, fn) {
  g.at({ id: id, x: c[0], y: c[1], s: s }, g => {
    g.at({ x: -c[0], y: -c[1] }, fn);
  });
}
function throb(t, a, b) {
  return t > a && t < b ? Math.abs(Math.sin((t - a) * 4.2)) : 0;
}
function swell(t, id) {
  let v = 0;
  for (const r of rowsOf(id, "swell")) v = Math.max(v, r.amount * Math.max(...r.spans.map(s => throb(t, T(s[0]), T(s[1])))));
  return v;
}

// PART background: wall and floor; settings: colours wallTop, wallBottom, floor, place floor
function drawFloor(g) {
  g.rect(P.floor[0], P.floor[1], 3400, 1200, { fill: C("floor"), line: 0 });
}
// PART fridge: cabinet cut open with shelf and side duct; settings: places cabinet, shelf, duct and their colours
function drawFridge(g) {
  const c = P.cabinet;
  g.at({ id: "fridge" }, g => {
    g.rect(P.duct[0], P.duct[1], 34, 290, { fill: C("metal") });
    g.rect(c[0], c[1], 650, 900, { fill: C("fridgeBody"), round: 40 });
    g.rect(c[0], c[1], 590, 840, { fill: [C("insideTop"), C("insideBottom")], round: 24 });
    g.rect(P.shelf[0], P.shelf[1], 520, 18, { fill: C("shelf"), round: 8 });
  });
}
// PART food: bowl of soup with steam; settings: place soup, warmth 0..1 (rows warm, swell), colours bowl, soup, pea, corn, steam
function drawFood(g, t) {
  const give = strength(t, "food", "warm"), r = rowsOf("food", "warm")[0];
  const x = P.soup[0], y = P.soup[1];
  part(g, "food", P.soupSwell, 1 + (r ? r.grow : 0) * give + swell(t, "food"), g => {
    g.shape([[x - 115, y], [x + 115, y], [x + 85, y + 75], [x + 40, y + 96], [x - 40, y + 96], [x - 85, y + 75]], { fill: tint(C("bowl"), colorOf("food", "warm"), give) });
    g.oval(x, y, 230, 56, { fill: tint(C("soup"), C("soupWarm"), give) });
    g.circle(x - 35, y - 2 + 6 * give * Math.sin(t * 9), 12, { fill: C("pea"), line: 0 });
    g.circle(x + 35, y + 5 - 6 * give * Math.sin(t * 9), 15, { fill: C("corn"), line: 0 });
    for (let i = 0; i < 3; i++) {
      const p = [];
      for (let j = 0; j < 9; j++) p.push([x - 60 + i * 60 + Math.sin(j * 0.9 - t * 5 + i) * (12 + 12 * give), y - 38 - j * (15 + 9 * give)]);
      g.line(p, { w: 9 + 7 * give, color: C("steam"), soft: true });
    }
  });
}
// PART pipes: the joining pipes; settings: point lists in LOOK pipes, widths in sizes, colours
function drawPipes(g) {
  tube(g, PI_.suction, S_.suctionPipe, C("ink"), C("suctionPipe"));
  tube(g, PI_.disch, S_.dischargePipe, C("ink"), C("dischargePipe"));
  tube(g, PI_.liq, S_.liquidPipe, C("ink"), C("liquidPipe"));
  tube(g, PI_.back, S_.backPipe, C("ink"), C("backPipe"));
}
// PART evaporator: cold coil with frost; settings: pipes evap, row frost (colour), row swell
function drawEvaporator(g, t) {
  const frost = strength(t, "evaporator", "frost");
  part(g, "evaporator", P.evaporatorSwell, 1 + swell(t, "evaporator"), g => {
    tube(g, EVAP, S_.evapTube + S_.evapFrostExtra * frost, C("evapEdge"), tint(C("evapFill"), colorOf("evaporator", "frost"), frost));
    if (frost > 0.02) {
      for (let i = 0; i < 9; i++) {
        const q = i < 5 ? P.evapFlakes : P.evapFlakesLow;
        g.flake(q[0] + (i % 5) * 98, q[1], S_.evapFlake * frost);
      }
    }
  });
}
// PART condenser: black hot coil with rails and liquid drops; settings: pipes cond and rails, rows glow, liquid, swell
function drawCondenser(g, t) {
  const glow = strength(t, "condenser", "glow"), R = PI_.rails;
  part(g, "condenser", P.condenserSwell, 1 + swell(t, "condenser"), g => {
    for (const x of R.xs) g.line([[x, R.top], [x, R.bottom]], { w: 10, color: C("rail") });
    tube(g, COND, S_.condTube + S_.condGlowExtra * glow, C("condEdge"), tint(C("condFill"), C("condGlow"), glow));
    const liq = strength(t, "condenser", "liquid");
    if (liq > 0.02) {
      for (let i = 0; i < 4; i++) g.drop(P.condDrops[0] + i * 45, P.condDrops[1] - 8 * Math.abs(Math.sin(t * 5 + i)), S_.condDrop * liq, { fill: colorOf("condenser", "liquid") });
    }
  });
}
// PART valve: very narrow coiled tube; settings: pipes valve, rows jet, chill, swell
function drawValve(g, t) {
  const jet = strength(t, "valve", "jet"), chill = strength(t, "valve", "chill");
  part(g, "valve", P.valveSwell, 1 + swell(t, "valve"), g => {
    tube(g, COIL, S_.valveTube + S_.valveExtra * Math.max(jet, chill), C("valveEdge"), tint(tint(C("valveFill"), colorOf("valve", "jet"), jet), colorOf("valve", "chill"), chill));
    if (chill > 0.02) {
      for (let i = 0; i < 4; i++) g.flake(P.valveFlakes[0] + i * 100, P.valveFlakes[1], S_.valveFlake * chill);
    }
  });
}
// PART coolant: dots and drops moving round the loop; settings: LOOK dots (radius, colour per stretch), dotGap
function drawCoolant(g, t, flow) {
  g.at({ id: "coolant" }, g => {
    const gap = S_.dotGap;
    for (let d = flow % gap; d < TOTAL; d += gap) {
      const p = placeOn(d);
      if (p.name === "comp") continue;
      const o = L_.dots[p.name];
      const r = Array.isArray(o.r) ? mix(o.r[0], o.r[1], p.f) : o.r;
      const c = Array.isArray(o.color) ? tint(C(o.color[0]), C(o.color[1]), p.f) : C(o.color);
      const liquid = p.name === "liq" || (p.name === "cond" && p.f > 0.65);
      if (liquid) g.drop(p.x, p.y, r, { fill: c });
      else g.circle(p.x, p.y, r, { fill: c });
    }
  });
}
// PART spray: freezing spray in the cold coil; settings: place spray, rows spray (times, colour)
function drawSpray(g, t) {
  const rows = rowsOf("coolant", "spray");
  let sp = false;
  for (const r of rows) if (during(t, T(r.from), T(r.to))) sp = true;
  if (!sp) return;
  const r = rows.find(q => t < T(q.to)) || rows[rows.length - 1];
  const on = pop(t, T(r.popAt));
  g.at({ a: clamp(on, 0, 1) }, g => {
    for (let i = 0; i < 34; i++) {
      const k = (t * 1.1 + rnd(i)) % 1;
      const x = P.spray[0] + k * 260, y = P.spray[1] + (rnd(i + 40) - 0.5) * 170 * k;
      if (i % 6 === 0) g.flake(x, y, 24);
      else g.circle(x, y, 6 + 8 * (1 - k), { fill: C(r.color), line: 0 });
    }
  });
}
// PART thermostat: box with gauge, dial, lamp and wire; settings: place thermostat, pipes wire, row needle, running or not
function drawThermostat(g, t, running) {
  const x = P.thermostat[0], y = P.thermostat[1];
  g.at({ id: "thermostat" }, g => {
    g.line(PI_.wire, { w: 8, color: running ? C("wireOn") : C("metal"), dash: [20, 14] });
    g.rect(x, y - 80, 130, 170, { fill: C("white"), round: 24 });
    const temp = keys(t, ...rowsOf("thermostat", "needle")[0].keys.map(k => [T(k[0]), k[1]]));
    g.rect(x - 30, y - 80, 24, 130, { fill: C("gaugeBack"), round: 10 });
    g.rect(x - 30, y - 15 - 65 * temp, 24, 130 * temp, { fill: temp > 0.45 ? C("hot") : C("cold"), round: 8, line: 0 });
    g.circle(x + 30, y - 110, 24, { fill: C("metal") });
    g.line([[x + 30, y - 110], [x + 30 + 20 * Math.cos(temp * 4 + 2), y - 110 + 20 * Math.sin(temp * 4 + 2)]], { w: 6, color: C("ink") });
    g.circle(x + 30, y - 40, 15, { fill: running ? C("lampOn") : C("lampOff") });
  });
}
// PART compressor: humming machine; settings: place compressor, running (shakes) or resting (pause bars), colours
function drawCompressor(g, t, running) {
  const x = P.compressor[0], y = P.compressor[1];
  const shake = running ? Math.sin(t * 38) * S_.shake : 0;
  g.at({ id: "compressor", x: shake }, g => {
    g.rect(x - 85, y + 100, 60, 30, { fill: C("ink"), round: 8 });
    g.rect(x + 85, y + 100, 60, 30, { fill: C("ink"), round: 8 });
    g.rect(x, y, 350, 200, { fill: C("compressorBody"), round: 85 });
    g.oval(x - 45, y - 70, 150, 30, { fill: C("compressorTop"), line: 0 });
    if (!running) for (let i = 0; i < 2; i++) g.rect(x - 20 + i * 50, y, 26, 90, { fill: C("white"), round: 8 });
  });
}
// PART heat: moving orange arrows; settings: LOOK heatStreams, rows heat (times, groups, colour)
function drawHeat(g, t) {
  const rows = rowsOf("heat", "heat");
  g.at({ id: "heat" }, g => {
    for (const name in L_.heatStreams) {
      const h = L_.heatStreams[name];
      let a = 0, color = C("heat");
      for (const r of rows) {
        if (r.streams.indexOf(name) < 0) continue;
        const s = T(r.from);
        let v = ease(t, s, s + r.fadeIn);
        if (r.to !== null) {
          const e = T(r.to);
          v = v * (1 - ease(t, e - r.fadeOut, e));
        }
        if (v > a) { a = v; color = C(r.color); }
      }
      if (a <= 0.01) continue;
      for (let i = 0; i < h.count; i++) {
        const x = h.at[0] + i * h.step[0], y = h.at[1] + i * h.step[1];
        const dx = h.move[0] + i * h.moveStep[0], dy = h.move[1] + i * h.moveStep[1];
        const k = (t * 0.7 + i * 0.37) % 1;
        g.at({ x: x + dx * k, y: y + dy * k, a: a * (0.35 + 0.65 * Math.sin(Math.PI * k)) }, g => {
          g.arrow([0, 0], [dx * 0.55, dy * 0.55], { bend: 22, color: color, w: S_.heatArrow });
        });
      }
    }
  });
}
// PART noCold: crossed-out snowflake; settings: row noCold (times, place)
function drawNoCold(g, t) {
  for (const r of rowsOf(null, "noCold")) {
    if (t >= T(r.until)) continue;
    const k = pop(t, T(r.popAt)) * (1 - span(t, r.out));
    if (k > 0.01) {
      g.at({ x: P[r.place][0], y: P[r.place][1], s: k }, g => {
        g.flake(0, 0, S_.noColdFlake);
        g.cross(0, 0, S_.noColdCross, span(t, r.cross));
      });
    }
  }
}
// PART zoomSqueeze: close-up of piston squeezing gas; settings: row zoomSqueeze (times, place, target, size)
function drawZoomSqueeze(g, t) {
  for (const r of rowsOf(null, "zoomSqueeze")) {
    const z = pop(t, T(r.popAt)) * (1 - span(t, r.out));
    if (z <= 0.01) continue;
    g.lens(P[r.place][0], P[r.place][1], S_[r.size] * z, g => {
      g.rect(0, 0, 800, 800, { fill: C("lensBack"), line: 0 });
      const sq = span(t, r.press);
      const hotK = span(t, r.warm);
      const face = mix(-180, 60, sq);
      g.rect(0, 0, 500, 300, { fill: tint(C("cylinderCool"), C("cylinderHot"), hotK), round: 24 });
      for (let i = 0; i < 16; i++) {
        const x = mix(face + 55, 220, rnd(i)) + Math.sin(t * (6 + sq * 14) + i) * (4 + sq * 4);
        const y = -115 + rnd(i + 20) * 230 + Math.cos(t * (7 + sq * 14) + i * 2) * (4 + sq * 4);
        g.circle(x, y, 22, { fill: tint(C("molecule"), C("hot"), Math.max(hotK, sq * 0.4)) });
      }
      g.rect((-340 + face) / 2, 0, face + 340, 56, { fill: C("metal") });
      g.rect(face, 0, 52, 288, { fill: C("piston"), round: 8 });
    }, { to: P[r.point] });
  }
}
// PART zoomNarrow: close-up of liquid squirting through the narrow tube; settings: row zoomNarrow (times, place, target, size)
function drawZoomNarrow(g, t) {
  for (const r of rowsOf(null, "zoomNarrow")) {
    const z = pop(t, T(r.popAt)) * (1 - span(t, r.out));
    if (z <= 0.01) continue;
    g.lens(P[r.place][0], P[r.place][1], S_[r.size] * z, g => {
      g.rect(0, 0, 800, 800, { fill: C("narrowBack"), line: 0 });
      g.rect(-250, 0, 280, 220, { fill: C("wideTube") });
      g.rect(140, 0, 500, 70, { fill: C("thinTube") });
      const go = span(t, r.squirt);
      for (let i = 0; i < 12; i++) {
        const k = (t * 0.6 + i / 12) % 1;
        if (k < 0.5) g.drop(mix(-320, -110, k * 2), (rnd(i) - 0.5) * 150 * (1 - k * 2), 26, { fill: C("warmLiquid") });
        else if (go > 0.5) g.circle(mix(-110, 320, (k - 0.5) * 2), 0, 19, { fill: C("warmLiquid") });
      }
    }, { to: P[r.point] });
  }
}
// PART label: a word with a pointer line; settings: rows label (word, point, text place, times), letter size
function drawLabels(g, t) {
  for (const r of rowsOf(null, "label")) {
    if (t < T(r.from) || t >= T(r.to)) continue;
    const p = P[r.point], x = P[r.text][0], y = P[r.text][1];
    const q = [p[0] + P.labelShift[0], p[1] + P.labelShift[1]];
    g.line([[x, y], q], { w: S_.labelLine, color: C("ink") });
    g.circle(q[0], q[1], S_.labelDot, { fill: C("ink") });
    g.text(r.word, x, y, { size: L_.letters.label, color: C("ink"), plate: C("plate") });
  }
}
// PART card: gas molecule and house with two thermometers; settings: row card (times, levels, place)
function drawCard(g, t) {
  for (const r of rowsOf(null, "card")) {
    const card = pop(t, T(r.popAt)) * (1 - span(t, r.out));
    if (card <= 0.01) continue;
    g.at({ x: P[r.place][0], y: P[r.place][1], s: card }, g => {
      g.rect(0, 0, 700, 530, { fill: C("white"), round: 40 });
      molecule(g, -150, -190, 48);
      thing(g, "house", 150, -140, 110);
      g.thermo(-150, 170, 290, mix(r.gasLevel[0], r.gasLevel[1], span(t, r.gasRise)));
      g.thermo(150, 170, 290, r.houseLevel * span(t, r.houseRise));
    });
  }
}

function draw(g, t) {
  const stops = rowsOf("compressor", "stop");
  const running = stops.every(r => t < T(r.from) || t >= T(r.to));
  const speeds = [[0, S_.flowSpeed]];
  for (const r of stops) speeds.push([T(r.from), 0], [T(r.to), S_.flowSpeed]);
  const flow = gone(t, ...speeds);

  g.fill([C("wallTop"), C("wallBottom")]);
  g.cam({ x: P.camera[0], y: P.camera[1], zoom: 1 }, g => {
    drawFloor(g);
    drawFridge(g);
    drawFood(g, t);
    drawPipes(g);
    drawEvaporator(g, t);
    drawCondenser(g, t);
    drawValve(g, t);
    drawCoolant(g, t, flow);
    drawSpray(g, t);
    drawThermostat(g, t, running);
    drawCompressor(g, t, running);
    drawHeat(g, t);
    drawNoCold(g, t);
  });
  drawZoomSqueeze(g, t);
  drawZoomNarrow(g, t);
  drawLabels(g, t);
  drawCard(g, t);
}

for (const r of rowsOf(null, "scene")) scene(from(r.from), to(r.to), (g, t) => draw(g, t));

// PART pumpArrow: arrows from the compressor to both coils; settings: row pumpArrow (times, start and end points, colour, width)
const drawBeforePumpArrow = draw;
draw = function (g, t) {
  drawBeforePumpArrow(g, t);
  g.cam({ x: P.camera[0], y: P.camera[1], zoom: 1 }, g => {
    for (const r of rowsOf(null, "pumpArrow")) {
      const a = T(r.from), b = T(r.to);
      if (t < a || t >= b) continue;
      const k = ease(t, a, a + 0.6);
      g.at({ id: "pumpArrow", a: 1 - ease(t, b - 0.3, b) }, g => {
        for (const q of r.arrows) g.arrow(q[0], q[1], { bend: 0, draw: k, color: C(r.color), w: r.width });
      });
    }
  });
};
