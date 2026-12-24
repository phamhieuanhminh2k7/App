function draw(t, g) {
  const m = S.now(t);
  const name = m.name;
  const on = S.on[name];
  const W = S.words[name];
  const B = S.box[name];
  const TC = S.textCol;

  // Entrance of this moment: its move, over the first 0.4 s.
  const p = S.ease(t, m.from, m.from + S.enter.dur);
  const sh = S.enter.shift;
  const ent = { dx: 0, dy: 0, sc: 1, al: 1 };
  if (m.move === "rise") ent.dy = sh * (1 - p);
  else if (m.move === "drop") ent.dy = -sh * (1 - p);
  else if (m.move === "slide_left") ent.dx = sh * (1 - p);
  else if (m.move === "slide_right") ent.dx = -sh * (1 - p);
  else if (m.move === "pop") ent.sc = S.enter.popFrom + (1 - S.enter.popFrom) * p;
  else if (m.move === "fade") ent.al = p;

  // Progress inside the moment (pictures and water level).
  const k = S.ease(t, m.from + 0.4, m.to - 0.3);

  const drawText = (grp, box, words, fill) => {
    const size = Math.min(S.textSize[grp], box.w / (0.58 * words.length), box.h) * ent.sc;
    g.text(words, box.x + ent.dx + box.w / 2, box.y + ent.dy + box.h / 2, size, {
      fill: fill,
      alpha: ent.al,
      bold: true
    });
  };

  // Product: same shapes everywhere; only the water level changes.
  g.group("product", () => {
    // In p1, p2, p3 the product sits under the headline (gap 70) and above the picture (gap 70).
    const underHeadline = (name === "p1" || name === "p2" || name === "p3");
    const pb = underHeadline
      ? { x: B.product.x, y: 410, w: B.product.w, h: 660 }
      : B.product;
    const sp = name === "hook" ? ent.sc : 1;
    let level = 0.7;
    if (name === "hook") level = 0.8;
    if (name === "p1") level = 0.9 - 0.4 * k;
    if (name === "p2") level = 0.3 + 0.5 * k;
    if (name === "p3") level = 0.6;
    const s = Math.min(pb.w / S.artBox.pot.w, pb.h / S.artBox.pot.h) * sp;
    g.at(pb.x + pb.w / 2, pb.y + pb.h, s, () => {
      S.art.pot(g, level);
    });
  });

  if (on.indexOf("headline") >= 0) {
    g.group("headline", () => {
      drawText("headline", B.headline, W.headline, TC.headline);
    });
  }

  if (on.indexOf("sub") >= 0) {
    g.group("sub", () => {
      drawText("sub", B.sub, W.sub, TC.sub);
    });
  }

  if (on.indexOf("pic") >= 0) {
    const idx = name === "p1" ? 1 : (name === "p2" ? 2 : 3);
    const art = "picture" + idx;
    const pb = B.pic;
    const s = Math.min(pb.w / S.artBox[art].w, pb.h / S.artBox[art].h);
    g.group("pic" + idx, () => {
      g.at(pb.x + pb.w / 2 + ent.dx, pb.y + pb.h / 2 + ent.dy, s, () => {
        S.art[art](g, k);
      });
    });
  }

  if (on.indexOf("price") >= 0) {
    g.group("price", () => {
      drawText("price", B.price, W.price, TC.price);
    });
  }

  if (on.indexOf("button") >= 0) {
    g.group("button", () => {
      const bb = B.button;
      g.rect(bb.x + ent.dx, bb.y + ent.dy, bb.w, bb.h, {
        fill: S.button.fill,
        r: S.button.r,
        alpha: ent.al
      });
      drawText("button", bb, W.button, S.button.text);
    });
  }
}
