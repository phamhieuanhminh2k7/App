function draw(g, t) {}

function drawTop(g, t) {
  const items = [
    { id: "ev_08", next: "ev_13", kind: "bubble", text: "THE BANK HAS NO CASH" },
    { id: "ev_13", next: "ev_14", kind: "sign", text: "NOTHING LEFT" },
    { id: "ev_14", next: "ev_20", kind: "news", text: "BANK IN TROUBLE" },
    { id: "ev_20", next: null, kind: "line", text: "SAFE UP TO THE LIMIT" }
  ];

  items.forEach(it => {
    const start = S.ev(it.id);
    const gone = it.next ? ease(t, S.ev(it.next) - .6, S.ev(it.next) - .2) : 0;
    const show = pop(t, start) * (1 - gone);

    g.at({ id: it.id, a: show }, g => {
      if (t < start - .25) return;

      if (it.kind === "bubble") {
        g.rect(540, 250, 640, 150, { fill: S.col.paper, line: 6, round: 40 });
        g.shape([[460, 322], [420, 400], [520, 322]], { fill: S.col.paper, line: 6 });
        g.text(it.text, 540, 255, { size: 60, color: S.col.ink });
      }

      if (it.kind === "sign") {
        g.rect(540, 250, 640, 130, { fill: S.col.paper, line: 8, round: 14 });
        g.text(it.text, 540, 250, { size: 70, color: S.col.bankDark });
      }

      if (it.kind === "news") {
        g.rect(540, 250, 900, 130, { fill: S.col.bankDark, round: 14 });
        g.text(it.text, 540, 250, { size: 76, color: S.col.paper });
      }

      if (it.kind === "line") {
        g.rect(540, 250, 920, 120, { fill: S.col.paper, line: 6, round: 60 });
        g.text(it.text, 540, 250, { size: 60, color: S.col.ink });
      }
    });
  });
}
