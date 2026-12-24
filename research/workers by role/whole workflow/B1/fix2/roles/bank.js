function draw(g, t) {
  const C = S.col;
  const cl = v => Math.max(0, Math.min(1, v));
  const UX = 240, UW = 240, BASE = 1180, STEP = 18, UH = 16;

  const e4 = S.ev("ev_04"), e10 = S.ev("ev_10"), e17 = S.ev("ev_17");
  const fillK = ease(t, e4, e4 + .6);
  const drainK = ease(t, e10, e10 + .7);
  const emptyK = ease(t, e17, e17 + .8);

  function unit(g, i, a, dx, dy) {
    if (a <= 0) return;
    const h = UH * a;
    const bottom = BASE - i * STEP + dy;
    g.rect(UX + dx, bottom - h / 2, UW, h, { fill: C.money, round: 4, line: 0 });
  }

  g.at({ id: "bank" }, g => {
    g.shape([[40, 830], [320, 740], [600, 830]], { fill: C.bankDark });
    g.rect(320, 1035, 520, 410, { fill: C.bank, round: 8 });
    g.rect(320, 830, 560, 24, { fill: C.bankDark, round: 6 });
    g.rect(410, 1045, 22, 390, { fill: C.paper, round: 4 });
    g.rect(235, 1090, 310, 220, { fill: C.paper, round: 18 });
    g.rect(235, 1090, 290, 200, { fill: C.bankDark, round: 14 });
    g.rect(500, 1140, 122, 212, { fill: C.paper, round: 8 });
    g.rect(500, 1140, 110, 200, { fill: C.bankDark, round: 6 });
  });

  g.at({ id: "ev_04" }, g => {
    for (let i = 0; i < 10; i++) {
      const full = cl(10 * fillK - i);
      const a = i < 3
        ? full * (1 - emptyK)
        : full * (1 - drainK) * (1 - emptyK);
      unit(g, i, a, 0, 0);
    }
  });

  g.at({ id: "ev_10" }, g => {
    const fall = ease(t, e10, e10 + .7);
    if (fall <= 0 || fall >= 1) return;
    for (let i = 3; i < 10; i++) {
      const present = cl(10 * fillK - i);
      unit(g, i, (1 - fall) * present, 260 * fall, 120 * fall);
    }
  });

  g.at({ id: "ev_17" }, g => {
    const k = ease(t, e17, e17 + .6);
    if (k <= 0) return;
    const h = 200 * k;
    g.rect(500, 1040 + h / 2, 110, h, { fill: C.bank, round: 6, line: 0 });
  });
}
