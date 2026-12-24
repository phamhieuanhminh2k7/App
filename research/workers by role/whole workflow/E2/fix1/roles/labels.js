function draw(g, t) {}

function drawTop(g, t) {
  g.at({ id: "ev_04", x: 540, y: 250, s: 0.6 + 0.4 * ease(t, S.ev("ev_04"), S.ev("ev_04") + 0.6) }, g => {
    g.text("KEEPS 10", 0, 0, { size: 150, color: S.col.ink, plate: S.col.paper });
  });

  g.at({ id: "ev_06", x: 540, y: 250, s: 0.6 + 0.4 * ease(t, S.ev("ev_06"), S.ev("ev_06") + 0.6) }, g => {
    g.text("SITS IN A HOUSE", 0, 0, { size: 100, color: S.col.ink, plate: S.col.paper });
  });

  g.at({ id: "ev_14", x: 540, y: 250, s: 0.6 + 0.4 * ease(t, S.ev("ev_14"), S.ev("ev_14") + 0.6) }, g => {
    g.text("BANK RUN", 0, 0, { size: 190, color: S.col.ink, plate: S.col.paper });
  });

  g.at({ id: "ev_19", x: 540, y: 250, s: 0.6 + 0.4 * ease(t, S.ev("ev_19"), S.ev("ev_19") + 0.6) }, g => {
    g.text("INSURED UP TO A LIMIT", 0, 0, { size: 64, color: S.col.ink, plate: S.col.paper });
  });
}
