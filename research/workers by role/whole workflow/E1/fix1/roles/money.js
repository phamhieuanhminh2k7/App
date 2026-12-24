function draw(g, t) {
  // ev_03: Mia's note flies into the bank's cash store
  g.at({ id: "ev_03" }, g => {
    const k = ease(t, S.ev("ev_03"), S.ev("ev_03") + 0.6);
    const x = mix(S.mia.x + 120, S.vault.x, k);
    const y = mix(S.mia.y - 150, S.vault.y, k);
    g.rect(x, y, 250, 120, { fill: S.col.money, round: 14 });
    g.text("100", x, y, { size: 80, color: S.col.paper });
  });

  // ev_05: nine stacks stream from the store to the right side
  g.at({ id: "ev_05" }, g => {
    for (let i = 0; i < 9; i++) {
      const k = ease(t, S.ev("ev_05") + i * 0.12, S.ev("ev_05") + i * 0.12 + 0.6);
      const x = mix(S.vault.x + 120, 860, k);
      const y = mix(S.vault.y + 40 + i * 6, 720 + i * 30, k);
      g.rect(x, y, 90, 40, { fill: S.col.money, round: 8 });
    }
  });

  // ev_07: a house on the street holds coins behind a closed lock
  g.at({ id: "ev_07" }, g => {
    const k = ease(t, S.ev("ev_07"), S.ev("ev_07") + 0.5);
    g.rect(800, 800, 180, 260, { fill: S.col.people, round: 10 });
    for (let i = 0; i < 4; i++) {
      const c = pop(t, S.ev("ev_07") + i * 0.1);
      g.circle(740 + i * 40, 900, 22 * c * k + 1, { fill: S.col.money });
    }
    g.circle(800, 930, 18 * k + 1, { fill: S.col.ink });
  });

  // ev_08: lent cash goes into houses and a lock closes on them
  g.at({ id: "ev_08" }, g => {
    const k = ease(t, S.ev("ev_08"), S.ev("ev_08") + 0.6);
    const lock = ease(t, S.ev("ev_08") + 0.8, S.ev("ev_08") + 1.4);
    g.rect(800, 800, 180, 260, { fill: S.col.people, round: 10 });
    g.rect(915, 860, 150, 200, { fill: S.col.bankDark, round: 10 });
    g.rect(800, 810, 340 * k + 1, 20, { fill: S.col.money, round: 6, line: 0 });
    g.circle(860, 900, 18 * lock + 6, { fill: S.col.ink });
  });

  // ev_14: house and shop shrink and sell at a loss
  g.at({ id: "ev_14" }, g => {
    const k = ease(t, S.ev("ev_14"), S.ev("ev_14") + 0.8);
    const s = mix(1, 0.2, k);
    g.at({ x: 860, y: 900, s }, g => {
      g.rect(-90, -130, 180, 260, { fill: S.col.people, round: 10 });
      g.rect(55, -70, 150, 200, { fill: S.col.bankDark, round: 10 });
    });
    const tag = ease(t, S.ev("ev_14") + 0.4, S.ev("ev_14") + 0.9);
    g.rect(860, 740, 120, 50, { fill: "#D9534F", round: 8 });
    g.text("SOLD LOW", 860, 740, { size: 44 * tag + 2, color: S.col.paper });
    g.rect(860, 900, 250 * k + 10, 120, { fill: S.col.money, round: 14, line: 0 });
  });

  // ev_16: protective shield with tick and limit line
  g.at({ id: "ev_16" }, g => {
    const k = ease(t, S.ev("ev_16"), S.ev("ev_16") + 0.6);
    g.at({ x: 860, y: 850, s: k }, g => {
      g.shape([[-160, -200], [160, -200], [160, 60], [0, 200], [-160, 60]], { fill: S.col.bankDark });
      g.line([[-120, 0], [120, 0]], { w: 6, color: S.col.paper, dash: [14, 10] });
      g.tick(0, -60, 50, 1);
      g.circle(-70, 40, 22, { fill: S.col.money });
      g.circle(0, 60, 22, { fill: S.col.money });
      g.circle(70, 40, 22, { fill: S.col.money });
    });
  });

  // ev_18: central bank cash case sends notes into the bank's store
  g.at({ id: "ev_18" }, g => {
    const k = ease(t, S.ev("ev_18"), S.ev("ev_18") + 0.6);
    g.at({ x: 860, y: 850, s: 1 }, g => {
      g.rect(-160, -110, 320, 220, { fill: S.col.bankDark, round: 16 });
      g.rect(-120, -70, 240, 40, { fill: S.col.money, round: 8 });
    });
    for (let i = 0; i < 6; i++) {
      const j = ease(t, S.ev("ev_18") + i * 0.1, S.ev("ev_18") + i * 0.1 + 0.6);
      const x = mix(780, S.vault.x + 150, j);
      const y = mix(820 - i * 12, S.vault.y + 40 + i * 8, j);
      g.rect(x, y, 80, 36, { fill: S.col.money, round: 8 });
    }
  });

  // ev_19: store window fills, crack closes, shutter lifts
  g.at({ id: "ev_19" }, g => {
    const k = ease(t, S.ev("ev_19"), S.ev("ev_19") + 0.8);
    for (let i = 0; i < 10; i++) {
      const row = Math.floor(i / 5);
      const col = i % 5;
      g.rect(S.vault.x - 140 + col * 70, S.vault.y - 50 + row * 60, 56, 40, { fill: S.col.money, round: 6, line: 0, alpha: k });
    }
    g.rect(S.door.x, S.door.y - 60 + 130 * k, 180, 130 * (1 - k) + 2, { fill: S.col.bankDark, round: 6 });
  });
}

function drawTop(g, t) {
  // ev_03 and others: money stacks in the store window are shown by bank owner; drawTop reserved for money overlays
}
