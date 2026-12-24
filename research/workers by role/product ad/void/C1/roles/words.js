// WORDS (words role only). Draws the groups headline, sub, price and button.
// The leading words of each moment make its move in the first 0.4 s.
function draw(t, g) {
  const C = S.col;
  const T = S.textY;
  const m = S.moment(t);
  const name = m.name;
  const w = S.words[name] || {};
  const k = Math.min(1, Math.max(0, S.ease(t, m.from, m.from + 0.4)));

  // HEADLINE: hook pop (0.7 -> 1), p1 rise, p2 slide_left, p3 drop.
  // The name SIPPO is drawn from the very first instant of hook.
  if (w.head) {
    let size = w.headSize;
    let x = 540;
    let y = T.headline;
    if (name === "hook") size = w.headSize * (0.7 + 0.3 * k);   // pop: 0.7 -> 1
    if (name === "p1") y += 16 * (1 - k);                       // rise: comes up from below
    if (name === "p2") x += 30 * (1 - k);                       // slide_left: moves into place
    if (name === "p3") y -= 16 * (1 - k);                       // drop: comes down from above
    g.group("headline", () => {
      g.text(w.head, x, y, size, { fill: C.INK, bold: true });
    });
  }

  // SUB: appears at the moment's start, no move.
  if (w.sub) {
    g.group("sub", () => {
      g.text(w.sub, 540, T.sub, w.subSize, { fill: C.INK });
    });
  }

  // PRICE: pops in the price moment (0.7 -> 1), and is shown at full size in end.
  if (name === "price" && w.price) {
    const size = w.priceSize * (0.7 + 0.3 * k);                 // pop: 0.7 -> 1
    g.group("price", () => {
      g.text(w.price, 540, T.price, size, { fill: C.INK, bold: true });
    });
  } else if (name === "end" && S.words.end.price) {
    g.group("price", () => {
      g.text(S.words.end.price, 540, T.price, S.words.end.priceSize, { fill: C.INK, bold: true });
    });
  }

  // BUTTON: only in end. Its words are fully opaque at every instant from the start;
  // the shape fades in over 0.4 s.
  if (name === "end") {
    const a = 0.5 + 0.5 * k;
    g.group("button", () => {
      g.rect(240, 1680, 600, 130, { fill: C.TERRA, r: 65, alpha: a });
      g.text(S.words.end.button, 540, T.button, S.words.end.buttonSize, { fill: C.CREAM, bold: true });
    });
  }
}
