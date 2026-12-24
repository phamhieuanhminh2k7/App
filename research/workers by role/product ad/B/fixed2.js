// ===== the video =====
const CREAM = "#F6F1E7", INK = "#1F2A24", TERRA = "#C8643C", LEAF = "#3E8E55", WATER = "#3B86C8";

const clamp = (x) => Math.max(0, Math.min(1, x));

const TL = [
  { name: "hook",  from: 0,    to: 3.5,  move: "pop" },
  { name: "p1",    from: 3.5,  to: 7,    move: "rise" },
  { name: "p2",    from: 7,    to: 10.5, move: "slide_left" },
  { name: "p3",    from: 10.5, to: 14,   move: "drop" },
  { name: "price", from: 14,   to: 16.5, move: "slide_right" },
  { name: "end",   from: 16.5, to: 20,   move: "fade" }
];

const HEAD = {
  hook: { t: "SIPPO", s: 110, sub: "Forgot to water again?" },
  p1:   { t: "waters itself for 30 days", s: 60, sub: "Your plant drinks on schedule." },
  p2:   { t: "a window shows the water", s: 60, sub: "Read the level at a glance." },
  p3:   { t: "no battery, no plug", s: 60, sub: "Nothing to charge or plug in." }
};

video({
  timeline: TL,
  draw: (t, g) => {
    const m = TL.find((x) => t >= x.from && t < x.to) || TL[TL.length - 1];
    const lt = t - m.from;
    const p = clamp(lt / 0.4);

    // entrance transform for the moment's move
    const e = { dx: 0, dy: 0, k: 1, a: 1 };
    switch (m.move) {
      case "pop":         e.k = 0.5 + 0.5 * p; break;
      case "rise":        e.dy = 80 * (1 - p); break;
      case "drop":        e.dy = -80 * (1 - p); break;
      case "slide_left":  e.dx = 80 * (1 - p); break;
      case "slide_right": e.dx = -250 * (1 - p); break;
      case "fade":        e.a = p; break;
    }
    const id = { dx: 0, dy: 0, k: 1, a: 1 };

    // product size and place: in p1, p2, p3 it is 1.4 times bigger,
    // standing on the same bottom line (y 890); body bottom = y + 100 * s
    const selling = m.name === "p1" || m.name === "p2" || m.name === "p3";
    const PS = selling ? 1.3 * 1.4 : 1.3;   // 1.82 or 1.3
    const PY = 890 - 100 * PS;              // 708 or 760

    // water level: p1 drains, p2 is read by sweeping, otherwise steady
    let lvl = 0.7;
    if (m.name === "p1") lvl = 0.9 - 0.5 * (lt / 3.5);
    if (m.name === "p2") lvl = 0.5 + 0.4 * Math.sin(lt * 2);

    // product: always on screen, same shapes everywhere
    const drawProduct = () => {
      g.group("product", () => {
        g.at(540, PY, PS, () => {
          g.group("body", () => g.rect(-130, -100, 260, 200, { fill: TERRA, r: 24 }));
          g.group("rim", () => g.rect(-150, -120, 300, 40, { fill: INK, r: 12 }));
          g.group("window", () => g.rect(-40, -40, 80, 120, { fill: CREAM }));
          g.group("water", () => g.rect(-40, 80 - 120 * lvl, 80, 120 * lvl, { fill: WATER }));
          g.group("plant", () => {
            g.line(0, -120, 0, -260, { stroke: LEAF, width: 8 });
            g.ellipse(-30, -200, 36, 16, { fill: LEAF, turn: -30 });
            g.ellipse(30, -235, 36, 16, { fill: LEAF, turn: 30 });
          });
        });
      });
    };

    g.group("bg", () => g.rect(0, 0, 1080, 1920, { fill: CREAM }));
    drawProduct();

    // headline and sub line for hook, p1, p2, p3
    if (HEAD[m.name]) {
      const h = HEAD[m.name];
      g.group("headline", () => {
        const y = 1020 + e.dy;
        g.text(h.t, 540 + e.dx, y, h.s * e.k, { fill: INK, alpha: e.a, bold: true });
      });
      g.group("sub", () => {
        g.text(h.sub, 540, 1170, 48, { fill: INK, alpha: 1 });
      });
    }

    // pictures
    if (m.name === "p1") {
      const days = Math.floor(clamp(lt / 3.5) * 30);
      g.group("pic1", () => {
        for (let i = 0; i < 30; i++) {
          const col = i % 6, row = Math.floor(i / 6);
          const lit = i < days;
          g.rect(270 + col * 92, 1220 + row * 92, 80, 80, {
            fill: lit ? LEAF : INK, alpha: lit ? 1 : 0.15, r: 10
          });
        }
      });
    }

    if (m.name === "p2") {
      const y = 1630 - 380 * lvl;
      g.group("pic2", () => {
        g.rect(440, 1250, 200, 380, { fill: INK, alpha: 0.15, r: 20 });
        g.rect(440, 1630 - 380 * lvl, 200, 380 * lvl, { fill: WATER, r: 20 });
        g.line(420, y, 660, y, { stroke: INK, width: 6 });
      });
    }

    if (m.name === "p3") {
      const q = clamp(lt / 0.8);     // plug slides in from the start
      const x = clamp((lt - 1) / 0.4);
      g.group("pic3", () => {
        // plug (moving)
        g.at(-150 * (1 - q), 0, 1, () => {
          g.rect(300, 1380, 120, 80, { fill: INK, r: 12 });
          g.rect(330, 1330, 14, 50, { fill: INK });
          g.rect(386, 1330, 14, 50, { fill: INK });
          g.line(420, 1420, 540, 1420, { stroke: INK, width: 8 });
        });
        // battery
        g.rect(600, 1380, 140, 80, { fill: INK, r: 12 });
        g.rect(740, 1405, 12, 30, { fill: INK });
        // crosses appear after 1 s
        g.line(280, 1310, 440, 1480, { stroke: TERRA, width: 16, alpha: x });
        g.line(440, 1310, 280, 1480, { stroke: TERRA, width: 16, alpha: x });
        g.line(580, 1360, 760, 1490, { stroke: TERRA, width: 16, alpha: x });
        g.line(760, 1360, 580, 1490, { stroke: TERRA, width: 16, alpha: x });
      });
    }

    // price: slides in during price moment, stays in end
    if (m.name === "price" || m.name === "end") {
      const pe = m.name === "price" ? e : id;
      g.group("price", () => {
        g.text("$24", 540 + pe.dx, 1120, 200, { fill: INK, bold: true });
      });
    }

    // end: name, and button fades in
    if (m.name === "end") {
      g.group("headline", () => {
        g.text("SIPPO", 540, 960, 96, { fill: INK, bold: true });
      });
      g.group("button", () => {
        g.rect(340, 1300, 400, 100, { fill: LEAF, r: 50, alpha: e.a });
        g.text("Order now", 540, 1350, 56, { fill: CREAM, alpha: e.a, bold: true });
      });
    }
  }
});
