function draw(t, g) {
  const m = S.moment(t);
  const e = S.ease(t, m.from, m.from + S.IN);

  // Pot anchor: the base sits at y 1620, so the whole pot stays inside the product area.
  const BX = 540;
  const BY = 1620;
  const AMP = 20; // entrance travel in px, kept small so the pot stays inside its area

  let s = S.potScale.normal;
  let dx = 0;
  let dy = 0;

  if (m.name === "hook") {
    s = S.potScale.hook;
  }

  if (m.move === "rise") {
    dy = (1 - e) * AMP;
  } else if (m.move === "drop") {
    dy = -(1 - e) * AMP;
  } else if (m.move === "slide_left") {
    dx = (1 - e) * 80;
  } else if (m.move === "slide_right") {
    dx = -(1 - e) * 80;
  } else if (m.move === "pop") {
    if (m.name === "hook") {
      s = S.potScale.hook * (0.5 + 0.5 * e);
    } else {
      s = S.potScale.normal * (0.8 + 0.2 * e);
    }
  }

  let level = 0.8;
  if (m.name === "hook") {
    level = 1.0;
  } else if (m.name === "p1") {
    level = 1.0 - 0.65 * S.ease(t, 3.0, 7.0);
  } else if (m.name === "p2") {
    level = 0.35 + 0.45 * S.ease(t, 7.0, 10.6);
  }

  g.group("bg", () => {
    g.rect(0, 0, 1080, 1920, { fill: S.col.cream });
  });

  g.group("product", () => {
    g.at(BX + dx, BY + dy, s, () => {
      S.pot(g, level);
    });
  });
}
