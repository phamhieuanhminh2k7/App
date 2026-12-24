function draw(g, t) {
  // ev_03: the label 100 sits above the coins, then 10 and 90 split off beside them
  g.at({ id: "ev_03", a: ease(t, S.ev("ev_03") - .25, S.ev("ev_03") + .15) * (1 - ease(t, line(4).s - .3, line(4).s)) }, g => {
    const k = ease(t, S.ev("ev_03") + .3, S.ev("ev_03") + .8);
    const [x10, y10] = mix([240, 300], [170, 380], k);
    const [x90, y90] = mix([420, 300], [490, 380], k);
    g.text("100", 330, 200, { size: 100, color: S.col.ink, plate: "#fff" });
    g.text("10", x10, y10, { size: 84, color: S.col.ink, plate: "#fff" });
    g.text("90", x90, y90, { size: 84, color: S.col.ink, plate: "#fff" });
  });

  // ev_06: a speech bubble with a question drifts toward the bank, kept inside x 40..1040
  g.at({ id: "ev_06", a: ease(t, S.ev("ev_06") - .25, S.ev("ev_06")) * (1 - ease(t, line(6).e - .2, line(6).e)) }, g => {
    const k = ease(t, S.ev("ev_06"), line(5).e);
    const x = mix(760, 520, k);
    g.text("Still safe?", x, 300, { size: 60, color: S.col.ink, plate: "#fff" });
  });

  // ev_10: a headline banner about the queue appears above the bank at full size
  g.at({ id: "ev_10", a: ease(t, S.ev("ev_10") - .25, S.ev("ev_10")) * (1 - ease(t, line(9).s - .3, line(9).s)) }, g => {
    g.at({ x: 540, y: 240 }, g => {
      g.text("QUEUE OUTSIDE", 0, 0, { size: 80, color: S.col.ink, plate: "#fff" });
    });
  });

  // ev_17: a limit line marks the top of the shield, with a label
  g.at({ id: "ev_17", a: ease(t, S.ev("ev_17") - .25, S.ev("ev_17")) }, g => {
    g.line([[600, 400], [1000, 400]], { w: 8, color: S.col.ink, dash: [20, 16], draw: ease(t, S.ev("ev_17") - .25, S.ev("ev_17") + .5) });
    g.text("Up to this line", 790, 320, { size: 60, color: S.col.ink, plate: "#fff" });
  });
}
