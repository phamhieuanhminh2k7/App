// WORDS (words role only). Draws the groups headline, sub, price and button.
// The leading words of each moment make its move in the first 0.4 s.
function draw(t, g) {
  const C = S.col;
  const T = S.textY;
  const m = S.moment(t);
  const w = S.words[m.name] || {};
  const k = S.ease(t, m.from, m.from + 0.4);

  // HEADLINE: hook pop, p1 rise, p2 slide_left, p3 drop; end shows at once with no move.
  if (w.head) {
    let size = w.headSize;
    let x = 540;
    let y = T.headline;
    if (m.name === "hook") size = w.headSize * (0.7 + 0.3 * k);
    if (m.name === "p1") y += 16 * (1 - k);   // comes up from below
    if (m.name === "p2") x += 30 * (1 - k);   // slides left into place
    if (m.name === "p3") y -= 16 * (1 - k);   // comes down from above
    g.group("headline", () => {
      g.text(w.head, x, y, size, { fill: C.INK, bold: true });
    });
  }

  // SUB: only appears at the moment's start, no move.
  if (w.sub) {
    g.group("sub", () => {
      g.text(w.sub, 540, T.sub, w.subSize, { fill: C.INK });
    });
  }

  // PRICE: pops in p-less price moment; shown at once in end.
  if (w.price && m.name === "price") {
    const size = w.priceSize * (0.7 + 0.3 * k);
    g.group("price", () => {
      g.text(w.price, 540, T.price, size, { fill: C.INK, bold: true });
    });
  } else if (w.price && m.name === "end") {
    g.group("price", () => {
      g.text(w.price, 540, T.price, w.priceSize, { fill: C.INK, bold: true });
    });
  }

  // BUTTON: only in end; fades in (visible from the first instant).
  if (m.name === "end") {
    const a = 0.15 + 0.85 * k;
    g.group("button", () => {
      g.rect(240, 1680, 600, 130, { fill: C.TERRA, r: 65, alpha: a });
      g.text(w.button, 540, T.button, w.buttonSize, { fill: C.CREAM, alpha: a, bold: true });
    });
  }
}
