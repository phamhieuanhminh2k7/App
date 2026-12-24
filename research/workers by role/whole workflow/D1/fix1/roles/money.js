function draw(g, t) {
  // ev_01: ten coins stay, ninety drift out (line 1)
  g.at({ id: "ev_01" }, g => {
    if (t < S.ev("ev_01") - .25) return;
    const k = ease(t, S.ev("ev_01") - .25, S.ev("ev_01") + .6);
    for (let i = 0; i < 10; i++) {
      g.circle(120 + (i % 5) * 60, 700 + Math.floor(i / 5) * 60, 22, { fill: S.col.money, line: 0 });
    }
    for (let i = 0; i < 9; i++) {
      const dx = mix(0, 260 + (i % 3) * 40, k), dy = mix(0, -120 + (i % 4) * 40, k);
      g.circle(380 + dx + (i % 3) * 30, 800 + dy + Math.floor(i / 3) * 40, 20, { fill: S.col.money, line: 0 });
    }
  });

  // ev_03: ninety coins leave the bank as a loan to a business (line 2)
  g.at({ id: "ev_03" }, g => {
    const k = ease(t, S.ev("ev_03") - .25, S.ev("ev_03") + .8);
    if (t < S.ev("ev_03") - .25) return;
    for (let i = 0; i < 9; i++) {
      const p = mix([400, 880], [760, 620], k);
      g.circle(p[0] + (i % 3) * 26 - 26, p[1] + Math.floor(i / 3) * 26 - 26, 18, { fill: S.col.money, line: 0 });
    }
    g.rect(800, 560, 200, 150, { fill: S.col.bankDark, round: 8 });
    g.rect(800, 500, 200, 40, { fill: S.col.bank, round: 6 });
  });

  // ev_05: coins slide into a house and stay locked there (line 3)
  g.at({ id: "ev_05" }, g => {
    if (t < S.ev("ev_05") - .25) return;
    const k = ease(t, S.ev("ev_05") - .25, S.ev("ev_05") + .6);
    g.shape([[626, 695], [690, 655], [754, 695]], { fill: S.col.bank });
    g.rect(690, 740, 116, 90, { fill: S.col.bankDark, round: 6 });
    for (let i = 0; i < 9; i++) {
      const p = mix([400, 930], [690 + (i % 3) * 24 - 24, 760 + Math.floor(i / 3) * 24 - 12], clamp(k * 1.2 - i * .06, 0, 1));
      g.circle(p[0], p[1], 18, { fill: S.col.money, line: 0 });
    }
  });

  // ev_07: ninety coins sit locked inside a business building (line 4)
  g.at({ id: "ev_07" }, g => {
    const k = land(t, "sits", "ease", .4);
    if (t < S.ev("ev_07") - .25) return;
    g.rect(800, 560, 200, 150, { fill: S.col.bankDark, round: 8 });
    g.rect(800, 500, 200, 40, { fill: S.col.bank, round: 6 });
    g.rect(800, 600, 150, 40, { fill: S.col.bank, round: 4, line: 0 });
    for (let i = 0; i < 9; i++) {
      g.circle(760 + (i % 3) * 26, 660 + Math.floor(i / 3) * 26, 18, { fill: S.col.money, line: 0, alpha: k });
    }
  });

  // ev_16: bank sells its houses cheaply, at a loss (line 9)
  g.at({ id: "ev_16" }, g => {
    const k = ease(t, S.ev("ev_16") - .25, S.ev("ev_16") + .6);
    if (t < S.ev("ev_16") - .25) return;
    const x = mix(640, 820, k);
    g.rect(x, 1000, 90, 120, { fill: S.col.bankDark, round: 6 });
    g.rect(x + 160, 1000, 90, 120, { fill: S.col.bankDark, round: 6 });
    g.rect(x + 80, 1040, 4, 4, { fill: S.col.money, line: 0 });
    for (let i = 0; i < 6; i++) {
      g.circle(560 + i * 70, 960 + (i % 2) * 40 - k * 30, 20, { fill: S.col.money, line: 0 });
    }
  });

  // ev_20: central bank's cash pours in to refill the store (line 11)
  g.at({ id: "ev_20" }, g => {
    const k = ease(t, S.ev("ev_20") - .25, S.ev("ev_20") + .8);
    if (t < S.ev("ev_20") - .25) return;
    for (let i = 0; i < 12; i++) {
      const start = [1000, 460], end = [400, 930];
      const p = mix(start, end, clamp(k * 1.2 - i * .06, 0, 1));
      g.circle(p[0] + (i % 4) * 14, p[1] + Math.floor(i / 4) * 14, 18, { fill: S.col.money, line: 0 });
    }
    g.rect(640, 450, 180, 110, { fill: S.col.bankDark, round: 10 });
  });
}
