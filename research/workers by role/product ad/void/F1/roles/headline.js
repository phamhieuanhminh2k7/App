function draw(t, g) {
  const m = S.now(t);
  const names = ["hook", "p1", "p2", "p3", "end"];
  if (names.indexOf(m.name) < 0) return;

  const b = S.box[m.name].headline;
  const text = S.words[m.name].headline;
  const size = S.size.headline;
  const cx = b.x + b.w / 2;
  const cy = b.y + b.h / 2;

  // k goes 0..1 over the first 0.4 s of the moment
  const k = S.ease(t, m.from, m.from + 0.4);

  let x = cx, y = cy, s = 1, alpha = 1;

  if (m.name === "hook") {
    // pop: words are already on screen at 0 s at 0.7 size (44.8 high, at least 44), growing to full size
    s = 0.7 + 0.3 * k;
  } else if (m.name === "p1") {
    // rise: comes up from just below its place
    y = cy + (1 - k) * 30;
  } else if (m.name === "p2") {
    // slide_left: moves leftward into place, starting inside the frame
    x = cx + (1 - k) * 40;
  } else if (m.name === "p3") {
    // drop: comes down from just above its place
    y = cy - (1 - k) * 40;
  } else if (m.name === "end") {
    // fade: only gets visible
    alpha = k;
  }

  g.group("headline", () => {
    g.at(x, y, s, () => {
      g.text(text, 0, 0, size, { fill: S.col.INK, alpha: alpha, bold: true });
    });
  });
}
