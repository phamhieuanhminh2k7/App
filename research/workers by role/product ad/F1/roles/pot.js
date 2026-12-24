function draw(t, g) {
  const C = S.col;
  const m = S.now(t);
  const B = S.box[m.name].product;

  // Water level: the only thing that changes inside the pot.
  let L;
  if (m.name === "hook") L = 0.8;
  else if (m.name === "p1") L = 0.8 - 0.55 * S.ease(t, m.from, m.to);
  else if (m.name === "p2") L = 0.25;
  else L = 0.6;
  L = Math.min(1, Math.max(0, L));

  // Size: always 1, so the whole product (bounds local x 36..404, y 14..530)
  // fits inside its box of the sheet (440 x 550) in every moment.
  const K = 1;

  // Entrance: the move of this moment, done in its first 0.4 s.
  const p = S.ease(t, m.from, m.from + 0.4);
  let e = 1, dx = 0, dy = 0, A = 1;
  switch (m.move) {
    case "pop":         e = 0.7 + 0.3 * p; break;
    case "rise":        dy = (1 - p) * 120; break;
    case "slide_left":  dx = (1 - p) * 20; e = 0.85 + 0.15 * p; break;
    case "drop":        dy = -(1 - p) * 120; break;
    case "slide_right": dx = -(1 - p) * 20; e = 0.85 + 0.15 * p; break;
    case "fade":        A = 0.25 + 0.75 * p; break;
  }
  const s = K * e;

  // Centre the local bounds (x centre 220, y centre 272) on the centre of the
  // product box (x +220, y +275), then keep the whole product inside the frame.
  const ox = Math.min(Math.max(B.x + 220 - 220 * s + dx, 40 - 36 * s), 1040 - 404 * s);
  const oy = Math.min(Math.max(B.y + 275 - 272 * s + dy, 80 - 14 * s), 1840 - 530 * s);

  g.group("bg", () => {
    g.rect(0, 0, 1080, 1920, { fill: C.CREAM });
  });

  g.group("product", () => {
    g.at(ox, oy, s, () => {
      g.group("plant", () => {
        g.rect(214, 60, 12, 110, { fill: C.LEAF, alpha: A });
        g.ellipse(166, 72, 62, 30, { fill: C.LEAF, alpha: A, turn: -25 });
        g.ellipse(274, 52, 62, 30, { fill: C.LEAF, alpha: A, turn: 25 });
      });

      g.group("body", () => {
        g.rect(50, 190, 340, 340, { fill: C.TERRA, r: 30, alpha: A });
      });

      g.group("rim", () => {
        g.rect(36, 160, 368, 40, { fill: C.INK, r: 14, alpha: A });
      });

      g.group("window", () => {
        g.rect(170, 250, 100, 230, { fill: C.INK, r: 16, alpha: A });
        g.rect(180, 260, 80, 210, { fill: C.CREAM, r: 8, alpha: A });
      });

      g.group("water", () => {
        const h = L * 200;
        if (h > 0) {
          g.rect(180, 460 - h, 80, h, { fill: C.WATER, r: Math.min(8, h / 2), alpha: A });
        }
      });
    });
  });
}
