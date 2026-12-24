function draw(g, t) {
  const M = S.col.money;
  const INK = S.col.ink;
  const BD = S.col.bankDark;

  // ev_03: 10 coins slide from Mia's stack into the cash store (keeps)
  g.at({ id: "ev_03" }, g => {
    if (t < S.ev("ev_03") - 0.25) return;
    const k = ease(t, S.ev("ev_03"), S.ev("ev_03") + 0.9);
    for (let i = 0; i < 10; i++) {
      const p = mix([S.mia.x + 60, S.mia.y - 120], [S.vault.x + 85, S.vault.y + 150], k);
      g.circle(p[0] + (i % 5) * 14 - 28, p[1] - Math.floor(i / 5) * 14 - k * 40, 14, { fill: M, line: 3 });
    }
  });

  // ev_04: 90 coins leave the cash store as a loan (lends)
  g.at({ id: "ev_04" }, g => {
    if (t < S.ev("ev_04") - 0.25) return;
    const k = ease(t, S.ev("ev_04"), S.ev("ev_04") + 1.0);
    const from = [S.vault.x + 85, S.vault.y + 150];
    const to = [240, 700];
    const p = arc(from, to, k, 120);
    for (let i = 0; i < 9; i++) {
      const d = i * 0.04;
      const kk = clamp(k - d, 0, 1);
      const q = arc(from, to, kk, 120);
      g.circle(q[0] + (i % 3) * 16, q[1] - Math.floor(i / 3) * 16, 14, { fill: M, line: 3 });
    }
  });

  // ev_07: loan coins turn into a house and stay locked there (cannot)
  g.at({ id: "ev_07" }, g => {
    if (t < S.ev("ev_07") - 0.25) return;
    const k = ease(t, S.ev("ev_07"), S.ev("ev_07") + 0.8);
    const cx = 240, cy = 700;
    g.at({ x: cx, y: cy, s: 0.4 + 0.6 * k }, g => {
      g.rect(0, 40, 160, 110, { fill: "#D9A441", round: 6, line: 4 });
      g.shape([[-100, -10], [0, -90], [100, -10]], { fill: BD, line: 4 });
      g.rect(0, 50, 36, 56, { fill: BD, round: 4, line: 3 });
    });
    g.lock = true;
  });

  // ev_11: Mia's coins flicker and shake as she clutches them (fears)
  g.at({ id: "ev_11" }, g => {
    if (t < S.ev("ev_11") - 0.25) return;
    const k = ease(t, S.ev("ev_11"), S.ev("ev_11") + 0.6);
    const sh = wave(t, 0.08, 6) * k;
    const bx = S.mia.x + 60 + sh;
    const by = S.mia.y - 120;
    for (let i = 0; i < 6; i++) {
      const fl = Math.sin(t * 40 + i * 2) > 0 ? 1 : 0.4;
      g.circle(bx + (i % 3) * 12 - 12, by - Math.floor(i / 3) * 12, 13, { fill: M, line: 3, alpha: fl });
    }
  });

  // ev_17: houses and coins sold cheap, pile shrinks (loss)
  g.at({ id: "ev_17" }, g => {
    if (t < S.ev("ev_17") - 0.25) return;
    const k = ease(t, S.ev("ev_17"), S.ev("ev_17") + 1.2);
    const n = Math.max(0, Math.round(10 * (1 - k)));
    for (let i = 0; i < n; i++) {
      const p = arc([S.vault.x + 85, S.vault.y + 150], [120, 900], k, 100);
      g.circle(p[0] + (i % 4) * 14, p[1] - Math.floor(i / 4) * 14, 14, { fill: M, line: 3 });
    }
  });

  // ev_19: state shield repays, coins flow back to Mia (repays)
  g.at({ id: "ev_19" }, g => {
    if (t < S.ev("ev_19") - 0.25) return;
    const k = ease(t, S.ev("ev_19"), S.ev("ev_19") + 1.2);
    const from = [200, 760];
    const to = [S.mia.x + 60, S.mia.y - 120];
    for (let i = 0; i < 8; i++) {
      const kk = clamp(k - i * 0.05, 0, 1);
      const p = arc(from, to, kk, 140);
      g.circle(p[0] + (i % 4) * 14, p[1] - Math.floor(i / 4) * 14, 14, { fill: M, line: 3 });
    }
  });

  // ev_21: central bank cash pile arrives and fills the bank's store (reason)
  g.at({ id: "ev_21" }, g => {
    if (t < S.ev("ev_21") - 0.25) return;
    const k = ease(t, S.ev("ev_21"), S.ev("ev_21") + 1.0);
    const from = [100, 560];
    const to = [S.vault.x + 85, S.vault.y + 150];
    const p = arc(from, to, k, 120);
    for (let i = 0; i < 12; i++) {
      const kk = clamp(k - i * 0.03, 0, 1);
      const q = arc(from, to, kk, 120);
      g.circle(q[0] + (i % 4) * 14, q[1] - Math.floor(i / 4) * 14, 14, { fill: M, line: 3 });
    }
  });
}
