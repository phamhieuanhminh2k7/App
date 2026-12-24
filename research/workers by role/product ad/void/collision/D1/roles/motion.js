function draw(t, g) {
  const m = S.now(t);
  const name = m.name;
  const box = S.box[name];
  const words = S.words[name];
  const on = S.on[name];
  const INK = S.col.INK, TERRA = S.col.TERRA, CREAM = S.col.CREAM;

  const artBox = S.artBox;
  const potFn = S.art.pot;
  const picFn = (n) => S.art["picture" + n];

  // entrance: 0..1 over the first S.moveDur seconds of the moment
  const e = S.ease(t, m.from, m.from + S.moveDur);
  // progress through the moment, 0..1
  const k = Math.max(0, Math.min(1, (t - m.from) / (m.to - m.from)));

  const tr = (move, p) => {
    const d = (1 - p) * S.moveDist;
    switch (move) {
      case "rise":        return { dx: 0,  dy: d,  sc: 1, al: 1 };
      case "drop":        return { dx: 0,  dy: -d, sc: 1, al: 1 };
      case "slide_left":  return { dx: d,  dy: 0,  sc: 1, al: 1 };
      case "slide_right": return { dx: -d, dy: 0,  sc: 1, al: 1 };
      case "pop":         return { dx: 0,  dy: 0,  sc: 1, al: 1 };
      case "fade":        return { dx: 0,  dy: 0,  sc: 1, al: 0.15 + 0.85 * p };
      default:            return { dx: 0,  dy: 0,  sc: 1, al: 1 };
    }
  };
  const T = tr(m.move, e);
  // pop: text grows from 0.9 to 1.0 so no word goes under 44 high
  const tsc = m.move === "pop" ? 0.9 + 0.1 * e : 1;

  // hook headline: pops from 60% to 100% over 0.0..0.4 s, then holds still
  const hookHeadlineSc = 0.6 + 0.4 * e;

  // product moves by position only where the move is positional
  const pT = (m.move === "rise" || m.move === "drop" || m.move === "slide_left" || m.move === "slide_right")
    ? T : { dx: 0, dy: 0, sc: 1, al: 1 };

  // product placement
  // In p1..p3 the product sits below the picture (picture bottom is y 1050),
  // centred, 400 x 560, bottom at y 1740, so it never lies on the picture.
  const inPic = name === "p1" || name === "p2" || name === "p3";
  const pb = box.product;
  let px, py, pw, ph;
  if (inPic) {
    pw = 400; ph = 560; px = 540; py = 1740;
  } else {
    pw = pb.w; ph = pb.h; px = pb.x + pb.w / 2; py = pb.y + pb.h;
  }
  const sPot = Math.min(pw / artBox.pot.w, ph / artBox.pot.h);

  let level;
  if (name === "p1") level = 0.9 - 0.6 * k;
  else if (name === "p2" || name === "p3") level = 0.3;
  else level = 0.9;

  g.group("product", () => {
    g.at(px + pT.dx, py + pT.dy, sPot, () => {
      potFn(g, level);
    });
  });

  // headline
  if (on.includes("headline")) {
    const hb = box.headline;
    const size = (name === "hook" || name === "end") ? S.size.name : S.size.headline;
    const hsc = name === "hook" ? hookHeadlineSc : tsc;
    g.group("headline", () => {
      g.at(hb.x + hb.w / 2 + T.dx, hb.y + hb.h / 2 + T.dy, hsc, () => {
        g.text(words.headline, 0, 0, size, { fill: INK, alpha: T.al, bold: true });
      });
    });
  }

  // sub line
  if (on.includes("sub")) {
    const sb = box.sub;
    g.group("sub", () => {
      g.at(sb.x + sb.w / 2 + T.dx, sb.y + sb.h / 2 + T.dy, tsc, () => {
        g.text(words.sub, 0, 0, S.size.sub, { fill: INK, alpha: T.al });
      });
    });
  }

  // picture (moving picture for p1, p2, p3)
  if (on.includes("pic")) {
    const n = name === "p1" ? 1 : name === "p2" ? 2 : 3;
    const pic = picFn(n);
    const pics = artBox["picture" + n];
    const pib = box.pic;
    const sPic = Math.min(pib.w / pics.w, pib.h / pics.h);
    // p3: the picture sways side to side while battery and plug stay unjoined
    const wob = name === "p3" ? 60 * Math.sin(k * Math.PI * 2) : 0;
    g.group("pic" + n, () => {
      g.at(pib.x + pib.w / 2 + T.dx + wob, pib.y + pib.h / 2 + T.dy, sPic, () => {
        pic(g, k);
      });
    });
  }

  // price
  if (on.includes("price")) {
    const prb = box.price;
    const size = name === "end" ? S.size.endPrice : S.size.price;
    g.group("price", () => {
      g.at(prb.x + prb.w / 2 + T.dx, prb.y + prb.h / 2 + T.dy, tsc, () => {
        g.text(words.price, 0, 0, size, { fill: INK, alpha: T.al, bold: true });
      });
    });
  }

  // button (end only)
  if (on.includes("button")) {
    const bb = box.button;
    g.group("button", () => {
      g.rect(bb.x + T.dx, bb.y + T.dy, bb.w, bb.h, { fill: TERRA, r: 28, alpha: T.al });
      g.text(words.button, bb.x + bb.w / 2 + T.dx, bb.y + bb.h / 2 + T.dy, S.size.button, {
        fill: CREAM, alpha: T.al, bold: true
      });
    });
  }
}
