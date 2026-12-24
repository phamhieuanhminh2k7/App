const LOOK_SHEET = {"colors": {"background": "#f3e2c7", "word": "#23313f", "plate": "#ffffff", "cold": "#1f78e0", "gas": "#9fd4ff", "hot": "#e8492a", "heat": "#ff9a1f", "shell": "#eef2f5", "inside": "#d3ebfa", "metal": "#8796a5", "black": "#2b2f36"}, "sizes": {"word": 100, "label": 54}, "places": {"o": [0, 0], "snow": [390, 700], "lensEvap": [390, 950], "lensComp": [390, 700], "lensTemp": [390, 740], "lensCond": [390, 760], "lensValve": [390, 760], "tEvap": [540, 490], "tComp": [870, 1240], "tCond": [875, 720], "tValve": [745, 860], "wTherm": [320, 180], "pTherm": [200, 400], "wCool": [380, 180], "pCool": [720, 340], "wEvap": [350, 180], "pEvap": [530, 340], "wCond": [520, 180], "pCond": [870, 420], "wValve": [420, 1085], "pValve": [735, 900], "wComp": [480, 1085], "pComp": [830, 1220]}}

const TABLE = {"rows": [{"part": "room"}, {"part": "fridge"}, {"part": "thermometer", "as": "thermostat", "from": "13", "to": "15", "state": {"level": 0.65}, "changes": [{"at": "13:cold", "state": {"level": 0.18}, "over": 1.2}, {"at": "14:warms", "state": {"level": 0.7}, "over": 1.3}]}, {"part": "pipes"}, {"part": "evaporator"}, {"part": "condenser", "state": {"hot": 0.25}, "changes": [{"at": "8", "state": {"hot": 1}, "over": 0.8}, {"at": "9", "state": {"hot": 0.6}, "over": 0.6}, {"at": "15", "state": {"hot": 1}, "over": 0.6}]}, {"part": "valve"}, {"part": "coolant"}, {"part": "compressor"}, {"part": "food"}, {"part": "thermostat"}, {"part": "soupHeat", "as": "heat", "from": "2:gives", "to": "4"}, {"part": "carryHeat", "as": "heat", "from": "3:carries", "to": "4"}, {"part": "inHeat", "as": "heat", "from": "5", "to": "6"}, {"part": "outHeat", "as": "heat", "from": "start", "to": "2"}, {"part": "outHeat", "as": "heat", "from": "8:leaks", "to": "13:stops"}, {"part": "outHeat", "as": "heat", "from": "14:starts", "to": "end"}, {"part": "noCold", "as": "heat", "from": "start", "to": "1:moves", "place": "snow"}, {"part": "bigArrow", "as": "heat", "from": "1:moves", "to": "2"}, {"part": "sprayLens", "as": "evaporator", "from": "4", "to": "5", "place": "lensEvap", "lens": {"target": "tEvap", "r": 290}}, {"part": "boilLens", "as": "evaporator", "from": "5", "to": "6", "place": "lensEvap", "lens": {"target": "tEvap", "r": 290}}, {"part": "squeezeLens", "as": "compressor", "from": "6", "to": "7", "place": "lensComp", "lens": {"target": "tComp", "r": 300}}, {"part": "tempLens", "as": "coolant", "from": "7", "to": "8", "place": "lensTemp", "lens": {"target": "tComp", "r": 290}}, {"part": "liquidLens", "as": "condenser", "from": "9", "to": "10", "place": "lensCond", "lens": {"target": "tCond", "r": 290}}, {"part": "valveLens", "as": "valve", "from": "10", "to": "12", "place": "lensValve", "lens": {"target": "tValve", "r": 300}}, {"part": "hand", "from": "15", "to": "end"}, {"label": "thermostat", "from": "2", "to": "2.end", "place": "wTherm", "point": "pTherm"}, {"label": "coolant", "from": "4", "to": "4.end", "place": "wCool", "point": "pCool"}, {"label": "evaporator", "from": "5", "to": "5.end", "place": "wEvap", "point": "pEvap"}, {"label": "condenser", "from": "8", "to": "8.end", "place": "wCond", "point": "pCond"}, {"label": "valve", "from": "10", "to": "10.end", "place": "wValve", "point": "pValve"}, {"label": "compressor", "from": "12", "to": "12.end", "place": "wComp", "point": "pComp"}, {"part": "flowArrow", "from": "12", "to": "13"}]}

const PARTS = {};
const EV = [[640,340],[430,340],[430,440],[640,440],[640,540],[430,540],[430,640],[640,640]];
const CO = [[940,420],[810,420],[810,520],[940,520],[940,620],[810,620],[810,720],[940,720],[940,820],[810,820],[810,920],[940,920],[940,1020],[810,1020],[810,1080]];
const LOOP = EV.concat([[705,640],[705,1240],[780,1240],[940,1240],[1000,1240],[1000,360],[940,360]], CO, [[745,1080],[745,860],[745,340],[640,340]]);
const phase = t => t < 52.6 ? t : t < 56.6 ? 52.6 : t - 4;
const running = t => t < 52.6 || t >= 56.6;
function wavy(g, x, y, dx, dy, t, i, w) {
  const k = (t * 0.7 + i * 0.31) % 1;
  const pts = [];
  const len = Math.hypot(dx, dy), nx = -dy / len, ny = dx / len;
  for (let j = 0; j <= 8; j++) {
    const u = j / 8, a = Math.sin(u * 9 - t * 7) * 14;
    const v = u * 0.65 + k * 0.35;
    pts.push([x + dx * v + nx * a, y + dy * v + ny * a]);
  }
  g.line(pts, { w: w, color: "#ff9a1f", soft: true });
  const e = pts[8], ux = dx / len, uy = dy / len;
  g.shape([[e[0] + ux * w * 2.2, e[1] + uy * w * 2.2], [e[0] + nx * w * 1.5, e[1] + ny * w * 1.5], [e[0] - nx * w * 1.5, e[1] - ny * w * 1.5]], { fill: "#ff9a1f", line: 0 });
}
// PART room: kitchen wall and floor, whole screen
PARTS.room = (g, s) => {
  g.rect(540, 960, 1100, 1940, { fill: ["#f7ead3", "#efd9b4"], line: 0 });
  g.rect(540, 1630, 1100, 580, { fill: "#b98a5e", line: 0 });
  g.line([[0, 1345], [1080, 1345]], { w: 10, color: "#8d6440" });
};
// PART fridge: cut open cabinet with shelf
PARTS.fridge = (g, s) => {
  g.rect(150, 1255, 60, 180, { fill: "#56606b" });
  g.rect(690, 1255, 60, 180, { fill: "#56606b" });
  g.rect(418, 715, 715, 910, { fill: "#eef2f5", round: 36 });
  g.rect(392, 718, 575, 825, { fill: ["#c4e2f8", "#e4f3fc"], round: 22 });
  g.rect(727, 718, 85, 830, { fill: "#f1dfa6", line: 0 });
  g.rect(392, 998, 575, 18, { fill: "#8796a5" });
};
// PART thermometer: inside temperature, state level 0..1
PARTS.thermometer = (g, s) => {
  g.rect(215, 680, 60, 300, { fill: "#ffffff", round: 30 });
  const h = 260 * s.level;
  const c = s.level > 0.4 ? "#e8492a" : "#1f78e0";
  g.rect(215, 815 - h / 2, 30, h + 10, { fill: c, line: 0 });
  g.circle(215, 840, 48, { fill: c });
};
// PART pipes: connecting pipes
PARTS.pipes = (g, s) => {
  g.line([[640,640],[705,640],[705,1240],[800,1240]], { w: 34, color: "#8796a5" });
  g.line([[930,1240],[1000,1240],[1000,360],[940,360],[940,420]], { w: 34, color: "#8796a5" });
  g.line([[810,1080],[745,1080]], { w: 30, color: "#8796a5" });
};
// PART evaporator: cold coil inside
PARTS.evaporator = (g, s) => {
  g.glow(535, 490, 210, "#7fc4ff");
  g.line(EV, { w: 40, color: "#5d8fc4" });
  for (let i = 0; i < 4; i++) g.flake(400, 370 + i * 80, 16);
};
// PART condenser: black coil on the back, state hot 0..1
PARTS.condenser = (g, s) => {
  if (s.hot > 0.4) g.glow(875, 720, 180 + 180 * s.hot, "#ff7a3a");
  for (let i = 0; i < 4; i++) g.line([[775, 470 + i * 180], [940, 470 + i * 180]], { w: 10, color: "#56606b" });
  g.line(CO, { w: 40, color: "#2b2f36" });
};
// PART valve: very narrow tube with a small coil
PARTS.valve = (g, s) => {
  g.line([[745,1080],[745,340],[640,340]], { w: 14, color: "#b86f2c" });
  for (let i = 0; i < 4; i++) g.circle(745, 820 + i * 32, 27, { fill: null });
};
// PART coolant: drops and bubbles flowing round the loop
PARTS.coolant = (g, s) => {
  const L = [];
  let total = 0;
  for (let i = 0; i < LOOP.length - 1; i++) {
    const l = Math.hypot(LOOP[i+1][0] - LOOP[i][0], LOOP[i+1][1] - LOOP[i][1]);
    L.push(l);
    total += l;
  }
  const n = Math.floor(total / 58), p = phase(s.t) * 150;
  for (let j = 0; j < n; j++) {
    let u = (j * total / n + p) % total, i = 0;
    while (i < L.length - 1 && u > L[i]) { u -= L[i]; i++; }
    if (i === 10) continue;
    const f = u / L[i];
    const x = LOOP[i][0] + (LOOP[i+1][0] - LOOP[i][0]) * f, y = LOOP[i][1] + (LOOP[i+1][1] - LOOP[i][1]) * f;
    let c = "#1f78e0", r = 13;
    if (i >= 3 && i < 10) { c = "#bfe4ff"; r = 15; }
    else if (i >= 11 && i < 22) { c = "#ff5a2a"; r = 15; }
    else if (i >= 22 && i < 31) { c = "#c2361c"; r = i >= 29 ? 10 : 13; }
    else if (i >= 31) { c = y > 850 ? "#c2361c" : "#1f78e0"; r = 9; }
    g.circle(x, y, r, { fill: c });
  }
};
// PART compressor: humming machine at the bottom
PARTS.compressor = (g, s) => {
  const on = running(s.t), j = on ? Math.sin(s.t * 50) * 3 : 0;
  g.rect(867, 1328, 210, 26, { fill: "#56606b" });
  g.oval(867 + j, 1240, 210, 170, { fill: ["#59616d", "#23272e"] });
  g.oval(835 + j, 1205, 50, 30, { fill: "#8b95a3", line: 0 });
  g.circle(867 + j, 1260, 20, { fill: on ? "#4fd66a" : "#8a8a8a" });
  if (on) for (let i = 0; i < 3; i++) g.line([[800 + i * 55, 1140], [815 + i * 55, 1118 - 12 * Math.sin(s.t * 12 + i)]], { w: 9, color: "#2b2f36" });
};
// PART food: warm bowl of soup
PARTS.food = (g, s) => {
  g.shape([[190,900],[470,900],[435,975],[375,992],[285,992],[225,975]], { fill: "#d9534a", soft: false });
  g.oval(330, 900, 280, 55, { fill: "#f0a63a" });
  g.oval(290, 898, 40, 14, { fill: "#e8693a", line: 0 });
  g.oval(365, 904, 46, 14, { fill: "#6fae4a", line: 0 });
  for (let i = 0; i < 3; i++) {
    const x = 270 + i * 60, a = Math.sin(s.t * 4 + i) * 16;
    g.line([[x, 865], [x + a, 830], [x - a, 795], [x, 765]], { w: 10, color: "#ffffff", soft: true });
  }
};
// PART thermostat: control box with dial and lamp
PARTS.thermostat = (g, s) => {
  const on = running(s.t);
  g.rect(205, 405, 160, 130, { fill: "#ffffff", round: 24 });
  g.circle(185, 405, 40, { fill: "#8796a5" });
  g.line([[185, 405], on ? [210, 380] : [160, 380]], { w: 10, color: "#2b2f36" });
  if (on) g.glow(255, 405, 45, "#4fd66a");
  g.circle(255, 405, 18, { fill: on ? "#4fd66a" : "#e8492a" });
  g.line([[285, 405], [420, 390]], { w: 7, color: "#56606b" });
};
// PART soupHeat: heat leaving the soup into the air
PARTS.soupHeat = (g, s) => {
  wavy(g, 250, 790, -60, -240, s.t, 0, 18);
  wavy(g, 340, 760, 10, -270, s.t, 1, 18);
  wavy(g, 440, 830, 90, -190, s.t, 2, 18);
};
// PART carryHeat: heat carried down and out with the coolant
PARTS.carryHeat = (g, s) => {
  for (let i = 0; i < 4; i++) {
    const y = 660 + ((s.t * 220 + i * 145) % 560);
    g.glow(705, y, 65, "#ff9a1f");
    g.circle(705, y, 24, { fill: "#ff9a1f" });
  }
};
// PART inHeat: heat from inside air into the cold coil
PARTS.inHeat = (g, s) => {
  wavy(g, 210, 560, 210, -30, s.t, 0, 18);
  wavy(g, 190, 700, 240, -100, s.t, 1, 18);
  wavy(g, 540, 800, 0, -145, s.t, 2, 18);
};
// PART outHeat: heat leaking from the back into the room
PARTS.outHeat = (g, s) => {
  wavy(g, 820, 400, -10, -290, s.t, 0, 20);
  wavy(g, 910, 340, 40, -270, s.t, 1, 20);
  for (let i = 0; i < 3; i++) wavy(g, 890, 570 + i * 200, 165, -80, s.t, i + 2, 18);
};
// PART noCold: a snowflake crossed out
PARTS.noCold = (g, s) => {
  g.circle(0, 0, 165, { fill: "#ffffff" });
  g.flake(0, 0, 120);
  if (s.t > 1) g.cross(0, 0, 150, Math.min(1, (s.t - 1) * 3));
};
// PART bigArrow: heat going from inside to outside
PARTS.bigArrow = (g, s) => {
  const k = Math.min(1, s.k / 0.9);
  g.arrow([220, 760], [1000, 200], { bend: -100, draw: k, color: "#ff9a1f", w: 60 });
};
// PART sprayLens: freezing spray entering the cold coil
PARTS.sprayLens = (g, s) => {
  g.rect(0, 0, 620, 620, { fill: "#d3ebfa", line: 0 });
  g.rect(-225, 0, 170, 40, { fill: "#b86f2c" });
  g.rect(85, 0, 460, 270, { fill: "#f4fbff", round: 30 });
  for (let i = 0; i < 42; i++) {
    const k = (s.t * 0.9 + i * 0.137) % 1, a = ((i * 7) % 11 - 5) / 5;
    g.circle(-140 + k * 440, a * 115 * k, 9 + (i % 3) * 4, { fill: "#1f78e0" });
  }
  g.flake(-150, -170, 45);
  g.flake(10, 210, 55);
  g.flake(170, -200, 40);
};
// PART boilLens: drops take in heat and boil into gas
PARTS.boilLens = (g, s) => {
  g.rect(0, 0, 620, 620, { fill: "#d3ebfa", line: 0 });
  g.rect(0, 0, 640, 220, { fill: "#f4fbff" });
  for (let i = 0; i < 12; i++) {
    const k = (s.t * 0.28 + i / 12) % 1, x = -300 + k * 600, y = ((i * 5) % 7 - 3) * 24;
    if (k < 0.5) g.circle(x, y, 26 - k * 20, { fill: "#1f78e0" });
    else g.circle(x, y, 18 + (k - 0.5) * 50, { fill: "#bfe4ff" });
  }
  for (let i = 0; i < 3; i++) {
    wavy(g, -170 + i * 170, -275, 0, 190, s.t, i, 18);
    wavy(g, -100 + i * 140, 275, 0, -190, s.t, i + 3, 18);
  }
};
// PART squeezeLens: piston squeezing gas until it is hot
PARTS.squeezeLens = (g, s) => {
  g.rect(0, 0, 620, 620, { fill: "#4a525e", line: 0 });
  const k = Math.min(1, (s.k % 1.6) / 1.1), top = -200, bot = 190 - 250 * k;
  g.rect(0, -5, 340, 390, { fill: k > 0.6 ? "#ffd0bd" : "#e4f3fc" });
  for (let i = 0; i < 16; i++) {
    const x = -125 + (i % 4) * 83 + Math.sin(s.t * 14 + i) * 8;
    const y = top + 30 + Math.floor(i / 4) * (bot - top - 60) / 3;
    g.circle(x, y, 23, { fill: k > 0.6 ? "#e8492a" : k > 0.3 ? "#f0a63a" : "#7fc4ff" });
  }
  g.rect(0, bot + 25, 330, 50, { fill: "#aeb9c6" });
  g.rect(0, bot + 190, 60, 280, { fill: "#8796a5" });
  g.rect(0, -212, 390, 30, { fill: "#2b2f36" });
};
// PART tempLens: hot gas thermometer against the room thermometer
PARTS.tempLens = (g, s) => {
  g.rect(0, 0, 620, 620, { fill: "#fff6e6", line: 0 });
  const k = Math.min(1, s.k / 2);
  const th = (x, h, c) => {
    g.rect(x, -40, 70, 340, { fill: "#ffffff", round: 35 });
    g.rect(x, 115 - h / 2, 34, h + 20, { fill: c, line: 0 });
    g.circle(x, 140, 55, { fill: c });
  };
  th(-110, 110, "#f0a63a");
  th(110, 110 + 170 * k, "#e8492a");
  g.shape([[-165, 245], [-110, 205], [-55, 245]], { fill: "#d9534a" });
  g.rect(-110, 265, 80, 45, { fill: "#f1dfa6" });
  for (let i = 0; i < 4; i++) g.circle(65 + i * 30, 240, 17, { fill: "#e8492a" });
};
// PART liquidLens: hot gas losing heat and turning to liquid
PARTS.liquidLens = (g, s) => {
  g.rect(0, 0, 620, 620, { fill: "#fff0e0", line: 0 });
  g.rect(0, 0, 660, 230, { fill: "#2b2f36" });
  g.rect(0, 0, 660, 180, { fill: "#ffe0d0", line: 0 });
  g.rect(140, 55, 360, 70, { fill: "#c2361c", line: 0 });
  for (let i = 0; i < 12; i++) {
    const k = (s.t * 0.3 + i / 12) % 1, x = -300 + k * 600;
    if (k < 0.55) g.circle(x, ((i * 5) % 7 - 3) * 18, 32 - k * 25, { fill: "#ff5a2a" });
    else g.circle(x, 45 + (i % 3) * 14, 25, { fill: "#c2361c" });
  }
  for (let i = 0; i < 3; i++) {
    wavy(g, -170 + i * 170, -120, 30, -170, s.t, i, 18);
    wavy(g, -170 + i * 170, 120, 30, 170, s.t, i + 3, 18);
  }
};
// PART valveLens: liquid squirting through the narrow tube, pressure falls, turns cold
PARTS.valveLens = (g, s) => {
  g.rect(0, 0, 620, 620, { fill: "#eaf4fb", line: 0 });
  g.rect(-235, 60, 190, 220, { fill: "#f3b09c" });
  g.rect(-55, 60, 180, 40, { fill: "#f3b09c" });
  g.rect(185, 60, 300, 270, { fill: "#cfe9ff" });
  for (let i = 0; i < 18; i++) g.circle(-300 + ((i % 3) * 55 + s.t * 40) % 165, -20 + Math.floor(i / 3) * 32, 17, { fill: "#c2361c" });
  for (let i = 0; i < 5; i++) g.circle(-145 + ((s.t * 260 + i * 36) % 180), 60, 12, { fill: "#c2361c" });
  for (let i = 0; i < 22; i++) {
    const k = (s.t * 1.1 + i * 0.173) % 1, a = ((i * 7) % 11 - 5) / 5;
    g.circle(40 + k * 260, 60 + a * 120 * k, 8 + (i % 3) * 4, { fill: "#1f78e0" });
  }
  const p = Math.max(0, Math.min(1, (s.t - 42.3) / 1.2));
  const a = -0.5 - (1 - p) * 0 + (p - 1) * 0;
  const ang = -0.6 - p * 1.9;
  g.circle(0, -180, 85, { fill: "#ffffff" });
  g.line([[0, -180], [Math.cos(ang) * 65, -180 + Math.sin(ang) * 65]], { w: 12, color: "#e8492a" });
  g.circle(0, -180, 12, { fill: "#2b2f36" });
  if (s.t > 43.5) {
    g.flake(110, 235, 40);
    g.flake(220, -140, 45);
  }
};
// PART hand: a hand reaching to feel the warm back
PARTS.hand = (g, s) => {
  const x = 1180 - 190 * Math.min(1, s.k / 1.2);
  g.line([[x + 250, 860], [x + 80, 800]], { w: 110, color: "#4a7fb5" });
  g.oval(x + 55, 780, 130, 150, { fill: "#e9b48f" });
  for (let i = 0; i < 4; i++) g.line([[x + 45, 735 + i * 34], [x - 25, 720 + i * 34]], { w: 30, color: "#e9b48f" });
  g.line([[x + 70, 720], [x + 30, 665]], { w: 34, color: "#e9b48f" });
};

// PART flowArrow: plain directional arrows along the flow, from the compressor to the condenser coil and on to the evaporator coil
PARTS.flowArrow = (g, s) => {
  const draw = (pts, k) => {
    if (k <= 0) return;
    const e = pts[pts.length - 1], b = pts[pts.length - 2];
    const len = Math.hypot(e[0] - b[0], e[1] - b[1]), ux = (e[0] - b[0]) / len, uy = (e[1] - b[1]) / len;
    g.line(pts, { w: 38, color: "#ffffff", soft: true, draw: k });
    g.line(pts, { w: 22, color: "#23313f", soft: true, draw: k });
    if (k >= 1) g.shape([[e[0] + ux * 48, e[1] + uy * 48], [e[0] - uy * 34, e[1] + ux * 34], [e[0] + uy * 34, e[1] - ux * 34]], { fill: "#23313f" });
  };
  draw([[875, 1170], [875, 1080], [875, 990]], clamp(s.k / 0.7, 0, 1));
  draw([[885, 400], [820, 290], [710, 255], [620, 295]], clamp((s.k - 0.8) / 0.9, 0, 1));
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
