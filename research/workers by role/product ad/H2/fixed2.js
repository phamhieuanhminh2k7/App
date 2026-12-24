// ===== the video =====
const CREAM = "#F6F1E7", INK = "#1F2A24", TERRA = "#C8643C", LEAF = "#3E8E55", WATER = "#3B86C8";

const timeline = [
  { name: "hook",  from: 0,    to: 3,    move: "pop" },
  { name: "p1",    from: 3,    to: 6.5,  move: "rise" },
  { name: "p2",    from: 6.5,  to: 10,   move: "slide_left" },
  { name: "p3",    from: 10,   to: 13.5, move: "drop" },
  { name: "price", from: 13.5, to: 16.5, move: "pop" },
  { name: "end",   from: 16.5, to: 20,   move: "fade" }
];

const clamp = x => Math.max(0, Math.min(1, x));
const ease = p => 1 - Math.pow(1 - clamp(p), 3);
const find = t => timeline.find(m => t >= m.from && t < m.to) || timeline[timeline.length - 1];
const level = t => t < 3 ? 1 : t < 6.5 ? 1 - 0.65 * (t - 3) / 3.5 : t < 10 ? 0.35 + 0.5 * (t - 6.5) / 3.5 : 0.85;

const HEAD = {
  hook:  ["SIPPO", 120],
  p1:    ["waters itself for 30 days", 60],
  p2:    ["a window shows the water", 60],
  p3:    ["no battery, no plug", 60],
  end:   ["SIPPO", 120]
};

function product(g, t) {
  const m = find(t);
  // p1, p2, p3: whole product 1.4 times as big, same shape.
  // The product's full height at 1.4 is about 616 px (plant top local -200, body bottom local 240),
  // so keeping the old bottom line y = 570 would put the plant top at about y -46, outside the frame (y 80..1840).
  // To keep the frame rule, the product top sits at y = 80, so origin y = 80 + 200 * 1.4 = 360
  // and the bottom line moves to y = 360 + 240 * 1.4 = 696.
  const big = m.name === "p1" || m.name === "p2" || m.name === "p3";
  const s = big ? 1.4 : 1;
  const oy = big ? 360 : 330;
  g.group("product", () => {
    g.at(540, oy, s, () => {
      g.group("body", () => g.rect(-100, 0, 200, 240, { fill: TERRA, r: 20 }));
      g.group("rim", () => g.rect(-120, -30, 240, 40, { fill: INK, r: 10 }));
      g.group("window", () => {
        g.rect(-46, 44, 92, 162, { fill: INK, r: 8 });
        g.rect(-40, 50, 80, 150, { fill: CREAM, r: 6 });
      });
      g.group("water", () => {
        const f = level(t);
        g.rect(-40, 50 + 150 * (1 - f), 80, 150 * f, { fill: WATER });
      });
      g.group("plant", () => {
        g.line(0, -30, 0, -180, { stroke: LEAF, width: 12 });
        g.ellipse(-28, -110, 34, 16, { fill: LEAF, turn: -30 });
        g.ellipse(28, -150, 34, 16, { fill: LEAF, turn: 30 });
        g.ellipse(-20, -185, 26, 13, { fill: LEAF, turn: -20 });
      });
    });
  });
}

function headline(g, t, m) {
  const h = HEAD[m.name];
  if (!h) return;
  const p = ease((t - m.from) / 0.4);
  // p1, p2, p3: product bottom is at 696, so the headline sits lower (rest y 800) to avoid lying on the product.
  const big = m.name === "p1" || m.name === "p2" || m.name === "p3";
  let x = 540, y = big ? 800 : 690, size = h[1];
  if (m.move === "pop") size = h[1] * (0.5 + 0.5 * p);
  if (m.move === "rise") y = big ? 860 - 60 * p : 750 - 60 * p;
  if (m.move === "slide_left") x = 620 - 80 * p;
  if (m.move === "drop") y = big ? 740 + 60 * p : 630 + 60 * p;
  g.group("headline", () => g.text(h[0], x, y, size, { fill: INK, bold: true }));
}

function pic1(g, t, m) {
  const p = clamp((t - m.from) / 3.5);
  const n = Math.floor(30 * p);
  g.group("pic1", () => {
    for (let i = 0; i < 30; i++) {
      const c = i % 6, r = Math.floor(i / 6);
      g.rect(200 + c * 130, 920 + r * 110, 80, 80, {
        fill: i < n ? TERRA : INK,
        alpha: i < n ? 1 : 0.2,
        r: 12
      });
    }
  });
}

function pic2(g, t) {
  const q = level(t);
  const yl = 1310 - 400 * q;
  g.group("pic2", () => {
    g.rect(430, 900, 220, 420, { fill: INK, alpha: 0.12, r: 20 });
    g.rect(440, 1310 - 400 * q, 200, 400 * q, { fill: WATER });
    g.line(400, yl, 460, yl, { stroke: INK, width: 8 });
  });
}

function pic3(g, t, m) {
  const p = clamp((t - m.from) / 3.5);
  const px = 120 + 380 * p;
  g.group("pic3", () => {
    g.rect(760, 1040, 200, 220, { fill: INK, r: 24 });
    g.circle(820, 1120, 14, { fill: CREAM });
    g.circle(900, 1120, 14, { fill: CREAM });
    g.rect(px, 1100, 140, 60, { fill: TERRA, r: 12 });
  });
}

function price(g, t, m) {
  if (m.name === "price") {
    const p = ease((t - m.from) / 0.4);
    const size = 200 * (0.5 + 0.5 * p);
    g.group("price", () => g.text("$24", 540, 1530, size, { fill: TERRA, bold: true }));
  }
  if (m.name === "end") {
    g.group("price", () => g.text("$24", 540, 1530, 200, { fill: TERRA, bold: true }));
  }
}

function button(g, t, m) {
  if (m.name !== "end") return;
  const p = clamp((t - m.from) / 0.4);
  g.group("button", () => {
    g.rect(290, 1640, 500, 100, { fill: TERRA, r: 50, alpha: p });
    g.text("Order now", 540, 1690, 52, { fill: CREAM, bold: true, alpha: p });
  });
}

const draw = (t, g) => {
  const m = find(t);
  g.group("bg", () => g.rect(0, 0, 1080, 1920, { fill: CREAM }));
  product(g, t);
  headline(g, t, m);
  if (m.name === "hook") {
    g.group("sub", () => g.text("Forgot to water again?", 540, 790, 48, { fill: INK, bold: true }));
  }
  if (m.name === "p1") pic1(g, t, m);
  if (m.name === "p2") pic2(g, t);
  if (m.name === "p3") pic3(g, t, m);
  price(g, t, m);
  button(g, t, m);
};

video({ timeline, draw });
