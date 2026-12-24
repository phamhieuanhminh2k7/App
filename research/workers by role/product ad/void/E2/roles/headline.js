function draw(t, g) {
  const m = S.moment(t);
  const H = S.headline[m.name];
  if (!H) return;
  const k = S.ease(t, m.from, m.from + 0.4);
  let x = 540, y = 210, size = H.size;
  if (m.name === 'hook') {
    // SIPPO is already on screen at full legibility from the first frame (size 96, well above 44), then grows to full size in the first 0.4 s
    size = 96 + (H.size - 96) * k;
  } else if (m.name === 'p1') {
    // starts left of centre and slides to 540; start offset kept at 45 so the 870-wide line stays inside the box
    x = 540 + 45 * (1 - k);
  } else if (m.name === 'p2') {
    y = 210 + 60 * (1 - k);
  } else if (m.name === 'p3') {
    x = 540 - 60 * (1 - k);
  }
  g.group("headline", () => {
    g.text(H.text, x, y, size, { fill: S.col.INK, bold: true });
  });
}
