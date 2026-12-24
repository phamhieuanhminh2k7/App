function draw(g, t) {
  g.at({ id: "ev_04" }, g => {
    if (during(t, S.ev("ev_04"), line(3).s))
      g.label("100 coins", [640, 820], [-60, -420], { at: S.ev("ev_04") });
  });

  g.at({ id: "ev_08" }, g => {
    if (during(t, S.ev("ev_08"), line(6).s))
      g.bubble(520, 240, 440, 130, [560, 330], pop(t, S.ev("ev_08")), g =>
        g.text("the bank may fail", 0, 0, { size: 44, color: S.col.ink }));
  });

  g.at({ id: "ev_14" }, g => {
    if (during(t, S.ev("ev_14"), line(9).s))
      g.title(["BANK RUN"], 540, 250, { size: 120, color: S.col.ink, flash: true });
  });

  g.at({ id: "ev_19" }, g => {
    if (t >= S.ev("ev_19")) {
      g.line([[620, 380], [1000, 380]], {
        w: 8, color: S.col.ink, dash: [20, 16], draw: ease(t, S.ev("ev_19"), S.ev("ev_19") + .6), soft: true
      });
      g.label("ceiling", [1000, 380], [-150, -70], { at: S.ev("ev_19") });
    }
  });
}
