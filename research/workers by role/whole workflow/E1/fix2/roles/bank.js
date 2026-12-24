function draw(g, t) {
  // the bank building: visible from second 0, shudders once when the threat is named
  const shake = bump(t, S.ev("ev_01"), 0.6) * Math.sin(t * 60) * 6;
  g.at({ id: "bank", x: shake, y: 0 }, g => {
    g.rect(360, 740, 600, 600, { fill: S.col.bank, round: 14 });
    g.rect(360, 470, 600, 60, { fill: S.col.bankDark, round: 8 });
    g.rect(360, 1045, 600, 20, { fill: S.col.bankDark, line: 0 });
    // the door, centre (360, 980), 180 x 130
    g.rect(360, 980, 180, 130, { fill: S.col.paper, line: 4, color: S.col.bankDark, round: 6 });
  });

  // stack fill for the nine lent places: 1 = full, 0 = gone
  // full until ev_04, shrinks to an outline at ev_04, refills at ev_19
  const k1 = ease(t, S.ev("ev_04"), S.ev("ev_04") + 0.3);
  const k2 = ease(t, S.ev("ev_19"), S.ev("ev_19") + 0.6);
  const fillLent = Math.max(0, Math.min(1, 1 - k1 + k2));

  // cash store window, centre (360, 775), 360 x 230, with ten stack places
  g.at({ id: "ev_01", x: shake, y: 0 }, g => {
    g.rect(360, 775, 360, 230, { fill: S.col.paper, line: 4, color: S.col.bankDark });
    for (let i = 0; i < 10; i++) {
      const col = i % 5, row = Math.floor(i / 5);
      const sx = 210 + col * 60, sy = 700 + row * 110;
      const f = i === 0 ? 1 : fillLent;
      if (f <= 0.02) continue;
      const h = 70 * f;
      g.rect(sx, sy + 35 - h / 2, 44, h, { fill: S.col.money, round: 4, line: 0 });
    }
  });

  // ev_04: nine stack places become empty outlines, only one stays filled
  g.at({ id: "ev_04" }, g => {
    for (let i = 1; i < 10; i++) {
      const col = i % 5, row = Math.floor(i / 5);
      const x = 210 + col * 60, y = 700 + row * 110;
      g.rect(x, y, 44, 70, { fill: S.col.paper, line: 3, color: S.col.bankDark, round: 4 });
    }
  });

  // ev_13: the store flashes empty, its frame flares; the last stack is gone
  g.at({ id: "ev_13" }, g => {
    const k = ease(t, S.ev("ev_13"), S.ev("ev_13") + 0.25);
    g.rect(360, 775, 360, 230, { fill: S.col.paper, line: 3 + 5 * k, color: S.col.bankDark, round: 6 });
  });

  // ev_15: a crack splits the front and a shutter drops over the door
  g.at({ id: "ev_15" }, g => {
    const k = ease(t, S.ev("ev_15") - 0.25, S.ev("ev_15") + 0.6);
    g.line([[420, 760], [470, 880], [440, 960], [500, 1040]], { w: 10, color: S.col.bankDark, draw: k });
    g.rect(360, 915 + 65 * k, 180, 130 * k, { fill: S.col.bankDark, round: 6 });
  });

  // ev_19: the crack closes and the shutter lifts; the store refills on ev_01
  g.at({ id: "ev_19" }, g => {
    const k = ease(t, S.ev("ev_19") - 0.25, S.ev("ev_19") + 0.6);
    g.line([[420, 760], [470, 880], [440, 960], [500, 1040]], { w: 10, color: S.col.bankDark, draw: 1 - k });
    g.rect(360, 915 + 65 * (1 - k), 180, 130 * (1 - k), { fill: S.col.bankDark, round: 6 });
  });
}
