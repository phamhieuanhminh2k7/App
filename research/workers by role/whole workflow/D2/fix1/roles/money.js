const M = S.col;
const ev = id => S.ev(id);

function houseIcon(g) {
  g.rect(0, 12, 70, 50, { fill: tint(M.money, M.ink, .35), round: 4 });
  g.shape([[-46, -10], [0, -52], [46, -10]], { fill: M.ink, soft: true });
}

function shopIcon(g) {
  g.rect(0, 10, 90, 56, { fill: dark(M.money), round: 6 });
  g.rect(0, -18, 110, 18, { fill: M.ink, round: 4 });
}

function draw(g, t) {
  // ev_02: Mia's coins slide into the bank's cash store
  g.at({ id: "ev_02" }, g => {
    const a = ev("ev_02");
    if (t < a - .25) return;
    for (let i = 0; i < 5; i++) {
      const s = a + i * .08;
      const k = ease(t, s, s + 1.0);
      const from = [880, 1060 - i * 26];
      const to = [150 + (i % 2) * 60, 1120 - i * 24];
      const p = arc(from, to, k, 160);
      g.circle(p[0], p[1], 24, { fill: M.money, line: 0 });
    }
  });

  // ev_04: a loan sits inside a house, out of reach of the savers
  g.at({ id: "ev_04" }, g => {
    const a = ev("ev_04");
    if (t < a - .25) return;
    const k = pop(t, a);
    g.at({ x: 780, y: 760, s: k }, g => {
      houseIcon(g);
      g.circle(0, 14, 16, { fill: M.money, line: 0 });
      g.rect(0, 22, 90, 10, { fill: M.ink, round: 4 });
    });
  });

  // ev_05: loan coins go into a house and a shop; a chain stops them coming back
  g.at({ id: "ev_05" }, g => {
    const a = ev("ev_05");
    if (t < a - .25) return;
    const kk = pop(t, a);
    g.at({ x: 660, y: 880, s: kk }, g => houseIcon(g));
    g.at({ x: 940, y: 880, s: kk }, g => shopIcon(g));
    for (let i = 0; i < 3; i++) {
      const s = a + .1 + i * .1;
      const k1 = ease(t, s, s + .9);
      const p1 = arc([360, 1000], [660, 900], k1, 120);
      g.circle(p1[0], p1[1], 22, { fill: M.money, line: 0 });
      const k2 = ease(t, s + .1, s + 1.0);
      const p2 = arc([360, 1000], [940, 900], k2, 120);
      g.circle(p2[0], p2[1], 22, { fill: M.money, line: 0 });
    }
    const P = [630, 930], Q = [410, 1000];
    const ang = Math.atan2(Q[1] - P[1], Q[0] - P[0]) * 180 / Math.PI;
    for (let i = 0; i < 6; i++) {
      const f = i / 5;
      const x = P[0] + (Q[0] - P[0]) * f;
      const y = P[1] + (Q[1] - P[1]) * f;
      const sc = pop(t, a + .5 + i * .08);
      g.at({ x, y, s: sc, r: ang }, g => {
        g.rect(0, 0, 34, 16, { fill: M.ink, round: 8, line: 0 });
      });
    }
  });

  // ev_08: empty coin slots at the back of the queue
  g.at({ id: "ev_08" }, g => {
    const a = ev("ev_08");
    if (t < a - .25) return;
    const k = pop(t, a);
    for (let i = 0; i < 3; i++) {
      const x = 640 + i * 80;
      g.circle(x, 880, 30 * k, { fill: tint(M.money, M.ink, .5), line: 0 });
      g.circle(x, 880, 20 * k, { fill: M.bg, line: 0 });
    }
  });

  // ev_13: houses and shops pushed to a sale pile, pulled away cheaply
  g.at({ id: "ev_13" }, g => {
    const a = ev("ev_13");
    if (t < a - .25) return;
    const pile = [220, 1290];
    const items = [
      { from: [660, 880], shop: false, d: 0 },
      { from: [940, 880], shop: true, d: .15 },
    ];
    items.forEach(it => {
      const k = ease(t, a + it.d, a + it.d + .8);
      const p = arc(it.from, pile, k, 120);
      g.at({ x: p[0], y: p[1], s: 1 - .3 * k }, g => {
        if (it.shop) shopIcon(g); else houseIcon(g);
      });
    });
    for (let i = 0; i < 2; i++) {
      const s = a + .9 + i * .12;
      const k = ease(t, s, s + .7);
      const p = arc([220, 1300], [380, 1330], k, 60);
      g.circle(p[0], p[1], 16, { fill: M.money, line: 0 });
    }
  });

  // ev_16: a protective shield forms over Mia's coins (right sky)
  g.at({ id: "ev_16" }, g => {
    const a = ev("ev_16");
    if (t < a - .25) return;
    const k = pop(t, a);
    const cx = 950, cy = 700, r = 90 * k;
    const pts = [];
    for (let i = 0; i <= 24; i++) {
      const ang = Math.PI + i * Math.PI / 24;
      pts.push([cx + r * Math.cos(ang), cy + r * Math.sin(ang)]);
    }
    g.shape(pts, { fill: light(M.money), soft: true });
    g.circle(930, 700, 20 * k, { fill: M.money, line: 0 });
    g.circle(960, 700, 20 * k, { fill: M.money, line: 0 });
    g.circle(945, 672, 20 * k, { fill: M.money, line: 0 });
  });

  // ev_18: a large central vault; its coins flow into the bank
  g.at({ id: "ev_18" }, g => {
    const a = ev("ev_18");
    if (t < a - .25) return;
    const k = pop(t, a);
    g.at({ x: 730, y: 680, s: k }, g => {
      g.rect(0, 0, 180, 240, { fill: M.bankDark, round: 14 });
      g.circle(0, 0, 36, { fill: M.money, line: 0 });
    });
    for (let i = 0; i < 6; i++) {
      const s = a + .4 + i * .12;
      if (t < s) continue;
      const kk = ease(t, s, s + 1.0);
      const p = arc([640, 700 + i * 8], [360, 1010], kk, 140);
      g.circle(p[0], p[1], 20, { fill: M.money, line: 0 });
    }
  });
}
