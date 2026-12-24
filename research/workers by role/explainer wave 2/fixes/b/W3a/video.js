globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
const ramp = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const active = (t, a, b) => Math.max(0, Math.min(t, b) - a);

S.geo = {
  fridge: { x: 540, y: 630, w: 600, h: 740 },
  food: { x: 540, y: 800, w: 300, h: 120 },
  thermostat: { x: 740, y: 380, w: 120, h: 160 },
  evaporator: { x: 540, y: 420, w: 440, h: 150 },
  compressor: { x: 540, y: 1200, w: 380, h: 220 },
  condenser: { x: 955, y: 630, w: 110, h: 660 },
  valve: { x: 300, y: 1050, w: 40, h: 180 },
  pipes: {
    evapToComp: [[700, 495], [700, 1090]],
    compToCond: [[730, 1180], [960, 1180], [960, 960]],
    condToValve: [[955, 300], [955, 220], [120, 220], [120, 960], [300, 960]],
    valveToEvap: [[300, 960], [300, 420], [320, 420]]
  },
  labels: {
    top: [540, 200],
    left: [120, 600],
    right: [1000, 300],
    bottom: [540, 1330]
  }
};

S.col = {
  cold: "#3a8fd8",
  hot: "#e8502e",
  heat: "#ff9a2e",
  pipe: "#7a8590",
  black: "#1c1c1c",
  fridge: "#f2f4f6",
  food: "#e8a04a",
  ground: "#d8d2c4",
  text: "#1a1a1a"
};

// compressor runs from the coolant start, stops while the thermostat is off (line 13 to 14)
S.on = t => {
  const runA = t >= line(3).s && t < line(13).s;
  const runB = t >= line(14).s;
  return runA || runB ? 1 : 0;
};

// coolant distance moved, 120 points per second while circulating
S.flow = t =>
  120 * (active(t, line(3).s, line(13).s) + active(t, line(14).s, Infinity));

// gas is hot from compression until it has lost its heat
S.hotK = t =>
  ramp(t, line(6).s, line(7).e) * (1 - ramp(t, line(9).s, line(9).e));

// heat from food and inside air enters the cold coil while the compressor runs
S.heatIn = t => S.on(t) * ramp(t, line(4).s, line(5).e);

// heat leaves through the black coil once the gas is hot
S.heatOut = t => S.on(t) * ramp(t, line(8).s, line(8).e);

// spray boils into gas in the evaporator, until the gas condenses again
S.boil = t =>
  ramp(t, line(5).s, line(5).e) * (1 - ramp(t, line(9).s, line(9).e));

// inside gets cold from the freezing spray, dipping while the gas is hot
S.cold = t =>
  ramp(t, line(4).s, line(4).e) * (1 - S.hotK(t));

} catch (e) { ROLE_ERRORS.sheet = 'sheet: ' + e.message; }
try { (() => {
function draw(g, t) {
  g.fill(["#fbfaf7", "#ece8df"]);
  g.ground(1250, S.col.ground, { hill: 0 });

  g.at({ id: "fridge" }, g => {
    // cabinet body, cut open
    g.rect(S.geo.fridge.x, S.geo.fridge.y, S.geo.fridge.w, S.geo.fridge.h, {
      fill: S.col.fridge,
      round: 28,
      shade: true
    });
    // inside cavity, the open part
    g.rect(540, 630, 520, 640, {
      fill: ["#dfe9f1", "#c6d6e3"],
      round: 18
    });
    // cut edge of the wall
    g.rect(540, 630, 520, 640, {
      fill: null,
      line: 6,
      color: "#9aa8b5",
      round: 18
    });
    // shelf inside
    g.rect(540, 720, 500, 16, {
      fill: "#c9d3dc",
      round: 6
    });
  });
}

if (typeof draw === 'function') __d["shell"] = draw; if (typeof drawTop === 'function') __top["shell"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["shell"] = 'the file of shell throws: ' + e.message; }
try { (() => {
// Food and thermostat parts only. Other workers draw the rest of the scene.
function draw(g, t) {
  // Local copy so this file does not depend on the shared sheet's scope.
  const ramp = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));

  const f = S.geo.food;
  const th = S.geo.thermostat;

  // The warm bowl of soup inside the fridge. Steam rises while it gives its heat away (line 2).
  const steamK = ramp(t, line(2).s, line(2).e);
  const steamFade = 1 - ramp(t, line(2).e, line(2).e + 2);
  const steamAlpha = Math.max(0, steamK * steamFade);

  g.at({ id: "food" }, g => {
    // Bowl body: bottom half of a wide round bowl with a flat rim.
    const bowl = [];
    for (let i = 0; i <= 16; i++) {
      const a = (i / 16) * Math.PI;
      bowl.push([f.x - 150 * Math.cos(a), f.y + 10 + 70 * Math.sin(a)]);
    }
    g.shape([[f.x - 150, f.y - 40], ...bowl, [f.x + 150, f.y - 40]], {
      fill: ["#f4f6f8", "#d9dee3"],
      soft: true
    });

    // Soup surface, warm orange.
    g.oval(f.x, f.y - 40, 280, 44, { fill: [light(S.col.food), S.col.food] });

    // Soup chunks so the warm food reads clearly.
    g.circle(f.x - 60, f.y - 42, 14, { fill: "#c96b2c" });
    g.circle(f.x + 40, f.y - 38, 11, { fill: "#c96b2c" });
    g.circle(f.x + 5, f.y - 46, 9, { fill: "#f3c27a" });

    // Steam: wavy lines rising from the soup, orange-red for warmth.
    if (steamAlpha > 0) {
      const col = `rgba(232,80,46,${steamAlpha.toFixed(3)})`;
      for (let i = -1; i <= 1; i++) {
        const x0 = f.x + i * 70;
        const wob = wave(t, 1.2, 14);
        g.line(
          [
            [x0, f.y - 70],
            [x0 + wob, f.y - 110],
            [x0 - wob, f.y - 150]
          ],
          { w: 10, color: col, soft: true }
        );
      }
    }
  });

  // Thermostat on the inside wall, enlarged so it reads clearly.
  // Its dial turns cold-to-warm; the light shows the compressor state.
  const on = S.on(t);
  const lightCol = on ? S.col.hot : S.col.cold;

  // Dial turns from cold to warm as the thermostat acts:
  // line 13 (stops the compressor) turns it toward cold, line 14 (starts it) turns it back to warm.
  const turnToCold = ramp(t, line(13).s, line(13).e);
  const turnToWarm = ramp(t, line(14).s, line(14).e);
  const needle = -50 + 100 * on + (-100 * turnToCold + 100 * turnToWarm) * 0; // base state from on
  const dialTurn = (-50 + 100 * turnToWarm - 100 * turnToCold) * (1 - on) + (50 - 100 * turnToCold + 100 * turnToWarm) * on;

  // Glow pulse while the thermostat acts (lines 13 and 14).
  const actK = Math.max(turnToCold, turnToWarm);

  // Whole thermostat nudges and tilts while it acts, so the change is seen.
  const pressK = Math.sin(Math.PI * actK);
  const tiltDeg = 6 * pressK * (turnToWarm > 0 && turnToCold === 0 ? 1 : -1);

  g.at({ x: th.x, y: th.y - 14 * pressK, s: 1.5, r: tiltDeg, id: "thermostat" }, g => {
    if (actK > 0) {
      g.glow(0, 0, 110, `rgba(58,143,216,${(0.35 * actK).toFixed(3)})`);
    }

    g.rect(0, 0, th.w, th.h, { fill: ["#ffffff", "#e6eaee"], round: 14 });
    g.circle(0, -20, 42, { fill: "#fafafa", line: 6, color: S.col.text });

    // Needle on the dial, turning with the thermostat action.
    const rad = (dialTurn - 90) * Math.PI / 180;
    g.line(
      [
        [0, -20],
        [Math.cos(rad) * 34, -20 + Math.sin(rad) * 34]
      ],
      { w: 8, color: S.col.black }
    );

    // Status light: blue while cooling, orange-red while the compressor runs.
    g.circle(0, 58, 14, { fill: lightCol });
  });
}

if (typeof draw === 'function') __d["food"] = draw; if (typeof drawTop === 'function') __top["food"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["food"] = 'the file of food throws: ' + e.message; }
try { (() => {
function draw(g, t) {
  const ramp = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
  const on = S.on(t);
  const cold = S.cold(t);
  const boil = S.boil(t);
  const spray = ramp(t, line(4).s, line(5).e) * (1 - ramp(t, line(5).e, line(5).e + 0.4));
  const drawK = ramp(t, line(4).s, line(4).e);

  g.at({ id: "evaporator" }, g => {
    // soft cold glow around the coil
    g.glow(540, 420, 260, "rgba(58,143,216," + (0.12 + 0.25 * cold).toFixed(3) + ")");

    // the coil: a serpentine blue pipe inside the fridge
    const coil = [[330, 360], [750, 360], [750, 420], [330, 420], [330, 480], [750, 480]];
    g.line(coil, { w: 34, color: S.col.cold, soft: true, draw: drawK });
    g.line(coil, { w: 10, color: light(S.col.cold), soft: true, draw: drawK });

    // frost on the coil, grows while the inside gets cold
    const frostA = (0.15 + 0.6 * cold).toFixed(3);
    for (let i = 0; i < 12; i++) {
      const x = 345 + i * 35;
      const y = i % 2 === 0 ? 352 : 488;
      g.circle(x, y, 14 + 6 * cold, { fill: "rgba(220,242,255," + frostA + ")", line: 0 });
    }

    // freezing spray droplets moving along the coil
    for (let i = 0; i < 7 && spray > 0; i++) {
      const p = ((t - line(4).s) * 0.35 + i / 7) % 1;
      const x = 330 + 420 * p;
      const y = [360, 420, 480][i % 3];
      g.circle(x, y, 9, { fill: light(S.col.cold), line: 0, a: spray });
    }

    // gas bubbles rising while the spray boils
    for (let i = 0; i < 6 && boil > 0; i++) {
      const p = ((t - line(5).s) * 0.3 + i / 6) % 1;
      const x = 380 + i * 60;
      const y = 480 - 120 * p;
      g.circle(x, y, 9 + 4 * p, { fill: "rgba(255,255,255," + (0.8 * boil).toFixed(3) + ")", line: 0 });
    }
  });
}

function drawTop(g, t) {
  g.label("evaporator", [540, 420], [0, -110], { at: at("freezing") });
  g.label("vapour forming", [540, 420], [0, 110], { at: at("drinks") });
}

if (typeof draw === 'function') __d["evaporator"] = draw; if (typeof drawTop === 'function') __top["evaporator"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["evaporator"] = 'the file of evaporator throws: ' + e.message; }
try { (() => {
function draw(g, t) {
  // local helpers (the shared sheet's ramp/active are not visible in this file)
  const rampK = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
  const activeK = (t, a, b) => Math.max(0, Math.min(t, b) - a);

  const hot = S.hotK(t);

  // how fast the machine runs: full speed while on, easing down over line 13, up again at line 14
  let run = 0;
  if (t >= line(3).s && t < line(13).e) run = 1 - rampK(t, line(13).s, line(13).e);
  if (t >= line(14).s) run = rampK(t, line(14).s, line(14).s + 0.6);

  // turning angle: keeps counting while running, slows to a stop in line 13, stays still while off
  const a13 = line(13).s, b13 = line(13).e;
  const k13 = rampK(t, a13, b13);
  const turnedIn13 = (b13 - a13) * (k13 - (k13 * k13) / 2);
  const turned = 240 * (activeK(t, line(3).s, a13) + turnedIn13 + activeK(t, line(14).s, Infinity));

  const shake = Math.sin(t * 90) * 2.5 * run;
  const piston = Math.sin(t * 90) * 30 * run;
  const lampColor = run > 0.5 ? S.col.hot : S.col.cold;

  // the main part: bigger (1.3 times) and red, moved up so its shadow stays above the subtitles
  g.at({ x: 540, y: 1170, s: 1.3, id: "compressor" }, g => {
    // shadow on the ground
    g.shape([[-200, 120], [200, 120], [215, 142], [-215, 142]], { fill: "rgba(0,0,0,.22)", line: 0 });

    // housing: red, glowing a little more orange-red while the gas is hot
    const body = tint("#b8281e", S.col.hot, 0.4 + hot * 0.4);
    g.rect(shake, 0, 380, 220, { fill: [light(body), dark(body)], round: 30 });

    // status lamp: orange-red while running, blue when stopped
    g.circle(150 + shake, -80, 20, { fill: lampColor });

    // cooling fins
    for (let i = 0; i < 6; i++) {
      const x = -150 + i * 60 + shake;
      g.line([[x, -90], [x, 90]], { w: 6, color: dark(body) });
    }

    // the crank gear: turns while running, slows and stops in line 13
    gear(g, { x: -80 + shake, y: 0, r: 70, turn: turned });

    // piston rod moving up and down while running, resting when stopped
    g.rect(80 + shake, piston, 90, 40, { fill: "#b8c0c8", round: 8 });
    g.rect(80 + shake, 0, 110, 170, { fill: null, line: 4, color: dark(body), round: 10 });

    // ports where the pipes meet the box
    g.circle(160, -110, 16, { fill: S.col.pipe });
    g.circle(190, -20, 16, { fill: tint(S.col.pipe, S.col.hot, hot) });
  });
}

function drawTop(g, t) {
  g.label("motor", [540, 1200], [-170, -170], { at: at("6:compressor") });
}

if (typeof draw === 'function') __d["compressor"] = draw; if (typeof drawTop === 'function') __top["compressor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["compressor"] = 'the file of compressor throws: ' + e.message; }
try { (() => {
// Condenser: the black hot coil on the back of the fridge.
function draw(g, t) {
  const c = S.geo.condenser;
  const hot = S.hotK(t);
  const k = S.heatOut(t);
  const col = tint(S.col.black, S.col.hot, hot);

  // Zigzag coil points, relative to the middle of the condenser
  const pts = [];
  for (let i = 0; i <= 7; i++) {
    pts.push([i % 2 ? 22 : -22, -330 + i * 90]);
  }

  // Coil sways slightly while heat leaves, so the picture acts with the line
  const sway = k * 6 * Math.sin(t * 4);

  g.at({ id: "condenser", x: c.x + sway, y: c.y }, g => {
    g.rect(0, 0, c.w, c.h, { fill: "#2a2a2a", round: 14 });
    g.line(pts, { w: 12, color: col, soft: true, draw: 1 });
    if (k > 0) {
      g.glow(0, 0, 260, S.col.hot);
    }
  });
}

if (typeof draw === 'function') __d["condenser"] = draw; if (typeof drawTop === 'function') __top["condenser"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["condenser"] = 'the file of condenser throws: ' + e.message; }
try { (() => {
function draw(g, t) {
  const V = S.geo.valve;
  const rp = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
  const flowing = S.on(t);
  const spray = S.boil(t);
  const k = S.flow(t) / 120;
  const cool = mix(0.2, 1, rp(t, line(10).s, line(11).e));
  const pulse = wave(t, 1.2, 6) * flowing;

  g.at({ id: "valve", x: V.x, y: V.y, s: 2 }, g => {
    // narrow tube body
    g.rect(0, 0, V.w, V.h, { fill: ["#b9c2cb", "#7a8590"], round: 12, line: 4 });
    // tight constriction rings
    g.rect(0, -40, V.w + 16, 14, { fill: "#5d6872", round: 6 });
    g.rect(0, 40, V.w + 16, 14, { fill: "#5d6872", round: 6 });
    // the very narrow outlet, pinched
    g.shape([[-8, -4], [8, -4], [8, 4], [-8, 4]], { fill: "#4a545d", line: 0 });

    // cold spray squirting out of the narrow tube
    if (spray > 0) {
      g.line([[0, -60], [4, -140], [30, -200]], {
        w: 14, color: tint("#9fd6ff", S.col.cold, cool), soft: true, draw: spray
      });
      g.circle(30, -200, 14 + pulse, { fill: S.col.cold });
    }

    // flow dots sliding through the pipe
    if (flowing > 0) {
      for (let i = 0; i < 4; i++) {
        const yy = 90 - ((S.flow(t) * 0.8 + i * 45) % 180);
        g.circle(0, yy, 7, { fill: S.col.cold, line: 0 });
      }
    }
  });
}

function drawTop(g, t) {
  const V = S.geo.valve;
  if (t >= line(10).s && t <= line(11).e) {
    g.label("valve", [V.x, V.y], [-220, -40], { at: at("narrow") });
  }
}

if (typeof draw === 'function') __d["valve"] = draw; if (typeof drawTop === 'function') __top["valve"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["valve"] = 'the file of valve throws: ' + e.message; }
try { (() => {
function draw(g, t) {
  const P = S.geo.pipes;
  const flow = S.flow(t);
  const cold = S.col.cold;
  const hot = S.col.hot;
  const warm = tint(hot, cold, 0.5);

  const run = (pts, color) => {
    pipe(g, pts, { w: 70, full: 1, moved: flow, color });
    stream(g, pts, {
      n: 9,
      moved: flow,
      draw: (g, i, k) => {
        g.circle(0, 0, 14, { fill: color });
      }
    });
  };

  g.at({ id: "coolant" }, g => {
    // cold gas returning from the evaporator to the compressor
    run(P.evapToComp, cold);
    // hot gas from the compressor to the condenser
    run(P.compToCond, hot);
    // warm liquid from the condenser to the valve
    run(P.condToValve, warm);
    // freezing spray from the valve back into the evaporator
    run(P.valveToEvap, cold);
  });
}

if (typeof draw === 'function') __d["coolant"] = draw; if (typeof drawTop === 'function') __top["coolant"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["coolant"] = 'the file of coolant throws: ' + e.message; }
try { (() => {
// heat: orange arrows and waves moving from the food and inside air into the cold coil,
// and from the black coil out into the kitchen. Only heat is drawn here.

function draw(g, t) {
  const G = S.geo;
  const rp = (x, a, b) => Math.min(1, Math.max(0, (x - a) / (b - a)));

  // the compressor runs from line 3 until line 13, and again from line 14
  const on = (t >= line(3).s && t < line(13).s) || t >= line(14).s ? 1 : 0;

  // heat from the warm food starts in line 1 and grows through line 2,
  // then fades as the cold coil takes it in (line 4)
  const foodK = rp(t, 0.2, 3.9) * (1 - rp(t, line(4).s, line(4).s + 0.6));

  // heat entering the cold coil while the compressor runs (lines 4 to 5)
  const inK = on * rp(t, line(4).s, line(5).e);

  // heat leaving the black coil into the kitchen (line 8)
  const outK = on * rp(t, line(8).s, line(8).e);

  // a small moving offset, so the heat is seen to travel
  const wig = Math.sin(t * 6) * 10;

  if (foodK > 0.001) {
    g.at({ id: "heat" }, g => {
      // waves rising from the warm food, into the inside air
      for (let i = 0; i < 3; i++) {
        const x = 460 + i * 80;
        const k = rp(foodK, i * 0.2, 1);
        g.line([[x, 730 - wig * 0.3], [x, 640 - wig * 0.3]], {
          w: 14, color: S.col.heat, soft: true, draw: k, dash: [20, 16]
        });
      }
      g.arrow([480, 730], [420, 540], {
        bend: -40, draw: foodK, color: S.col.heat, w: 16
      });
    });
  }

  if (inK > 0.001) {
    g.at({ id: "heat" }, g => {
      // from the inside air on the right of the cold coil into the coil
      g.arrow([760, 620], [700 + wig, 520], {
        bend: 50, draw: inK, color: S.col.heat, w: 16
      });
      // heat waves rising up into the cold coil underneath it
      for (let i = 0; i < 3; i++) {
        const x = 400 + i * 140;
        const k = rp(inK, i * 0.2, 1);
        g.line([[x, 580], [x, 500]], {
          w: 14, color: S.col.heat, soft: true, draw: k, dash: [20, 16]
        });
      }
    });
  }

  if (outK > 0.001) {
    g.at({ id: "heat" }, g => {
      // arrows leaving the black coil to the right, into the kitchen (kept inside x 40 to 1040)
      const ys = [520, 680, 840];
      for (let i = 0; i < ys.length; i++) {
        const k = rp(outK, i * 0.25, 1);
        g.arrow([1000, ys[i]], [1030 + wig * 0.2, ys[i] - 50], {
          bend: -20, draw: k, color: S.col.heat, w: 16
        });
      }
      // waves arcing up out of the top of the black coil
      for (let i = 0; i < 2; i++) {
        const x = 920 + i * 50;
        const k = rp(outK, 0.3 + i * 0.2, 1);
        g.line([[x, 270 - wig * 0.4], [x + 20, 220 - wig * 0.4]], {
          w: 14, color: S.col.heat, soft: true, draw: k, dash: [20, 16]
        });
      }
    });
  }
}

function drawTop(g, t) {
  // no labels from heat: the top part of the picture is left for the other workers
}

if (typeof draw === 'function') __d["heat"] = draw; if (typeof drawTop === 'function') __top["heat"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["heat"] = 'the file of heat throws: ' + e.message; }
try { (() => {
// Labels only. The parts are drawn elsewhere; these words name them while the picture shows them.
function draw(g, t) {
  // no parts drawn here
}

function drawTop(g, t) {
  // food: the warm bowl inside the fridge
  g.label("Food", [540, 800], [-230, 0], { at: line(2).s });

  // evaporator: the cold coil inside; label sits just below the coil, clear of the pipes
  g.label("Evaporator", [540, 420], [0, 140], { at: line(4).s });

  // coolant: what flows inside the pipes
  g.label("Coolant", [845, 1250], [0, 0], { at: line(4).s });

  // compressor: the humming machine at the bottom
  g.label("Compressor", [540, 1200], [-340, 0], { at: line(7).s });

  // condenser: the black hot coil on the back; label up and right, above the pipe
  g.label("Condenser", [955, 300], [-55, -140], { at: line(8).s });

  // valve: the very narrow tube; label moved left, clear of the motor and the pipes
  g.label("Valve", [300, 1050], [-110, 0], { at: line(10).s });

  // thermostat: the switch inside the fridge; label sits just above it, clear of the evaporator coil
  g.label("Thermostat", [740, 380], [0, -80], { at: line(12).s });
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = 'the file of labels throws: ' + e.message; }
scene(0, TIMES.length, (g, t) => { g.fill('#f1e6d2'); for (const [set, list] of [[__d, ["shell", "food", "evaporator", "compressor", "condenser", "valve", "coolant", "heat", "labels"]], [__top, ["shell", "food", "evaporator", "compressor", "condenser", "valve", "coolant", "heat", "labels"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = 'the file of ' + n + ' throws: ' + e.message; } finally { g.c.restore(); } } });
