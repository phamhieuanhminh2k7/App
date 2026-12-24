// money role file: coins, loans, houses, sold cash, central bank cash, insurance

function draw(g, t) {
  // ev_05 line 3: coins of Mia's savings are locked inside a house, out of reach
  g.at({ id: "ev_05" }, g => {
    if (t < S.ev("ev_05") - 0.25) return;
    const k = pop(t, S.ev("ev_05"));
    g.at({ x: 860, y: 600, s: k, id: "lockedHouse" }, g => {
      g.rect(0, 0, 110, 90, { fill: [S.col.paper, tint(S.col.paper, S.col.ground, .3)], round: 6 });
      g.shape([[-70, -45], [0, -105], [70, -45]], { fill: S.col.bankDark });
      for (let i = 0; i < 3; i++) {
        g.circle(-30 + i * 30, 12, 14, { fill: [S.col.money, dark(S.col.money)] });
      }
    });
  });

  // ev_04 line 2: ninety coins slide out of the bank as a loan
  g.at({ id: "ev_04" }, g => {
    if (t < S.ev("ev_04") - 0.25) return;
    const k = ease(t, S.ev("ev_04"), S.ev("ev_04") + 1.2);
    for (let i = 0; i < 9; i++) {
      const p = clamp(k * 1.4 - i * 0.08, 0, 1);
      const x = mix(560, 880, p);
      const y = mix(1000, 1240, p) + Math.sin(p * Math.PI) * -90;
      g.circle(x, y, 22, { fill: [S.col.money, dark(S.col.money)] });
    }
  });

  // ev_06 line 4: loaned coins turn into houses and stay locked in place
  g.at({ id: "ev_06" }, g => {
    const k = pop(t, S.ev("ev_06"));
    const houses = [[760, 880], [880, 880], [960, 930]];
    houses.forEach(([x, y], i) => {
      const s = clamp(k - i * 0.15, 0, 1);
      if (s <= 0) return;
      g.at({ x, y, s, id: "house" + i }, g => {
        g.rect(0, 0, 110, 90, { fill: [S.col.paper, tint(S.col.paper, S.col.ground, .3)], round: 6 });
        g.shape([[-70, -45], [0, -105], [70, -45]], { fill: S.col.bankDark });
        g.rect(0, 26, 26, 38, { fill: S.col.ink });
      });
    });
  });

  // ev_10 line 7: a later person's money bag hangs empty
  g.at({ id: "ev_10" }, g => {
    if (t < S.ev("ev_10") - 0.25) return;
    const k = pop(t, S.ev("ev_10"));
    g.at({ x: 900, y: 1200, s: k, id: "emptyBag" }, g => {
      g.line([[-6, -90], [0, -120], [6, -90]], { w: 6, color: S.col.ink });
      g.shape([[-40, -90], [40, -90], [52, 40], [-52, 40]], { fill: [S.col.paper, tint(S.col.paper, S.col.ground, .4)], soft: true });
      g.text("nothing", 0, -10, { size: 44, color: S.col.ink });
    });
  });

  // ev_13 line 9: the bank sells a house and cash flows out at a loss
  g.at({ id: "ev_13" }, g => {
    if (t < S.ev("ev_13") - 0.25) return;
    const k = ease(t, S.ev("ev_13"), S.ev("ev_13") + 1.4);
    const hx = mix(760, 1000, k);
    const hy = mix(880, 1200, k);
    g.at({ x: hx, y: hy, s: 1 - k * 0.4, id: "soldHouse" }, g => {
      g.rect(0, 0, 110, 90, { fill: [S.col.paper, tint(S.col.paper, S.col.ground, .3)], round: 6 });
      g.shape([[-70, -45], [0, -105], [70, -45]], { fill: S.col.bankDark });
    });
    for (let i = 0; i < 7; i++) {
      const p = clamp(k * 1.5 - i * 0.07, 0, 1);
      const x = mix(560, 240, p);
      const y = mix(1080, 1230, p) + Math.sin(p * Math.PI) * -60;
      g.circle(x, y, 20, { fill: [S.col.money, dark(S.col.money)] });
    }
  });

  // ev_15 line 11: a shield of state money appears around the bank's cash
  g.at({ id: "ev_15" }, g => {
    if (t < S.ev("ev_15") - 0.25) return;
    const k = ease(t, S.ev("ev_15"), S.ev("ev_15") + .8);
    g.ring(230, 1000, 170 * k, 170 * k, 1);
  });

  // ev_17 line 12: cash flows from a central bank vault into the bank
  g.at({ id: "ev_17" }, g => {
    if (t < S.ev("ev_17") - 0.25) return;
    const k = ease(t, S.ev("ev_17"), S.ev("ev_17") + 1.4);
    g.rect(960, 820, 130, 110, { fill: [S.col.bankDark, S.col.bank], round: 10 });
    g.text("CB", 960, 820, { size: 50, color: S.col.paper });
    for (let i = 0; i < 8; i++) {
      const p = clamp(k * 1.4 - i * 0.08, 0, 1);
      const x = mix(960, 620, p);
      const y = mix(860, 1040, p) + Math.sin(p * Math.PI) * -80;
      g.circle(x, y, 20, { fill: [S.col.money, dark(S.col.money)] });
    }
  });
}
