function draw(t, g) {
  if (S.now(t).name !== "p1") return;
  if (t < 3.6) return; // picture waits until the product has moved in clear of it
  const col = S.col;
  const bx = S.box.p1.pic1;               // {x:540, y:200, w:480, h:550}
  const u = S.ease(t, 3.3, 6.2);           // 0..1 progress through the 30 days
  const vis = S.ease(t, 3.6, 3.9);         // 0..1 picture fades in
  const done = Math.round(u * 30);         // days passed, 0..30
  const cell = 60, gap = 20;
  const ox = bx.x + 50, oy = bx.y + 45;    // grid stays inside the box

  g.group("pic1", () => {
    g.rect(bx.x, bx.y, bx.w, bx.h, {fill: col.INK, alpha: 0.06 * vis, r: 30});
    for (let i = 0; i < 30; i++) {
      const c = i % 5, r = Math.floor(i / 5);
      const x = ox + c * (cell + gap);
      const y = oy + r * (cell + gap);
      if (i === done && done < 30) {
        g.rect(x, y, cell, cell, {fill: col.TERRA, r: 12, alpha: vis});
      } else if (i < done) {
        g.rect(x, y, cell, cell, {fill: col.LEAF, r: 12, alpha: vis});
      } else {
        g.rect(x, y, cell, cell, {fill: col.INK, alpha: 0.15 * vis, r: 12});
      }
    }
  });
}
