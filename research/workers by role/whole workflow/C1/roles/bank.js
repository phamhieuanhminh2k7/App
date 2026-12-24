function draw(g, t) {
  const Z = S.zone.bank;
  const cx = (Z.x0 + Z.x1) / 2;
  const cy = (Z.y0 + Z.y1) / 2;
  const bw = Z.x1 - Z.x0;
  const bh = Z.y1 - Z.y0;
  const V = S.vault;
  const D = S.door;

  g.at({ id: "bank" }, g => {
    g.rect(cx, cy, bw, bh, { fill: S.col.bank });
    g.rect(cx, Z.y0 + 28, bw, 56, { fill: S.col.bankDark });
    g.rect(470, cy + 40, 24, bh - 80, { fill: S.col.bankDark });
    g.rect(1010, cy + 40, 24, bh - 80, { fill: S.col.bankDark });
    g.rect(D.x, D.y - 90, 136, 180, { fill: S.col.bankDark });
    g.rect(D.x, D.y - 90, 120, 180, { fill: S.col.paper });
    g.rect(V.x + V.w / 2, V.y + V.h / 2, V.w + 12, V.h + 12, { fill: S.col.bankDark });
    g.rect(V.x + V.w / 2, V.y + V.h / 2, V.w, V.h, { fill: S.col.paper });
  });

  const kept = ease(t, S.ev("ev_03"), S.ev("ev_03") + .5);
  const emptied = ease(t, S.ev("ev_16"), S.ev("ev_16") + .8);
  const refilled = ease(t, S.ev("ev_21"), S.ev("ev_21") + .9);
  const coins = 2 * kept * (1 - emptied) + 10 * refilled;

  g.at({ id: "cash" }, g => {
    for (let i = 0; i < 12; i++) {
      const f = Math.max(0, Math.min(1, coins - i));
      if (f <= 0.02) continue;
      const x = V.x + 30 + (i % 6) * 22;
      const y = V.y + V.h - 24 - Math.floor(i / 6) * 22;
      g.circle(x, y, 11 * f, { fill: S.col.money });
    }
  });

  g.at({ id: "ev_01" }, g => {
    if (t < S.ev("ev_01") - .25) return;
    const k = pop(t, S.ev("ev_01"));
    g.glow(cx, cy - 40, 320 * k, tint(S.col.bg, S.col.bank, .3));
  });

  g.at({ id: "ev_09" }, g => {
    if (t < S.ev("ev_09") - .25) return;
    const k = ease(t, S.ev("ev_09"), S.ev("ev_09") + .5);
    g.line([[900, 520], [910, 600], [894, 660], [916, 740], [904, 820]],
      { w: 6, color: S.col.ink, draw: k });
  });

  g.at({ id: "ev_16" }, g => {
    if (t < S.ev("ev_16") - .25) return;
    const k = ease(t, S.ev("ev_16"), S.ev("ev_16") + .3);
    if (k <= 0) return;
    g.rect(D.x - 60 + 60 * k, D.y - 90, 120 * k, 180, { fill: S.col.bankDark });
  });

  g.at({ id: "ev_18" }, g => {
    if (t < S.ev("ev_18") - .25) return;
    const k = ease(t, S.ev("ev_18"), S.ev("ev_18") + 1.2);
    if (k <= 0) return;
    const h = bh * k;
    g.rect(cx, Z.y1 - h / 2, bw, h, { fill: S.col.ground, line: 0 });
  });
}
