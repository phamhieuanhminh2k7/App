const LOOK_SHEET = {
  "colors": {
    "cold": "#2f86e0", "pale": "#8fd0f5", "hot": "#e8492b", "heat": "#ff8a1f", "ink": "#24303c", "white": "#ffffff",
    "bg_top": "#f6dfb8", "bg_bottom": "#fbeed3", "floor": "#b9855a", "floor_line": "#8a5f3d",
    "cabinet": "#eef2f5", "inside_cold": "#cfe8fa", "inside_warm": "#ffe2c4", "machine_bay": "#55626e", "shelf": "#8aa4b8",
    "bowl": "#e8604c", "soup_hot": "#ff7a2a", "soup_cool": "#f2b95a", "veg_green": "#6fae4a", "veg_red": "#d9534a", "soup_bubble": "#ffd08a",
    "comp_dome": "#2d3742", "comp_body": "#dfe7ee", "piston": "#66727e",
    "signal": "#ffd83d", "click": "#ffe66b", "dial": "#d5dde5", "light_on": "#39c463", "light_off": "#e8492b",
    "rail": "#59636d", "coil_edge": "#15191e", "coil_body": "#a8321f", "coil_glow": "#ff6a2a", "coil_dot": "#ffd23d",
    "liquid_warm": "#f08a63", "warm_dot": "#ffd0b0", "hot_gas": "#ffc09a", "ice_pipe": "#bfe4fb",
    "hand_glow": "rgba(255,120,40,.55)", "sleeve": "#4a78c2", "skin": "#f1bf95",
    "lens_air": "#e3f3fd", "lens_warm": "#fff0e4", "lens_cream": "#fbeed3"
  },
  "letters": { "label": 54 },
  "view": { "x": 530, "y": 955, "zoom": 1.03 },
  "sizes": {
    "fridge": [650, 1070], "fridge_inside": [550, 820], "fridge_bay": [590, 175], "fridge_foot": [80, 36], "shelf_line": 14,
    "food": 1.35, "food_grow": 0.12, "food_pulse": 0.05, "steam_line": 12,
    "compressor": 1, "thermostat": 1, "thermostat_grow": 0.25, "condenser_grow": 0.05,
    "pipe_edge": 10, "return_pipe": 22, "hot_pipe": 22, "evaporator_pipe": 40, "condenser_outer": 40, "condenser_inner": 22, "valve_pipe": 9, "valve_swell": 7,
    "wire": 8, "rail": 8,
    "heat_arrow": 16, "heat_bend": 18, "press_arrow": 16, "stop_cross": 70,
    "sign_circle": 190, "sign_flake": 130, "sign_cross": 140,
    "lens_spray": 200, "lens_boil": 180, "lens_squeeze": 240, "lens_condense": 250, "lens_narrow": 240, "lens_frost": 230,
    "compare_card": [570, 560], "compare_thermo": 310, "level_card": [230, 440], "level_thermo": 310,
    "hand_glow": 170
  },
  "places": {
    "fridge": [375, 755],
    "food": [300, 1024],
    "compressor": [440, 1185],
    "thermostat": [140, 760],
    "floor": [540, 1820],
    "floor_line": [[-1000, 1322], [2100, 1322]],
    "evaporator_path": [[600, 320], [160, 320], [160, 420], [560, 420], [560, 520], [160, 520], [160, 600], [600, 600]],
    "return_path": [[600, 600], [600, 1140], [550, 1160]],
    "hot_path": [[550, 1240], [945, 1240], [945, 330], [900, 330]],
    "condenser_path": [[900, 330], [750, 330], [750, 430], [900, 430], [900, 530], [750, 530], [750, 630], [900, 630], [900, 730], [750, 730], [750, 830], [900, 830], [900, 930], [750, 930], [750, 1040]],
    "condenser_middle": [825, 665],
    "condenser_rail_left": [[750, 300], [750, 1060]],
    "condenser_rail_right": [[900, 300], [900, 1060]],
    "valve_start": [[750, 1040], [670, 1040]],
    "valve_end": [[670, 270], [600, 270], [600, 320]],
    "valve_cold_end": [[670, 440], [670, 270], [600, 270], [600, 320]],
    "thermostat_wire": [[140, 850], [140, 1185], [290, 1185]],
    "press_arrow_left": [[220, 1110], [300, 1150]],
    "press_arrow_right": [[660, 1110], [580, 1150]],
    "spray_mouth": [600, 320],
    "frost_row": [200, 225],
    "sign": [370, 760],
    "compare_card": [380, 690],
    "level_card": [420, 760],
    "hand_from": [1280, 690],
    "hand_to": [915, 690],
    "hand_glow": [900, 690],
    "zoom_spray": [370, 930], "zoom_boil": [370, 940], "zoom_squeeze": [370, 690], "zoom_condense": [370, 720], "zoom_narrow": [370, 700], "zoom_frost": [370, 830],
    "at_coil_inlet": [600, 320], "at_coil_bottom": [360, 600], "at_compressor_top": [440, 1150], "at_condenser": [750, 930], "at_valve_coil": [670, 780],
    "tag_coolant_on": [600, 850], "tag_coolant": [380, 780],
    "tag_evaporator_on": [250, 520], "tag_evaporator": [330, 690],
    "tag_pressure_on": [440, 1100], "tag_pressure": [370, 1010],
    "tag_condenser_on": [750, 480], "tag_condenser": [450, 720],
    "tag_valve_on": [650, 780], "tag_valve": [370, 1020],
    "tag_thermostat_on": [140, 700], "tag_thermostat": [360, 650],
    "tag_compressor_on": [440, 1150], "tag_compressor": [450, 810]
  },
  "valve_coil": { "x": 670, "bottom": 860, "height": 160, "radius": 30, "turns": 4, "steps": 48 },
  "valve_cold_above_y": 700,
  "flows": {
    "evaporator": { "speed": 130, "gap": 46 },
    "return": { "speed": 150, "gap": 55 },
    "hot": { "speed": 190, "gap": 42 },
    "condenser": { "speed": 110, "gap": 48 },
    "valve": { "speed": 170, "gap": 38 }
  },
  "return_arrows": { "count": 4, "speed": 230, "gap": 150, "dx": -34, "top": -40, "bottom": 45, "width": 18 },
  "arrow_sets": {
    "from_soup": [[[190, 820], [130, 630], 0], [[300, 760], [310, 610], 0.33], [[420, 820], [500, 640], 0.66]],
    "into_coil": [[[130, 760], [190, 610], 0], [[300, 750], [300, 610], 0.3], [[480, 760], [440, 610], 0.6], [[380, 210], [380, 305], 0.15], [[630, 720], [520, 615], 0.8]],
    "into_room": [[[915, 390], [1060, 350], 0], [[915, 530], [1060, 490], 0.23], [[915, 670], [1060, 630], 0.46], [[915, 810], [1060, 770], 0.69], [[915, 950], [1060, 910], 0.92], [[780, 310], [790, 160], 0.1], [[870, 310], [890, 160], 0.6]],
    "carried": [[[200, 700], [240, 610], 0], [[440, 760], [420, 630], 0.5]],
    "from_pump": [[[430, 1100], [360, 640], 0.5], [[520, 1120], [700, 1010], 0]]
  }
};

// Each row is one thing that happens. Rows are independent; to change the timing, change "when"/"from"/"to"/"appear".
// WHEN values (used in from, to, when, appear, leave, gone, cross, and inside keys):
//   "6" = the start of narrator line 6; "6.end" = the end of line 6; "6:squeezes" = the moment the word "squeezes" of line 6 begins;
//   "start" = the start of the video; "end" = the end of the video; ["6:squeezes", -0.2] = that moment plus or minus seconds.
// part = who acts. do = what it does. from / to = the row is active between these. appear = when the thing pops in (null = already fully there).
// color = a name in LOOK_SHEET.colors. size = a name in LOOK_SHEET.sizes. place / target = a name in LOOK_SHEET.places. set = a name in LOOK_SHEET.arrow_sets.
// Allowed rows (part / do):
//   fridge / warm_up: the inside air turns warm colour from "from" to "to", cold again from "coolFrom" to "coolTo".
//   food, thermostat, condenser, valve / highlight: the part swells and moves to draw the eye. Any number of rows, only these four parts.
//   food / cool: the soup loses its hot colour between from and to (one row).
//   compressor / stop and compressor / start: "when" it halts and runs again (one row each; flow inside the pipes pauses too).
//   compressor / squeeze: the piston gas turns hot (one row). compressor / press_arrows: two arrows push on it. compressor / crossed_out: a red cross on it.
//   thermostat / signal: yellow dots run down its wire from "from" while the compressor runs. thermostat / needle: "keys" = [[when, angle]], angle -0.9 (cold side) to 0.9 (warm side).
//   valve / turn_cold: the narrow tube turns cold colour between from and to, and back between offFrom and offTo.
//   heat / arrows: looping arrows of "set". heat / arrows_down_pipe: arrows ride down the return pipe. heat / arrows_out: like arrows, only one such row shows at a time (from or to may be left out = no limit).
//   coolant / spray_out: droplets spray into the cold coil; flakes true adds snowflakes.
//   hand / touch_back: a hand comes to feel the warm back coil.
//   sign / no_cold: a snowflake sign that pops at "appear", is crossed at "cross", shrinks between "leave" and "gone".
//   zoom / spray, boil, squeeze, condense, narrow: a round close-up (spray has "frost" true/false; squeeze has "moveFrom","moveTo" for its piston). target = the spot it points to.
//   card / compare_heat: two thermometers, the gas ("hotFrom" to "hotTo", rising from "riseFrom" to "riseTo") and the kitchen ("kitchenLevel", popping at "kitchenAppear").
//   card / inside_temperature: one thermometer, "keys" = [[when, level 0..1]].
//   label / show: "text" (1 to 3 words) at "place", pointing to "target", between from and to.
const TABLE = [
  {"part": "fridge", "do": "warm_up", "from": ["13:stops", 0.6], "to": "14:starts", "coolFrom": ["14:starts", 0.3], "coolTo": ["14:starts", 3]},
  {"part": "food", "do": "highlight", "from": "2", "to": "2.end"},
  {"part": "food", "do": "cool", "from": "2:gives", "to": "2.end"},
  {"part": "compressor", "do": "stop", "when": "13:stops"},
  {"part": "compressor", "do": "start", "when": "14:starts"},
  {"part": "compressor", "do": "squeeze", "from": ["6:squeezes", -0.2], "to": ["6:squeezes", 0.6]},
  {"part": "thermostat", "do": "highlight", "from": "13", "to": "13.end"},
  {"part": "thermostat", "do": "highlight", "from": "14", "to": "14.end"},
  {"part": "thermostat", "do": "signal", "from": "13"},
  {"part": "thermostat", "do": "needle", "keys": [["13", 0.9], ["13:stops", -0.9], ["14", -0.7], ["14:starts", 0.9]]},
  {"part": "condenser", "do": "highlight", "from": "8", "to": "8.end"},
  {"part": "condenser", "do": "highlight", "from": "9", "to": "9.end"},
  {"part": "condenser", "do": "highlight", "from": "15", "to": "15.end"},
  {"part": "valve", "do": "highlight", "from": "10", "to": "10.end"},
  {"part": "valve", "do": "highlight", "from": "11", "to": "11.end"},
  {"part": "valve", "do": "turn_cold", "from": "11:drops", "to": ["11:freezing", 0.5], "offFrom": "12", "offTo": ["12", 0.5]},

  {"part": "heat", "do": "arrows", "set": "from_soup", "from": "2", "to": ["2.end", 0.3], "appear": "2:gives", "color": "heat"},
  {"part": "heat", "do": "arrows_down_pipe", "from": "3", "to": "3.end", "appear": "3:carries", "color": "heat"},
  {"part": "heat", "do": "arrows", "set": "into_coil", "from": "5", "to": "6", "appear": "5:drinks", "color": "heat"},
  {"part": "heat", "do": "arrows_out", "set": "into_room", "to": "2", "appear": "1:moves", "color": "heat"},
  {"part": "heat", "do": "arrows_out", "set": "into_room", "from": "8", "to": "10", "appear": "8:heat", "color": "heat"},
  {"part": "heat", "do": "arrows_out", "set": "into_room", "from": "12", "to": "13:stops", "appear": null, "color": "heat"},
  {"part": "heat", "do": "arrows_out", "set": "into_room", "from": "14:starts", "appear": "14:starts", "color": "heat"},
  {"part": "heat", "do": "arrows", "set": "carried", "from": "12", "to": "13", "appear": "12:carrying", "color": "heat"},
  {"part": "heat", "do": "arrows", "set": "from_pump", "from": "6", "to": "8.end", "appear": "6", "color": "heat"},

  {"part": "coolant", "do": "spray_out", "from": "4", "to": "5", "appear": "4:spray", "flakes": false, "color": "cold", "place": "spray_mouth"},
  {"part": "coolant", "do": "spray_out", "from": "11", "to": "12", "appear": "11:freezing", "flakes": true, "color": "cold", "place": "spray_mouth"},
  {"part": "compressor", "do": "press_arrows", "from": "6", "to": "7", "appear": "6:squeezes", "color": "ink"},
  {"part": "compressor", "do": "crossed_out", "from": "13:stops", "to": "14:starts", "appear": "13:stops"},
  {"part": "hand", "do": "touch_back", "from": "15", "to": ["end", 1], "appear": "15:back"},

  {"part": "sign", "do": "no_cold", "to": "2", "appear": "1:make", "cross": "1:not", "leave": ["1:moves", -0.2], "gone": ["1:moves", 0.2], "place": "sign"},

  {"part": "zoom", "do": "spray", "from": "4", "to": "5", "place": "zoom_spray", "size": "lens_spray", "target": "at_coil_inlet", "frost": false},
  {"part": "zoom", "do": "boil", "from": "5", "to": "6", "place": "zoom_boil", "size": "lens_boil", "target": "at_coil_bottom"},
  {"part": "zoom", "do": "squeeze", "from": "6", "to": "7", "place": "zoom_squeeze", "size": "lens_squeeze", "target": "at_compressor_top", "moveFrom": ["6:squeezes", -0.1], "moveTo": ["6:squeezes", 1.6]},
  {"part": "zoom", "do": "condense", "from": "9", "to": "10", "place": "zoom_condense", "size": "lens_condense", "target": "at_condenser"},
  {"part": "zoom", "do": "narrow", "from": "10", "to": "11", "place": "zoom_narrow", "size": "lens_narrow", "target": "at_valve_coil"},
  {"part": "zoom", "do": "spray", "from": "11", "to": "12", "place": "zoom_frost", "size": "lens_frost", "target": "at_coil_inlet", "frost": true},

  {"part": "card", "do": "compare_heat", "from": "7", "to": "8", "appear": ["7", 0.1], "place": "compare_card", "riseFrom": ["7:hot", -0.2], "riseTo": ["7:hot", 0.9], "hotFrom": 0.2, "hotTo": 0.95, "kitchenAppear": "7:kitchen", "kitchenLevel": 0.4},
  {"part": "card", "do": "inside_temperature", "from": "13", "to": "15", "place": "level_card", "keys": [["13", 0.6], ["13:stops", 0.2], ["14", 0.22], ["14:starts", 0.75], ["15", 0.5]]},

  {"part": "label", "do": "show", "text": "coolant", "target": "tag_coolant_on", "place": "tag_coolant", "from": "3:pipes", "to": "3.end"},
  {"part": "label", "do": "show", "text": "evaporator", "target": "tag_evaporator_on", "place": "tag_evaporator", "from": "4:coil", "to": "5"},
  {"part": "label", "do": "show", "text": "high pressure", "target": "tag_pressure_on", "place": "tag_pressure", "from": "6:squeezes", "to": "7"},
  {"part": "label", "do": "show", "text": "condenser", "target": "tag_condenser_on", "place": "tag_condenser", "from": "8:coil", "to": "9"},
  {"part": "label", "do": "show", "text": "valve", "target": "tag_valve_on", "place": "tag_valve", "from": "10:narrow", "to": "11"},
  {"part": "label", "do": "show", "text": "thermostat", "target": "tag_thermostat_on", "place": "tag_thermostat", "from": ["12:round", 0.4], "to": "12:carrying"},
  {"part": "label", "do": "show", "text": "compressor", "target": "tag_compressor_on", "place": "tag_compressor", "from": ["12:carrying", 0.1], "to": "13"}
];

// PART fridge: the cut-open cabinet with shelf and feet; settings: place, sizes, colours, warm 0..1 (from TABLE fridge/warm_up).
// PART food: the soup bowl with steam heat waves; settings: place, size, colours, highlight and cool (from TABLE).
// PART compressor: the humming box with piston; settings: place, size, colours, running or stopped, squeeze amount.
// PART thermostat: switch with dial, lamp and wire; settings: place, size, colours, needle keys, highlight, signal.
// PART evaporator: the cold coil with flakes; settings: path, width, colour.
// PART condenser: the black hot coil on the back; settings: path, rails, widths, colours, highlight.
// PART valve: the very narrow coiled tube; settings: coil shape, width, colours, highlight, cold amount.
// PART coolant: dots and drops flowing in all pipes, and the spray; settings: speeds, gaps, colours.
// PART heat: orange arrows; settings: arrow set, width, bend, colour, when.
// PART hand: a hand with sleeve feeling the back; settings: from/to places, glow, colours.
// PART sign: crossed-out snowflake circle; settings: place, sizes.
// PART zoom: round close-ups (spray, boil, squeeze, condense, narrow); settings: place, size, target, colours.
// PART card: thermometer cards (compare_heat, inside_temperature); settings: place, size, levels.
// PART label: a short word pointing at a thing; settings: text, place, target, letter size.
const C = LOOK_SHEET.colors, S = LOOK_SHEET.sizes, P = LOOK_SHEET.places;
const LP = Math.PI * 2;

function T(w) {
  if (Array.isArray(w)) return T(w[0]) + w[1];
  if (w === "start") return 0;
  if (w === "end") return TIMES.length;
  if (w.indexOf(":") >= 0) return at(w);
  if (w.slice(-4) === ".end") return line(+w.slice(0, -4)).e;
  return line(+w).s;
}
function W(w) { return typeof w === "string" && w.indexOf(":") >= 0 ? w : T(w); }
function rows(part, what) { return TABLE.filter(r => r.part === part && (what === undefined || r.do === what)); }
function row(part, what) { return rows(part, what)[0]; }
function on_(t, r) { return during(t, T(r.from), T(r.to)); }

function valvePath() {
  const c = LOOK_SHEET.valve_coil, pts = [];
  for (let i = 0; i <= c.steps; i++) pts.push([c.x + c.radius * Math.sin(i / c.steps * c.turns * LP), c.bottom - i * c.height / c.steps]);
  return P.valve_start.concat(pts, P.valve_end);
}

function len(p) { let s = 0; for (let i = 1; i < p.length; i++) s += Math.hypot(p[i][0] - p[i-1][0], p[i][1] - p[i-1][1]); return s; }
function ptAt(p, d) {
  for (let i = 1; i < p.length; i++) {
    const l = Math.hypot(p[i][0] - p[i-1][0], p[i][1] - p[i-1][1]);
    if (d <= l) { const k = l ? d / l : 0; return [p[i-1][0] + (p[i][0] - p[i-1][0]) * k, p[i-1][1] + (p[i][1] - p[i-1][1]) * k]; }
    d -= l;
  }
  return p[p.length - 1];
}
function flow(p, d, gap, fn) { const L = len(p); for (let s = d % gap; s < L; s += gap) { const q = ptAt(p, s); fn(q[0], q[1], s / L); } }
function tube(g, p, w, color) { g.line(p, { w: w + S.pipe_edge, color: C.ink }); g.line(p, { w: w, color: color }); }

function stopT() { const r = row("compressor", "stop"); return r ? T(r.when) : Infinity; }
function startT() { const r = row("compressor", "start"); return r ? T(r.when) : Infinity; }
function runTime(t) { return Math.min(t, stopT()) + Math.max(0, t - startT()); }
function running(t) { return t < stopT() || t >= startT(); }
function act(t, part) {
  let k = 0;
  for (const r of rows(part, "highlight")) k = Math.max(k, ease(t, T(r.from), T(r.from) + 0.35) * (1 - ease(t, T(r.to), T(r.to) + 0.3)));
  return k;
}

function heatArrow(g, a, b, t, phase, k, color) {
  if (k <= 0) return;
  const u = (t * 0.7 + phase) % 1;
  const p = mix(a, b, u * 0.55), q = mix(a, b, u * 0.55 + 0.45);
  g.at({ a: Math.min(1, Math.sin(u * Math.PI) * 1.8) * k }, g => g.arrow(p, q, { color: color || C.heat, w: S.heat_arrow, bend: S.heat_bend }));
}

function fridge(g, t) {
  const r = row("fridge", "warm_up");
  const warm = r ? ease(t, T(r.from), T(r.to)) * (1 - ease(t, T(r.coolFrom), T(r.coolTo))) : 0;
  const [x, y] = P.fridge;
  g.at({ id: "fridge" }, g => {
    g.rect(x, y, S.fridge[0], S.fridge[1], { fill: C.cabinet, round: 34 });
    g.rect(x - 10, y - 85, S.fridge_inside[0], S.fridge_inside[1], { fill: tint(C.inside_cold, C.inside_warm, warm), round: 16 });
    g.rect(x - 10, y + 430, S.fridge_bay[0], S.fridge_bay[1], { fill: C.machine_bay, round: 14 });
    g.line([[x - 283, y + 275], [x + 185, y + 275]], { w: S.shelf_line, color: C.shelf });
    g.rect(x - 225, y + 550, S.fridge_foot[0], S.fridge_foot[1], { fill: C.ink, round: 8 });
    g.rect(x + 245, y + 550, S.fridge_foot[0], S.fridge_foot[1], { fill: C.ink, round: 8 });
  });
}

function soup(g, t) {
  const k = act(t, "food");
  const r = row("food", "cool");
  const cool = r ? ease(t, T(r.from), T(r.to)) : 0;
  const s = S.food * (1 + k * (S.food_grow + S.food_pulse * Math.sin(t * 7)));
  const [X, Y] = P.food;
  g.at({ x: X, y: Y, s: s }, g => g.at({ x: -X, y: -Y }, g => {
    g.at({ id: "food", x: X, y: Y, r: k * 3 * Math.sin(t * 6) }, g => g.at({ x: -X, y: -Y }, g => {
      g.shape([[X - 120, Y - 94], [X + 120, Y - 94], [X + 90, Y - 24], [X + 40, Y], [X - 40, Y], [X - 90, Y - 24]], { fill: C.bowl, soft: false });
      g.oval(X, Y - 94, 240, 54, { fill: tint(C.soup_hot, C.soup_cool, cool) });
      g.circle(X - 32 + 14 * Math.sin(t * 3) * k, Y - 96, 12, { fill: C.veg_green, line: 0 });
      g.circle(X + 32 - 14 * Math.sin(t * 3) * k, Y - 90, 14, { fill: C.veg_red, line: 0 });
      for (let i = 0; i < 4; i++) {
        const u = (t * 1.3 + i / 4) % 1;
        if (k > 0) g.circle(X - 75 + i * 50, Y - 90 - u * 10, 4 + 9 * u * k, { fill: C.soup_bubble });
      }
    }));
    g.at({ id: "heat" }, g => {
      for (let i = 0; i < 3; i++) {
        const x = X - 60 + i * 60, pts = [];
        for (let j = 0; j < 7; j++) pts.push([x + 16 * Math.sin(j * 1.3 - t * 4 + i), Y - 129 - j * 22]);
        g.line(pts, { w: S.steam_line, color: C.heat, soft: true });
      }
    });
  }));
}

function compressor(g, t) {
  const on = running(t);
  const shake = on ? Math.sin(t * 45) * 2.5 : 0;
  const r = row("compressor", "squeeze");
  const sq = r ? ease(t, T(r.from), T(r.to)) : 0;
  g.at({ id: "compressor", x: P.compressor[0] + shake, y: P.compressor[1], s: S.compressor }, g => {
    g.rect(0, 82, 270, 24, { fill: C.ink, round: 8 });
    g.shape([[-145,70],[-150,-20],[-105,-78],[0,-94],[105,-78],[150,-20],[145,70]], { fill: C.comp_dome, soft: true });
    g.rect(0, -4, 220, 106, { fill: C.comp_body, round: 20 });
    const cyc = on ? (Math.sin(runTime(t) * 7) + 1) / 2 : 0;
    const px = -82 + cyc * 100;
    const col = tint(C.pale, C.hot, cyc * (0.4 + 0.6 * sq));
    for (let i = 0; i < 12; i++) {
      const x0 = px + 22, x = x0 + (98 - x0) * ((i % 4) + 0.5) / 4;
      g.circle(x, -34 + Math.floor(i / 4) * 30, 10, { fill: col, line: 0 });
    }
    g.rect(px, -4, 22, 92, { fill: C.piston, round: 6 });
    g.line([[-108,-4],[px - 10,-4]], { w: 16, color: C.piston });
  });
}

function thermostat(g, t) {
  const on = running(t);
  g.line(P.thermostat_wire, { w: S.wire, color: C.ink });
  const sig = row("thermostat", "signal");
  if (sig && t > T(sig.from) && on) {
    flow(P.thermostat_wire, t * 160, 120, (x, y) => g.circle(x, y, 9, { fill: C.signal, line: 0 }));
  }
  const k = act(t, "thermostat");
  const click = Math.max(bump(t, stopT(), 0.6), bump(t, startT(), 0.6));
  const n = row("thermostat", "needle");
  const a = n ? keys(t, ...n.keys.map(q => [T(q[0]), q[1]])) : 0.9;
  g.at({ id: "thermostat", x: P.thermostat[0], y: P.thermostat[1], s: S.thermostat * (1 + k * (S.thermostat_grow + 0.04 * Math.sin(t * 8)) + 0.18 * click), r: k * 4 * Math.sin(t * 10) }, g => {
    g.rect(0, 0, 90, 180, { fill: tint(C.white, C.click, click), round: 22 });
    g.circle(0, -38, 34, { fill: C.dial });
    g.line([[0,-38],[Math.sin(a) * 30, -38 - Math.cos(a) * 30]], { w: 9, color: C.hot });
    g.circle(0, 45, 24, { fill: on ? C.light_on : C.light_off });
    g.rect(0, on ? 38 : 52, 34, 14, { fill: C.white, round: 6 });
  });
}

function evaporator(g, t) {
  g.at({ id: "evaporator" }, g => {
    tube(g, P.evaporator_path, S.evaporator_pipe, C.ice_pipe);
    for (let i = 0; i < 7; i++) g.flake(190 + i * 60, i % 2 ? 370 : 470, 13 + 3 * Math.sin(t * 3 + i));
  });
}

function condenser(g, t) {
  const k = act(t, "condenser");
  const beat = 0.5 + 0.5 * Math.sin(t * 6);
  const [X, Y] = P.condenser_middle;
  g.at({ id: "condenser", x: X + k * 7 * Math.sin(t * 9), y: Y, s: 1 + k * S.condenser_grow * beat }, g => g.at({ x: -X, y: -Y }, g => {
    g.line(P.condenser_rail_left, { w: S.rail, color: C.rail });
    g.line(P.condenser_rail_right, { w: S.rail, color: C.rail });
    g.line(P.condenser_path, { w: S.condenser_outer + 10 * k * beat, color: C.coil_edge });
    g.line(P.condenser_path, { w: S.condenser_inner, color: tint(C.coil_body, C.coil_glow, k * beat) });
    if (k > 0.05) flow(P.condenser_path, t * 180, 240, (x, y) => g.circle(x, y, 20 * k, { fill: C.coil_dot, line: 0 }));
  }));
}

function valve(g, t) {
  const k = act(t, "valve");
  const r = row("valve", "turn_cold");
  const cold = r ? ease(t, T(r.from), T(r.to)) * (1 - ease(t, T(r.offFrom), T(r.offTo))) : 0;
  const beat = 0.5 + 0.5 * Math.sin(t * 9);
  const path = valvePath();
  g.at({ id: "valve", x: k * 6 * Math.sin(t * 14), y: 0 }, g => {
    tube(g, path, S.valve_pipe + S.valve_swell * k * beat, tint(C.liquid_warm, C.cold, cold));
    g.line(P.valve_cold_end, { w: S.valve_pipe + S.valve_swell * k * beat, color: C.cold });
    if (k > 0.05) flow(path, t * 260, 210, (x, y) => g.circle(x, y, 18 * k, { fill: y < LOOK_SHEET.valve_cold_above_y ? C.pale : C.warm_dot }));
  });
}

function coolant(g, t) {
  const d = runTime(t), F = LOOK_SHEET.flows;
  g.at({ id: "coolant" }, g => {
    flow(P.evaporator_path, d * F.evaporator.speed, F.evaporator.gap, (x, y, u) => {
      if (u < 0.55) {
        for (let i = 0; i < 3; i++) g.circle(x + (i - 1) * 9, y + (i % 2 ? -9 : 7), 7 * (1 - u * 0.6), { fill: C.cold, line: 0 });
      } else g.circle(x, y + 4 * Math.sin(t * 9 + u * 40), 8 + 8 * u, { fill: C.white });
    });
    flow(P.return_path, d * F.return.speed, F.return.gap, (x, y) => g.circle(x, y, 10, { fill: C.white }));
    flow(P.hot_path, d * F.hot.speed, F.hot.gap, (x, y) => g.circle(x, y, 9, { fill: C.warm_dot }));
    flow(P.condenser_path, d * F.condenser.speed, F.condenser.gap, (x, y, u) => {
      if (u < 0.6) g.circle(x, y, 11 - u * 5, { fill: C.hot_gas });
      else g.drop(x, y, 12);
    });
    flow(valvePath(), d * F.valve.speed, F.valve.gap, (x, y) => g.circle(x, y, 5, { fill: C.white, line: 0 }));
  });
}

function machine(g, t) {
  fridge(g, t);
  soup(g, t);
  tube(g, P.return_path, S.return_pipe, C.pale);
  tube(g, P.hot_path, S.hot_pipe, C.hot);
  evaporator(g, t);
  condenser(g, t);
  valve(g, t);
  compressor(g, t);
  thermostat(g, t);
  coolant(g, t);
}

function heatAll(g, t) {
  g.at({ id: "heat" }, g => {
    let outDone = false;
    for (const r of rows("heat")) {
      if (r.do === "arrows") {
        if (!on_(t, r)) continue;
        const k = r.appear === null ? 1 : land(t, W(r.appear));
        if (k > 0) for (const a of LOOK_SHEET.arrow_sets[r.set]) heatArrow(g, a[0], a[1], t, a[2], k, C[r.color]);
      } else if (r.do === "arrows_down_pipe") {
        if (!on_(t, r)) continue;
        const k = land(t, W(r.appear)), A = LOOK_SHEET.return_arrows;
        for (let i = 0; i < A.count; i++) if (k > 0) {
          const q = ptAt(P.return_path, ((t * A.speed + i * A.gap) % len(P.return_path)));
          g.at({ a: k }, g => g.arrow([q[0] + A.dx, q[1] + A.top], [q[0] + A.dx, q[1] + A.bottom], { color: C[r.color], w: A.width }));
        }
      } else if (r.do === "arrows_out") {
        if (outDone || (r.from !== undefined && t < T(r.from)) || (r.to !== undefined && t >= T(r.to))) continue;
        outDone = true;
        const k = r.appear === null ? 1 : land(t, W(r.appear));
        if (k > 0) for (const a of LOOK_SHEET.arrow_sets[r.set]) heatArrow(g, a[0], a[1], t, a[2], k, C[r.color]);
      }
    }
  });
}

function sprayOut(g, t) {
  for (const r of rows("coolant", "spray_out")) {
    if (!on_(t, r)) continue;
    const k = land(t, W(r.appear)), [X, Y] = P[r.place];
    if (k > 0) for (let i = 0; i < 14; i++) {
      const u = (t * 1.5 + rnd(i)) % 1;
      g.at({ id: "coolant", a: k * (1 - u) }, g => g.circle(X - u * 190, Y + (rnd(i + 30) - 0.5) * 130 * u, 9, { fill: C[r.color], line: 0 }));
    }
    if (r.flakes && t > T(r.from)) for (let i = 0; i < 5; i++) g.at({ a: k }, g => g.flake(P.frost_row[0] + i * 85, P.frost_row[1] + (i % 2) * 20, 24));
  }
}

function hand(g, t, r) {
  const k = land(t, W(r.appear), "out", 0.6);
  if (k > 0) {
    g.glow(P.hand_glow[0], P.hand_glow[1], S.hand_glow, C.hand_glow);
    g.at({ x: mix(P.hand_from[0], P.hand_to[0], k), y: P.hand_to[1] }, g => {
      g.rect(235, 25, 210, 130, { fill: C.sleeve, round: 30 });
      g.rect(85, 15, 130, 150, { fill: C.skin, round: 50 });
      for (let i = 0; i < 4; i++) g.rect(28, -45 + i * 37, 90, 34, { fill: C.skin, round: 17 });
      g.rect(75, -75, 45, 80, { fill: C.skin, round: 22 });
    });
  }
}

function extras(g, t) {
  heatAll(g, t);
  sprayOut(g, t);
  for (const r of rows("compressor", "press_arrows")) {
    if (!on_(t, r)) continue;
    const k = land(t, W(r.appear));
    if (k > 0) g.at({ a: k }, g => {
      g.arrow(P.press_arrow_left[0], P.press_arrow_left[1], { color: C[r.color], w: S.press_arrow });
      g.arrow(P.press_arrow_right[0], P.press_arrow_right[1], { color: C[r.color], w: S.press_arrow });
    });
  }
  for (const r of rows("compressor", "crossed_out")) if (on_(t, r)) g.cross(P.compressor[0], P.compressor[1], S.stop_cross, land(t, W(r.appear)));
  for (const r of rows("hand", "touch_back")) if (on_(t, r)) hand(g, t, r);
}

function screenPt(p) { const V = LOOK_SHEET.view; return [(p[0] - V.x) * V.zoom + 540, (p[1] - V.y) * V.zoom + 960]; }

function spray(g, t, r) {
  g.rect(0, 0, 600, 600, { fill: C.lens_air, line: 0 });
  g.rect(180, 0, 180, 80, { fill: C.liquid_warm });
  g.rect(70, 0, 50, 150, { fill: C.ice_pipe });
  for (let i = 0; i < 34; i++) {
    const u = (t * 1.2 + rnd(i)) % 1;
    g.circle(70 - u * 270, (rnd(i + 50) - 0.5) * (40 + 300 * u), 14 - 5 * u, { fill: C.cold, line: 0 });
  }
  if (r.frost) for (let i = 0; i < 5; i++) g.flake(-140 + i * 70, i % 2 ? 140 : -140, 30);
}
function boil(g, t) {
  g.rect(0, 0, 600, 600, { fill: C.lens_air, line: 0 });
  g.rect(0, 0, 600, 210, { fill: C.ice_pipe });
  for (let i = 0; i < 10; i++) {
    const u = (t * 0.4 + i / 10) % 1;
    const x = -240 + u * 480, y = (rnd(i) - 0.5) * 120;
    if (u < 0.5) g.drop(x, y, 26);
    else g.circle(x, y, 20 + 24 * (u - 0.5), { fill: C.white });
  }
  for (let i = 0; i < 3; i++) {
    heatArrow(g, [-120 + i * 120, -230], [-120 + i * 120, -60], t, i * 0.3, 1);
    heatArrow(g, [-120 + i * 120, 230], [-120 + i * 120, 60], t, i * 0.3 + 0.5, 1);
  }
}
function squeeze(g, t, r) {
  g.rect(0, 0, 600, 600, { fill: C.comp_body, line: 0 });
  const k = ease(t, T(r.moveFrom), T(r.moveTo));
  const px = mix(-180, 40, k);
  const col = tint(C.pale, C.hot, k);
  for (let i = 0; i < 20; i++) {
    const x0 = px + 45;
    g.circle(x0 + (170 - x0) * ((i % 5) + 0.5) / 5 + 4 * Math.sin(t * 20 + i), -95 + Math.floor(i / 5) * 63, 20, { fill: col });
  }
  g.line([[-190,-140],[190,-140],[190,140],[-190,140]], { w: 18, color: C.ink });
  g.rect(px, 0, 50, 260, { fill: C.piston, round: 8 });
  g.line([[-260,0],[px - 20,0]], { w: 36, color: C.piston });
}
function condense(g, t) {
  g.rect(0, 0, 600, 600, { fill: C.lens_warm, line: 0 });
  g.rect(0, 0, 190, 600, { fill: C.coil_body });
  for (let i = 0; i < 9; i++) {
    const u = (t * 0.4 + i / 9) % 1;
    const y = -240 + u * 480, x = (rnd(i) - 0.5) * 90;
    if (u < 0.5) g.circle(x, y, 32 - u * 24, { fill: C.hot_gas });
    else g.drop(x, y, 30);
  }
  for (let i = 0; i < 3; i++) {
    heatArrow(g, [90, -120 + i * 120], [230, -140 + i * 120], t, i * 0.3, 1);
    heatArrow(g, [-90, -120 + i * 120], [-230, -140 + i * 120], t, i * 0.3 + 0.5, 1);
  }
}
function narrow(g, t) {
  g.rect(0, 0, 600, 600, { fill: C.lens_cream, line: 0 });
  g.shape([[-300,-110],[-80,-110],[-40,-30],[300,-30],[300,30],[-40,30],[-80,110],[-300,110]], { fill: C.liquid_warm });
  for (let i = 0; i < 12; i++) {
    const u = (t * 0.35 + i / 12) % 1;
    g.drop(-220 + u * 140, (rnd(i) - 0.5) * 150, 20);
  }
  for (let i = 0; i < 9; i++) {
    const u = (t * 1.4 + i / 9) % 1;
    g.circle(-30 + u * 260, 0, 17, { fill: C.white });
  }
}
const LENS = { spray: spray, boil: boil, squeeze: squeeze, condense: condense, narrow: narrow };

function zoomSpot(g, t, r) {
  if (!on_(t, r)) return;
  const k = pop(t, T(r.from) + 0.15);
  if (k <= 0.01) return;
  const pos = P[r.place];
  g.lens(pos[0], pos[1], S[r.size] * k, g => LENS[r.do](g, t, r), { to: screenPt(P[r.target]) });
}

function sign(g, t, r) {
  if (!(t < T(r.to))) return;
  const k = land(t, W(r.appear)) * (1 - ease(t, T(r.leave), T(r.gone)));
  if (k > 0.01) g.at({ x: P[r.place][0], y: P[r.place][1], s: k }, g => {
    g.circle(0, 0, S.sign_circle, { fill: C.white });
    g.flake(0, 0, S.sign_flake);
    g.cross(0, 0, S.sign_cross, land(t, W(r.cross)));
  });
}

function compareCard(g, t, r) {
  if (!on_(t, r)) return;
  const k = land(t, W(r.appear));
  g.at({ x: P[r.place][0], y: P[r.place][1], s: k }, g => {
    g.rect(0, 0, S.compare_card[0], S.compare_card[1], { fill: C.white, round: 40 });
    g.thermo(-130, 100, S.compare_thermo, mix(r.hotFrom, r.hotTo, ease(t, T(r.riseFrom), T(r.riseTo))));
    g.thermo(130, 100, S.compare_thermo, r.kitchenLevel * land(t, W(r.kitchenAppear)));
    g.at({ x: -130, y: 210, s: 0.4 }, g => {
      g.shape([[-145,70],[-150,-20],[-105,-78],[0,-94],[105,-78],[150,-20],[145,70]], { fill: C.comp_dome, soft: true });
      g.circle(0, 0, 40, { fill: C.hot });
    });
    thing(g, "house", 130, 250, 110, {});
  });
}

function levelCard(g, t, r) {
  if (!on_(t, r)) return;
  const level = keys(t, ...r.keys.map(q => [T(q[0]), q[1]]));
  g.at({ x: P[r.place][0], y: P[r.place][1] }, g => {
    g.rect(0, 0, S.level_card[0], S.level_card[1], { fill: C.white, round: 40 });
    g.thermo(0, 130, S.level_thermo, level);
  });
}

function tag(g, t, r) {
  if (!on_(t, r)) return;
  const s = screenPt(P[r.target]), pos = P[r.place];
  g.label(r.text, s, [pos[0] - s[0], pos[1] - s[1]], { at: T(r.from), size: LOOK_SHEET.letters.label });
}

scene(0, TIMES.length, (g, t) => {
  g.fill([C.bg_top, C.bg_bottom]);
  g.cam(LOOK_SHEET.view, g => {
    g.rect(P.floor[0], P.floor[1], 3200, 1000, { fill: C.floor, line: 0 });
    g.line(P.floor_line, { w: 10, color: C.floor_line });
    machine(g, t);
    extras(g, t);
  });
  for (const r of rows("sign", "no_cold")) sign(g, t, r);
  for (const r of rows("zoom")) zoomSpot(g, t, r);
  for (const r of rows("card", "compare_heat")) compareCard(g, t, r);
  for (const r of rows("card", "inside_temperature")) levelCard(g, t, r);
  for (const r of rows("label", "show")) tag(g, t, r);
});
