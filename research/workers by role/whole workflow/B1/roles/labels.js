function drawTop(g, t) {
  // One label at a time. ev_09 (RUMOUR) gives way to ev_18 (INSURED UP TO A LIMIT).
  const start9 = S.ev("ev_09") - 0.25;
  const out9Start = S.ev("ev_18") - 0.6;
  const out9End = S.ev("ev_18") - 0.3;
  const start18 = S.ev("ev_18") - 0.25;

  const in9 = ease(t, start9, S.ev("ev_09") + 0.15);
  const out9 = 1 - ease(t, out9Start, out9End);
  const in18 = ease(t, start18, S.ev("ev_18") + 0.15);

  g.at({ id: "ev_09", x: 540, y: 250, a: in9 * out9 }, g => {
    if (t >= start9) {
      g.text(0, 0, "RUMOUR", { size: 120, color: S.col.ink, plate: S.col.paper });
    }
  });

  g.at({ id: "ev_18", x: 540, y: 250, a: in18 }, g => {
    if (t >= start18) {
      g.text(0, 0, "INSURED UP TO A LIMIT", { size: 90, color: S.col.ink, plate: S.col.paper });
    }
  });
}

function draw(g, t) {}
