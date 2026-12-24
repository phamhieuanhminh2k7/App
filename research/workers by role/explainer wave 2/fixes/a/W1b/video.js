const CL = { cold: "#2f86e0", pale: "#8fd0f5", hot: "#e8492b", heat: "#ff8a1f", ink: "#24303c" };
const LP = Math.PI * 2;

const evap = [[600,320],[160,320],[160,420],[560,420],[560,520],[160,520],[160,600],[600,600]];
const suction = [[600,600],[600,1140],[550,1160]];
const discharge = [[550,1240],[945,1240],[945,330],[900,330]];
const cond = [[900,330],[750,330],[750,430],[900,430],[900,530],[750,530],[750,630],[900,630],[900,730],[750,730],[750,830],[900,830],[900,930],[750,930],[750,1040]];
const coilPts = [];
for (let i = 0; i <= 48; i++) coilPts.push([670 + 30 * Math.sin(i / 48 * 4 * LP), 860 - i * 160 / 48]);
const valveP = [[750,1040],[670,1040]].concat(coilPts, [[670,270],[600,270],[600,320]]);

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
function tube(g, p, w, color) { g.line(p, { w: w + 10, color: CL.ink }); g.line(p, { w: w, color: color }); }

const stopT = () => at("13:stops");
const startT = () => at("14:starts");
function runTime(t) { return Math.min(t, stopT()) + Math.max(0, t - startT()); }
function running(t) { return t < stopT() || t >= startT(); }
function act(t, n) { return ease(t, line(n).s, line(n).s + 0.35) * (1 - ease(t, line(n).e, line(n).e + 0.3)); }

function heatArrow(g, a, b, t, phase, k) {
  if (k <= 0) return;
  const u = (t * 0.7 + phase) % 1;
  const p = mix(a, b, u * 0.55), q = mix(a, b, u * 0.55 + 0.45);
  g.at({ a: Math.min(1, Math.sin(u * Math.PI) * 1.8) * k }, g => g.arrow(p, q, { color: CL.heat, w: 16, bend: 18 }));
}

function fridge(g, t) {
  const warm = ease(t, stopT() + 0.6, startT()) * (1 - ease(t, startT() + 0.3, startT() + 3));
  g.at({ id: "fridge" }, g => {
    g.rect(375, 755, 650, 1070, { fill: "#eef2f5", round: 34 });
    g.rect(365, 670, 550, 820, { fill: tint("#cfe8fa", "#ffe2c4", warm), round: 16 });
    g.rect(365, 1185, 590, 175, { fill: "#55626e", round: 14 });
    g.line([[92,1030],[560,1030]], { w: 14, color: "#8aa4b8" });
    g.rect(150, 1305, 80, 36, { fill: CL.ink, round: 8 });
    g.rect(620, 1305, 80, 36, { fill: CL.ink, round: 8 });
  });
}

function soup(g, t) {
  const k = act(t, 2);
  const cool = ease(t, at("2:gives"), line(2).e);
  const s = 1.35 * (1 + k * (0.12 + 0.05 * Math.sin(t * 7)));
  g.at({ x: 300, y: 1024, s: s }, g => g.at({ x: -300, y: -1024 }, g => {
    g.at({ id: "food", x: 300, y: 1024, r: k * 3 * Math.sin(t * 6) }, g => g.at({ x: -300, y: -1024 }, g => {
      g.shape([[180,930],[420,930],[390,1000],[340,1024],[260,1024],[210,1000]], { fill: "#e8604c", soft: false });
      g.oval(300, 930, 240, 54, { fill: tint("#ff7a2a", "#f2b95a", cool) });
      g.circle(268 + 14 * Math.sin(t * 3) * k, 928, 12, { fill: "#6fae4a", line: 0 });
      g.circle(332 - 14 * Math.sin(t * 3) * k, 934, 14, { fill: "#d9534a", line: 0 });
      for (let i = 0; i < 4; i++) {
        const u = (t * 1.3 + i / 4) % 1;
        if (k > 0) g.circle(225 + i * 50, 934 - u * 10, 4 + 9 * u * k, { fill: "#ffd08a" });
      }
    }));
    g.at({ id: "heat" }, g => {
      for (let i = 0; i < 3; i++) {
        const x = 240 + i * 60, pts = [];
        for (let j = 0; j < 7; j++) pts.push([x + 16 * Math.sin(j * 1.3 - t * 4 + i), 895 - j * 22]);
        g.line(pts, { w: 12, color: CL.heat, soft: true });
      }
    });
  }));
}

function compressor(g, t) {
  const on = running(t);
  const shake = on ? Math.sin(t * 45) * 2.5 : 0;
  const sq = ease(t, at("6:squeezes") - 0.2, at("6:squeezes") + 0.6);
  g.at({ id: "compressor", x: 440 + shake, y: 1185 }, g => {
    g.rect(0, 82, 270, 24, { fill: CL.ink, round: 8 });
    g.shape([[-145,70],[-150,-20],[-105,-78],[0,-94],[105,-78],[150,-20],[145,70]], { fill: "#2d3742", soft: true });
    g.rect(0, -4, 220, 106, { fill: "#dfe7ee", round: 20 });
    const cyc = on ? (Math.sin(runTime(t) * 7) + 1) / 2 : 0;
    const px = -82 + cyc * 100;
    const col = tint(CL.pale, CL.hot, cyc * (0.4 + 0.6 * sq));
    for (let i = 0; i < 12; i++) {
      const x0 = px + 22, x = x0 + (98 - x0) * ((i % 4) + 0.5) / 4;
      g.circle(x, -34 + Math.floor(i / 4) * 30, 10, { fill: col, line: 0 });
    }
    g.rect(px, -4, 22, 92, { fill: "#66727e", round: 6 });
    g.line([[-108,-4],[px - 10,-4]], { w: 16, color: "#66727e" });
  });
}

function thermostat(g, t) {
  const on = running(t);
  g.line([[140,850],[140,1185],[290,1185]], { w: 8, color: CL.ink });
  if (t > line(13).s && on) {
    flow([[140,850],[140,1185],[290,1185]], t * 160, 120, (x, y) => g.circle(x, y, 9, { fill: "#ffd83d", line: 0 }));
  }
  const k = Math.max(act(t, 13), act(t, 14));
  const click = Math.max(bump(t, stopT(), 0.6), bump(t, startT(), 0.6));
  // needle: swings towards cold before the stop, towards warm before the start
  const a = keys(t, [line(13).s, 0.9], [stopT(), -0.9], [line(14).s, -0.7], [startT(), 0.9]);
  g.at({ id: "thermostat", x: 140, y: 760, s: 1 + k * (0.25 + 0.04 * Math.sin(t * 8)) + 0.18 * click, r: k * 4 * Math.sin(t * 10) }, g => {
    g.rect(0, 0, 90, 180, { fill: tint("#ffffff", "#ffe66b", click), round: 22 });
    g.circle(0, -38, 34, { fill: "#d5dde5" });
    g.line([[0,-38],[Math.sin(a) * 30, -38 - Math.cos(a) * 30]], { w: 9, color: CL.hot });
    g.circle(0, 45, 24, { fill: on ? "#39c463" : "#e8492b" });
    g.rect(0, on ? 38 : 52, 34, 14, { fill: "#ffffff", round: 6 });
  });
}

function condenser(g, t) {
  const k = Math.max(act(t, 8), act(t, 9), act(t, 15));
  const beat = 0.5 + 0.5 * Math.sin(t * 6);
  g.at({ id: "condenser", x: 825 + k * 7 * Math.sin(t * 9), y: 665, s: 1 + k * 0.05 * beat }, g => g.at({ x: -825, y: -665 }, g => {
    g.line([[750,300],[750,1060]], { w: 8, color: "#59636d" });
    g.line([[900,300],[900,1060]], { w: 8, color: "#59636d" });
    g.line(cond, { w: 40 + 10 * k * beat, color: "#15191e" });
    g.line(cond, { w: 22, color: tint("#a8321f", "#ff6a2a", k * beat) });
    if (k > 0.05) flow(cond, t * 180, 240, (x, y) => g.circle(x, y, 20 * k, { fill: "#ffd23d", line: 0 }));
  }));
}

function valve(g, t) {
  const k = Math.max(act(t, 10), act(t, 11));
  const cold = ease(t, at("11:drops"), at("11:freezing") + 0.5) * (1 - ease(t, line(12).s, line(12).s + 0.5));
  const beat = 0.5 + 0.5 * Math.sin(t * 9);
  g.at({ id: "valve", x: k * 6 * Math.sin(t * 14), y: 0 }, g => {
    tube(g, valveP, 9 + 7 * k * beat, tint("#f08a63", CL.cold, cold));
    g.line([[670,440],[670,270],[600,270],[600,320]], { w: 9 + 7 * k * beat, color: CL.cold });
    if (k > 0.05) flow(valveP, t * 260, 210, (x, y) => g.circle(x, y, 18 * k, { fill: y < 700 ? CL.pale : "#ffd0b0" }));
  });
}

function machine(g, t) {
  const d = runTime(t);
  fridge(g, t);
  soup(g, t);
  tube(g, suction, 22, CL.pale);
  tube(g, discharge, 22, CL.hot);
  g.at({ id: "evaporator" }, g => {
    tube(g, evap, 40, "#bfe4fb");
    for (let i = 0; i < 7; i++) g.flake(190 + i * 60, i % 2 ? 370 : 470, 13 + 3 * Math.sin(t * 3 + i));
  });
  condenser(g, t);
  valve(g, t);
  compressor(g, t);
  thermostat(g, t);
  g.at({ id: "coolant" }, g => {
    flow(evap, d * 130, 46, (x, y, u) => {
      if (u < 0.55) {
        for (let i = 0; i < 3; i++) g.circle(x + (i - 1) * 9, y + (i % 2 ? -9 : 7), 7 * (1 - u * 0.6), { fill: CL.cold, line: 0 });
      } else g.circle(x, y + 4 * Math.sin(t * 9 + u * 40), 8 + 8 * u, { fill: "#ffffff" });
    });
    flow(suction, d * 150, 55, (x, y) => g.circle(x, y, 10, { fill: "#ffffff" }));
    flow(discharge, d * 190, 42, (x, y) => g.circle(x, y, 9, { fill: "#ffd0b0" }));
    flow(cond, d * 110, 48, (x, y, u) => {
      if (u < 0.6) g.circle(x, y, 11 - u * 5, { fill: "#ffc09a" });
      else g.drop(x, y, 12);
    });
    flow(valveP, d * 170, 38, (x, y) => g.circle(x, y, 5, { fill: "#ffffff", line: 0 }));
  });
}

function extras(g, t) {
  g.at({ id: "heat" }, g => {
    const k2 = during(t, line(2).s, line(2).e + 0.3) ? land(t, "2:gives") : 0;
    if (k2 > 0) {
      heatArrow(g, [190,820], [130,630], t, 0, k2);
      heatArrow(g, [300,760], [310,610], t, 0.33, k2);
      heatArrow(g, [420,820], [500,640], t, 0.66, k2);
    }
    if (during(t, line(3).s, line(3).e)) {
      const k = land(t, "3:carries");
      for (let i = 0; i < 4; i++) if (k > 0) {
        const q = ptAt(suction, ((t * 230 + i * 150) % len(suction)));
        g.at({ a: k }, g => g.arrow([q[0] - 34, q[1] - 40], [q[0] - 34, q[1] + 45], { color: CL.heat, w: 18 }));
      }
    }
    if (during(t, line(5).s, line(6).s)) {
      const k = land(t, "5:drinks");
      heatArrow(g, [130,760], [190,610], t, 0, k);
      heatArrow(g, [300,750], [300,610], t, 0.3, k);
      heatArrow(g, [480,760], [440,610], t, 0.6, k);
      heatArrow(g, [380,210], [380,305], t, 0.15, k);
      heatArrow(g, [630,720], [520,615], t, 0.8, k);
    }
    let out = 0;
    if (t < line(2).s) out = land(t, "1:moves");
    else if (t >= line(8).s && t < line(10).s) out = land(t, "8:heat");
    else if (t >= line(12).s && t < stopT()) out = 1;
    else if (t >= startT()) out = land(t, startT());
    if (out > 0) {
      for (let i = 0; i < 5; i++) heatArrow(g, [915, 390 + i * 140], [1060, 350 + i * 140], t, i * 0.23, out);
      heatArrow(g, [780,310], [790,160], t, 0.1, out);
      heatArrow(g, [870,310], [890,160], t, 0.6, out);
    }
    if (during(t, line(12).s, line(13).s)) {
      const k = land(t, "12:hauls");
      heatArrow(g, [200,700], [240,610], t, 0, k);
      heatArrow(g, [440,760], [420,630], t, 0.5, k);
    }
  });
  if (during(t, line(4).s, line(5).s) || during(t, line(11).s, line(12).s)) {
    const k = t < line(6).s ? land(t, "4:spray") : land(t, "11:freezing");
    if (k > 0) for (let i = 0; i < 14; i++) {
      const u = (t * 1.5 + rnd(i)) % 1;
      g.at({ id: "coolant", a: k * (1 - u) }, g => g.circle(600 - u * 190, 320 + (rnd(i + 30) - 0.5) * 130 * u, 9, { fill: CL.cold, line: 0 }));
    }
    if (t > line(11).s) for (let i = 0; i < 5; i++) g.at({ a: k }, g => g.flake(200 + i * 85, 225 + (i % 2) * 20, 24));
  }
  if (during(t, line(6).s, line(7).s)) {
    const k = land(t, "6:squeezes");
    if (k > 0) g.at({ a: k }, g => {
      g.arrow([220,1110], [300,1150], { color: CL.ink, w: 16 });
      g.arrow([660,1110], [580,1150], { color: CL.ink, w: 16 });
    });
  }
  if (during(t, stopT(), startT())) g.cross(440, 1185, 70, land(t, stopT()));
  if (during(t, line(15).s, TIMES.length + 1)) {
    const k = land(t, "15:back", "out", 0.6);
    if (k > 0) {
      g.glow(900, 690, 170, "rgba(255,120,40,.55)");
      g.at({ x: mix(1280, 915, k), y: 690 }, g => {
        g.rect(235, 25, 210, 130, { fill: "#4a78c2", round: 30 });
        g.rect(85, 15, 130, 150, { fill: "#f1bf95", round: 50 });
        for (let i = 0; i < 4; i++) g.rect(28, -45 + i * 37, 90, 34, { fill: "#f1bf95", round: 17 });
        g.rect(75, -75, 45, 80, { fill: "#f1bf95", round: 22 });
      });
    }
  }
}

const VIEW = { x: 530, y: 955, zoom: 1.03 };
function screenPt(p) { return [(p[0] - VIEW.x) * VIEW.zoom + 540, (p[1] - VIEW.y) * VIEW.zoom + 960]; }
function tag(g, t, text, p, pos, a, b) {
  if (!during(t, a, b)) return;
  const s = screenPt(p);
  g.label(text, s, [pos[0] - s[0], pos[1] - s[1]], { at: a, size: 54 });
}
function zoomSpot(g, t, a, b, pos, r, target, draw) {
  if (!during(t, a, b)) return;
  const k = pop(t, a + 0.15);
  if (k <= 0.01) return;
  g.lens(pos[0], pos[1], r * k, draw, { to: screenPt(target) });
}

function spray(g, t, frost) {
  g.rect(0, 0, 600, 600, { fill: "#e3f3fd", line: 0 });
  g.rect(180, 0, 180, 80, { fill: "#f08a63" });
  g.rect(70, 0, 50, 150, { fill: "#bfe4fb" });
  for (let i = 0; i < 34; i++) {
    const u = (t * 1.2 + rnd(i)) % 1;
    g.circle(70 - u * 270, (rnd(i + 50) - 0.5) * (40 + 300 * u), 14 - 5 * u, { fill: CL.cold, line: 0 });
  }
  if (frost) for (let i = 0; i < 5; i++) g.flake(-140 + i * 70, i % 2 ? 140 : -140, 30);
}
function boil(g, t) {
  g.rect(0, 0, 600, 600, { fill: "#e3f3fd", line: 0 });
  g.rect(0, 0, 600, 210, { fill: "#bfe4fb" });
  for (let i = 0; i < 10; i++) {
    const u = (t * 0.4 + i / 10) % 1;
    const x = -240 + u * 480, y = (rnd(i) - 0.5) * 120;
    if (u < 0.5) g.drop(x, y, 26);
    else g.circle(x, y, 20 + 24 * (u - 0.5), { fill: "#ffffff" });
  }
  for (let i = 0; i < 3; i++) {
    heatArrow(g, [-120 + i * 120, -230], [-120 + i * 120, -60], t, i * 0.3, 1);
    heatArrow(g, [-120 + i * 120, 230], [-120 + i * 120, 60], t, i * 0.3 + 0.5, 1);
  }
}
function squeeze(g, t) {
  g.rect(0, 0, 600, 600, { fill: "#dfe7ee", line: 0 });
  const k = ease(t, at("6:squeezes") - 0.1, at("6:squeezes") + 1.6);
  const px = mix(-180, 40, k);
  const col = tint(CL.pale, CL.hot, k);
  for (let i = 0; i < 20; i++) {
    const x0 = px + 45;
    g.circle(x0 + (170 - x0) * ((i % 5) + 0.5) / 5 + 4 * Math.sin(t * 20 + i), -95 + Math.floor(i / 5) * 63, 20, { fill: col });
  }
  g.line([[-190,-140],[190,-140],[190,140],[-190,140]], { w: 18, color: CL.ink });
  g.rect(px, 0, 50, 260, { fill: "#66727e", round: 8 });
  g.line([[-260,0],[px - 20,0]], { w: 36, color: "#66727e" });
}
function condense(g, t) {
  g.rect(0, 0, 600, 600, { fill: "#fff0e4", line: 0 });
  g.rect(0, 0, 190, 600, { fill: "#a8321f" });
  for (let i = 0; i < 9; i++) {
    const u = (t * 0.4 + i / 9) % 1;
    const y = -240 + u * 480, x = (rnd(i) - 0.5) * 90;
    if (u < 0.5) g.circle(x, y, 32 - u * 24, { fill: "#ffc09a" });
    else g.drop(x, y, 30);
  }
  for (let i = 0; i < 3; i++) {
    heatArrow(g, [90, -120 + i * 120], [230, -140 + i * 120], t, i * 0.3, 1);
    heatArrow(g, [-90, -120 + i * 120], [-230, -140 + i * 120], t, i * 0.3 + 0.5, 1);
  }
}
function narrow(g, t) {
  g.rect(0, 0, 600, 600, { fill: "#fbeed3", line: 0 });
  g.shape([[-300,-110],[-80,-110],[-40,-30],[300,-30],[300,30],[-40,30],[-80,110],[-300,110]], { fill: "#f08a63" });
  for (let i = 0; i < 12; i++) {
    const u = (t * 0.35 + i / 12) % 1;
    g.drop(-220 + u * 140, (rnd(i) - 0.5) * 150, 20);
  }
  for (let i = 0; i < 9; i++) {
    const u = (t * 1.4 + i / 9) % 1;
    g.circle(-30 + u * 260, 0, 17, { fill: "#ffffff" });
  }
}

scene(0, TIMES.length, (g, t) => {
  // line 12, "day and night": the wall darkens and the sun gives way to a moon
  const night = ease(t, at("12:night") - 0.2, at("12:night") + 0.2) * (1 - ease(t, line(13).s - 0.15, line(13).s + 0.25));
  const sky = tint("#f6dfb8", "#53648f", night);
  g.fill([sky, tint("#fbeed3", "#7685aa", night)]);
  g.cam(VIEW, g => {
    g.rect(540, 1820, 3200, 1000, { fill: "#b9855a", line: 0 });
    g.line([[-1000,1322],[2100,1322]], { w: 10, color: "#8a5f3d" });
    machine(g, t);
    extras(g, t);
  });

  if (during(t, line(12).s, line(13).s)) {
    const day = land(t, "12:day");
    const moon = land(t, "12:night");
    if (moon > 0) g.at({ x: 380, y: 105, s: moon }, g => {
      g.circle(0, 0, 70, { fill: "#fff3c4" });
      g.circle(32, -18, 58, { fill: sky, line: 0 });
    });
    else if (day > 0) g.at({ x: 380, y: 105, s: day }, g => g.sun(0, 0, 60));
  }

  if (t < line(2).s) {
    const k = land(t, "1:make") * (1 - ease(t, at("1:moves") - 0.2, at("1:moves") + 0.2));
    if (k > 0.01) g.at({ x: 370, y: 760, s: k }, g => {
      g.circle(0, 0, 190, { fill: "#ffffff" });
      g.flake(0, 0, 130);
      g.cross(0, 0, 140, land(t, "1:not"));
    });
  }

  zoomSpot(g, t, line(4).s, line(5).s, [370, 930], 200, [600, 320], g => spray(g, t, false));
  zoomSpot(g, t, line(5).s, line(6).s, [370, 940], 180, [360, 600], g => boil(g, t));
  zoomSpot(g, t, line(6).s, line(7).s, [370, 690], 240, [440, 1150], g => squeeze(g, t));
  zoomSpot(g, t, line(9).s, line(10).s, [370, 720], 250, [750, 930], g => condense(g, t));
  zoomSpot(g, t, line(10).s, line(11).s, [370, 700], 240, [670, 780], g => narrow(g, t));
  zoomSpot(g, t, line(11).s, line(12).s, [370, 830], 230, [600, 320], g => spray(g, t, true));

  if (during(t, line(7).s, line(8).s)) {
    const k = land(t, line(7).s + 0.1);
    g.at({ x: 380, y: 690, s: k }, g => {
      g.rect(0, 0, 570, 560, { fill: "#ffffff", round: 40 });
      g.thermo(-130, 100, 310, mix(0.2, 0.95, ease(t, at("7:hot") - 0.2, at("7:hot") + 0.9)));
      g.thermo(130, 100, 310, 0.4 * land(t, "7:kitchen"));
      g.at({ x: -130, y: 210, s: 0.4 }, g => {
        g.shape([[-145,70],[-150,-20],[-105,-78],[0,-94],[105,-78],[150,-20],[145,70]], { fill: "#2d3742", soft: true });
        g.circle(0, 0, 40, { fill: CL.hot });
      });
      thing(g, "house", 130, 250, 110, {});
    });
  }

  if (during(t, line(13).s, line(15).s)) {
    const level = keys(t, [line(13).s, 0.6], [stopT(), 0.2], [line(14).s, 0.22], [startT(), 0.75], [line(15).s, 0.5]);
    g.at({ x: 420, y: 760 }, g => {
      g.rect(0, 0, 230, 440, { fill: "#ffffff", round: 40 });
      g.thermo(0, 130, 310, level);
    });
  }

  tag(g, t, "coolant", [600,850], [380,780], at("3:pipes"), line(3).e);
  tag(g, t, "evaporator", [250,520], [330,690], at("4:coil"), line(5).s);
  tag(g, t, "high pressure", [440,1100], [370,1010], at("6:squeezes"), line(7).s);
  tag(g, t, "condenser", [750,480], [450,720], at("8:coil"), line(9).s);
  tag(g, t, "valve", [650,780], [370,1020], at("10:narrow"), line(11).s);
  tag(g, t, "thermostat", [140,700], [360,650], at("12:round") + 0.4, at("12:hauls"));
  tag(g, t, "compressor", [440,1150], [450,810], at("12:hauls") + 0.1, line(13).s);
});
