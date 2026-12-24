function bankTilt(t) {
  return -6 * ease(t, S.ev("ev_14"), S.ev("ev_14") + 1.2);
}

function bankStore(t) {
  var a = ease(t, line(9).s, line(9).e);
  var b = ease(t, line(12).s, line(12).e);
  var v = 1 - 0.85 * a + 0.85 * b;
  return Math.max(0, Math.min(1, v));
}

function draw(g, t) {
  // plinth, fixed to the ground
  g.rect(330, 1240, 580, 200, { fill: S.col.bankDark, round: 0 });

  // the bank building, pivot at its base centre
  g.at({ id: "bank", x: 330, y: 1140, r: bankTilt(t) }, g => {
    g.rect(0, -190, 520, 380, { fill: S.col.bank, round: 6 });
    g.shape([[-260, -380], [0, -420], [260, -380]], { fill: S.col.bankDark });

    // windows
    g.rect(-170, -300, 60, 70, { fill: S.col.paper });
    g.rect(170, -300, 60, 70, { fill: S.col.paper });

    // cash store (vault frame)
    g.rect(-90, -130, 260, 180, { fill: S.col.bankDark });

    // stored cash: six rows that empty and refill
    var store = bankStore(t);
    for (var i = 0; i < 6; i++) {
      var lv = Math.max(0, Math.min(1, store * 6 - i));
      if (lv > 0) {
        g.rect(-90, -52 - i * 28, 230, 22 * lv, { fill: S.col.money });
      }
    }

    // door
    g.rect(170, -85, 110, 170, { fill: S.col.bankDark, round: 0 });
  });

  // event 1: cracks spread across the facade
  g.at({ id: "ev_01", x: 330, y: 1140, r: bankTilt(t) }, g => {
    var a = S.ev("ev_01");
    if (t < a - 0.25) return;
    var k = ease(t, a, a + 1);
    g.line([[-210, -340], [-175, -300], [-195, -258], [-160, -225]], { w: 8, color: S.col.ink, draw: k });
    g.line([[70, -350], [100, -310], [78, -270]], { w: 8, color: S.col.ink, draw: k });
    g.line([[200, -330], [230, -300], [215, -265]], { w: 8, color: S.col.ink, draw: k });
  });

  // event 10: the bank tilts and its doors slam shut
  g.at({ id: "ev_14", x: 330, y: 1140, r: bankTilt(t) }, g => {
    var a = S.ev("ev_14");
    if (t < a - 0.25) return;
    var slam = -236 + 76 * ease(t, a, a + 0.4);
    g.rect(170, slam, 120, 16, { fill: S.col.ink });
  });
}
