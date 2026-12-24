// PRODUCT (look only). Drawn around 0,0 = bottom middle of the body.
// Every shape lies inside x -220..220, y -520..0. Top of the plant is at y -520.
S.col = S.col || { CREAM: "#F6F1E7", INK: "#1F2A24", TERRA: "#C8643C", LEAF: "#3E8E55", WATER: "#3B86C8" };

S.potBox = { w: 340, h: 520 };

// Window glass area (inside the frame) and its bottom edge
const WIN = { x: -40, w: 80, top: -250, bottom: -130 };

S.pot = function (g, level) {
  const C = S.col;
  const lv = Math.min(1, Math.max(0, level));
  const innerH = WIN.bottom - WIN.top; // 120

  g.group("body", () => {
    g.rect(-150, -340, 300, 340, { fill: C.TERRA, r: 30 });
  });

  g.group("rim", () => {
    g.rect(-170, -370, 340, 30, { fill: C.INK, r: 12 });
  });

  g.group("plant", () => {
    g.line(0, -370, 0, -480, { stroke: C.LEAF, width: 14 });
    g.ellipse(-45, -430, 55, 26, { fill: C.LEAF, turn: -30 });
    g.ellipse(45, -455, 55, 26, { fill: C.LEAF, turn: 30 });
    g.ellipse(0, -490, 26, 30, { fill: C.LEAF });
  });

  g.group("window", () => {
    // frame (INK) then glass (CREAM) on top
    g.rect(WIN.x - 10, WIN.top - 10, WIN.w + 20, innerH + 20, { fill: C.INK, r: 14 });
    g.rect(WIN.x, WIN.top, WIN.w, innerH, { fill: C.CREAM, r: 6 });
  });

  g.group("water", () => {
    const wh = innerH * lv;
    g.rect(WIN.x, WIN.bottom - wh, WIN.w, wh, { fill: C.WATER });
  });
};
