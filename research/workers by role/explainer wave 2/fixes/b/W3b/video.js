globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Shared sheet: geometry, colours and time functions for every role.
const rr = (t, a, b) => {
  const k = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return k * k * (3 - 2 * k);
};

S.geo = {
  fridge: { x: 540, y: 670, w: 680, h: 780 },        // cabinet cut open, y 280..1060
  food: { x: 400, y: 960, w: 300, h: 160 },          // bowl of soup, inside bottom-left
  thermostat: { x: 790, y: 600, w: 90, h: 120 },     // on the inside right wall
  evaporator: { x: 540, y: 430, w: 520, h: 120 },    // cold coil inside, top
  compressor: { x: 540, y: 1200, w: 400, h: 200 },   // humming box at the bottom, y 1100..1300
  condenser: { x: 960, y: 680, w: 80, h: 700 },      // black coil on the back, right side
  valve: { x: 700, y: 240, w: 200, h: 30 },          // very narrow tube, top
  pipes: {
    evapToComp: [[280, 430], [160, 430], [160, 1200], [340, 1200]],
    compToCond: [[740, 1200], [960, 1200], [960, 1030]],
    condToValve: [[960, 330], [960, 240], [800, 240]],
    valveToEvap: [[600, 240], [600, 370]],
  },
  labelBand: { x0: 40, x1: 1040, y0: 170, y1: 250 }, // labels go here (y under 250)
  forbidden: { y0: 1385, y1: 1515 },                 // subtitles, nothing here
};

S.col = {
  cold: "#3a8fd9",
  hot: "#e0532b",
  heat: "#ff9a2e",
  food: "#d9822b",
  fridge: "#f4f7fa",
  evaporator: "#5aa9e6",
  compressor: "#7a8491",
  condenser: "#222222",
  valve: "#9aa3ad",
  coolant: "#3a8fd9",
  label: "#1b1b1b",
};

// Compressor works from the spray (line 4) until the thermostat stops it (line 13),
// and runs again from line 14 to the end.
S.on = t => {
  if (t >= line(4).s && t < line(13).s) return 1;
  if (t >= line(14).s) return 1;
  return 0;
};

// Coolant distance moved in points, starting with the spray (line 3).
S.flow = t => Math.max(0, t - line(3).s) * 120;

// Gas heats up in the compressor (lines 6-7), cools as it gives up heat (line 9).
S.hotK = t => rr(t, line(6).s, line(7).e) * (1 - 0.7 * rr(t, line(9).s, line(9).e));

// Heat flows from food and inside air into the cold coil (lines 2-5).
S.heatIn = t =>
  Math.min(rr(t, line(2).s, line(2).s + 0.6), 1 - rr(t, line(5).e, line(5).e + 0.6));

// Heat leaves the black coil into the kitchen (line 8 onward).
S.heatOut = t => rr(t, line(8).s, line(8).s + 0.6);

// Coolant boils into gas in the evaporator (lines 4-5), stays gas until the condenser (line 9).
S.boil = t =>
  rr(t, line(4).e, line(5).s + 1) * (1 - rr(t, line(9).s, line(9).e));

// Freezing from the spray (line 4), warm during compression (6-7), freezing again after the valve (line 11).
S.cold = t => {
  const first = rr(t, line(4).s, line(4).s + 1) * (1 - rr(t, line(6).s, line(7).e));
  const again = rr(t, line(11).s, line(11).e);
  return Math.max(first, again);
};

} catch (e) { ROLE_ERRORS.sheet = 'sheet: ' + e.message; }
try { (() => {
function draw(g, t) {
  const F = S.geo.fridge;

  // Ground first, far to near.
  g.ground(1250, "#7cc36a", { hill: 30 });

  g.at({ id: "fridge" }, g => {
    // Cabinet walls, cut open at the front.
    g.rect(F.x, F.y, F.w, F.h, { fill: S.col.fridge, round: 40, line: 10, color: "#9aa6b2" });

    // Open inside cavity.
    g.rect(540, 670, 620, 720, { fill: "#e8f3fa", round: 28, line: 0 });

    // Shelf inside the cavity.
    g.rect(540, 820, 580, 14, { fill: "#b7c4cf", round: 6, line: 0 });
  });
}

if (typeof draw === 'function') __d["shell"] = draw; if (typeof drawTop === 'function') __top["shell"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["shell"] = 'the file of shell throws: ' + e.message; }
try { (() => {
// Food: the warm bowl of soup inside the fridge, and the thermostat on the inside right wall.

function draw(g, t) {
  // The bowl of soup, bottom left inside the cabinet
  g.at({ id: "food", x: S.geo.food.x, y: S.geo.food.y }, g => {
    // bowl body
    g.oval(0, 30, 300, 120, { fill: S.col.food });
    // soup surface
    g.oval(0, 0, 260, 50, { fill: light(S.col.food) });
    // steam rises more while heat leaves the food (lines 2-5)
    const a = 0.4 + 0.6 * S.heatIn(t);
    for (let i = -1; i <= 1; i++) {
      const x = i * 60;
      const wob = Math.sin(t * 4 + i) * 10;
      g.line(
        [[x, -30], [x + wob, -70], [x - wob, -110]],
        { w: 8, color: tint("#ffffff", S.col.heat, 0.3), soft: true, a }
      );
    }
  });

  // The thermostat on the inside right wall
  // Its dial turns smoothly and its body gives a small click when it switches
  // (stops the compressor at line 13, starts it again at line 14).
  let k;
  if (t < line(13).s) k = S.on(t);
  else if (t < line(14).s) k = 1 - ease(t, line(13).s, line(13).s + 0.6);
  else k = ease(t, line(14).s, line(14).s + 0.6);

  const click = bump(t, line(13).s, 0.5) + bump(t, line(14).s, 0.5);
  const sc = 1 + 0.06 * click;

  g.at({ id: "thermostat", x: S.geo.thermostat.x, y: S.geo.thermostat.y, sx: sc, sy: sc }, g => {
    // body
    g.rect(0, 0, 90, 120, { fill: "#eef2f5", round: 14 });
    // dial
    g.circle(0, -20, 26, { fill: "#ffffff" });
    // needle turns smoothly: up when running, down when stopped
    const deg = mix(-120, 120, k);
    const rad = (deg * Math.PI) / 180 - Math.PI / 2;
    g.line(
      [[0, -20], [Math.cos(rad) * 20, -20 + Math.sin(rad) * 20]],
      { w: 6, color: S.col.label }
    );
    // indicator lamp: colour slides from hot (running) to cold (resting)
    g.circle(0, 42, 11, { fill: tint(S.col.cold, S.col.hot, k) });
  });
}

if (typeof draw === 'function') __d["food"] = draw; if (typeof drawTop === 'function') __top["food"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["food"] = 'the file of food throws: ' + e.message; }
try { (() => {
function draw(g, t) {
  const cold = S.cold(t);
  const boil = S.boil(t);
  const e = S.geo.evaporator;

  g.at({ x: e.x, y: e.y, id: "evaporator" }, g => {
    // Serpentine cold coil, 520 wide, centred on its own 0, 0
    const pts = [];
    for (let i = 0; i <= 8; i++) pts.push([-260 + i * 65, i % 2 ? 50 : -50]);
    g.line(pts, { w: 20, color: S.col.evaporator, soft: true });

    // Frost grows on the coil while it is freezing
    if (cold > 0.05) {
      for (let i = 0; i < pts.length; i++) {
        const [x, y] = pts[i];
        g.circle(x, y - 22, (14 + 6 * cold) * cold + 4, { fill: "rgba(255,255,255,0.85)", line: 0 });
      }
    }

    // Coolant boiling into gas: bubbles rise while it boils
    if (boil > 0.05) {
      for (let i = 0; i < 5; i++) {
        const k = (t * 1.5 + i * 0.2) % 1;
        g.circle(-220 + i * 110, 20 - k * 60, 9 * boil, { fill: "#dff0f7", line: 0 });
      }
    }
  });
}

function drawTop(g, t) {
  const e = S.geo.evaporator;
  g.label("evaporator", [e.x, e.y], [0, -175], { at: at("spray") });
}

if (typeof draw === 'function') __d["evaporator"] = draw; if (typeof drawTop === 'function') __top["evaporator"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["evaporator"] = 'the file of evaporator throws: ' + e.message; }
try { (() => {
// Compressor: the humming box at the bottom. Spins when on, glows hot when the gas is squeezed.
// From line 13 it visibly slows, dims and stops as the thermostat switches it off;
// from line 14 it visibly wakes up again and starts to spin.
function draw(g, t) {
  const c = S.geo.compressor;
  const on = S.on(t);
  const hot = S.hotK(t);

  const a = line(13).s;
  const b = line(13).e;
  const k13 = rr(t, a, b);
  const restart = rr(t, line(14).s, line(14).s + 0.6);

  // how much the machine is running: 1 = full, 0 = stopped
  let running;
  if (t < a) running = on ? 1 : 0;
  else if (t < b) running = 1 - k13;
  else running = on ? restart : 0;

  const shake = running > 0.01 ? wave(t, 0.08, 3) * running : 0;

  // fan angle: full speed before line 13, slows to a stop over line 13, spins again from line 14
  const D = b - a;
  const F = k => k - k * k * k + (k * k * k * k) / 2; // integral of the slowing speed
  let spin;
  if (t < a) spin = t * 720;
  else if (t < b) spin = 720 * (a + D * F(k13));
  else spin = 720 * (a + D * 0.5) + (on ? (t - line(14).s) * 720 * restart : 0);

  // body dims as it stops, lights back up as it restarts
  let dimK;
  if (t < a) dimK = on ? 0 : 1;
  else if (t < b) dimK = k13;
  else dimK = on ? 1 - restart : 1;

  const RED = "#d62828";

  // whole machine drawn 1.2 times bigger, placed so it stays above the subtitles
  g.at({ x: c.x, y: 1170, s: 1.2, id: "compressor" }, g => {
    // feet on the floor of the machine
    g.rect(-150, 118, 40, 30, { fill: "#333", round: 6 });
    g.rect(150, 118, 40, 30, { fill: "#333", round: 6 });

    // pipe ports where the coolant enters and leaves
    g.circle(-200, 0, 26, { fill: "#4d5560" });
    g.circle(200, 0, 26, { fill: "#4d5560" });

    // hot glow while the gas is squeezed
    if (hot > 0.05) {
      g.glow(60, 0, 90 + 110 * hot, S.col.hot);
    }

    // main body, red, fades to dark as it stops, shakes while running
    const body = tint(RED, dark(RED), dimK);
    g.rect(shake, 0, 400, 200, {
      fill: [light(body), body],
      round: 30,
      shade: true,
    });

    // cylinder that holds the gas, tinted hot as the gas is squeezed
    const cyl = tint(RED, S.col.hot, hot);
    g.circle(60 + shake, 0, 62, { fill: cyl, shade: true });

    // motor fan on the left, turning while running, slowing to a stop over line 13
    g.circle(-90 + shake, 0, 62, { fill: "#4d5560" });
    for (let i = 0; i < 3; i++) {
      const ang = ((spin + i * 120) * Math.PI) / 180;
      g.line(
        [
          [-90 + shake, 0],
          [-90 + shake + Math.cos(ang) * 50, Math.sin(ang) * 50],
        ],
        { w: 12, color: "#c9d1db" }
      );
    }
    g.circle(-90 + shake, 0, 10, { fill: "#c9d1db" });
  });

  // label, shown while the compressor works (line 6), kept inside the picture
  g.label("pump", [c.x, 1170], [0, -150], { at: line(6).s });
}

if (typeof draw === 'function') __d["compressor"] = draw; if (typeof drawTop === 'function') __top["compressor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["compressor"] = 'the file of compressor throws: ' + e.message; }
try { (() => {
// Condenser: the black hot coil on the back of the fridge.
function draw(g, t) {
  const c = S.geo.condenser;
  const hot = S.hotK(t);
  const out = S.heatOut(t);
  // warm pulse during line 15: the back of the fridge feels warm
  const warm = bump(t, line(15).s, line(15).e - line(15).s);
  const fin = tint(S.col.condenser, S.col.hot, Math.min(1, hot * 0.6 + warm * 0.5));

  g.at({ id: "condenser" }, g => {
    // the coil body, turning orange-red as the gas gets hot
    g.rect(c.x, c.y, c.w, c.h, { fill: fin, round: 12 });

    // the zigzag pipe across the body
    const pts = [];
    const top = c.y - c.h / 2 + 30;
    const step = (c.h - 60) / 10;
    for (let i = 0; i <= 10; i++) {
      pts.push([c.x + (i % 2 ? 26 : -26), top + i * step]);
    }
    g.line(pts, { w: 10, color: "#111111", soft: true });

    // heat leaving into the room, to the right of the coil
    if (out > 0) {
      for (let i = 0; i < 3; i++) {
        const y = c.y - 200 + i * 200;
        g.arrow([1000, y], [1035, y], { draw: out, color: S.col.heat, w: 14 });
      }
    }

    // during line 15: extra heat arrows slide out from the coil and pulse
    if (warm > 0) {
      const slide = (t - line(15).s) * 60;
      for (let i = 0; i < 4; i++) {
        const y = c.y - 300 + i * 200;
        const x0 = 1000 - (slide % 60) + i * 8;
        g.arrow([x0 - 30, y], [x0 + 10, y], { draw: warm, color: S.col.heat, w: 14 });
      }
    }
  });
}

function drawTop(g, t) {
  const c = S.geo.condenser;
  g.label("hot coil", [c.x, c.y], [0, -420], { at: at("leaks") });
}

if (typeof draw === 'function') __d["condenser"] = draw; if (typeof drawTop === 'function') __top["condenser"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["condenser"] = 'the file of condenser throws: ' + e.message; }
try { (() => {
// Role: valve. The very narrow tube (expansion valve) between the condenser and the cold coil.
function draw(g, t) {
  const v = S.geo.valve;
  const c = S.cold(t);            // 0 = warm, 1 = freezing
  const warm = S.col.hot;
  const cold = S.col.cold;
  const pipeCol = tint(warm, cold, c);

  g.at({ id: "valve" }, g => {
    // small cold halo around the narrow tube, kept inside the top band, fades in after line 11
    g.at({ x: v.x, y: v.y, a: c }, g => {
      g.circle(0, 0, 50, { fill: cold, line: 0 });
    });

    // the pipe run through the valve, colour turns from hot to cold
    g.line([[600, 240], [800, 240]], { w: 26, color: pipeCol, soft: true });

    // the valve body: a narrow block
    g.rect(v.x, v.y, v.w, v.h, { fill: S.col.valve, round: 10 });

    // the very narrow slit the coolant squirts through
    g.rect(v.x, v.y, 26, 8, { fill: "#2b2f35", round: 4 });

    // coolant squirting through, only while the compressor-driven flow runs
    stream(g, [[600, 240], [800, 240]], {
      n: 7,
      moved: S.flow(t),
      draw: (g, i, k) => {
        g.circle(0, 0, 9, { fill: S.col.coolant, line: 0 });
      },
    });
  });
}

function drawTop(g, t) {
  g.label("tiny opening", [700, 240], [0, -70], { at: at("squirts") });
}

if (typeof draw === 'function') __d["valve"] = draw; if (typeof drawTop === 'function') __top["valve"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["valve"] = 'the file of valve throws: ' + e.message; }
try { (() => {
function draw(g, t) {
  const P = S.geo.pipes;
  const num = (v, fallback) => (typeof v === "number" && Number.isFinite(v) ? v : fallback);
  const moved = Math.max(0, num(S.flow(t), 0));
  const hot = Math.min(1, Math.max(0, num(S.hotK(t), 0)));
  const coldSide = S.col.cold;
  const warm = tint(S.col.cold, S.col.hot, hot) || S.col.hot;
  const liquid = tint(S.col.hot, S.col.cold, 0.4) || S.col.coolant;

  g.at({ id: "coolant" }, g => {
    // Low-pressure return: evaporator to compressor
    pipe(g, P.evapToComp, { w: 70, full: 1, moved, color: coldSide });
    stream(g, P.evapToComp, {
      n: 9, moved,
      draw: (g, i, k) => g.circle(0, 0, 14, { fill: S.col.cold })
    });

    // High-pressure hot side: compressor to condenser
    pipe(g, P.compToCond, { w: 70, full: 1, moved, color: warm });
    stream(g, P.compToCond, {
      n: 9, moved,
      draw: (g, i, k) => g.circle(0, 0, 14, { fill: S.col.hot })
    });

    // Condenser to valve: liquid cooling down
    pipe(g, P.condToValve, { w: 70, full: 1, moved, color: liquid });
    stream(g, P.condToValve, {
      n: 9, moved,
      draw: (g, i, k) => g.circle(0, 0, 14, { fill: S.col.coolant })
    });

    // Very narrow valve tube back into the evaporator
    pipe(g, P.valveToEvap, { w: 40, full: 1, moved, color: coldSide });
    stream(g, P.valveToEvap, {
      n: 5, moved,
      draw: (g, i, k) => g.circle(0, 0, 10, { fill: S.col.cold })
    });
  });
}

function drawTop(g, t) {
  g.label("hot gas", [560, 210], [0, 0], { at: at("7:hotter") });
}

if (typeof draw === 'function') __d["coolant"] = draw; if (typeof drawTop === 'function') __top["coolant"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["coolant"] = 'the file of coolant throws: ' + e.message; }
try { (() => {
// Role: heat. Orange arrows from the food and inside air into the cold coil,
// and from the black coil out into the kitchen.
function rrH(t, a, b) {
  const k = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return k * k * (3 - 2 * k);
}

function draw(g, t) {
  const kIn = S.heatIn(t);
  const kOut = S.heatOut(t);
  // Heat shown from the start: orange arrows leave the cabinet (line 1).
  const kIntro = rrH(t, line(1).s, line(1).s + 0.6) * (1 - rrH(t, line(1).e - 0.5, line(1).e));

  g.at({ id: "heat" }, g => {
    // Line 1: heat moves out of the fridge, shown from the first second.
    if (kIntro > 0.01) {
      for (const y of [420, 600, 780]) {
        g.arrow([880, y], [1030, y], { bend: 0, draw: kIntro, color: S.col.heat, w: 16 });
      }
    }

    // Heat from the warm food and inside air, rising into the cold coil (lines 2-5).
    if (kIn > 0.01) {
      const starts = [
        [330, 880], [400, 880], [470, 880],
        [620, 800], [700, 800],
      ];
      for (const [x, y] of starts) {
        g.arrow([x, y], [x, 520], { bend: 0, draw: kIn, color: S.col.heat, w: 16 });
      }
    }

    // Heat leaving the black coil into the kitchen (line 8 onward).
    if (kOut > 0.01) {
      for (const y of [420, 600, 780]) {
        g.arrow([940, y], [1035, y], { bend: 0, draw: kOut, color: S.col.heat, w: 16 });
      }
    }
  });
}

if (typeof draw === 'function') __d["heat"] = draw; if (typeof drawTop === 'function') __top["heat"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["heat"] = 'the file of heat throws: ' + e.message; }
try { (() => {
// Labels only: at most 7 short labels, each timed to its line.
function drawTop(g, t) {
  g.label("cabinet", [300, 210], [0, 0], { at: line(1).s });
  g.label("refrigerant", [160, 800], [150, -40], { at: line(3).s });
  g.label("evaporator", [540, 430], [0, -110], { at: line(4).s });
  g.label("motor", [540, 1200], [0, -130], { at: line(6).s });
  g.label("condenser", [960, 760], [-150, 0], { at: line(8).s });
  g.label("valve", [700, 240], [0, -60], { at: line(10).s });
  g.label("switch", [790, 600], [0, -90], { at: line(13).s });
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = 'the file of labels throws: ' + e.message; }
scene(0, TIMES.length, (g, t) => { g.fill('#f1e6d2'); for (const [set, list] of [[__d, ["shell", "food", "evaporator", "compressor", "condenser", "valve", "coolant", "heat", "labels"]], [__top, ["shell", "food", "evaporator", "compressor", "condenser", "valve", "coolant", "heat", "labels"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = 'the file of ' + n + ' throws: ' + e.message; } finally { g.c.restore(); } } });
