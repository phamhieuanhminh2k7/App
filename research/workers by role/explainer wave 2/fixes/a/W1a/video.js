const W = "#2b2f3a", HOT = "#f0502e", COLD = "#2f8fe8", HEAT = "#ff8a1e";

function serp(x0, x1, y0, gap, rows, startLeft) {
  const p = [];
  let left = startLeft;
  for (let r = 0; r < rows; r++) {
    const y = y0 + r * gap, a = left ? x0 : x1, b = left ? x1 : x0;
    p.push([a, y], [b, y]);
    if (r < rows - 1) {
      const side = b === x1 ? 1 : -1;
      for (let i = 1; i < 8; i++) {
        const an = -Math.PI / 2 + Math.PI * i / 8;
        p.push([b + side * Math.cos(an) * gap * 0.45, y + gap / 2 + Math.sin(an) * gap / 2]);
      }
    }
    left = !left;
  }
  return p;
}

const EVAP = serp(170, 600, 290, 100, 3, true);
const COND = serp(790, 970, 260, 100, 7, false);
const COIL = [];
for (let i = 0; i <= 120; i++) {
  const k = i / 120, a = k * Math.PI * 10;
  COIL.push([500 - 300 * k + 30 * Math.sin(a), 1190 + 52 * (Math.cos(a) - 1)]);
}
const SUCTION = [[600, 490], [650, 500], [650, 1090], [690, 1165]];
const DISCH = [[950, 1200], [1030, 1180], [1030, 260], [970, 260]];
const LIQ = [[790, 860], [745, 900], [745, 1075], [560, 1095], [500, 1190]];
const BACK = [[200, 1190], [125, 1190], [125, 290], [170, 290]];

const PTS = [], MARK = {};
function addSeg(name, pts) {
  MARK[name] = PTS.length;
  pts.forEach(p => PTS.push(p));
}
addSeg("evap", EVAP);
addSeg("suction", SUCTION);
addSeg("comp", [[690, 1200], [950, 1200]]);
addSeg("disch", DISCH);
addSeg("cond", COND);
addSeg("liq", LIQ);
addSeg("valve", COIL);
addSeg("back", BACK);
const CUM = [0];
for (let i = 1; i < PTS.length; i++) CUM.push(CUM[i - 1] + Math.hypot(PTS[i][0] - PTS[i - 1][0], PTS[i][1] - PTS[i - 1][1]));
const TOTAL = CUM[CUM.length - 1];
const NAMES = ["evap", "suction", "comp", "disch", "cond", "liq", "valve", "back"];

function place(d) {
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

// a named part that can swell round its own middle (cx, cy)
function part(g, id, cx, cy, s, fn) {
  g.at({ id: id, x: cx, y: cy, s: s }, g => {
    g.at({ x: -cx, y: -cy }, fn);
  });
}

// repeated swelling 0..1 between two seconds
function throb(t, a, b) {
  return t > a && t < b ? Math.abs(Math.sin((t - a) * 4.2)) : 0;
}

function heatMove(g, t, x, y, dx, dy, i, a) {
  if (a <= 0.01) return;
  const k = (t * 0.7 + i * 0.37) % 1;
  g.at({ x: x + dx * k, y: y + dy * k, a: a * (0.35 + 0.65 * Math.sin(Math.PI * k)) }, g => {
    g.arrow([0, 0], [dx * 0.55, dy * 0.55], { bend: 22, color: HEAT, w: 18 });
  });
}

function draw(g, t) {
  const stopT = at("stops"), startT = at("starts");
  const running = t < stopT || t >= startT;
  const flow = gone(t, [0, 140], [stopT, 0], [startT, 140]);
  const shake = running ? Math.sin(t * 38) * 2.5 : 0;

  // line 12: day, then night, while the loop keeps running
  const night = ease(t, at("12:night") - 0.3, at("12:night") + 0.1) * (1 - ease(t, line(13).s, line(13).s + 0.5));
  const sky = tint("#f6e7cf", "#2c3a63", night);
  g.fill([sky, tint("#f1dcbc", "#45527d", night)]);
  const dayK = pop(t, at("12:day")) * (1 - ease(t, at("12:night") - 0.3, at("12:night")));
  if (dayK > 0.01) g.sun(540, 100, 60 * dayK);
  const moonK = pop(t, at("12:night")) * (1 - ease(t, line(13).s, line(13).s + 0.4));
  if (moonK > 0.01) {
    g.circle(540, 100, 65 * moonK, { fill: "#fff3c4", line: 0 });
    g.circle(570, 80, 55 * moonK, { fill: sky, line: 0 });
  }

  g.cam({ x: 550, y: 920, zoom: 1 }, g => {
    g.rect(540, 1930, 3400, 1200, { fill: "#b98a62", line: 0 });

    g.at({ id: "fridge" }, g => {
      g.rect(88, 1185, 34, 290, { fill: "#8b95a5" });
      g.rect(395, 600, 650, 900, { fill: "#dfe6ee", round: 40 });
      g.rect(395, 600, 590, 840, { fill: ["#cfeaff", "#eef8ff"], round: 24 });
      g.rect(390, 1005, 520, 18, { fill: "#9fb6c9", round: 8 });
    });

    // line 2: the soup swells, glows warm and throws up tall steam
    const give = ease(t, at("2:warm") - 0.3, at("2:warm") + 0.3) * (1 - ease(t, line(2).e, line(2).e + 0.5));
    part(g, "food", 330, 990, 1 + 0.16 * give + 0.06 * throb(t, line(2).s, line(2).e), g => {
      g.shape([[215, 900], [445, 900], [415, 975], [370, 996], [290, 996], [245, 975]], { fill: tint("#e8604c", "#ff3b1f", give) });
      g.oval(330, 900, 230, 56, { fill: tint("#f2a23c", "#ffc04a", give) });
      g.circle(295, 898 + 6 * give * Math.sin(t * 9), 12, { fill: "#6cab4a", line: 0 });
      g.circle(365, 905 - 6 * give * Math.sin(t * 9), 15, { fill: "#f6d36b", line: 0 });
      for (let i = 0; i < 3; i++) {
        const p = [];
        for (let j = 0; j < 9; j++) p.push([270 + i * 60 + Math.sin(j * 0.9 - t * 5 + i) * (12 + 12 * give), 862 - j * (15 + 9 * give)]);
        g.line(p, { w: 9 + 7 * give, color: "#f08a5a", soft: true });
      }
    });

    tube(g, SUCTION, 34, W, "#d5e6f5");
    tube(g, DISCH, 34, W, "#f6d3c4");
    tube(g, LIQ, 28, W, "#f7ddc4");
    tube(g, BACK, 24, W, "#cfe4fa");

    // line 4: the coil turns icy and grows frost
    const frost = ease(t, at("4:cold") - 0.2, at("4:spray") + 0.3) * (1 - ease(t, line(6).s, line(6).s + 0.8));
    part(g, "evaporator", 385, 390, 1 + 0.07 * throb(t, line(4).s, line(4).e), g => {
      tube(g, EVAP, 50 + 12 * frost, "#1f62ab", tint("#bfe0ff", "#5fb4ff", frost));
      if (frost > 0.02) {
        for (let i = 0; i < 9; i++) {
          const x = 190 + (i % 5) * 98, y = i < 5 ? 260 : 520;
          g.flake(x + (i < 5 ? 0 : 45), y, 30 * frost);
        }
      }
    });

    // lines 8, 9, 15: the black coil glows hot, then cools a little as the gas turns liquid
    const hot8 = ease(t, line(8).s, at("leaks") + 0.4) * (1 - 0.6 * ease(t, at("9:turns"), line(9).e)) * (1 - ease(t, line(10).s, line(10).s + 0.6));
    const hot15 = ease(t, line(15).s, at("15:warm"));
    const glow = Math.max(hot8, hot15);
    const beat = Math.max(throb(t, line(8).s, line(8).e), throb(t, line(9).s, line(9).e), throb(t, line(15).s, TIMES.length));
    part(g, "condenser", 880, 560, 1 + 0.06 * beat, g => {
      for (const x of [820, 940]) g.line([[x, 235], [x, 885]], { w: 10, color: "#555b66" });
      tube(g, COND, 48 + 12 * glow, "#15161a", tint("#4a4648", "#ff5a2a", glow));
      const liq = ease(t, at("9:turns") - 0.4, line(9).e) * (1 - ease(t, line(10).s, line(10).s + 0.6));
      if (liq > 0.02) {
        for (let i = 0; i < 4; i++) g.drop(815 + i * 45, 860 - 8 * Math.abs(Math.sin(t * 5 + i)), 22 * liq, { fill: "#ff8a45" });
      }
    });

    // lines 10, 11: the narrow tube pulses, then turns freezing blue
    const jet = ease(t, at("10:squirts") - 0.3, at("10:squirts") + 0.2) * (1 - ease(t, line(11).s, line(11).s + 0.5));
    const chill = ease(t, at("11:drops"), at("11:freezing") + 0.3) * (1 - ease(t, line(12).s, line(12).s + 0.8));
    const vbeat = Math.max(throb(t, line(10).s, line(10).e), throb(t, line(11).s, line(11).e));
    part(g, "valve", 350, 1138, 1 + 0.12 * vbeat, g => {
      tube(g, COIL, 17 + 8 * Math.max(jet, chill), "#7a4a22", tint(tint("#f1c99a", "#ff8a45", jet), "#5fc0ff", chill));
      if (chill > 0.02) {
        for (let i = 0; i < 4; i++) g.flake(190 + i * 100, 1045, 30 * chill);
      }
    });

    // line 12: the same coolant swells as it goes round
    const same = ease(t, at("12:same") - 0.2, at("12:same") + 0.2) * (1 - ease(t, line(12).e - 0.4, line(12).e));
    g.at({ id: "coolant" }, g => {
      const gap = 56;
      for (let d = flow % gap; d < TOTAL; d += gap) {
        const p = place(d);
        if (p.name === "comp") continue;
        let r = 12, c = COLD;
        if (p.name === "evap") {
          r = mix(10, 15, p.f);
          c = tint(COLD, "#c8ecff", p.f);
        } else if (p.name === "suction") {
          r = 13; c = "#a9dcff";
        } else if (p.name === "disch") {
          r = 12; c = HOT;
        } else if (p.name === "cond") {
          r = mix(15, 12, p.f); c = tint(HOT, "#ff9a55", p.f);
        } else if (p.name === "liq") {
          r = 10; c = "#ff8a45";
        } else if (p.name === "valve") {
          r = 6; c = tint("#ff8a45", COLD, p.f);
        } else r = 9;
        r *= 1 + 0.4 * same;
        const liquid = p.name === "liq" || (p.name === "cond" && p.f > 0.65);
        if (liquid) g.drop(p.x, p.y, r, { fill: c });
        else g.circle(p.x, p.y, r, { fill: c });
      }
    });

    const sp = during(t, line(4).s, line(6).s) || during(t, line(11).s, line(12).s);
    if (sp) {
      const on = t < line(6).s ? pop(t, at("4:spray")) : pop(t, at("11:freezing"));
      g.at({ a: clamp(on, 0, 1) }, g => {
        for (let i = 0; i < 34; i++) {
          const k = (t * 1.1 + rnd(i)) % 1;
          const x = 180 + k * 260, y = 290 + (rnd(i + 40) - 0.5) * 170 * k;
          if (i % 6 === 0) g.flake(x, y, 24);
          else g.circle(x, y, 6 + 8 * (1 - k), { fill: COLD, line: 0 });
        }
      });
    }

    g.at({ id: "thermostat" }, g => {
      g.line([[545, 790], [545, 1035], [700, 1150]], { w: 8, color: running ? "#f2b92c" : "#8b95a5", dash: [20, 14] });
      g.rect(545, 710, 130, 170, { fill: "#ffffff", round: 24 });
      const temp = keys(t, [0, 0.7], [line(12).s, 0.7], [at("13:cold"), 0.2], [line(14).s, 0.2], [startT, 0.8]);
      g.rect(515, 710, 24, 130, { fill: "#e3e8ee", round: 10 });
      g.rect(515, 775 - 65 * temp, 24, 130 * temp, { fill: temp > 0.45 ? HOT : COLD, round: 8, line: 0 });
      g.circle(575, 680, 24, { fill: "#8b95a5" });
      g.line([[575, 680], [575 + 20 * Math.cos(temp * 4 + 2), 680 + 20 * Math.sin(temp * 4 + 2)]], { w: 6, color: W });
      g.circle(575, 750, 15, { fill: running ? "#4ac26b" : "#d9534a" });
    });

    g.at({ id: "compressor", x: shake }, g => {
      g.rect(720, 1315, 60, 30, { fill: W, round: 8 });
      g.rect(890, 1315, 60, 30, { fill: W, round: 8 });
      g.rect(805, 1215, 350, 200, { fill: "#4b566b", round: 85 });
      g.oval(760, 1145, 150, 30, { fill: "#8591a8", line: 0 });
      if (!running) for (let i = 0; i < 2; i++) g.rect(785 + i * 50, 1215, 26, 90, { fill: "#ffffff", round: 8 });
    });

    g.at({ id: "heat" }, g => {
      const on = (a, b) => ease(t, a, a + 0.4) * (1 - ease(t, b - 0.3, b));
      const a1 = on(at("1:heat"), line(2).s);
      for (let i = 0; i < 3; i++) heatMove(g, t, 520, 420 + i * 200, 320, -30, i, a1);
      const a2 = on(at("2:heat") - 0.5, line(4).s);
      for (let i = 0; i < 3; i++) heatMove(g, t, 250 + i * 90, 830, (i - 1) * 100, -220, i, a2);
      const a5 = on(at("drinks"), line(6).s);
      for (let i = 0; i < 4; i++) heatMove(g, t, 220 + i * 115, 700, 0, -170, i, a5);
      const a8 = on(at("leaks"), line(10).s);
      const a12 = on(line(12).s + 0.4, stopT);
      const a14 = on(startT, line(15).s);
      const a15 = ease(t, line(15).s, line(15).s + 0.5);
      const back = Math.max(a8, a12, a14, a15);
      for (let i = 0; i < 5; i++) heatMove(g, t, 850, 300 + i * 130, 170, -50, i, back);
      const inner = Math.max(a12, a14);
      for (let i = 0; i < 3; i++) heatMove(g, t, 230 + i * 120, 760, 0, -190, i, inner);
    });

    if (t < line(2).s) {
      const k = pop(t, at("make")) * (1 - ease(t, at("moves"), at("moves") + 0.3));
      if (k > 0.01) {
        g.at({ x: 390, y: 700, s: k }, g => {
          g.flake(0, 0, 110);
          g.cross(0, 0, 130, ease(t, at("1:cold"), at("1:cold") + 0.4));
        });
      }
    }
  });

  const squeeze = pop(t, line(6).s + 0.2) * (1 - ease(t, at("7:hot") - 0.3, at("7:hot")));
  if (squeeze > 0.01) {
    g.lens(400, 610, 340 * squeeze, g => {
      g.rect(0, 0, 800, 800, { fill: "#4b566b", line: 0 });
      const sq = ease(t, at("squeezes"), at("squeezes") + 1.1);
      const hotK = ease(t, line(7).s, at("7:hot"));
      const face = mix(-180, 60, sq);
      g.rect(0, 0, 500, 300, { fill: tint("#eaf5ff", "#ffd8c8", hotK), round: 24 });
      for (let i = 0; i < 16; i++) {
        const x = mix(face + 55, 220, rnd(i)) + Math.sin(t * (6 + sq * 14) + i) * (4 + sq * 4);
        const y = -115 + rnd(i + 20) * 230 + Math.cos(t * (7 + sq * 14) + i * 2) * (4 + sq * 4);
        g.circle(x, y, 22, { fill: tint("#8fd0ff", HOT, Math.max(hotK, sq * 0.4)) });
      }
      g.rect((-340 + face) / 2, 0, face + 340, 56, { fill: "#8b95a5" });
      g.rect(face, 0, 52, 288, { fill: "#c3cad6", round: 8 });
    }, { to: [795, 1250] });
  }

  const narrow = pop(t, line(10).s + 0.2) * (1 - ease(t, line(11).s - 0.3, line(11).s));
  if (narrow > 0.01) {
    g.lens(400, 610, 320 * narrow, g => {
      g.rect(0, 0, 800, 800, { fill: "#f6e7cf", line: 0 });
      g.rect(-250, 0, 280, 220, { fill: "#f7ddc4" });
      g.rect(140, 0, 500, 70, { fill: "#f1c99a" });
      const go = ease(t, at("10:squirts") - 0.3, at("10:squirts"));
      for (let i = 0; i < 12; i++) {
        const k = (t * 0.6 + i / 12) % 1;
        if (k < 0.5) g.drop(mix(-320, -110, k * 2), (rnd(i) - 0.5) * 150 * (1 - k * 2), 26, { fill: "#ff8a45" });
        else if (go > 0.5) g.circle(mix(-110, 320, (k - 0.5) * 2), 0, 19, { fill: "#ff8a45" });
      }
    }, { to: [310, 1170] });
  }

  const S = p => [p[0] - 10, p[1] + 40];
  const tag = (word, p, x, y, a, b) => {
    if (t < a || t >= b) return;
    const q = S(p);
    g.line([[x, y], q], { w: 7, color: W });
    g.circle(q[0], q[1], 11, { fill: W });
    g.text(word, x, y, { size: 52, color: W, plate: "#fff" });
  };
  tag("compressor", [660, 1215], 300, 1335, at("carries"), line(4).s - 0.2);
  tag("cold coil", [380, 290], 360, 110, line(5).s + 0.6, line(6).s - 0.3);
  tag("hot coil", [850, 260], 800, 110, line(9).s + 0.6, line(10).s - 0.3);
  tag("capillary", [320, 1120], 300, 1335, at("squirts"), line(11).s - 0.3);
  tag("coolant", [500, 1180], 300, 1335, at("11:drops"), line(11).e);
  tag("thermostat", [545, 790], 300, 1335, at("12:hauls"), line(13).s - 0.3);
  tag("resting", [700, 1200], 300, 1335, stopT + 0.2, line(14).s);
  tag("running", [700, 1200], 300, 1335, startT, line(15).s - 0.2);

  const card = pop(t, at("7:hot")) * (1 - ease(t, line(8).s - 0.4, line(8).s - 0.1));
  if (card > 0.01) {
    g.at({ x: 540, y: 430, s: card }, g => {
      g.rect(0, 0, 700, 530, { fill: "#ffffff", round: 40 });
      molecule(g, -150, -190, 48);
      thing(g, "house", 150, -140, 110);
      g.thermo(-150, 170, 290, mix(0.35, 0.95, ease(t, at("7:hot"), at("hotter") + 0.6)));
      g.thermo(150, 170, 290, 0.38 * ease(t, at("kitchen") - 0.6, at("kitchen")));
    });
  }
}

scene(from(1), to(15), (g, t) => draw(g, t));
