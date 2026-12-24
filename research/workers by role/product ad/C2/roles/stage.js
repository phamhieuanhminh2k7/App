function draw(t, g) {
  const m = S.moment(t);
  const e = S.ease(t, m.from, m.from + S.IN);

  // Anchor for the normal size: the pot stands on y 1600, so its top stays inside the product area.
  const BX = 540;
  const BY = 1600;

  let s = m.name === "hook" ? 1.4 : 0.9;
  let dx = 0;
  let dy = 0;

  switch (m.move) {
    case "rise":
      dy = (1 - e) * 35;
      break;
    case "drop":
      dy = -(1 - e) * 35;
      break;
    case "slide_left":
      dx = (1 - e) * 80;
      break;
    case "slide_right":
      dx = -(1 - e) * 80;
      break;
    case "pop":
      if (m.name === "hook") {
        s = 1.4 * (0.5 + 0.5 * e);
      } else {
        s = 0.9 * (0.8 + 0.2 * e);
      }
      break;
    default:
      break;
  }

  let level = 0.8;
  if (m.name === "hook") {
    level = 1.0;
  } else if (m.name === "p1") {
    level = 1.0 - 0.65 * S.ease(t, 3.0, 7.0);
  } else if (m.name === "p2") {
    level = 0.35 + 0.45 * S.ease(t, 7.0, 10.6);
  } else {
    level = 0.8;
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
