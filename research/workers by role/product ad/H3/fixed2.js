// ===== the video =====
const C = { CREAM: "#F6F1E7", INK: "#1F2A24", TERRA: "#C8643C", LEAF: "#3E8E55", WATER: "#3B86C8" };

const timeline = [
  { name: "hook",  from: 0,    to: 3,    move: "pop" },
  { name: "p1",    from: 3,    to: 7,    move: "rise" },
  { name: "p2",    from: 7,    to: 11,   move: "slide_left" },
  { name: "p3",    from: 11,   to: 15,   move: "drop" },
  { name: "price", from: 15,   to: 17.5, move: "pop" },
  { name: "end",   from: 17.5, to: 20,   move: "fade" },
];

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const ease = (u) => { const v = clamp(u, 0, 1); return v * v * (3 - 2 * v); };
const momentAt = (t) => timeline.find(m => t >= m.from && t < m.to) || timeline[timeline.length - 1];
const waterH = (t) => 70 + 30 * Math.sin(t * 0.9); // local units, range 40..100
const inSell = (m) => m.name === "p1" || m.name === "p2" || m.name === "p3";

const heads = {
  hook: { text: "SIPPO", size: 160 },
  p1: { text: "30 days", size: 150 },
  p2: { text: "window", size: 150 },
  p3: { text: "no battery", size: 130 },
  end: { text: "SIPPO", size: 150 },
};

const subs = {
  hook: "Forgot to water again?",
  p1: "Waters itself for 30 days",
  p2: "A window shows the water",
  p3: "No battery, no plug",
};

function product(t, g) {
  const h = waterH(t);
  const m = momentAt(t);
  const s = 1.3 * (inSell(m) ? 1.4 : 1);
  const y0 = 926 - 220 * s; // bottom line stays at y 926
  g.group("product", () => {
    g.at(540, y0, s, () => {
      g.group("body", () => {
        g.poly([[-100, 0], [100, 0], [85, 220], [-85, 220]], { fill: C.TERRA });
      });
      g.group("rim", () => {
        g.rect(-120, -30, 240, 30, { fill: C.INK, r: 10 });
      });
      g.group("window", () => {
        g.rect(-40, 60, 80, 120, { fill: C.CREAM, r: 8 });
      });
      g.group("water", () => {
        g.rect(-36, 180 - h, 72, h, { fill: C.WATER });
      });
      g.group("plant", () => {
        g.line(0, -30, 0, -130, { stroke: C.LEAF, width: 12 });
        g.ellipse(-30, -100, 36, 18, { fill: C.LEAF, turn: -30 });
        g.ellipse(30, -120, 36, 18, { fill: C.LEAF, turn: 30 });
      });
    });
  });
}

function headline(t, g) {
  const m = momentAt(t);
  const h = heads[m.name];
  if (!h) return;
  const p = ease((t - m.from) / 0.4);
  const sell = inSell(m);
  const base = sell ? (m.name === "p3" ? 200 : 160) : 230;
  let x = 540, y = base, s = h.size;
  if (m.move === "pop") s = h.size * (0.6 + 0.4 * p);
  if (m.move === "rise") y = base + (1 - p) * (sell ? 20 : 100);
  if (m.move === "slide_left") x = 540 + (1 - p) * 100;
  if (m.move === "drop") y = base - (1 - p) * (sell ? 40 : 70);
  g.group("headline", () => {
    g.text(h.text, x, y, s, { fill: C.INK, bold: true });
  });
}

function sub(t, g) {
  const m = momentAt(t);
  const s = subs[m.name];
  if (!s || t < m.from + 0.4) return;
  g.group("sub", () => {
    g.text(s, 540, inSell(m) ? 970 : 360, 48, { fill: C.INK });
  });
}

function pic1(t, g) {
  const m = momentAt(t);
  if (m.name !== "p1") return;
  const tl = clamp((t - m.from - 0.4) / 3.2, 0, 1);
  const d = Math.floor(tl * 30);
  g.group("pic1", () => {
    for (let i = 0; i < 30; i++) {
      const col = i % 10, row = Math.floor(i / 10);
      const x = 186 + col * 72, y = 1080 + row * 72;
      if (i < d) {
        g.rect(x, y, 60, 60, { fill: C.LEAF, r: 8 });
      } else {
        g.rect(x, y, 60, 60, { fill: C.INK, r: 8, alpha: 0.15 });
      }
    }
  });
}

function pic2(t, g) {
  const m = momentAt(t);
  if (m.name !== "p2") return;
  const lvl = (waterH(t) - 40) / 60;
  const top = 1020, bot = 1340;
  const yv = bot - lvl * (bot - top);
  g.group("pic2", () => {
    g.rect(480, top, 120, bot - top, { fill: C.INK, alpha: 0.15 });
    g.rect(480, yv, 120, bot - yv, { fill: C.WATER });
    g.poly([[470, yv], [432, yv - 18], [432, yv + 18]], { fill: C.TERRA });
  });
}

function pic3(t, g) {
  const m = momentAt(t);
  if (m.name !== "p3") return;
  const bob = 10 * Math.sin(t * 2);
  g.group("pic3", () => {
    g.rect(640, 1080, 160, 200, { fill: C.INK, r: 24 });
    g.rect(676, 1140, 22, 44, { fill: C.CREAM });
    g.rect(742, 1140, 22, 44, { fill: C.CREAM });
    g.rect(280, 1140 + bob, 120, 60, { fill: C.TERRA, r: 12 });
    g.rect(400, 1152 + bob, 36, 12, { fill: C.INK });
    g.rect(400, 1176 + bob, 36, 12, { fill: C.INK });
    g.line(610, 1060, 830, 1300, { stroke: C.TERRA, width: 16 });
  });
}

function price(t, g) {
  const m = momentAt(t);
  if (m.name === "price") {
    const p = ease((t - m.from) / 0.4);
    const s = 380 * (0.6 + 0.4 * p);
    g.group("price", () => {
      g.text("$24", 540, 1200, s, { fill: C.INK, bold: true });
    });
  } else if (m.name === "end") {
    g.group("price", () => {
      g.text("$24", 540, 1200, 260, { fill: C.INK, bold: true });
    });
  }
}

function button(t, g) {
  const m = momentAt(t);
  if (m.name !== "end") return;
  const p = ease((t - m.from) / 0.4);
  g.group("button", () => {
    g.rect(290, 1600, 500, 120, { fill: C.TERRA, r: 60, alpha: p });
    g.text("Buy now", 540, 1660, 56, { fill: C.CREAM, alpha: p, bold: true });
  });
}

const draw = (t, g) => {
  g.group("bg", () => {
    g.rect(0, 0, 1080, 1920, { fill: C.CREAM });
  });
  product(t, g);
  headline(t, g);
  sub(t, g);
  pic1(t, g);
  pic2(t, g);
  pic3(t, g);
  price(t, g);
  button(t, g);
};

video({ timeline, draw });
