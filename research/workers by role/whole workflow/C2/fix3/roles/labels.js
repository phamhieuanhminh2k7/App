function drawTop(g, t) {
  const a100 = S.ev("ev_03");
  const a90 = S.ev("ev_04");
  const a10 = (a100 + a90) / 2;
  const e2 = line(2).e;

  // 100: Mia's coins going in (line 2)
  g.at({ id: "ev_03", x: 700, y: 250, s: pop(t, a100) * (1 - ease(t, a10 - 0.15, a10)) }, g => {
    g.text("100", 0, 0, { size: 150, color: S.col.bank, plate: S.col.paper });
  });

  // 10: the part the bank keeps (line 2)
  g.at({ id: "lab_10", x: 560, y: 250, s: pop(t, a10) * (1 - ease(t, a90 - 0.15, a90)) }, g => {
    g.text("10", 0, 0, { size: 150, color: S.col.bankDark, plate: S.col.paper });
  });

  // 90: the part lent out (line 2)
  g.at({ id: "lab_90", x: 560, y: 250, s: pop(t, a90) * (1 - ease(t, e2, e2 + 0.2)) }, g => {
    g.text("90", 0, 0, { size: 150, color: S.col.money, plate: S.col.paper });
  });

  // rumour: speech bubble drifting toward the bank (line 5, gone by end of line 6)
  const a7 = S.ev("ev_07");
  const e6 = line(6).e;
  const p7 = ease(t, a7, a7 + 0.8);
  g.at({ id: "ev_07", x: mix(820, 560, p7), y: 200, s: pop(t, a7) * (1 - ease(t, e6 - 0.1, e6)) }, g => {
    g.text("rumour", 0, 0, { size: 110, color: S.col.ink, plate: S.col.paper });
  });

  // news headline flashing above the queue (line 8, gone by end of line 9)
  const a12 = S.ev("ev_12");
  const e9 = line(9).e;
  g.at({ id: "ev_12", x: 540, y: 230, s: pop(t, a12) * (1 - ease(t, e9 - 0.1, e9)) }, g => {
    g.text("NEWS", 0, 0, { size: 150, color: S.col.paper, plate: S.col.ink });
  });
}

function draw(g, t) {}
