const LOOK_SHEET = {
  "colour": {
    "wall": "#f3e6d2", "counter": "#c99a6b", "casing": "#8d99a6", "inside": "#eef1f4", "pipe": "#59636e", "pipeEmpty": "#d5dbe1",
    "cold": "#2f8fe0", "hot": "#f0582b", "coffee": "#6b3a1c", "crema": "#c98a48", "grounds": "#8a5530", "oil": "#f2b53a",
    "heat": "#ff8a1f", "steel": "#c3ccd5", "pumpBody": "#46b59a", "copper": "#d9833b", "glass": "#ffffff", "coilOff": "#77706a",
    "dark": "#2b2b33", "white": "#ffffff", "red": "#d93a32", "green": "#3aa856", "smoke": "#6d6666"
  },
  "size": { "label": 56, "pipeOuter": 46, "pipeInner": 30, "dot": 9, "pumpR": 150, "tankW": 270, "tankH": 540, "boilerW": 320, "boilerH": 330, "thermoW": 170, "thermoH": 108, "basketW": 260, "basketH": 120, "cupW": 230, "cupH": 220 },
  "box": {
    "tank": [-147, -296, 147, 270], "pump": [-150, -150, 150, 150], "boiler": [-165, -165, 165, 165], "thermostat": [-85, -55, 165, 280],
    "basket": [-148, -126, 175, 98], "cup": [-115, -300, 170, 0], "heat": [-180, 100, 140, 265]
  },
  "place": {
    "machine": [540, 792], "tank": [230, 610], "pump": [500, 1080], "boiler": [710, 560], "thermostat": [755, 320], "basket": [800, 915], "cup": [800, 1310],
    "pipeCold": [[230, 870], [230, 1080], [365, 1080]],
    "pipeUp": [[500, 940], [500, 600], [560, 600]],
    "pipeHot": [[860, 650], [960, 650], [960, 775], [800, 775], [800, 835]],
    "wire": [[840, 320], [920, 320], [920, 600], [860, 600]],
    "viewAll": [540, 960, 1], "viewTank": [340, 930, 1.35], "viewPump": [400, 940, 1.4], "viewFeed": [600, 890, 1.2], "viewBoiler": [700, 625, 1.9],
    "viewThermo": [720, 590, 1.65], "viewHot": [720, 565, 1.5], "viewPipe": [790, 765, 1.6], "viewBasket": [800, 880, 1.9], "viewPuck": [800, 910, 2.8], "viewCup": [800, 1110, 1.9],
    "topMiddle": [540, 165], "rightHigh": [800, 340], "overPump": [720, 800], "leftHigh": [260, 420], "overSensor": [540, 300], "leftMid": [280, 1290], "topRight": [790, 420], "underTimer": [180, 790],
    "burnt": [260, 350], "timer": [180, 610]
  }
};

// Each row is ONE CHANGE to one part. A part keeps its values until a later row for the same part changes them. Keep the rows of one part in time order.
// "when": "0" = the very start; "6" = start of narrator line 6; "6:off" = the moment the word "off" is said in line 6.
// "part": camera, machine, tank, pump, boiler, thermostat, basket, cup, water, heat, burnt, timer, label.
// "secs": how long the change takes (default 0.6). "place": a name from LOOK_SHEET.place. "size": 1 = normal (pipes do not move or grow with a part). "colour": a name from LOOK_SHEET.colour.
// camera: "place" = a view name (viewAll, viewTank, viewPump, viewFeed, viewBoiler, viewThermo, viewHot, viewPipe, viewBasket, viewPuck, viewCup).
// machine: "hum" 0..1 shaking and sound arcs. colour = casing.
// tank: "level" 0..1 water height. colour = its water.
// pump: "run" 0 still, 1 working. "force" 0..1 big push arrows. colour = pump case.
// boiler: "fill" 0..1 water inside. "warm" 0 water cold (blue), 1 hot (orange-red). "glow" 0..1 coil glow. colour = metal.
// thermostat: "on" 1 switch closed, 0 open. "temp" 0..1 needle (above 0.9 is too hot).
// water (in the pipes): "reach" 0 empty, 1 tank to pump, 2 up to boiler, 3 up to basket (fractions allowed). "move" 0 quiet, 1 flowing.
// heat: "k" 0..1 orange heat waves at the boiler.
// basket: "spray" 0..1 hot water from above. "soak" 0..1 how far water has fought down through the coffee. "extract" 0..1 flavour and oil drops pulled out.
// cup: "level" 0..1 coffee in the cup. "drip" 0..1 coffee falling.
// burnt (picture of a burnt cup) and timer (clock): "show" 0 hidden, 1 shown. timer also "turn" 0..1 (0.5 = half a minute).
// label: "text" 1 to 3 words, "place", "colour" (text colour), "until" = a "when" at which it goes away.
const TABLE = [{"when": "0", "part": "camera", "place": "viewAll"}, {"when": "0", "part": "machine", "place": "machine", "size": 1, "colour": "casing", "hum": 0.4}, {"when": "0", "part": "tank", "place": "tank", "size": 1, "colour": "cold", "level": 0.8}, {"when": "0", "part": "pump", "place": "pump", "size": 1, "colour": "pumpBody", "run": 1, "force": 0}, {"when": "0", "part": "boiler", "place": "boiler", "size": 1, "colour": "steel", "fill": 1, "warm": 1, "glow": 1}, {"when": "0", "part": "thermostat", "place": "thermostat", "size": 1, "colour": "white", "on": 1, "temp": 0.75}, {"when": "0", "part": "water", "reach": 3, "move": 1}, {"when": "0", "part": "heat", "colour": "heat", "k": 1}, {"when": "0", "part": "basket", "place": "basket", "size": 1, "colour": "grounds", "spray": 1, "soak": 1, "extract": 0.6}, {"when": "0", "part": "cup", "place": "cup", "size": 1, "colour": "coffee", "level": 0.12, "drip": 1}, {"when": "0", "part": "burnt", "place": "burnt", "size": 1, "show": 0}, {"when": "0", "part": "timer", "place": "timer", "size": 1, "show": 0, "turn": 0}, {"when": "1", "part": "cup", "level": 0.35, "secs": 4}, {"when": "1:pushes", "part": "pump", "force": 1, "secs": 0.4}, {"when": "1:pushes", "part": "machine", "hum": 1, "secs": 0.3}, {"when": "2", "part": "camera", "place": "viewTank", "secs": 0.9}, {"when": "2", "part": "pump", "run": 0, "force": 0}, {"when": "2", "part": "machine", "hum": 0}, {"when": "2", "part": "water", "reach": 0, "move": 0, "secs": 0.3}, {"when": "2", "part": "boiler", "fill": 0, "warm": 0, "glow": 0}, {"when": "2", "part": "heat", "k": 0}, {"when": "2", "part": "thermostat", "on": 0, "temp": 0.1}, {"when": "2", "part": "basket", "spray": 0, "soak": 0, "extract": 0}, {"when": "2", "part": "cup", "level": 0, "drip": 0}, {"when": "2", "part": "label", "text": "reservoir", "place": "rightHigh", "colour": "cold", "until": "3"}, {"when": "3", "part": "camera", "place": "viewPump", "secs": 0.8}, {"when": "3", "part": "pump", "run": 1}, {"when": "3:pulls", "part": "water", "reach": 1, "move": 1, "secs": 0.8}, {"when": "3:pulls", "part": "tank", "level": 0.7, "secs": 8}, {"when": "3:squeezes", "part": "water", "reach": 1.6, "secs": 0.9}, {"when": "3:squeezes", "part": "pump", "force": 1, "secs": 0.3}, {"when": "3:squeezes", "part": "label", "text": "high pressure", "place": "overPump", "colour": "dark", "until": "4"}, {"when": "4", "part": "camera", "place": "viewFeed", "secs": 0.8}, {"when": "4", "part": "pump", "force": 0}, {"when": "4:shoves", "part": "water", "reach": 2, "secs": 0.8}, {"when": "4:boiler", "part": "boiler", "fill": 1, "secs": 2}, {"when": "5", "part": "camera", "place": "viewBoiler", "secs": 0.8}, {"when": "5", "part": "thermostat", "on": 1}, {"when": "5:glows", "part": "boiler", "glow": 1, "secs": 0.6}, {"when": "5:glows", "part": "heat", "k": 1}, {"when": "5:water", "part": "boiler", "warm": 1, "secs": 1.8}, {"when": "5:water", "part": "thermostat", "temp": 0.78, "secs": 2}, {"when": "5:boiling", "part": "label", "text": "93 °C", "place": "leftHigh", "colour": "red", "until": "6"}, {"when": "6", "part": "camera", "place": "viewThermo", "secs": 0.8}, {"when": "6:thermostat", "part": "label", "text": "tiny sensor", "place": "overSensor", "colour": "dark", "until": "7"}, {"when": "6:off", "part": "thermostat", "on": 0, "temp": 0.65, "secs": 0.3}, {"when": "6:off", "part": "boiler", "glow": 0.05, "secs": 0.3}, {"when": "6:off", "part": "heat", "k": 0.1, "secs": 0.3}, {"when": "6:on", "part": "thermostat", "on": 1, "temp": 0.76, "secs": 0.3}, {"when": "6:on", "part": "boiler", "glow": 1, "secs": 0.3}, {"when": "6:on", "part": "heat", "k": 1, "secs": 0.3}, {"when": "7", "part": "camera", "place": "viewHot"}, {"when": "7", "part": "thermostat", "temp": 1, "secs": 1}, {"when": "7:coffee", "part": "burnt", "show": 1, "secs": 0.4}, {"when": "7:burnt", "part": "thermostat", "on": 0, "secs": 0.3}, {"when": "7:burnt", "part": "boiler", "glow": 0.15}, {"when": "7:burnt", "part": "heat", "k": 0.2}, {"when": "8", "part": "burnt", "show": 0, "secs": 0.3}, {"when": "8", "part": "camera", "place": "viewPipe", "secs": 0.8}, {"when": "8", "part": "thermostat", "on": 1, "temp": 0.76}, {"when": "8", "part": "boiler", "glow": 0.8}, {"when": "8", "part": "heat", "k": 0.7}, {"when": "8:leaves", "part": "water", "reach": 3, "secs": 2.8}, {"when": "9", "part": "camera", "place": "viewBasket", "secs": 0.8}, {"when": "9:hits", "part": "basket", "spray": 1, "secs": 0.3}, {"when": "9:hits", "part": "basket", "soak": 0.2, "secs": 2}, {"when": "9:basket", "part": "label", "text": "metal filter", "place": "leftMid", "colour": "dark", "until": "10"}, {"when": "10", "part": "camera", "place": "viewPuck", "secs": 0.8}, {"when": "10:water", "part": "basket", "soak": 0.85, "secs": 2.8}, {"when": "10:fight", "part": "pump", "force": 1}, {"when": "10:fight", "part": "label", "text": "9 bar", "place": "topRight", "colour": "red", "until": "11"}, {"when": "11", "part": "basket", "soak": 1, "secs": 1}, {"when": "11:pulls", "part": "basket", "extract": 1, "secs": 1}, {"when": "11:flavour", "part": "label", "text": "aroma", "place": "leftHigh", "colour": "coffee", "until": "12"}, {"when": "12", "part": "camera", "place": "viewCup", "secs": 0.9}, {"when": "12", "part": "pump", "force": 0}, {"when": "12:drips", "part": "cup", "drip": 1, "secs": 0.4}, {"when": "12:falls", "part": "cup", "level": 0.4, "secs": 2}, {"when": "13", "part": "timer", "show": 1, "secs": 0.4}, {"when": "13", "part": "timer", "turn": 0.5, "secs": 2.3}, {"when": "13", "part": "cup", "level": 0.92, "secs": 2.3}, {"when": "13:half", "part": "label", "text": "30 s", "place": "underTimer", "colour": "dark", "until": "14"}, {"when": "14", "part": "timer", "show": 0, "secs": 0.3}, {"when": "14", "part": "camera", "place": "viewAll", "secs": 0.9}, {"when": "14:stops", "part": "pump", "run": 0}, {"when": "14:stops", "part": "cup", "drip": 0}, {"when": "14:stops", "part": "basket", "spray": 0, "extract": 0}, {"when": "14:stops", "part": "water", "move": 0}, {"when": "14:stops", "part": "label", "text": "motor off", "place": "topMiddle", "colour": "dark", "until": "15"}, {"when": "15", "part": "cup", "level": 0.04, "secs": 0.4}, {"when": "15", "part": "pump", "run": 1}, {"when": "15", "part": "water", "move": 1}, {"when": "15", "part": "basket", "spray": 1, "extract": 0.6}, {"when": "15", "part": "cup", "drip": 1}, {"when": "15:machine", "part": "cup", "level": 0.12, "secs": 2.5}, {"when": "15:hums", "part": "machine", "hum": 1, "secs": 0.3}, {"when": "15:hums", "part": "label", "text": "bzzz", "place": "topMiddle", "colour": "red", "until": "end"}, {"when": "15:pours", "part": "machine", "hum": 0.4, "secs": 1}, {"when": "4:shoves", "part": "arrow", "from": [615, 950], "to": [685, 690], "bend": 60, "colour": "red", "secs": 0.6, "until": "5"}];

// PART machine: cut-open casing, drip tray, empty pipes; settings colour, hum, size, place
// PART water: flow in the pipes (blue cold, orange-red hot); settings reach, move
// PART tank: water tank at the back; settings level, colour, size, place
// PART pump: cut-open piston pump with magnet coil; settings run, force, colour, size, place
// PART boiler: metal pot with heating coil; settings fill, warm, glow, colour, size, place
// PART thermostat: heat dial, switch and wire to the coil; settings on, temp, colour, size, place
// PART basket: brew head and basket of packed coffee; settings spray, soak, extract, colour, size, place
// PART cup: glass cup and falling coffee; settings level, drip, colour, size, place
// PART heat: orange waves; settings k, colour
// PART burnt: burnt cup in a round picture; settings show, size, place
// PART timer: round clock; settings show, turn, size, place
// PART label: short word on a plate; settings text, place, colour, until
const C = LOOK_SHEET.colour, S = LOOK_SHEET.size, P = LOOK_SHEET.place;
const c01 = v => Math.max(0, Math.min(1, v));

function pathPart(g, pts, k, w, color) {
  if (k <= 0.01) return;
  const q = [];
  for (let i = 0; i <= 30; i++) q.push(along(pts, k * i / 30));
  g.line(q, { w, color });
}

function drawMachine(g, v) {
  g.rect(0, 0, 980, 1110, { fill: C[v.colour], round: 70 });
  g.rect(0, -5, 920, 1040, { fill: C.inside, round: 45 });
  g.rect(0, 532, 940, 34, { fill: C.pipe, round: 12 });
  g.rect(-360, 575, 130, 45, { fill: C.dark, round: 14 });
  g.rect(360, 575, 130, 45, { fill: C.dark, round: 14 });
}

function drawPipes(g) {
  [P.pipeCold, P.pipeUp, P.pipeHot].forEach(p => {
    g.line(p, { w: S.pipeOuter, color: C.pipe });
    g.line(p, { w: S.pipeInner, color: C.pipeEmpty });
  });
}

function drawWater(g, v, t) {
  [[P.pipeCold, C.cold, 0], [P.pipeUp, C.cold, 1], [P.pipeHot, C.hot, 2]].forEach(([pts, col, n]) => {
    const k = c01(v.reach - n);
    pathPart(g, pts, k, S.pipeInner, col);
    if (v.move > 0.05) for (let i = 0; i < 7; i++) {
      const f = (i / 7 + t * 0.55) % 1;
      if (f < k) { const p = along(pts, f); g.circle(p[0], p[1], S.dot * v.move, { fill: C.white, line: 0 }); }
    }
  });
}

function drawTank(g, v, t) {
  const w = S.tankW, h = S.tankH;
  g.rect(0, 0, w, h, { fill: C.glass, round: 34 });
  const top = h / 2 - 12 - (h - 40) * v.level;
  const surf = [];
  for (let i = 0; i <= 8; i++) surf.push([-w / 2 + 12 + (w - 24) * i / 8, top + Math.sin(t * 2.5 + i) * 6]);
  g.shape(surf.concat([[w / 2 - 12, h / 2 - 12], [-w / 2 + 12, h / 2 - 12]]), { fill: C[v.colour], line: 0 });
  for (let i = 0; i < 6; i++) {
    const f = (rnd(i) + t * 0.12) % 1;
    g.circle(-90 + rnd(i + 9) * 180, h / 2 - 30 - f * (h / 2 - 40 - top), 8 + rnd(i + 3) * 8, { fill: C.white, line: 0 });
  }
  g.rect(0, -h / 2 - 8, w + 24, 36, { fill: C.pipe, round: 14 });
  g.line([[-w / 2 + 28, -h / 2 + 40], [-w / 2 + 28, 0]], { w: 14, color: C.white });
}

function drawPump(g, v, t) {
  const r = S.pumpR, x = Math.sin(t * 17) * 32 * v.run;
  g.circle(0, 0, r, { fill: C[v.colour] });
  g.circle(0, 0, r - 24, { fill: C.inside });
  [-78, 78].forEach(y => {
    g.rect(0, y, 170, 52, { fill: C.copper, round: 16 });
    for (let i = -3; i <= 3; i++) g.line([[i * 22, y - 24], [i * 22 + 8, y + 24]], { w: 6, color: C.dark });
  });
  g.rect(0, 0, 236, 86, { fill: C.cold, round: 18 });
  g.rect(x, 0, 80, 80, { fill: C.steel, round: 14 });
  const z = [];
  for (let i = 0; i <= 8; i++) z.push([-115 + i * (x + 75) / 8, i % 2 ? 26 : -26]);
  g.line(z, { w: 9, color: C.dark });
  g.arrow([x - 25, 0], [x + 38, 0], { w: 12, color: C.white });
  if (v.force > 0.05) {
    const b = 1 + 0.12 * Math.sin(t * 10);
    g.arrow([0, -r - 5], [0, -r - 5 - 110 * v.force * b], { w: 36, color: C.cold });
    g.arrow([-r - 90 * v.force * b, -45], [-r - 5, -45], { w: 26, color: C.cold });
  }
  if (v.run > 0.5) [-1, 1].forEach(d => g.line([[d * (r + 18), 40], [d * (r + 36 + Math.sin(t * 20) * 7), 75], [d * (r + 18), 112]], { w: 9, color: C.dark, soft: true }));
}

function drawBoiler(g, v, t) {
  const w = S.boilerW, h = S.boilerH;
  g.rect(0, 0, w, h, { fill: C[v.colour], round: 80 });
  g.rect(0, 0, w - 44, h - 44, { fill: C.inside, round: 58 });
  if (v.fill > 0.02) {
    const fh = (h - 60) * v.fill;
    g.rect(0, h / 2 - 30 - fh / 2, w - 60, fh, { fill: tint(C.cold, C.hot, v.warm), round: Math.min(44, fh / 2), line: 0 });
  }
  const coil = [[-w / 2 - 5, 40]];
  for (let i = 0; i <= 8; i++) coil.push([-100 + i * 25, i % 2 ? 110 : 30]);
  coil.push([w / 2 + 5, 40]);
  if (v.glow > 0.3) g.line(coil, { w: 42, color: C.heat, soft: true });
  g.line(coil, { w: 22, color: tint(C.coilOff, C.red, v.glow), soft: true });
  if (v.glow > 0.3) g.line(coil, { w: 7, color: C.oil, soft: true });
  if (v.fill > 0.5 && v.warm > 0.5) for (let i = 0; i < 10; i++) {
    const f = (rnd(i + 20) + t * 0.6) % 1;
    g.circle(-110 + rnd(i + 30) * 220, 90 - f * 200, 6 + 9 * rnd(i), { fill: C.white, line: 0 });
  }
}

function drawThermostat(g, v, t) {
  const w = S.thermoW, h = S.thermoH;
  g.rect(0, 0, w, h, { fill: C[v.colour], round: 24 });
  g.circle(-36, 8, 38, { fill: C.inside });
  const a = Math.PI * (1 + v.temp);
  g.line([[-64, -7], [-52, -20]], { w: 9, color: C.green });
  g.line([[-20, -20], [-8, -7]], { w: 9, color: C.red });
  g.line([[-36, 8], [-36 + Math.cos(a) * 32, 8 + Math.sin(a) * 32]], { w: 8, color: v.temp > 0.9 ? C.red : C.dark });
  g.circle(28, 18, 9, { fill: C.dark });
  g.circle(70, 18, 9, { fill: C.dark });
  g.line([[28, 18], [70, 18 - 38 * (1 - v.on)]], { w: 10, color: v.on > 0.5 ? C.heat : C.dark });
  g.line([[0, h / 2], [0, h / 2 + 24]], { w: 16, color: C.pipe });
}

function drawWire(g, on, t) {
  g.line(P.wire, { w: 12, color: on > 0.5 ? C.heat : C.dark });
  if (on > 0.5) for (let i = 0; i < 4; i++) { const p = along(P.wire, (i / 4 + t * 0.8) % 1); g.circle(p[0], p[1], 11, { fill: C.oil }); }
}

function drawBasket(g, v, t) {
  const w = S.basketW, h = S.basketH, top = -h / 2;
  g.rect(0, top - 40, w + 36, 52, { fill: C.pipe, round: 18 });
  g.shape([[-w / 2 - 12, top], [w / 2 + 12, top], [w / 2 - 22, h / 2 + 8], [-w / 2 + 22, h / 2 + 8]], { fill: C.steel });
  g.shape([[-w / 2 + 4, top + 18], [w / 2 - 4, top + 18], [w / 2 - 30, h / 2 - 8], [-w / 2 + 30, h / 2 - 8]], { fill: C[v.colour] });
  for (let i = 0; i < 90; i++) g.circle(-100 + rnd(i + 40) * 200, top + 24 + rnd(i + 140) * (h - 40), 5 + rnd(i + 240) * 4, { fill: dark(C[v.colour]), line: 0 });
  if (v.soak > 0.02) [-75, -25, 25, 75].forEach((x, n) => {
    const pts = [[x, top + 18], [x + 16, top + 38], [x - 14, top + 58], [x + 12, top + 80], [x - 4, h / 2 - 8]];
    pathPart(g, pts, c01(v.soak * (1 + 0.1 * (n % 2))), 11, C.hot);
  });
  if (v.spray > 0.05) for (let i = 0; i < 9; i++) {
    const x = -96 + i * 24, f = (t * 2.2 + rnd(i)) % 1;
    g.line([[x, top - 14], [x, top + 14]], { w: 5 * v.spray, color: C.hot });
    g.circle(x, top - 12 + f * 28, 6 * v.spray, { fill: C.hot, line: 0 });
  }
  if (v.extract > 0.05) for (let i = 0; i < 14; i++) {
    const f = (t * 0.7 + rnd(i + 60)) % 1, x = -90 + rnd(i + 80) * 180;
    g.circle(x * (1 - f * 0.6), top + 30 + f * (h - 10), (5 + 5 * rnd(i)) * v.extract, { fill: i % 3 ? C.oil : C.crema });
  }
  g.rect(w / 2 + 65, top + 16, 90, 30, { fill: C.dark, round: 14 });
  g.shape([[-40, h / 2 + 8], [40, h / 2 + 8], [18, h / 2 + 38], [-18, h / 2 + 38]], { fill: C.pipe });
}

function drawCup(g, v, t, gap) {
  const w = S.cupW, h = S.cupH;
  g.oval(w / 2 + 10, -h / 2, 90, 110, { fill: null });
  g.shape([[-w / 2, -h], [w / 2, -h], [w / 2 - 28, 0], [-w / 2 + 28, 0]], { fill: C.glass });
  const lh = (h - 30) * v.level, surf = -12 - lh;
  if (v.level > 0.02) {
    const hw = y => w / 2 - 12 - 26 * (1 + y / h);
    g.shape([[-hw(surf), surf], [hw(surf), surf], [hw(-12), -12], [-hw(-12), -12]], { fill: C[v.colour], line: 0 });
    g.rect(0, surf + 7, hw(surf) * 2, 16, { fill: C.crema, round: 8, line: 0 });
  }
  if (v.drip > 0.05) [-12, 12].forEach((x, n) => {
    g.line([[x, -gap], [x * 0.8, surf]], { w: 9 * v.drip, color: C[v.colour] });
    const f = (t * 2 + n * 0.5) % 1;
    g.circle(x, mix(-gap, surf, f), 9 * v.drip, { fill: C[v.colour], line: 0 });
  });
}

function drawHeat(g, v, t) {
  if (v.k < 0.05) return;
  const b = P.boiler;
  [-130, -60, 60, 130].forEach((dx, n) => {
    const y = b[1] + S.boilerH / 2 + 15, pts = [];
    for (let i = 0; i <= 5; i++) pts.push([b[0] + dx + Math.sin(i * 1.8 - t * 7 + n) * 15, y + 100 - i * 20]);
    g.line(pts, { w: 13 * v.k, color: C[v.colour], soft: true });
    g.arrow(pts[4], [pts[5][0], y - 8], { w: 13 * v.k, color: C[v.colour] });
  });
  [0, 1, 2].forEach(i => {
    const x = b[0] - S.boilerW / 2 - 28, y = b[1] - 100 + i * 45;
    g.line([[x + 20, y], [x, y - 12], [x - 20, y], [x - 40 - 8 * Math.sin(t * 6 + i), y - 12]], { w: 10 * v.k, color: C[v.colour], soft: true });
  });
}

function drawBurnt(g, t) {
  g.circle(0, 0, 200, { fill: C.white });
  g.shape([[-100, -20], [100, -20], [70, 130], [-70, 130]], { fill: C.steel });
  g.oval(0, -20, 200, 52, { fill: C.dark });
  [-55, 0, 55].forEach((x, i) => {
    const pts = [];
    for (let j = 0; j <= 5; j++) pts.push([x + Math.sin(j * 1.7 + t * 5 + i) * 18, -50 - j * 23]);
    g.line(pts, { w: 16, color: C.smoke, soft: true });
  });
  g.face(0, 60, 120, { mood: "sad" });
  g.cross(130, 100, 52, 1);
}

function drawTimer(g, v) {
  g.circle(0, 0, 115, { fill: C.white });
  const pts = [[0, 0]];
  for (let i = 0; i <= 20; i++) { const a = -Math.PI / 2 + Math.PI * 2 * v.turn * i / 20; pts.push([Math.cos(a) * 92, Math.sin(a) * 92]); }
  if (v.turn > 0.02) g.shape(pts, { fill: C.oil, line: 0 });
  const a = -Math.PI / 2 + Math.PI * 2 * v.turn;
  g.line([[0, 0], [Math.cos(a) * 90, Math.sin(a) * 90]], { w: 14, color: C.dark });
  g.circle(0, 0, 14, { fill: C.dark });
  g.rect(0, -130, 44, 28, { fill: C.dark, round: 8 });
}

// PLAYER
const timeOf = w => w === "0" ? 0 : w === "end" ? TIMES.length + 1 : w.includes(":") ? at(w) : line(+w).s;
const lerpAny = (a, b, k) => Array.isArray(a) ? a.map((q, i) => q + (b[i] - q) * k) : a + (b - a) * k;

function stateOf(part, t) {
  const v = {};
  TABLE.filter(r => r.part === part).map(r => ({ r, s: timeOf(r.when) })).sort((a, b) => a.s - b.s).forEach(({ r, s }) => {
    if (t < s) return;
    const k = part === "camera" ? 1 : ease(t, s, s + (r.secs || 0.6));
    Object.keys(r).forEach(key => {
      if (key === "when" || key === "part" || key === "secs") return;
      const val = key === "place" ? P[r.place] : r[key];
      v[key] = (typeof val === "string" || v[key] === undefined || k >= 1) ? val : lerpAny(v[key], val, k);
    });
  });
  return v;
}

// a part is drawn only when the camera really shows it: mostly inside the picture and clear of the subtitles
function seen(cam, place, size, box) {
  const z = cam[2];
  const x1 = 540 + (place[0] + box[0] * size - cam[0]) * z, x2 = 540 + (place[0] + box[2] * size - cam[0]) * z;
  const y1 = 960 + (place[1] + box[1] * size - cam[1]) * z, y2 = 960 + (place[1] + box[3] * size - cam[1]) * z;
  const inX = Math.max(0, Math.min(1080, x2) - Math.max(0, x1)), inY = Math.max(0, Math.min(1920, y2) - Math.max(0, y1));
  const part = inX * inY / ((x2 - x1) * (y2 - y1));
  return part > 0.72 && (y2 < 1383 || y1 > 1515);
}

function picture(g, t) {
  const cam = stateOf("camera", t).place, z = cam[2];
  const M = stateOf("machine", t), T = stateOf("tank", t), U = stateOf("pump", t), B = stateOf("boiler", t), H = stateOf("thermostat", t);
  const W = stateOf("water", t), E = stateOf("heat", t), K = stateOf("basket", t), Q = stateOf("cup", t);
  const BOX = LOOK_SHEET.box;
  const put = (g, id, v, fn) => { if (seen(cam, v.place, v.size, BOX[id])) g.at({ id, x: v.place[0], y: v.place[1], s: v.size }, fn); };
  g.fill(C.wall);
  const shake = Math.sin(t * 45) * 4 * M.hum;
  g.at({ x: 540 - cam[0] * z + shake, y: 960 - cam[1] * z, s: z }, g => {
    g.rect(540, 1760, 2400, 800, { fill: C.counter, line: 0 });
    g.at({ id: "machine", x: M.place[0], y: M.place[1], s: M.size }, g => { drawMachine(g, M); g.at({ x: -M.place[0], y: -M.place[1] }, g => drawPipes(g)); });
    g.at({ id: "water" }, g => drawWater(g, W, t));
    put(g, "tank", T, g => drawTank(g, T, t));
    put(g, "pump", U, g => drawPump(g, U, t));
    put(g, "boiler", B, g => drawBoiler(g, B, t));
    if (E.k >= 0.05 && seen(cam, B.place, B.size, BOX.heat)) g.at({ id: "heat" }, g => drawHeat(g, E, t));
    if (seen(cam, H.place, H.size, BOX.thermostat)) g.at({ id: "thermostat" }, g => {
      drawWire(g, H.on, t);
      g.at({ x: H.place[0], y: H.place[1], s: H.size }, g => drawThermostat(g, H, t));
    });
    put(g, "cup", Q, g => drawCup(g, Q, t, (Q.place[1] - K.place[1]) / Q.size - S.basketH / 2 - 38));
    put(g, "basket", K, g => drawBasket(g, K, t));
    if (M.hum > 0.6) [-1, 1].forEach(d => [0, 1, 2].forEach(i => {
      const x = 540 + d * 505, y = 450 + i * 300;
      g.line([[x, y], [x + d * 24, y + 50], [x, y + 100]], { w: 12, color: C.dark, soft: true });
    }));
  });
  ["burnt", "timer"].forEach(id => {
    const v = stateOf(id, t);
    if (v.show > 0.03) g.at({ id, x: v.place[0], y: v.place[1], s: v.size * v.show }, g => id === "burnt" ? drawBurnt(g, t) : drawTimer(g, v));
  });
  TABLE.filter(r => r.part === "label").forEach(r => {
    const a = timeOf(r.when), b = timeOf(r.until);
    if (t < a - 0.15 || t >= b - 0.05) return;
    const p = P[r.place];
    g.at({ x: p[0], y: p[1], s: pop(t, a - 0.15) }, g => g.text(r.text, 0, 0, { size: S.label, color: C[r.colour], plate: C.white }));
  });
}

scene(0, TIMES.length, (g, t) => picture(g, t));

// PART arrow: one arrow from the pump to the boiler's heating coil; settings from, to, bend, colour, until
const pictureWithoutArrow = picture;
picture = (g, t) => {
  pictureWithoutArrow(g, t);
  const cam = stateOf("camera", t).place, z = cam[2];
  const shake = Math.sin(t * 45) * 4 * stateOf("machine", t).hum;
  TABLE.filter(r => r.part === "arrow").forEach(r => {
    const a = timeOf(r.when), b = timeOf(r.until);
    if (t < a || t >= b) return;
    g.at({ x: 540 - cam[0] * z + shake, y: 960 - cam[1] * z, s: z }, g => {
      g.at({ id: "arrow" }, g => g.arrow(r.from, r.to, { bend: r.bend, draw: ease(t, a, a + (r.secs || 0.6)), color: C[r.colour], w: 22 }));
    });
  });
};
