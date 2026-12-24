// ===== the video =====
const C = { CREAM: "#F6F1E7", INK: "#1F2A24", TERRA: "#C8643C", LEAF: "#3E8E55", WATER: "#3B86C8" };

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const ease = p => 1 - Math.pow(1 - clamp(p, 0, 1), 3);

const timeline = [
  { name: "hook",  from: 0,    to: 3,    move: "pop" },
  { name: "p1",    from: 3,    to: 7,    move: "rise" },
  { name: "p2",    from: 7,    to: 11,   move: "slide_left" },
  { name: "p3",    from: 11,   to: 15,   move: "drop" },
  { name: "price", from: 15,   to: 17.5, move: "pop" },
  { name: "end",   from: 17.5, to: 20,   move: "slide_right" }
];

const M = {};
timeline.forEach(m => { M[m.name] = m; });

// Entrance offsets for a move at progress p (0..1 over the first 0.4 s)
function entry(move, p) {
  const e = ease(p);
  const r = { dx: 0, dy: 0, s: 1, a: 1 };
  if (move === "rise") { r.dy = (1 - e) * 120; r.a = e; }
  else if (move === "drop") { r.dy = -(1 - e) * 120; r.a = e; }
  else if (move === "slide_left") { r.dx = (1 - e) * 120; r.a = e; }
  else if (move === "slide_right") { r.dx = -(1 - e) * 120; r.a = e; }
  else if (move === "pop") { r.s = Math.max(e, 0.001); r.a = e; }
  else if (move === "fade") { r.a = e; }
  return r;
}

function draw(t, g) {
  const on = n => t >= M[n].from && t < M[n].to;

  // Places content centred at (cx, cy) with the moment's entrance move applied
  const place = (m, cx, cy, fn) => {
    const e = entry(m.move, (t - m.from) / 0.4);
    g.at(cx + e.dx, cy + e.dy, e.s, () => fn(e.a));
  };

  // p1, p2, p3 use the 1.4x product standing on a lower bottom line (760),
  // so the top stays at y 88 (inside the frame). Headline and sub move down to clear it.
  const sp = t >= M.p1.from && t < M.p3.to;
  const PS  = sp ? 1.68 : 1.2;   // product scale
  const BOT = sp ? 760 : 680;    // product bottom line (body bottom)
  const HY  = sp ? 960 : 800;    // headline centre y
  const SY  = sp ? 1200 : 1000;  // sub centre y

  // Background
  g.group("bg", () => {
    g.rect(0, 0, 1080, 1920, { fill: C.CREAM });
  });

  // Product: present in every moment; only the water level changes
  const level = 0.4 + 0.4 * (0.5 + 0.5 * Math.sin(t * 0.8));
  g.group("product", () => {
    g.at(540, BOT - 200 * PS, PS, () => {
      g.group("plant", () => {
        g.line(0, -30, 0, -200, { stroke: C.LEAF, width: 10 });
        g.ellipse(-38, -130, 40, 18, { fill: C.LEAF, turn: -25 });
        g.ellipse(38, -165, 40, 18, { fill: C.LEAF, turn: 25 });
      });
      g.group("body", () => {
        g.poly([[-115, -10], [115, -10], [95, 200], [-95, 200]], { fill: C.TERRA });
      });
      g.group("rim", () => {
        g.rect(-130, -50, 260, 40, { fill: C.INK, r: 10 });
      });
      g.group("window", () => {
        g.rect(-40, 40, 80, 120, { fill: C.CREAM, r: 10 });
      });
      g.group("water", () => {
        g.rect(-36, 160 - 116 * level, 72, 116 * level, { fill: C.WATER });
      });
    });
  });

  // hook
  if (on("hook")) {
    g.group("headline", () => {
      place(M.hook, 540, HY, a => g.text("SIPPO", 0, 0, 150, { fill: C.INK, alpha: a, bold: true }));
    });
    g.group("sub", () => {
      g.text("Forgot to water again?", 540, SY, 56, { fill: C.INK });
    });
  }

  // p1: 30 days
  if (on("p1")) {
    g.group("headline", () => {
      place(M.p1, 540, HY, a => g.text("30 days", 0, 0, 150, { fill: C.TERRA, alpha: a, bold: true }));
    });
    g.group("sub", () => {
      g.text("waters itself for 30 days", 540, SY, 56, { fill: C.INK });
    });
    const f = clamp((t - M.p1.from) / (M.p1.to - M.p1.from), 0, 1);
    const days = Math.floor(f * 30);
    g.group("pic1", () => {
      for (let i = 0; i < 30; i++) {
        const c = i % 6, r = Math.floor(i / 6);
        const lit = i < days;
        g.rect(220 + c * 110, 1270 + r * 110, 90, 90, {
          fill: lit ? C.LEAF : C.INK,
          alpha: lit ? 1 : 0.15,
          r: 12
        });
      }
    });
  }

  // p2: window shows the water
  if (on("p2")) {
    g.group("headline", () => {
      place(M.p2, 540, HY, a => g.text("window", 0, 0, 150, { fill: C.WATER, alpha: a, bold: true }));
    });
    g.group("sub", () => {
      g.text("a window shows the water", 540, SY, 56, { fill: C.INK });
    });
    const u = t - M.p2.from;
    const L = 0.5 + 0.35 * Math.sin(u * 1.5);
    const ylev = 1690 - 420 * L;
    g.group("pic2", () => {
      g.rect(400, 1270, 280, 420, { fill: C.INK, alpha: 0.15, r: 20 });
      g.rect(400, ylev, 280, 1690 - ylev, { fill: C.WATER });
      g.line(340, ylev, 400, ylev, { stroke: C.INK, width: 6 });
    });
  }

  // p3: no battery, no plug
  if (on("p3")) {
    g.group("headline", () => {
      place(M.p3, 540, HY, a => g.text("no battery", 0, 0, 120, { fill: C.INK, alpha: a, bold: true }));
    });
    g.group("sub", () => {
      g.text("nothing to plug in", 540, SY, 56, { fill: C.INK });
    });
    const u = t - M.p3.from;
    const px = 240 + 140 * (0.5 + 0.5 * Math.sin(u * 2));
    g.group("pic3", () => {
      g.rect(760, 1270, 60, 200, { fill: C.INK, alpha: 0.3, r: 8 });
      g.rect(px, 1290, 120, 160, { fill: C.INK, r: 16 });
    });
  }

  // price: $24, large, pops in
  if (on("price")) {
    g.group("price", () => {
      place(M.price, 540, 1000, a => g.text("$24", 0, 0, 260, { fill: C.TERRA, alpha: a, bold: true }));
    });
  }

  // end: name, price, button
  if (on("end")) {
    g.group("headline", () => {
      g.text("SIPPO", 540, 800, 150, { fill: C.INK, bold: true });
    });
    g.group("price", () => {
      g.text("$24", 540, 1000, 200, { fill: C.TERRA, bold: true });
    });
    g.group("button", () => {
      const e = entry(M.end.move, (t - M.end.from) / 0.4);
      g.at(540 + e.dx, 1265 + e.dy, 1, () => {
        g.rect(-250, -65, 500, 130, { fill: C.TERRA, r: 30, alpha: e.a });
        g.text("Order now", 0, 0, 56, { fill: C.CREAM, bold: true, alpha: e.a });
      });
    });
  }
}

video({ timeline, draw });
