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
