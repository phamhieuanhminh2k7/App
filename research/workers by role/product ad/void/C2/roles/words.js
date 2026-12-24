function draw(t, g) {
  const m = S.moment(t);
  const ink = S.col.ink, terra = S.col.terra, leaf = S.col.leaf, cream = S.col.cream;
  const OFF = 40;
  const e = S.ease(t, m.from, m.from + S.IN);
  const k = 1 - e;

  // Entrance of a moment's leading words, driven by the moment's move.
  // Words stay at alpha 1 so they are on screen from moment.from.
  function motion(move) {
    const mo = { dx: 0, dy: 0, sc: 1, al: 1 };
    if (move === "rise") mo.dy = k * OFF;
    else if (move === "drop") mo.dy = -k * OFF;
    else if (move === "slide_left") mo.dx = k * OFF;
    else if (move === "slide_right") mo.dx = -k * OFF;
    else if (move === "pop") mo.sc = 0.5 + 0.5 * e;
    return mo;
  }
  const still = { dx: 0, dy: 0, sc: 1, al: 1 };

  // Headline: the name SIPPO in hook and end; two-line headlines in p1, p2, p3.
  if (["hook", "p1", "p2", "p3", "end"].includes(m.name)) {
    g.group("headline", () => {
      if (m.name === "hook") {
        // Leading words of hook: the name SIPPO, popping in.
        const mo = motion(m.move);
        g.at(540 + mo.dx, S.type.name.y + mo.dy, mo.sc, () => {
          g.text(S.words.hook.headline[0], 0, 0, S.type.name.size, { fill: ink, alpha: 1, bold: true });
        });
      } else if (m.name === "end") {
        // The name SIPPO holds still in end.
        g.at(540, S.type.name.y, 1, () => {
          g.text(S.words.end.headline[0], 0, 0, S.type.name.size, { fill: ink, alpha: 1, bold: true });
        });
      } else {
        const mo = motion(m.move);
        const lines = S.words[m.name].headline;
        lines.forEach((line, i) => {
          const y = S.type.head.y[i];
          g.at(540 + mo.dx, y + mo.dy, mo.sc, () => {
            g.text(line, 0, 0, S.type.head.size, { fill: ink, alpha: 1, bold: true });
          });
        });
      }
    });
  }

  // Sub line: only in hook, held still.
  if (m.name === "hook") {
    g.group("sub", () => {
      g.text(S.words.hook.sub, 540, S.type.sub.y, S.type.sub.size, { fill: ink, alpha: 1 });
    });
  }

  // Price: the price itself makes the move in price; it holds still in end.
  if (m.name === "price" || m.name === "end") {
    g.group("price", () => {
      const mo = m.name === "price" ? motion(m.move) : still;
      g.at(540 + mo.dx, S.type.price.y + mo.dy, mo.sc, () => {
        g.text(S.words[m.name].price, 0, 0, S.type.price.size, { fill: terra, alpha: 1, bold: true });
      });
    });
  }

  // Button: only in end; it makes the end's move.
  if (m.name === "end") {
    g.group("button", () => {
      const mo = motion(m.move);
      const b = S.type.button;
      g.rect(b.x - b.w / 2 + mo.dx, b.y - b.h / 2 + mo.dy, b.w, b.h, {
        fill: leaf, r: 60, alpha: 1
      });
      g.text(S.words.end.button, b.x + mo.dx, b.y + mo.dy, b.size, {
        fill: cream, alpha: 1, bold: true
      });
    });
  }
}
