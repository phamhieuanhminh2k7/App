function draw(t, g) {
  var C = S.col;
  var m = S.now(t);
  if (!m) m = { name: "hook", from: 0, to: 3, move: "pop" };
  var B = S.box[m.name].product;

  // Water level: the only thing that changes inside the pot.
  var L;
  if (m.name === "hook") L = 0.8;
  else if (m.name === "p1") L = 0.8 - 0.55 * S.ease(t, m.from, m.to);
  else if (m.name === "p2") L = 0.25;
  else L = 0.6;
  L = Math.min(1, Math.max(0, L));

  // Entrance: the move of this moment, done in its first 0.4 s.
  var p = S.ease(t, m.from, m.from + 0.4);
  var s = 1, dx = 0, dy = 0, A = 1;
  if (m.move === "pop") s = 0.7 + 0.3 * p;
  else if (m.move === "rise") dy = (1 - p) * 120;
  else if (m.move === "slide_left") { dx = (1 - p) * 20; s = 0.85 + 0.15 * p; }
  else if (m.move === "drop") dy = -(1 - p) * 120;
  else if (m.move === "slide_right") { dx = -(1 - p) * 20; s = 0.85 + 0.15 * p; }
  else if (m.move === "fade") A = 0.25 + 0.75 * p;

  // Scale about the centre of the product box (local size 440 x 550).
  var cx = B.x + 220, cy = B.y + 275;
  var ox = cx - 220 * s + dx;
  var oy = cy - 275 * s + dy;

  g.group("bg", function () {
    g.rect(0, 0, 1080, 1920, { fill: C.CREAM });
  });

  g.group("product", function () {
    g.at(ox, oy, s, function () {
      g.group("body", function () {
        g.rect(50, 190, 340, 340, { fill: C.TERRA, r: 30, alpha: A });
      });

      g.group("rim", function () {
        g.rect(36, 160, 368, 40, { fill: C.INK, r: 14, alpha: A });
      });

      g.group("window", function () {
        g.rect(170, 250, 100, 230, { fill: C.INK, r: 16, alpha: A });
        g.rect(180, 260, 80, 210, { fill: C.CREAM, r: 8, alpha: A });
      });

      g.group("water", function () {
        var h = L * 200;
        if (h > 0) {
          g.rect(180, 460 - h, 80, h, { fill: C.WATER, r: Math.min(8, h / 2), alpha: A });
        }
      });

      g.group("plant", function () {
        g.rect(214, 60, 12, 110, { fill: C.LEAF, alpha: A });
        g.ellipse(166, 72, 62, 30, { fill: C.LEAF, alpha: A, turn: -25 });
        g.ellipse(274, 52, 62, 30, { fill: C.LEAF, alpha: A, turn: 25 });
      });
    });
  });
}
