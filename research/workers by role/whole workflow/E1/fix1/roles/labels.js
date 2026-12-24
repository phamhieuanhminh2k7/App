function draw(g, t) {}

function drawTop(g, t) {
  const C = S.col;
  const show = (id, str, size) => {
    const a = S.ev(id);
    if (t < a - 0.25) return;
    const grow = 0.9 + 0.1 * ease(t, a, a + 0.6);
    g.at({ id, x: 540, y: 260 }, g => {
      g.text(str, 0, 0, { size, color: C.ink, plate: C.paper, s: Math.max(0.01, grow) });
    });
  };
  show("ev_02", "CAN IT FAIL?", 110);
  show("ev_06", "LENT 90", 120);
  show("ev_17", "DEPOSIT INSURANCE", 80);
  show("ev_20", "CENTRAL BANK", 120);
  show("ev_22", "NO REASON TO RUN", 90);
}
