const LOOK_SHEET = {
  "colors": {
    "wallTop": "#f6ecd9", "wallBottom": "#e9d9bb", "floor": "#b98a5e", "floorLine": "#8f6640",
    "shell": "#f4f7f9", "shellDark": "#8d99a6", "airCold": "#cfeaff", "airWarm": "#ffe6c7", "shelf": "#8fa9bd",
    "cold": "#1f7fe0", "coldLight": "#8fd0ff", "coldInner": "#eaf7ff",
    "hot": "#e8452a", "warm": "#f57c3a", "hotInner": "#ffd9cc", "heat": "#ff8a1f",
    "coilBlack": "#22252b", "coilInner": "#62302a",
    "metal": "#4a515c", "metalLight": "#aab4c0", "piston": "#d9dee5",
    "bowl": "#ffffff", "bowlStripe": "#e8604c", "soup": "#f0a030", "veg": "#5cab4a",
    "ink": "#27303a", "white": "#ffffff", "plate": "#ffffff", "skin": "#f2c09a", "sleeve": "#4a78b8",
    "on": "#2fa35a", "off": "#c0392b"
  },
  "sizes": {
    "pipe": 38, "pipeInner": 24, "thinPipe": 20, "thinInner": 10, "dot": 10, "dotGap": 48, "flowSpeed": 170,
    "labelText": 60, "tempText": 64, "cameraLead": 0.3, "cameraSettle": 0.5, "fillTime": 2.4, "levelTime": 1.5,
    "soup": 1, "thermostat": 1, "compressor": 1, "inset": 250, "gauge": 160, "flake": 150, "hand": 1
  },
  "places": {
    "viewWide": [540, 960, 1],
    "viewSoup": [390, 930, 1.65],
    "viewCoil": [400, 540, 1.5],
    "viewCompressor": [630, 1265, 2.2],
    "viewHotGas": [650, 1060, 1.35],
    "viewBack": [800, 720, 1.5],
    "viewValve": [300, 1350, 2.2],
    "viewControl": [550, 1020, 1.25],
    "viewTouch": [700, 760, 1.2],
    "soup": [390, 870],
    "thermostat": [590, 650],
    "compressor": [630, 1215],
    "flakeIcon": [390, 680],
    "insetLow": [540, 1105],
    "insetLeft": [280, 930],
    "card": [540, 490],
    "gauge": [780, 500],
    "hand": [975, 850],
    "onCoil": [330, 290],
    "onBack": [800, 550],
    "onValve": [310, 1300],
    "onCompressor": [500, 1215],
    "onThermostat": [530, 650],
    "textCoil": [540, 340],
    "textBack": [270, 600],
    "textValve": [540, 450],
    "textWideCompressor": [240, 1160],
    "textWideThermostat": [300, 640],
    "textSwitch": [220, 1150]
  }
};

// Each row says: from this moment on, this part does this. A row stays until the next row with the same "part".
// when : "start", "end", "6" (line 6 begins), "6:end" (line 6 ends), "6:squeezes" (that word in line 6). Keep rows in time order.
// part : camera, fridge, food, thermostat, evaporator, compressor, condenser, valve, coolant, heat, inset, card, icon, hand, label.
// do   : camera: look. fridge: show. food: steam. thermostat: sense. evaporator: idle | frost. compressor: hum | squeeze | off.
//        condenser: idle | hot. valve: idle | spray. coolant: hidden | fill (pipes fill up, then flow) | run | stop.
//        heat: show. inset (big round close-up): spray | boil | condense | hide. card: thermos | gauge | hide.
//        icon: noFlake (crossed-out snowflake) | hide. hand: touch | hide. label: show | hide.
// state: fridge: "cold" or "warm" air. thermostat: {"level": 0..1 (inside temperature), "on": true|false}.
//        heat: list of any of "bigout" (big arrow out), "soup" (soup to air), "air" (air into cold coil), "condenser" (back coil to room), "carry" (heat riding in the pipes).
//        label: the name of the place in LOOK_SHEET.places that the label points at.
// size : 1 is normal (scales that part; for coolant it is the flow speed).
// color: a name from LOOK_SHEET.colors.
// place: a name from LOOK_SHEET.places (camera: a view; label: where the word stands).
// text : label: 1 to 3 words. card thermos: [hot reading, room reading].
// Keep compressor "off" and coolant "stop" at the same moment, and also the restart.
const TABLE = [{"when": "start", "part": "camera", "do": "look", "place": "viewWide"}, {"when": "start", "part": "fridge", "do": "show", "state": "cold", "color": "shell"}, {"when": "start", "part": "food", "do": "steam", "size": 1, "color": "soup", "place": "soup"}, {"when": "start", "part": "thermostat", "do": "sense", "state": {"level": 0.45, "on": true}, "size": 1, "color": "white", "place": "thermostat"}, {"when": "start", "part": "evaporator", "do": "idle", "color": "cold"}, {"when": "start", "part": "compressor", "do": "hum", "size": 1, "color": "metal", "place": "compressor"}, {"when": "start", "part": "condenser", "do": "idle", "color": "coilBlack"}, {"when": "start", "part": "valve", "do": "idle", "color": "warm"}, {"when": "start", "part": "coolant", "do": "hidden", "size": 1}, {"when": "start", "part": "heat", "do": "show", "state": [], "color": "heat"}, {"when": "1:make", "part": "icon", "do": "noFlake", "size": 1, "color": "cold", "place": "flakeIcon"}, {"when": "1:moves", "part": "icon", "do": "hide"}, {"when": "1:moves", "part": "heat", "do": "show", "state": ["bigout"], "color": "heat"}, {"when": "2", "part": "camera", "do": "look", "place": "viewSoup"}, {"when": "2", "part": "heat", "do": "show", "state": [], "color": "heat"}, {"when": "2:gives", "part": "heat", "do": "show", "state": ["soup"], "color": "heat"}, {"when": "3", "part": "camera", "do": "look", "place": "viewWide"}, {"when": "3:coolant", "part": "coolant", "do": "fill", "size": 1}, {"when": "3:carries", "part": "heat", "do": "show", "state": ["soup", "carry"], "color": "heat"}, {"when": "4", "part": "camera", "do": "look", "place": "viewCoil"}, {"when": "4", "part": "heat", "do": "show", "state": [], "color": "heat"}, {"when": "4:coil", "part": "label", "do": "show", "state": "onCoil", "place": "textCoil", "color": "cold", "text": "evaporator"}, {"when": "4:freezing", "part": "evaporator", "do": "frost", "color": "cold"}, {"when": "4:freezing", "part": "inset", "do": "spray", "size": 1, "color": "cold", "place": "insetLow"}, {"when": "5:drinks", "part": "inset", "do": "boil", "size": 1, "color": "cold", "place": "insetLow"}, {"when": "5:drinks", "part": "heat", "do": "show", "state": ["air"], "color": "heat"}, {"when": "6", "part": "label", "do": "hide"}, {"when": "6", "part": "inset", "do": "hide"}, {"when": "6", "part": "heat", "do": "show", "state": [], "color": "heat"}, {"when": "6", "part": "camera", "do": "look", "place": "viewCompressor"}, {"when": "6:squeezes", "part": "compressor", "do": "squeeze", "size": 1, "color": "metal", "place": "compressor"}, {"when": "7", "part": "camera", "do": "look", "place": "viewHotGas"}, {"when": "7:hot", "part": "card", "do": "thermos", "color": "hot", "place": "card", "text": ["60 °C", "20 °C"]}, {"when": "8", "part": "card", "do": "hide"}, {"when": "8", "part": "camera", "do": "look", "place": "viewBack"}, {"when": "8", "part": "condenser", "do": "hot", "color": "coilBlack"}, {"when": "8:black", "part": "label", "do": "show", "state": "onBack", "place": "textBack", "color": "hot", "text": "condenser"}, {"when": "8:heat", "part": "heat", "do": "show", "state": ["condenser"], "color": "heat"}, {"when": "9", "part": "label", "do": "hide"}, {"when": "9", "part": "inset", "do": "condense", "size": 0.92, "color": "hot", "place": "insetLeft"}, {"when": "10", "part": "inset", "do": "hide"}, {"when": "10", "part": "heat", "do": "show", "state": [], "color": "heat"}, {"when": "10", "part": "camera", "do": "look", "place": "viewValve"}, {"when": "10:narrow", "part": "label", "do": "show", "state": "onValve", "place": "textValve", "color": "ink", "text": "valve"}, {"when": "11", "part": "label", "do": "hide"}, {"when": "11", "part": "card", "do": "gauge", "color": "cold", "place": "gauge"}, {"when": "11:drops", "part": "valve", "do": "spray", "color": "warm"}, {"when": "12", "part": "card", "do": "hide"}, {"when": "12", "part": "camera", "do": "look", "place": "viewWide"}, {"when": "12", "part": "coolant", "do": "run", "size": 1.7}, {"when": "12", "part": "heat", "do": "show", "state": ["air", "carry", "condenser"], "color": "heat"}, {"when": "12", "part": "label", "do": "show", "state": "onCompressor", "place": "textWideCompressor", "color": "ink", "text": "compressor"}, {"when": "12:carrying", "part": "label", "do": "show", "state": "onThermostat", "place": "textWideThermostat", "color": "ink", "text": "thermostat"}, {"when": "13", "part": "label", "do": "hide"}, {"when": "13", "part": "camera", "do": "look", "place": "viewControl"}, {"when": "13", "part": "thermostat", "do": "sense", "state": {"level": 0.15, "on": true}, "size": 1.25, "color": "white", "place": "thermostat"}, {"when": "13", "part": "coolant", "do": "run", "size": 1}, {"when": "13", "part": "heat", "do": "show", "state": ["condenser"], "color": "heat"}, {"when": "13:stops", "part": "thermostat", "do": "sense", "state": {"level": 0.15, "on": false}, "size": 1.25, "color": "white", "place": "thermostat"}, {"when": "13:stops", "part": "compressor", "do": "off", "size": 1, "color": "metal", "place": "compressor"}, {"when": "13:stops", "part": "coolant", "do": "stop", "size": 1}, {"when": "13:stops", "part": "heat", "do": "show", "state": [], "color": "heat"}, {"when": "13:stops", "part": "condenser", "do": "idle", "color": "coilBlack"}, {"when": "13:stops", "part": "label", "do": "show", "state": "onCompressor", "place": "textSwitch", "color": "off", "text": "OFF"}, {"when": "14", "part": "label", "do": "hide"}, {"when": "14:warms", "part": "thermostat", "do": "sense", "state": {"level": 0.85, "on": false}, "size": 1.25, "color": "white", "place": "thermostat"}, {"when": "14:warms", "part": "fridge", "do": "show", "state": "warm", "color": "shell"}, {"when": "14:starts", "part": "thermostat", "do": "sense", "state": {"level": 0.85, "on": true}, "size": 1.25, "color": "white", "place": "thermostat"}, {"when": "14:starts", "part": "compressor", "do": "squeeze", "size": 1, "color": "metal", "place": "compressor"}, {"when": "14:starts", "part": "coolant", "do": "run", "size": 1}, {"when": "14:starts", "part": "condenser", "do": "hot", "color": "coilBlack"}, {"when": "14:starts", "part": "label", "do": "show", "state": "onCompressor", "place": "textSwitch", "color": "on", "text": "ON"}, {"when": "15", "part": "label", "do": "hide"}, {"when": "15", "part": "camera", "do": "look", "place": "viewTouch"}, {"when": "15", "part": "fridge", "do": "show", "state": "cold", "color": "shell"}, {"when": "15", "part": "thermostat", "do": "sense", "state": {"level": 0.45, "on": true}, "size": 1, "color": "white", "place": "thermostat"}, {"when": "15", "part": "heat", "do": "show", "state": ["condenser"], "color": "heat"}, {"when": "15:back", "part": "hand", "do": "touch", "size": 1, "color": "skin", "place": "hand"}, {"when": "15:end", "part": "hand", "do": "hide"}, {"when": "15:end", "part": "heat", "do": "show", "state": [], "color": "heat"}, {"when": "15:end", "part": "camera", "do": "look", "place": "viewWide"}, {"when": "12", "part": "pumparrow", "do": "show"}, {"when": "13", "part": "pumparrow", "do": "hide"}];

const C = LOOK_SHEET.colors, Z = LOOK_SHEET.sizes, P = LOOK_SHEET.places;
const PATHS = {
  evaporator: [[130, 290], [630, 290], [630, 345], [160, 345], [160, 400], [630, 400], [630, 450], [690, 450]],
  suction: [[690, 450], [710, 450], [710, 1065], [560, 1065], [560, 1120]],
  discharge: [[720, 1120], [760, 1115], [760, 310], [800, 310]],
  condenser: [[800, 310], [945, 310], [945, 390], [800, 390], [800, 470], [945, 470], [945, 550], [800, 550], [800, 630], [945, 630], [945, 710], [800, 710], [800, 790], [945, 790], [945, 870], [800, 870], [800, 950], [945, 950]],
  liquid: [[945, 950], [945, 1355], [430, 1355]],
  valve: [[430, 1355], [395, 1355], [385, 1285], [350, 1345], [320, 1265], [280, 1335], [250, 1260], [200, 1270]],
  riser: [[200, 1270], [70, 1270], [70, 290], [130, 290]]
};
const ORDER = ["evaporator", "suction", "discharge", "condenser", "liquid", "valve", "riser"];
const HEAT_BOXES = { bigout: [300, 140, 1050, 790], soup: [145, 540, 560, 840], air: [190, 470, 530, 700], condenser: [945, 270, 1070, 990], carry: [105, 265, 970, 1115] };
const clip01 = v => Math.max(0, Math.min(1, v));
const lerp = (a, b, k) => a + (b - a) * k;
const lengthOf = p => { let s = 0; for (let i = 1; i < p.length; i++) s += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return s; };
const pointOn = (p, d) => {
  for (let i = 1; i < p.length; i++) {
    const l = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    if (d <= l || i === p.length - 1) { const k = l ? clip01(d / l) : 0; return [lerp(p[i - 1][0], p[i][0], k), lerp(p[i - 1][1], p[i][1], k)]; }
    d -= l;
  }
  return p[0];
};

// PART pipe: a tube along points; settings: casing colour, inner colour, widths.
function tube(g, pts, casing, inner, w, wi) {
  g.line(pts, { w: w, color: casing });
  g.line(pts, { w: wi, color: inner });
}
// PART wavy arrow: moving heat from one point to another; settings: ends, colour, width, phase.
function waveArrow(g, a, b, color, w, t, k) {
  if (k <= 0.02) return;
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L;
  const pts = [];
  for (let i = 0; i <= 14; i++) {
    const f = i / 14 * k, s = Math.sin(f * 14 - t * 9) * w * 0.8 * (1 - i / 14);
    pts.push([a[0] + dx * f - uy * s, a[1] + dy * f + ux * s]);
  }
  g.line(pts, { w: w, color: color, soft: true });
  const e = pts[pts.length - 1], h = w * 1.9;
  g.shape([[e[0] + ux * h, e[1] + uy * h], [e[0] - uy * h * 0.8, e[1] + ux * h * 0.8], [e[0] + uy * h * 0.8, e[1] - ux * h * 0.8]], { fill: color, line: 0 });
}
// PART fridge: the cabinet cut open with shelf and machine base; settings: shell colour, warmth of the air 0..1.
function drawFridge(g, color, warm) {
  g.rect(390, 620, 680, 900, { fill: color, round: 36 });
  g.rect(390, 620, 600, 820, { fill: warm > 0.5 ? C.airWarm : C.airCold, round: 20 });
  g.rect(390, 960, 590, 20, { fill: C.shelf, round: 8 });
  g.rect(390, 1210, 680, 270, { fill: C.shellDark, round: 22 });
}
// PART food: a warm bowl of soup with steam; settings: place, size, soup colour.
function drawFood(g, place, size, color, t) {
  g.at({ x: place[0], y: place[1], s: size }, g => {
    g.shape([[-150, -10], [150, -10], [110, 58], [60, 80], [-60, 80], [-110, 58]], { fill: C.bowl, soft: true });
    g.line([[-128, 26], [128, 26]], { w: 16, color: C.bowlStripe });
    g.oval(0, -12, 300, 62, { fill: C.bowl });
    g.oval(0, -12, 262, 46, { fill: color });
    g.circle(-50, -14, 13, { fill: C.veg, line: 0 });
    g.circle(35, -6, 11, { fill: C.bowlStripe, line: 0 });
    g.circle(75, -18, 9, { fill: C.veg, line: 0 });
    for (let i = -1; i <= 1; i++) {
      const pts = [];
      for (let j = 0; j < 7; j++) pts.push([i * 70 + Math.sin(j * 1.3 - t * 4 + i) * 16, -45 - j * 22]);
      g.line(pts, { w: 10, color: C.white, soft: true });
    }
  });
}
// PART thermostat: a control box with temperature bar, switch lamp and wire to the compressor; settings: place, size, colour, level 0..1, on.
function drawThermostat(g, place, size, color, level, on) {
  g.line([[place[0], place[1] + 90], [place[0], 1010], [610, 1040], [610, 1115]], { w: 9, color: on ? C.on : C.metal });
  g.at({ x: place[0], y: place[1], s: size }, g => {
    g.rect(0, 0, 120, 180, { fill: color, round: 22 });
    g.rect(-24, -12, 30, 122, { fill: C.coldInner, round: 14 });
    const h = 14 + 100 * level;
    g.rect(-24, 45 - h / 2, 18, h, { fill: level > 0.5 ? C.hot : C.cold, round: 8, line: 0 });
    g.circle(28, -42, 20, { fill: on ? C.on : C.off });
    g.line([[28, 46], [on ? 28 : 48, on ? 4 : 14]], { w: 10, color: C.ink });
    g.circle(28, 48, 12, { fill: C.metal });
  });
}
// PART evaporator: the cold coil inside; settings: colour, frost on or off.
function drawEvaporator(g, color, frost, t) {
  tube(g, PATHS.evaporator, color, C.coldInner, Z.pipe, Z.pipeInner);
  if (frost) for (let i = 0; i < 9; i++) g.flake(165 + i * 55, i % 2 ? 250 : 490, 14 + 4 * Math.sin(t * 3 + i));
}
// PART compressor: the humming machine with a cut window where a piston squeezes gas; settings: place, size, colour, state hum|squeeze|off, start time.
function drawCompressor(g, place, size, color, mode, since, t) {
  const on = mode !== "off";
  const s = t - since;
  let q = 0.15;
  if (mode === "hum") q = 0.3 + 0.25 * Math.sin(t * 6);
  if (mode === "squeeze") q = s < 1 ? ease(t, since, since + 1) : 0.5 + 0.5 * Math.cos((s - 1) * 5.5);
  const shake = on ? Math.sin(t * 55) * 2 : 0;
  g.at({ x: place[0] + shake, y: place[1], s: size }, g => {
    g.rect(-95, 100, 60, 24, { fill: C.ink, round: 8 });
    g.rect(95, 100, 60, 24, { fill: C.ink, round: 8 });
    g.rect(0, -5, 300, 205, { fill: color, round: 90 });
    g.rect(0, 0, 228, 122, { fill: C.metalLight, round: 16 });
    const face = -75 + 120 * q;
    g.rect((face + 100) / 2, 0, 100 - face, 96, { fill: q > 0.6 ? C.hotInner : C.coldInner, round: 4 });
    for (let i = 0; i < 18; i++) {
      const x = face + 9 + rnd(i) * (82 - face) + (on ? Math.sin(t * 9 + i) * 3 : 0);
      g.circle(x, -38 + rnd(i + 40) * 76, 7, { fill: q > 0.6 ? C.hot : C.coldLight, line: 0 });
    }
    g.line([[-108, 0], [face - 16, 0]], { w: 20, color: C.ink });
    g.rect(face - 10, 0, 22, 100, { fill: C.piston, round: 5 });
  });
  if (on) for (let i = 0; i < 2; i++) {
    const r = 18 + i * 20 + (t * 30) % 14, x = place[0] - 150 * size;
    g.line([[x - r * 0.5, place[1] - 100 - r], [x - r, place[1] - 100], [x - r * 0.5, place[1] - 100 + r]], { w: 7, color: C.white, soft: true });
  }
}
// PART condenser: the black coil on the back; settings: casing colour, hot or idle.
function drawCondenser(g, color, hot) {
  for (const x of [835, 910]) g.line([[x, 290], [x, 975]], { w: 9, color: C.shellDark });
  tube(g, PATHS.condenser, color, hot ? C.coilInner : C.metal, Z.pipe + 4, Z.pipeInner);
}
// PART valve: the very narrow tube; settings: colour, spraying or idle, squirting (slugs of liquid push through while the coolant flows).
function drawValve(g, color, spraying, flowing, t) {
  tube(g, PATHS.valve, color, C.hotInner, Z.thinPipe, Z.thinInner);
  if (flowing) {
    const L = lengthOf(PATHS.valve);
    for (let i = 0; i < 4; i++) {
      const d = (i * L / 4 + t * 240) % L, p = pointOn(PATHS.valve, d);
      g.circle(p[0], p[1], 15, { fill: color });
      g.circle(p[0], p[1], 7, { fill: C.hotInner, line: 0 });
    }
  }
  if (spraying) for (let i = 0; i < 22; i++) {
    const f = (t * 1.6 + rnd(i)) % 1;
    g.circle(200 - f * 110, 1268 + (rnd(i + 7) - 0.5) * 100 * f, 7 - 3 * f, { fill: C.cold, line: 0 });
  }
}
// PART coolant: what flows in all the pipes (blue spray, pale gas, red hot gas, warm liquid); settings: distance flowed, how much is filled 0..1, which spots are in view.
function drawCoolant(g, dist, filled, seen, t) {
  const lens = ORDER.map(n => lengthOf(PATHS[n]));
  const total = lens.reduce((a, b) => a + b, 0);
  const n = Math.floor(total / Z.dotGap);
  for (let i = 0; i < n; i++) {
    let d = (i * total / n + dist) % total;
    if (d > total * filled) continue;
    let j = 0;
    while (j < lens.length - 1 && d > lens[j]) { d -= lens[j]; j++; }
    const name = ORDER[j], f = d / lens[j], p = pointOn(PATHS[name], d), r = Z.dot;
    if (!seen(p)) continue;
    if (name === "evaporator") {
      if (f < 0.5) g.circle(p[0], p[1], r, { fill: C.cold, line: 0 });
      else { g.circle(p[0], p[1], r + 1, { fill: C.coldLight, line: 0 }); g.circle(p[0] - 3, p[1] - 3, 4, { fill: C.white, line: 0 }); }
    } else if (name === "suction") g.circle(p[0], p[1], r - 1, { fill: C.coldLight, line: 0 });
    else if (name === "discharge") g.circle(p[0], p[1], r + 1, { fill: C.hot, line: 0 });
    else if (name === "condenser") g.circle(p[0], p[1], f < 0.55 ? r + 1 : r - 1, { fill: f < 0.55 ? C.hot : C.warm, line: 0 });
    else if (name === "liquid") g.circle(p[0], p[1], r, { fill: C.warm, line: 0 });
    else if (name === "valve") g.circle(p[0], p[1], 5, { fill: C.warm, line: 0 });
    else { g.circle(p[0] - 5, p[1] + Math.sin(t * 8 + i) * 4, 6, { fill: C.cold, line: 0 }); g.circle(p[0] + 6, p[1] + 13, 5, { fill: C.cold, line: 0 }); }
  }
}
// PART heat: orange waves and arrows showing heat moving; settings: list of flows, colour, growth 0..1.
function drawHeat(g, list, color, k, t) {
  if (list.includes("bigout")) waveArrow(g, [330, 760], [1010, 180], color, 34, t, k);
  if (list.includes("soup")) {
    waveArrow(g, [280, 820], [170, 640], color, 17, t, k);
    waveArrow(g, [390, 790], [390, 570], color, 17, t, k);
    waveArrow(g, [500, 820], [530, 720], color, 17, t, k);
  }
  if (list.includes("air")) for (const x of [220, 370, 500]) waveArrow(g, [x, 680], [x, 500], color, 17, t, k);
  if (list.includes("condenser")) for (let i = 0; i < 5; i++) {
    const y = 360 + i * 140;
    waveArrow(g, [970, y], [1050, y - 45], color, 17, t + i, k);
  }
  if (list.includes("carry")) {
    const road = PATHS.evaporator.concat(PATHS.suction, PATHS.discharge, PATHS.condenser);
    const L = lengthOf(road);
    for (let i = 0; i < 9; i++) {
      const p = pointOn(road, (i * L / 9 + t * 260) % L);
      g.circle(p[0], p[1], 22 * k, { fill: color });
      g.circle(p[0], p[1], 9 * k, { fill: C.white, line: 0 });
    }
  }
}
// PART inset: a big round close-up of the coolant in a pipe: spray, boil (takes heat, turns to gas) or condense (gives heat, turns to liquid); settings: place, radius, mode, colour.
function drawInset(g, place, R, mode, color, t) {
  g.at({ id: "coolant", x: place[0], y: place[1], s: R / 250 }, g => {
    g.circle(0, 0, 250, { fill: C.white });
    g.inside(c => c.arc(0, 0, 244, 0, 7), g => {
      const casing = mode === "condense" ? C.coilBlack : color;
      g.rect(0, 0, 560, 220, { fill: casing, line: 0 });
      g.rect(0, 0, 560, 176, { fill: mode === "condense" ? C.hotInner : C.coldInner, line: 0 });
      if (mode === "spray") {
        g.rect(-200, -55, 180, 100, { fill: casing, line: 0 });
        g.rect(-200, 55, 180, 100, { fill: casing, line: 0 });
        g.rect(-200, 0, 180, 18, { fill: C.warm, line: 0 });
        for (let i = 0; i < 60; i++) {
          const f = (t * 0.9 + rnd(i)) % 1;
          g.circle(-110 + f * 360, (rnd(i + 100) - 0.5) * 160 * Math.min(1, f * 2.2), 9 + rnd(i + 3) * 5, { fill: C.cold, line: 0 });
        }
        for (let i = 0; i < 6; i++) g.flake(-180 + i * 75, i % 2 ? -160 : 160, 28);
      } else {
        const boil = mode === "boil";
        for (let i = 0; i < 26; i++) {
          const f = (t * 0.28 + i / 26) % 1;
          const x = -250 + f * 500, y = (rnd(i + 20) - 0.5) * 125;
          if (boil) {
            if (f < 0.45) g.circle(x, y, 17, { fill: C.cold, line: 0 });
            else { g.circle(x, y, 17 + (f - 0.45) * 30, { fill: C.coldLight }); g.circle(x - 6, y - 6, 6, { fill: C.white, line: 0 }); }
          } else if (f < 0.5) g.circle(x, y, 30 - f * 24, { fill: C.hot });
          else g.circle(x, lerp(y, 52, clip01((f - 0.5) * 3)), 18, { fill: C.warm, line: 0 });
        }
        if (!boil) g.rect(150, 68, 260, 40, { fill: C.warm, round: 18, line: 0 });
        for (const x of [-100, 20, 130]) {
          if (boil) {
            waveArrow(g, [x, -220], [x, -95], C.heat, 20, t, 1);
            waveArrow(g, [x, 220], [x, 95], C.heat, 20, t, 1);
          } else {
            waveArrow(g, [x, -95], [x, -195], C.heat, 20, t, 1);
            waveArrow(g, [x, 95], [x, 195], C.heat, 20, t, 1);
          }
        }
      }
    });
    g.circle(0, 0, 250, { fill: null });
  });
}
// PART card: two thermometers (squeezed gas against the room) with readings; settings: place, colour, readings, rise 0..1.
function drawThermos(g, place, color, texts, k) {
  g.at({ x: place[0], y: place[1] }, g => {
    g.rect(0, 0, 760, 560, { fill: C.plate, round: 40 });
    [[-180, 0.95, color], [180, 0.35, C.metalLight]].forEach((a, i) => {
      const h = 290 * a[1] * k;
      g.rect(a[0], -60, 70, 320, { fill: C.coldInner, round: 34 });
      g.rect(a[0], 100 - h / 2, 40, h + 4, { fill: a[2], round: 18, line: 0 });
      g.circle(a[0], 112, 52, { fill: a[2] });
      g.text(texts[i], a[0], 215, { size: Z.tempText, color: C.ink });
    });
    for (let i = 0; i < 3; i++) g.circle(-300 + (i % 2) * 22, -50 + i * 45, 15, { fill: C.hot });
    thing(g, "house", 305, 100, 120, {});
  });
}
// PART gauge: a pressure dial whose needle falls; settings: place, radius, needle colour, fall 0..1.
function drawGauge(g, place, r, color, k) {
  g.circle(place[0], place[1], r, { fill: C.plate });
  for (let i = 0; i <= 8; i++) {
    const a = Math.PI * (0.8 + 1.4 * i / 8), c = i > 5 ? C.hot : i < 3 ? C.cold : C.metalLight;
    g.line([[place[0] + Math.cos(a) * r * 0.66, place[1] + Math.sin(a) * r * 0.66], [place[0] + Math.cos(a) * r * 0.86, place[1] + Math.sin(a) * r * 0.86]], { w: 18, color: c });
  }
  const a = Math.PI * (0.8 + 1.4 * lerp(0.9, 0.1, k));
  g.line([place, [place[0] + Math.cos(a) * r * 0.7, place[1] + Math.sin(a) * r * 0.7]], { w: 16, color: color });
  g.circle(place[0], place[1], 22, { fill: C.ink });
  g.arrow([place[0], place[1] + 45], [place[0], place[1] + 135], { color: color, w: 18, draw: k });
}
// PART icon: a crossed-out snowflake (the fridge does not make cold); settings: place, size, colour.
function drawNoFlake(g, place, r, color, k, t) {
  g.circle(place[0], place[1], r * 1.2 * k, { fill: C.plate });
  for (let i = 0; i < 6; i++) {
    const a = i * Math.PI / 3, c = Math.cos(a), s = Math.sin(a), q = r * 0.8 * k;
    g.line([place, [place[0] + c * q, place[1] + s * q]], { w: 20, color: color });
    g.line([[place[0] + c * q * 0.6 - s * q * 0.2, place[1] + s * q * 0.6 + c * q * 0.2], [place[0] + c * q * 0.8, place[1] + s * q * 0.8], [place[0] + c * q * 0.6 + s * q * 0.2, place[1] + s * q * 0.6 - c * q * 0.2]], { w: 14, color: color });
  }
  g.cross(place[0], place[1], r * 0.9, k);
}
// PART hand: a hand coming to feel the warm back; settings: place, size, skin colour, arrival 0..1.
function drawHand(g, place, size, color, k) {
  g.at({ x: place[0] + (1 - k) * 300, y: place[1], s: size }, g => {
    g.line([[60, 20], [260, 80]], { w: 110, color: C.sleeve });
    g.oval(20, 8, 120, 150, { fill: color });
    for (let i = 0; i < 4; i++) g.line([[10, -45 + i * 34], [-80 + Math.abs(i - 1) * 10, -55 + i * 34]], { w: 32, color: color });
    g.line([[35, 60], [-25, 100]], { w: 36, color: color });
  });
}
// PART label: a short word on a plate with a pointer to the thing; settings: text, word place, target on screen, colour.
function drawLabel(g, text, place, target, color, k) {
  g.line([place, target], { w: 7, color: color, draw: k });
  g.circle(target[0], target[1], 13 * k, { fill: color });
  g.at({ x: place[0], y: place[1], s: k }, g => {
    g.text(text, 0, 0, { size: Z.labelText, color: color, plate: C.plate });
  });
}

// PLAYER
const whenOf = w => {
  if (w === "start") return 0;
  if (w === "end") return TIMES.length;
  if (w.indexOf(":") < 0) return line(Number(w)).s;
  const parts = w.split(":");
  return parts[1] === "end" ? line(Number(parts[0])).e : at(w);
};
const picture = (g, t) => {
  const rows = TABLE.map(r => Object.assign({ t: whenOf(r.when) }, r));
  const all = part => rows.filter(r => r.part === part);
  const now = part => {
    const list = all(part).filter(r => r.t <= t);
    return list[list.length - 1] || null;
  };
  const views = all("camera");
  let cam = P[views[0].place].slice();
  for (const r of views.slice(1)) {
    const k = ease(t, r.t - Z.cameraLead, r.t + Z.cameraSettle), v = P[r.place];
    cam = cam.map((c, i) => lerp(c, v[i], k));
  }
  const onScreen = p => [540 + (p[0] - cam[0]) * cam[2], 960 + (p[1] - cam[1]) * cam[2]];
  const spotSeen = p => {
    const q = onScreen(p);
    return q[0] > 30 && q[0] < 1050 && q[1] > 30 && q[1] < 1360;
  };
  // a part carries its name only while it is well in view; cut-off scenery stays unnamed
  const inView = box => {
    const a = onScreen([box[0], box[1]]), b = onScreen([box[2], box[3]]);
    const w = Math.max(0, Math.min(1080, b[0]) - Math.max(0, a[0]));
    const h = Math.max(0, Math.min(1920, b[1]) - Math.max(0, a[1]));
    return w * h >= 0.75 * (b[0] - a[0]) * (b[1] - a[1]) && b[1] < 1382;
  };
  const named = (g, id, box, draw) => g.at(inView(box) ? { id: id } : {}, draw);

  let dist = 0;
  const flows = all("coolant");
  flows.forEach((r, i) => {
    const end = Math.min(t, i + 1 < flows.length ? flows[i + 1].t : t);
    if (end > r.t && (r.do === "run" || r.do === "fill")) dist += (end - r.t) * Z.flowSpeed * r.size;
  });
  const fillRow = flows.find(r => r.do === "fill");
  const filled = fillRow ? clip01((t - fillRow.t) / Z.fillTime) : 1;

  let level = 0;
  all("thermostat").forEach((r, i) => {
    if (i === 0) level = r.state.level;
    else level = lerp(level, r.state.level, ease(t, r.t, r.t + Z.levelTime));
  });

  const fr = now("fridge"), fo = now("food"), th = now("thermostat"), ev = now("evaporator");
  const cp = now("compressor"), cd = now("condenser"), va = now("valve"), co = now("coolant"), he = now("heat");
  const fp = P[fo.place], fs = Z.soup * fo.size;
  const tp = P[th.place], ts = Z.thermostat * th.size;
  const mp = P[cp.place], ms = Z.compressor * cp.size;
  const squirting = (co.do === "run" || co.do === "fill") && filled >= 1;

  g.fill([C.wallTop, C.wallBottom]);
  g.at({ x: 540 - cam[0] * cam[2], y: 960 - cam[1] * cam[2], s: cam[2] }, g => {
    g.at({ id: "fridge" }, g => drawFridge(g, C[fr.color], fr.state === "warm" ? 1 : 0));
    tube(g, PATHS.suction, C.cold, C.coldInner, Z.pipe, Z.pipeInner);
    tube(g, PATHS.discharge, C.hot, C.hotInner, Z.pipe, Z.pipeInner);
    tube(g, PATHS.liquid, C.warm, C.hotInner, Z.pipe, Z.pipeInner);
    tube(g, PATHS.riser, C.cold, C.coldInner, Z.pipe, Z.pipeInner);
    named(g, "evaporator", [110, 230, 710, 510], g => drawEvaporator(g, C[ev.color], ev.do === "frost", t));
    named(g, "condenser", [778, 285, 968, 980], g => drawCondenser(g, C[cd.color], cd.do === "hot"));
    named(g, "valve", [90, 1215, 440, 1370], g => drawValve(g, C[va.color], va.do === "spray", squirting, t));
    named(g, "food", [fp[0] - 155 * fs, fp[1] - 190 * fs, fp[0] + 155 * fs, fp[1] + 85 * fs], g => drawFood(g, fp, fs, C[fo.color], t));
    named(g, "thermostat", [tp[0] - 65 * ts, tp[1] - 95 * ts, Math.max(615, tp[0] + 65 * ts), 1120], g => drawThermostat(g, tp, ts, C[th.color], level, th.state.on));
    if (co.do !== "hidden") g.at({ id: "coolant" }, g => drawCoolant(g, dist, filled, spotSeen, t));
    named(g, "compressor", [mp[0] - 215 * ms, mp[1] - 160 * ms, mp[0] + 155 * ms, mp[1] + 118 * ms], g => drawCompressor(g, mp, ms, C[cp.color], cp.do, cp.t, t));
    if (he.state.length) {
      const boxes = he.state.map(n => HEAT_BOXES[n]);
      const box = [Math.min(...boxes.map(b => b[0])), Math.min(...boxes.map(b => b[1])), Math.max(...boxes.map(b => b[2])), Math.max(...boxes.map(b => b[3]))];
      named(g, "heat", box, g => drawHeat(g, he.state, C[he.color], ease(t, he.t, he.t + 0.8), t));
    }
  });
  g.rect(540, 1650, 1180, 544, { fill: C.floor, line: 0 });
  g.line([[-20, 1380], [1100, 1380]], { w: 10, color: C.floorLine });

  const ic = now("icon");
  if (ic && ic.do === "noFlake") drawNoFlake(g, P[ic.place], Z.flake * ic.size, C[ic.color], clip01(pop(t, ic.t)), t);
  const ins = now("inset");
  if (ins && ins.do !== "hide") {
    const k = ease(t, ins.t - 0.1, ins.t + 0.25);
    const first = all("inset").filter(r => r.t <= ins.t);
    const before = first[first.length - 2];
    const grow = before && before.do !== "hide" ? 1 : k;
    if (grow > 0.02) drawInset(g, P[ins.place], Z.inset * ins.size * grow, ins.do, C[ins.color], t);
  }
  const ca = now("card");
  if (ca && ca.do === "thermos") drawThermos(g, P[ca.place], C[ca.color], ca.text, ease(t, ca.t, ca.t + 1));
  if (ca && ca.do === "gauge") {
    const fall = all("valve").find(r => r.do === "spray");
    drawGauge(g, P[ca.place], Z.gauge, C[ca.color], fall ? ease(t, fall.t, fall.t + 1) : 0);
  }
  const ha = now("hand");
  if (ha && ha.do === "touch") drawHand(g, P[ha.place], Z.hand * ha.size, C[ha.color], ease(t, ha.t, ha.t + 0.8));
  const la = now("label");
  if (la && la.do === "show") drawLabel(g, la.text, P[la.place], onScreen(P[la.state]), C[la.color], clip01(pop(t, la.t)));
};
scene(0, TIMES.length, picture);

// PART pumparrow: two arrows from the compressor (the pump) to the two coils, drawn from the "pumparrow" table rows.
const baseCompressor = drawCompressor;
drawCompressor = function (g, place, size, color, mode, since, t) {
  baseCompressor(g, place, size, color, mode, since, t);
  const list = TABLE.filter(r => r.part === "pumparrow" && whenOf(r.when) <= t);
  const r = list[list.length - 1];
  if (!r || r.do !== "show") return;
  const k = ease(t, whenOf(r.when) + 0.3, whenOf(r.when) + 1.1);
  if (k <= 0.02) return;
  g.at({ id: "pumparrow" }, g => {
    g.arrow([662, 1100], [674, 484], { color: C.ink, w: 14, draw: k });
    g.arrow([722, 1105], [852, 988], { bend: 30, color: C.ink, w: 14, draw: k });
  });
};
