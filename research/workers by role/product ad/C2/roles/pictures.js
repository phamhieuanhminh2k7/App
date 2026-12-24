function draw(t, g) {
  const m = S.moment(t).name;

  if (m === "p1") {
    // 30 day dots fill one by one with water (6 columns x 5 rows, kept above y 940)
    const filled = Math.floor(30 * S.ease(t, 3.4, 6.6));
    g.group("pic1", () => {
      for (let i = 0; i < 30; i++) {
        const c = i % 6;
        const r = Math.floor(i / 6);
        const x = 200 + c * 136;
        const y = 600 + r * 70;
        const on = i < filled;
        g.circle(x, y, 30, {
          fill: on ? S.col.water : S.col.ink,
          alpha: on ? 1 : 0.15
        });
      }
    });
  }

  if (m === "p2") {
    // Enlarged level gauge; water level rises and settles (kept above y 940)
    const e = S.ease(t, 7.4, 10.2);
    const L = 0.25 + 0.65 * e;
    const innerTop = 596;
    const innerH = 292;
    const bottom = 888;
    const waterH = innerH * L;
    g.group("pic2", () => {
      g.rect(400, 580, 280, 340, { fill: S.col.ink, r: 20 });
      g.rect(416, 596, 248, 308, { fill: S.col.cream, r: 12 });
      g.rect(416, bottom - waterH, 248, waterH, { fill: S.col.water });
      g.line(370, 640, 395, 640, { stroke: S.col.ink, width: 8 });
      g.line(370, 740, 395, 740, { stroke: S.col.ink, width: 8 });
      g.line(370, 840, 395, 840, { stroke: S.col.ink, width: 8 });
    });
  }

  if (m === "p3") {
    // Battery and plug, both crossed out by terra lines (all above y 940)
    const e1 = S.ease(t, 11.4, 12.2);
    const e2 = S.ease(t, 11.6, 12.4);
    g.group("pic3", () => {
      // battery
      g.rect(200, 680, 200, 120, { fill: S.col.ink, r: 16 });
      g.rect(400, 710, 20, 60, { fill: S.col.ink });
      // plug
      g.rect(660, 690, 160, 120, { fill: S.col.leaf, r: 20 });
      g.rect(690, 620, 16, 70, { fill: S.col.ink });
      g.rect(754, 620, 16, 70, { fill: S.col.ink });
      // crossing lines
      g.line(180, 660, 180 + 240 * e1, 660 + 160 * e1, { stroke: S.col.terra, width: 16 });
      g.line(640, 600, 640 + 220 * e2, 600 + 240 * e2, { stroke: S.col.terra, width: 16 });
    });
  }
}
