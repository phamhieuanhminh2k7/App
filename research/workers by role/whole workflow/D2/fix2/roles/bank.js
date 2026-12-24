function draw(g, t) {
  const B = S.col.bank, D = S.col.bankDark, I = S.col.ink, P = S.col.paper, M = S.col.money;
  const from = id => t >= S.ev(id) - 0.25;

  const grow = 0.8 + 0.2 * ease(t, line(1).s, line(1).e);
  const sagK = ease(t, S.ev("ev_14"), S.ev("ev_15"));
  const recov = ease(t, S.ev("ev_20"), S.ev("ev_20") + 0.8);
  const dmg = sagK * (1 - recov);
  const lvl = 1 - ease(t, S.ev("ev_12"), S.ev("ev_12") + 0.9);
  const shutK = ease(t, S.ev("ev_15"), S.ev("ev_15") + 0.4) * (1 - ease(t, S.ev("ev_20"), S.ev("ev_20") + 0.4));
  const openK = ease(t, S.ev("ev_20"), S.ev("ev_20") + 0.5);

  g.at({ x: 310, y: 1180, s: grow, r: -3 * dmg, sy: 1 - 0.04 * dmg, id: "bank" }, g => {
    // building body and roof
    g.rect(0, -260, 480, 520, { fill: B, round: 10 });
    g.shape([[-240, -520], [0, -600], [240, -520]], { fill: D });

    // windows
    for (const [x, y] of [[-160, -420], [-40, -420], [80, -420], [-160, -300], [80, -300]]) {
      g.rect(x, y, 70, 70, { fill: P, round: 6 });
    }

    // cash store (cutaway) and its stack
    g.rect(-85, -140, 270, 220, { fill: D, round: 8 });
    const H = 180 * lvl;
    if (H > 2) g.rect(-120, -40 - H / 2, 170, H, { fill: M, round: 6 });

    // door
    g.rect(150, -95, 110, 190, { fill: D, round: 6 });

    // ev_01: the bank holds the frame, light around the door
    g.at({ id: "ev_01" }, g => {
      if (!from("ev_01")) return;
      const k = pop(t, S.ev("ev_01"));
      if (k > 0.01) g.glow(150, -95, 90 * k, P);
    });

    // ev_12: cash spills from the store onto the floor
    g.at({ id: "ev_12" }, g => {
      if (!from("ev_12")) return;
      for (let i = 0; i < 9; i++) {
        const a = S.ev("ev_12") + i * 0.04;
        const k = ease(t, a, a + 0.5);
        const end = [-200 + i * 30, -14];
        const p = mix([-120, -120], end, k);
        g.circle(p[0], p[1], 14, { fill: M });
      }
    });

    // ev_14: cracks appear in the walls
    g.at({ id: "ev_14" }, g => {
      if (!from("ev_14") || t >= S.ev("ev_20")) return;
      const k = ease(t, S.ev("ev_14"), S.ev("ev_14") + 0.6);
      g.line([[-30, -500], [-12, -440], [-52, -390], [-22, -320], [-62, -260]], { w: 10, color: I, soft: true, draw: k });
      g.line([[120, -510], [100, -450], [140, -400]], { w: 10, color: I, soft: true, draw: k });
    });

    // ev_15: doors shut and a closed sign hangs in the window
    g.at({ id: "ev_15" }, g => {
      if (!from("ev_15")) return;
      const sh = 190 * shutK;
      if (sh > 2) g.rect(150, -190 + sh / 2, 110, sh, { fill: I, round: 4 });
      if (t < S.ev("ev_20")) {
        const k = pop(t, S.ev("ev_15"));
        if (k > 0.01) g.rect(-40, -300, 120 * k, 56 * k, { fill: P, round: 6 });
      }
    });

    // ev_20: the bank stands whole again, doors open
    g.at({ id: "ev_20" }, g => {
      if (!from("ev_20")) return;
      const pw = 110 - 70 * openK;
      g.rect(150, -95, 110, 190, { fill: P, round: 6 });
      g.rect(95 + pw / 2, -95, pw, 190, { fill: D, round: 6 });
    });
  });
}
