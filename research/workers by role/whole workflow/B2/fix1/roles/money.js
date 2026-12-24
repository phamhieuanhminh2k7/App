// money worker: draws only money and what money becomes.
// Zone: S.zone.money {x0:640,y0:440,x1:1040,y1:940}, plus coin travel across the bank zone.
// Events are drawn in their own groups; nothing shows before S.ev(id) - 0.25.

function coin(g, x, y, r) {
  g.circle(x, y, r, { fill: [S.col.money, dark(S.col.money)], line: 0 });
  g.circle(x, y, r * 0.55, { fill: null, line: 3, color: light(S.col.money) });
}

function coinRow(g, x, y, n, r) {
  for (let i = 0; i < n; i++) coin(g, x + (i % 5) * (r * 2.2), y - Math.floor(i / 5) * (r * 2.2), r);
}

function draw(g, t) {
  // ev_02: most coins inside the bank fade out, leaving only a few.
  g.at({ id: "ev_02" }, g => {
    const a = S.ev("ev_02") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 0.8);
    g.at({ x: 360, y: 880, a: 1 - k * 0.8 }, g => {
      coinRow(g, 0, 0, 10, 14);
    });
  });

  // ev_05: only 10 coins stay in the cash store; the rest are set aside.
  g.at({ id: "ev_05" }, g => {
    const a = S.ev("ev_05") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 0.8) * (1 - ease(t, S.ev("ev_06") - 0.25, S.ev("ev_06") - 0.05));
    coinRow(g, 170, 900, 2, 14);
    g.at({ x: 660, y: 720, a: k }, g => {
      coinRow(g, 0, 0, 9, 16);
    });
  });

  // ev_06: the other 90 coins travel across the street and settle into a house.
  g.at({ id: "ev_06" }, g => {
    const a = S.ev("ev_06") - 0.25;
    if (t < a) return;
    const hk = ease(t, a, a + 0.6);
    g.at({ x: 920, y: 600, a: hk }, g => {
      g.rect(0, -40, 150, 80, { fill: [S.col.paper, S.col.ground], round: 6 });
      g.shape([[-95, -80], [0, -150], [95, -80]], { fill: [S.col.bankDark, S.col.bank], line: 0 });
    });
    const p = ease(t, a, a + 1.6);
    const x = mix(700, 920, p);
    const y = mix(720, 575, p);
    g.at({ x, y }, g => {
      coinRow(g, -52, -12, 9, 12);
    });
  });

  // ev_07: a label reading LOCKED sits on the coins inside the house.
  g.at({ id: "ev_07" }, g => {
    const a = S.ev("ev_07") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 0.5);
    g.at({ x: 920, y: 578, a: k }, g => {
      g.text("LOCKED", 0, 0, { size: 44, color: S.col.ink, plate: S.col.paper });
    });
  });

  // ev_09: loaned coins sit locked inside the bakery and do not come back.
  g.at({ id: "ev_09" }, g => {
    const a = S.ev("ev_09") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 0.8);
    g.at({ x: 850, y: 800, a: k }, g => {
      g.rect(0, 0, 220, 150, { fill: [S.col.paper, S.col.ground], round: 14 });
      coinRow(g, -70, 10, 9, 14);
    });
  });

  // ev_17: houses and bonds sold off cheaply, coins falling short.
  g.at({ id: "ev_17" }, g => {
    const a = S.ev("ev_17") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 1.0);
    g.at({ x: 740, y: 560, a: k }, g => {
      g.rect(0, 0, 180, 120, { fill: [S.col.paper, S.col.ground], round: 12 });
      g.text("SOLD", 0, 0, { size: 60, color: S.col.bankDark, plate: null });
    });
    coinRow(g, 690, 700, 2, 14);
  });

  // ev_19: a state shield pays coins back to Mia, up to a marked limit.
  g.at({ id: "ev_19" }, g => {
    const a = S.ev("ev_19") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 0.9);
    g.at({ x: 930, y: 640, a: k }, g => {
      g.shape([[-60, -40], [60, -40], [60, 20], [0, 60], [-60, 20]], { fill: [S.col.bankDark, S.col.bank], line: 0 });
    });
    const p = ease(t, a + 0.4, a + 1.6);
    const x = mix(930, 640, p);
    const y = mix(640, 900, p);
    g.at({ x, y }, g => {
      coinRow(g, -40, 0, 4, 14);
    });
  });

  // ev_20: coins from the central bank flow into the bank's cash store.
  g.at({ id: "ev_20" }, g => {
    const a = S.ev("ev_20") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 0.9);
    g.at({ x: 930, y: 640, a: k }, g => {
      g.circle(0, 0, 70, { fill: [S.col.bankDark, S.col.bank], line: 0 });
    });
    const p = ease(t, a + 0.4, a + 1.6);
    const x = mix(930, 420, p);
    const y = mix(640, 800, p);
    g.at({ x, y }, g => {
      coinRow(g, -30, 0, 3, 14);
    });
  });
}

function drawTop(g, t) {}
