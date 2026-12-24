function stack(g, x, y, n, col) {
  for (let i = 0; i < n; i++) g.oval(x, y - i * 9, 44, 15, { fill: col, line: 0 });
}

function house(g) {
  g.rect(0, 30, 130, 100, { fill: S.col.paper });
  g.shape([[-75, -20], [0, -80], [75, -20]], { fill: S.col.bank });
  g.rect(0, 62, 34, 46, { fill: S.col.bankDark });
}

function shop(g) {
  g.rect(0, -10, 120, 30, { fill: S.col.bankDark });
  g.rect(0, 50, 110, 100, { fill: S.col.paper });
  g.rect(0, 62, 46, 46, { fill: S.col.money });
}

function draw(g, t) {
  const vx = S.vault.x + S.vault.w / 2;
  const vy = S.vault.y + S.vault.h / 2;
  const top = [vx, S.vault.y];
  const mia = [800, 640];

  // ev_01: Mia's coin pile shakes and fades at its edges
  const a1 = S.ev("ev_01");
  const a3 = S.ev("ev_03");
  const b4 = S.ev("ev_04");
  if (t >= a1 - .25 && t < a3) {
    const shake = Math.sin(t * 50) * 9 * ease(t, a1, a1 + .3);
    const fade = 1 - .35 * ease(t, a1, a1 + 1.2);
    g.at({ id: "ev_01", x: mia[0] + shake, y: mia[1], a: fade }, g => {
      stack(g, 0, 0, 10, S.col.money);
    });
  }

  // ev_03: one stack of 100 slides through the door into the store
  if (t >= a3 - .25) {
    const k = ease(t, a3, b4);
    const p = along([[800, 660], [640, 1000], [500, 1200], [vx, vy]], k);
    g.at({ id: "ev_03", x: p[0], y: p[1], a: 1 - ease(t, b4, b4 + .3) }, g => {
      stack(g, 0, 0, 10, S.col.money);
    });
  }

  // ev_05: the 90 coins leave the bank, travel right toward the house, and settle inside it, stuck there
  const a5 = S.ev("ev_05");
  if (t >= a5 - .25) {
    g.at({ id: "ev_05" }, g => {
      for (let i = 0; i < 9; i++) {
        const k = ease(t, a5 + i * .1, a5 + i * .1 + 1.6);
        if (k <= 0 || k >= 1) continue;
        const p = arc(top, [830, 640], k, 170);
        g.oval(p[0], p[1], 40, 15, { fill: S.col.money, line: 0 });
      }
      g.at({ x: 830, y: 700, a: ease(t, a5 + 1.6, a5 + 2.5) }, g => {
        stack(g, 0, 0, 9, S.col.money);
      });
    });
  }

  // ev_06: a house appears on the right and receives the coins
  const a6 = S.ev("ev_06");
  if (t >= a6 - .25) {
    g.at({ id: "ev_06" }, g => {
      g.at({ x: 830, y: 640, s: pop(t, a6) }, g => house(g));
    });
  }

  // ev_08: loan coins stay locked in houses and shops; the return arrow is blocked
  const a8 = S.ev("ev_08");
  if (t >= a8 - .25) {
    g.at({ id: "ev_08" }, g => {
      g.at({ x: 975, y: 620, s: pop(t, a8) }, g => shop(g));
      const k = ease(t, a8, a8 + .6);
      g.arrow([780, 690], [340, 690], { bend: -40, draw: k, color: S.col.ink, w: 10 });
      g.cross(560, 690, 36, ease(t, a8 + .4, a8 + .9));
    });
  }

  // ev_12: the first person in line receives a full coin stack at the door
  const a12 = S.ev("ev_12");
  if (t >= a12 - .25) {
    g.at({ id: "ev_12" }, g => {
      const k = ease(t, a12 - .2, a12 + .2);
      const p = mix([500, 1210], [600, 1150], k);
      stack(g, p[0], p[1], 10, S.col.money);
    });
  }

  // ev_16: a house is sold in a hurry and returns a smaller stack than its loan
  const a16 = S.ev("ev_16");
  if (t >= a16 - .25) {
    g.at({ id: "ev_16" }, g => {
      const k = ease(t, a16, a16 + 1.3);
      g.at({ x: 830, y: 700, a: 1 - k }, g => {
        stack(g, 0, 0, 9, tint(S.col.money, S.col.paper, .6));
      });
      const p = arc([830, 640], top, k, 120);
      stack(g, p[0], p[1], 6, S.col.money);
    });
  }

  // ev_19: a central bank block appears and sends cash back into the bank
  const a19 = S.ev("ev_19");
  if (t >= a19 - .25) {
    g.at({ id: "ev_19" }, g => {
      g.at({ x: 170, y: 600, s: pop(t, a19) }, g => {
        g.rect(0, 0, 200, 120, { fill: S.col.bankDark, round: 14 });
      });
      for (let i = 0; i < 6; i++) {
        const k = ease(t, a19 + .3 + i * .1, a19 + 1.4 + i * .1);
        if (k <= 0 || k >= 1) continue;
        const p = arc([170, 660], top, k, 140);
        g.oval(p[0], p[1], 40, 15, { fill: S.col.money, line: 0 });
      }
    });
  }

  // ev_20: Mia's pile turns solid again and sits safely back in the bank
  const a20 = S.ev("ev_20");
  if (t >= a20 - .25) {
    g.at({ id: "ev_20" }, g => {
      const k = ease(t, a20 + .6, a20 + 1.8);
      const p = arc(mia, [vx, vy], k, 160);
      g.at({ x: p[0], y: p[1], s: pop(t, a20) }, g => {
        g.rect(0, 0, 150, 46, { fill: S.col.money, round: 12 });
      });
    });
  }
}
