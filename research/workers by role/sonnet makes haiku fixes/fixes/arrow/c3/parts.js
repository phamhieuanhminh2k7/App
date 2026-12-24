const PARTS = {};
// PART backdrop: kitchen wall and counter, no settings
PARTS.backdrop = (g, s) => {
  g.fill(["#f7e8cf", "#efd9b6"]);
  g.rect(540, 1660, 1140, 640, { fill: s.colors.counter, round: 0 });
  g.rect(540, 1355, 1140, 34, { fill: "#b98a60", round: 0 });
};
// PART machine: the coffee machine cut open, no settings
PARTS.machine = (g, s) => {
  g.rect(540, 780, 1000, 1120, { fill: s.color || s.colors.case, round: 70 });
  g.rect(540, 780, 930, 1050, { fill: s.colors.inside, round: 45 });
  g.rect(540, 1327, 930, 24, { fill: s.colors.dark, round: 8 });
};
// PART tank: the water tank; level 0..1
PARTS.tank = (g, s) => {
  g.rect(245, 635, 280, 540, { fill: "#dcecf5", round: 34 });
  const h = 500 * s.level, top = 885 - h;
  g.rect(245, top + h / 2, 244, h, { fill: s.colors.cold, round: 20, line: 0 });
  const pts = [];
  for (let i = 0; i <= 8; i++) pts.push([130 + i * 28.7, top + 8 + Math.sin(s.t * 3 + i) * 7]);
  g.line(pts, { w: 14, color: "#9fd0f7", soft: true });
  g.rect(245, 355, 310, 40, { fill: s.colors.dark, round: 14 });
};
// PART water: the pipes and what flows; a, b, c fill 0..1, drip 0..1, flow 0..1
PARTS.water = (g, s) => {
  const C = s.colors;
  const A = [[230, 890], [230, 1130], [330, 1130]];
  const B = [[400, 1040], [400, 590], [570, 590]];
  const D = [[730, 740], [730, 960]];
  const at = (p, k) => {
    const L = [];
    let sum = 0;
    for (let i = 1; i < p.length; i++) { const d = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); L.push(d); sum += d; }
    let d = k * sum;
    for (let i = 0; i < L.length; i++) {
      if (d <= L[i] || i === L.length - 1) { const f = d / L[i]; return [p[i][0] + (p[i + 1][0] - p[i][0]) * f, p[i][1] + (p[i + 1][1] - p[i][1]) * f]; }
      d -= L[i];
    }
    return p[0];
  };
  const tube = (p, fill, color, w, n) => {
    g.line(p, { w: w + 22, color: "#7d8791" });
    g.line(p, { w: w, color: "#e4e9ed" });
    if (fill > 0.01) g.line(p, { w: w, color: color, draw: fill });
    if (s.flow > 0.05) for (let i = 0; i < n; i++) {
      const k = (i / n + s.t * 0.6) % 1;
      if (k < fill) { const q = at(p, k); g.at({ x: q[0], y: q[1], a: s.flow }, g => g.circle(0, 0, w * 0.26, { fill: "#ffffff", line: 0 })); }
    }
  };
  tube(A, s.a, C.cold, 44, 4);
  tube(B, s.b, C.cold, 44, 7);
  tube(D, s.c, C.hot, 28, 3);
  if (s.drip > 0.02) {
    g.line([[705, 1055], [705, 1200]], { w: 14 * s.drip, color: C.coffee });
    g.line([[755, 1055], [755, 1200]], { w: 14 * s.drip, color: C.coffee });
    for (let i = 0; i < 4; i++) {
      const k = (s.t * 1.8 + i / 4) % 1;
      g.circle(i % 2 ? 705 : 755, 1065 + k * 120, 13 * s.drip, { fill: C.coffee, line: 0 });
    }
  }
};
// PART boiler: metal pot; fill 0..1, hot 0..1
PARTS.boiler = (g, s) => {
  const C = s.colors;
  g.rect(730, 590, 380, 340, { fill: s.color || C.metal, round: 60 });
  g.rect(730, 590, 330, 290, { fill: "#eef1f3", round: 40 });
  if (s.fill > 0.02) {
    const h = 280 * s.fill;
    g.rect(730, 730 - h / 2, 318, h, { fill: tint(C.cold, C.hot, s.hot), round: Math.min(34, h / 2), line: 0 });
    for (let i = 0; i < 9; i++) {
      const k = (s.t * 0.7 + i * 0.23) % 1;
      if (s.hot > 0.5) g.circle(600 + (i * 97) % 260, 720 - k * h * 0.9, 7 + (i % 3) * 4, { fill: "#ffd9c9", line: 0 });
    }
  }
};
// PART heat: heating coil and heat waves; glow 0..1
PARTS.heat = (g, s) => {
  const C = s.colors;
  const pts = [[575, 690]];
  for (let i = 0; i < 11; i++) pts.push([605 + i * 25, i % 2 ? 715 : 665]);
  pts.push([885, 690]);
  if (s.glow > 0.05) g.at({ a: s.glow }, g => g.glow(730, 690, 210, C.heat));
  g.line(pts, { w: 22, color: tint("#5b6068", "#ffb01f", s.glow) });
  if (s.glow > 0.05) g.at({ a: s.glow }, g => {
    for (let j = 0; j < 4; j++) {
      const w = [];
      const up = (s.t * 40) % 30;
      for (let i = 0; i <= 6; i++) w.push([620 + j * 73 + Math.sin(i * 1.6 + s.t * 5) * 15, 645 - up - i * 22]);
      g.line(w, { w: 14, color: C.heat, soft: true });
    }
  });
};
// PART thermostat: small sensor with wire; temp 0..1, on 0..1
PARTS.thermostat = (g, s) => {
  const C = s.colors;
  g.line([[60, 0], [88, 0], [88, 370], [0, 370]], { w: 12, color: s.on > 0.5 ? C.heat : "#7d8791" });
  g.line([[-20, 50], [-40, 120]], { w: 18, color: "#7d8791" });
  g.circle(0, 0, 72, { fill: "#ffffff" });
  const a = Math.PI * (1 + s.temp);
  g.line([[0, 10], [Math.cos(a) * 52, 10 + Math.sin(a) * 52]], { w: 12, color: C.hot });
  g.circle(0, 36, 16, { fill: s.on > 0.5 ? "#3fbf5f" : "#8a8f96" });
};
// PART pump: the main pump; on 0..1
PARTS.pump = (g, s) => {
  const C = s.colors;
  const shake = Math.sin(s.t * 60) * 4 * s.on;
  g.rect(400, 1275, 250, 50, { fill: C.dark, round: 14 });
  g.at({ x: 400 + shake, y: 1140 }, g => {
    g.circle(0, 0, 130, { fill: s.color || "#4d8f86" });
    g.circle(0, 0, 92, { fill: "#e4f0ee" });
    const turn = s.on > 0.5 ? s.t * 7 : 0.4;
    for (let i = 0; i < 4; i++) {
      const a = turn + i * Math.PI / 2;
      g.line([[0, 0], [Math.cos(a) * 76, Math.sin(a) * 76]], { w: 30, color: "#2f5f59" });
    }
    g.circle(0, 0, 28, { fill: "#ffd34d" });
  });
  if (s.on > 0.05) g.at({ x: 400, y: 1140, a: s.on }, g => {
    const p = 8 * Math.sin(s.t * 18);
    [0, Math.PI].forEach(m => {
      [155, 185].forEach(r => {
        const q = [];
        for (let i = -3; i <= 3; i++) q.push([Math.cos(m + i * 0.13) * (r + p), Math.sin(m + i * 0.13) * (r + p)]);
        g.line(q, { w: 11, color: C.dark, soft: true });
      });
    });
  });
};
// PART basket: basket of ground coffee with handle; spray 0..1
PARTS.basket = (g, s) => {
  const C = s.colors;
  g.rect(925, 990, 130, 46, { fill: C.dark, round: 22 });
  g.shape([[575, 955], [885, 955], [840, 1065], [620, 1065]], { fill: s.color || C.metal });
  g.shape([[598, 968], [862, 968], [828, 1050], [632, 1050]], { fill: C.coffee });
  for (let i = 0; i < 34; i++) g.circle(635 + (i * 53) % 190, 980 + (i * 29) % 62, 6, { fill: "#8d5430", line: 0 });
  if (s.spray > 0.05) g.at({ a: s.spray }, g => {
    for (let i = -3; i <= 3; i++) {
      const k = (s.t * 2 + (i + 3) * 0.17) % 1;
      g.circle(730 + i * 34 * (0.4 + k), 938 + k * 24, 10, { fill: C.hot, line: 0 });
    }
  });
};
// PART cup: the cup, cut open; fill 0..1
PARTS.cup = (g, s) => {
  const C = s.colors;
  g.circle(108, -5, 48, { fill: "#ffffff" });
  g.circle(108, -5, 24, { fill: C.inside });
  g.shape([[-115, -80], [115, -80], [88, 88], [-88, 88]], { fill: "#ffffff" });
  g.shape([[-97, -66], [97, -66], [76, 72], [-76, 72]], { fill: "#e8eef2", line: 0 });
  if (s.fill > 0.02) {
    const y = 72 - 125 * s.fill;
    const wAt = v => 76 + (72 - v) * 21 / 138;
    g.shape([[-wAt(y), y], [wAt(y), y], [76, 72], [-76, 72]], { fill: C.coffee, line: 0 });
    g.line([[-wAt(y) + 8, y], [wAt(y) - 8, y]], { w: 18, color: "#d39a54" });
  }
};
// PART dial: enlarged thermostat with switch; temp 0..1, on 0..1
PARTS.dial = (g, s) => {
  const C = s.colors;
  g.circle(0, 0, 340, { fill: "#ffffff", line: 0 });
  const arc = (from, to, color) => {
    const q = [];
    for (let i = 0; i <= 10; i++) { const a = Math.PI * (1 + from + (to - from) * i / 10); q.push([Math.cos(a) * 175, 20 + Math.sin(a) * 175]); }
    g.line(q, { w: 46, color: color });
  };
  arc(0, 0.4, C.cold);
  arc(0.4, 0.75, "#3fbf5f");
  arc(0.75, 1, C.hot);
  const a = Math.PI * (1 + s.temp);
  g.line([[0, 20], [Math.cos(a) * 140, 20 + Math.sin(a) * 140]], { w: 22, color: C.dark });
  g.circle(0, 20, 30, { fill: C.dark });
  const on = s.on > 0.5;
  g.circle(-90, 130, 18, { fill: C.dark });
  g.circle(90, 130, 18, { fill: C.dark });
  g.line([[-90, 130], on ? [90, 130] : [55, 50]], { w: 20, color: on ? C.heat : "#7d8791" });
  if (s.temp > 0.82) g.cross(105, -35, 45, 1);
};
// PART puck: enlarged packed coffee with water pushing through; through 0..1, oils 0..1
PARTS.puck = (g, s) => {
  const C = s.colors;
  g.circle(0, 0, 340, { fill: "#fdf6ea", line: 0 });
  g.rect(0, -175, 620, 150, { fill: C.hot, round: 0, line: 0 });
  g.rect(0, 0, 620, 200, { fill: C.coffee, round: 0, line: 0 });
  for (let i = 0; i < 48; i++) g.circle(-215 + (i % 8) * 61 + (Math.floor(i / 8) % 2) * 30, -75 + Math.floor(i / 8) * 30, 25, { fill: i % 2 ? "#8d5430" : "#7a4424" });
  for (let j = -1; j <= 1; j++) {
    const x = j * 110;
    g.line([[x, -100], [x + 30, -50], [x - 25, 0], [x + 25, 55], [x, 100]], { w: 17, color: C.hot, draw: s.through });
    const push = 14 * Math.sin(s.t * 8);
    g.arrow([x, -215 + push], [x, -120 + push], { color: "#ffffff", w: 24 });
    if (s.through > 0.9) for (let i = 0; i < 2; i++) {
      const k = (s.t * 1.3 + i * 0.5 + j * 0.2 + 1) % 1;
      g.circle(x, 120 + k * 100, 20, { fill: C.coffee });
      if (s.oils > 0.05) g.at({ a: s.oils }, g => g.circle(x + 40, 120 + ((k + 0.25) % 1) * 100, 14, { fill: "#f2b23a" }));
    }
  }
  g.line([[-250, 108], [250, 108]], { w: 14, color: "#7d8791", dash: [30, 22] });
};
// PART timer: clock face whose hand goes half a turn, no settings
PARTS.timer = (g, s) => {
  const C = s.colors;
  g.circle(0, 0, 340, { fill: "#ffffff", line: 0 });
  g.circle(0, 0, 165, { fill: C.inside });
  for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.line([[Math.cos(a) * 130, Math.sin(a) * 130], [Math.cos(a) * 152, Math.sin(a) * 152]], { w: 10, color: C.dark }); }
  const k = clamp(s.k / 2.4, 0, 1);
  const a = -Math.PI / 2 + Math.PI * k;
  const q = [];
  for (let i = 0; i <= 16; i++) { const b = -Math.PI / 2 + Math.PI * k * i / 16; q.push([Math.cos(b) * 100, Math.sin(b) * 100]); }
  if (k > 0.02) g.line(q, { w: 26, color: C.heat });
  g.line([[0, 0], [Math.cos(a) * 125, Math.sin(a) * 125]], { w: 18, color: C.dark });
  g.circle(0, 0, 20, { fill: C.dark });
};

// PART pumparrow: a curved arrow from the pump up to the heating coil; draws itself in
PARTS.pumparrow = (g, s) => {
  const C = s.colors;
  const pts = [[460, 1018], [464, 940], [472, 860], [502, 788], [566, 733]];
  const k = ease(s.k, 0, 0.7);
  if (k > 0.02) {
    g.line(pts, { w: 30, color: "#ffffff", soft: true, draw: k });
    g.line(pts, { w: 18, color: s.color || C.dark, soft: true, draw: k });
  }
  const head = pop(s.k, 0.65);
  if (head > 0.02) g.at({ x: 566, y: 733, s: head }, g => g.shape([[30, -24], [12, 24], [-22, -20]], { fill: s.color || C.dark }));
};
