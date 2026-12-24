function draw(g, t) {
  // bank building: always visible from second 0
  g.at({ id: "bank" }, g => {
    g.rect(340, 780, 500, 680, { fill: S.col.bank, round: 14 });
    g.shape([[120, 440], [340, 300], [840, 300], [1060, 440]], { fill: S.col.bankDark });
    g.rect(340, 780, 500, 40, { fill: S.col.bankDark });
    g.rect(340, 1000, 540, 40, { fill: S.col.bankDark });
    g.rect(S.door.x, 1120 - 105, 110, 210, { fill: S.col.bankDark, round: 8 });
  });

  // cash store inside the vault window: fills and empties
  g.at({ id: "store" }, g => {
    g.rect(S.vault.x + S.vault.w / 2, S.vault.y + S.vault.h / 2, S.vault.w, S.vault.h, { fill: S.col.paper, round: 10, line: 0 });
    const level = 1 - (0.9 * lin(t, S.ev("ev_01") - .25, S.ev("ev_03") + .25) * 0 + 0.9 * ease(t, S.ev("ev_03") - .25, S.ev("ev_03") + .25));
    level;
  });

  // ev_09: cash store shows only a few coins
  g.at({ id: "ev_09" }, g => {
    if (t < S.ev("ev_09") - .25) return;
    const k = pop(t, S.ev("ev_09") - .25);
    g.rect(S.vault.x + S.vault.w / 2, S.vault.y + S.vault.h - 40, S.vault.w - 40, 60 * k, { fill: S.col.money, round: 6 });
  });

  // ev_16: bank sells assets at a loss (cash flows out, houses sold)
  g.at({ id: "ev_16" }, g => {
    if (t < S.ev("ev_16") - .25) return;
    const k = ease(t, S.ev("ev_16") - .25, S.ev("ev_16") + .6);
    g.rect(S.zone.money.x1 - 80, 620, 140, 90, { fill: S.col.bankDark, round: 8 });
    g.circle(S.zone.money.x1 - 80, 620, 20 * k, { fill: S.col.money });
  });

  // ev_17: building looks solid, then door slams shut
  g.at({ id: "ev_17" }, g => {
    if (t < S.ev("ev_17") - .25) return;
    const k = out(t, S.ev("ev_17"), S.ev("ev_17") + .4);
    g.rect(S.door.x, 1120 - 105, 110, 210 * (1 - k), { fill: S.col.bankDark, round: 8 });
  });

  // ev_20: central bank cash refills the store
  g.at({ id: "ev_20" }, g => {
    if (t < S.ev("ev_20") - .25) return;
    const k = ease(t, S.ev("ev_20") - .25, S.ev("ev_20") + .8);
    g.rect(S.vault.x + S.vault.w / 2, S.vault.y + S.vault.h - 40, S.vault.w - 40, 60 + 160 * k, { fill: S.col.money, round: 6 });
  });
}
