function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'p1') return;
  const u = t - m.from;
  const cols = 6, tw = 120, th = 90, gx = 30, gy = 30;
  const ox = 105, oy = 1205;
  g.group("pic1", () => {
    for (let k = 0; k < 30; k++) {
      const c = k % cols, r = Math.floor(k / cols);
      const x = ox + c * (tw + gx), y = oy + r * (th + gy);
      const start = 0.4 + k * 0.1;
      const a = Math.min(1, Math.max(0, (u - start) / 0.2));
      g.rect(x, y, tw, th, { fill: S.col.INK, r: 14, alpha: 0.12 });
      if (a > 0) {
        const w = tw * a, h = th * a;
        g.rect(x + (tw - w) / 2, y + (th - h) / 2, w, h, { fill: S.col.LEAF, r: 14 * a });
      }
    }
  });
}
