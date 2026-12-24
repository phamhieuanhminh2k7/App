function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'p3') return;
  const u = t - m.from;
  const a = S.ease(t, m.from, m.from + 0.6);
  const p1 = S.ease(t, m.from + 0.8, m.from + 1.6);
  const p2 = S.ease(t, m.from + 1.8, m.from + 2.6);
  const dx = (1 - a) * -40;
  const bob = Math.sin(u * 2) * 6;
  const strike = (x1, y1, x2, y2, p) => {
    if (p <= 0) return;
    g.line(x1, y1, x1 + (x2 - x1) * p, y1 + (y2 - y1) * p,
      { stroke: S.col.TERRA, width: 18, alpha: 1 });
  };
  g.group("pic3", () => {
    // plug (INK), unplugged, with a loose cord
    g.group("plug", () => {
      const px = 220 + dx, py = 1400 + bob;
      g.rect(px, py, 180, 150, { fill: S.col.INK, r: 20, alpha: a });
      g.rect(px + 30, py - 70, 20, 80, { fill: S.col.INK, alpha: a });
      g.rect(px + 110, py - 70, 20, 80, { fill: S.col.INK, alpha: a });
      const cord = [[px + 90, py + 150], [px + 110, py + 200], [px + 70, py + 250], [px + 130, py + 300]];
      for (let i = 0; i < cord.length - 1; i++) {
        g.line(cord[i][0], cord[i][1], cord[i + 1][0], cord[i + 1][1],
          { stroke: S.col.INK, width: 12, alpha: a });
      }
    });
    // battery (LEAF)
    g.group("battery", () => {
      const bx = 620 + (1 - a) * 40, by = 1420 - bob;
      g.rect(bx, by, 200, 120, { fill: S.col.LEAF, r: 16, alpha: a });
      g.rect(bx + 200, by + 30, 24, 60, { fill: S.col.LEAF, alpha: a });
    });
    // struck-through strokes (TERRA), drawn in turn
    g.group("strikes", () => {
      strike(180, 1300, 470, 1600, p1);
      strike(560, 1380, 860, 1580, p2);
    });
  });
}
