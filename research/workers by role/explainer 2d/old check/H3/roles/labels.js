function draw(g, t) {
  // Labels only; no parts drawn here.
}

function drawTop(g, t) {
  const ok = (v, d) => (typeof v === "number" && isFinite(v) ? v : d);
  const floatAt = tt => {
    const y = S.floatY(ok(tt, 0));
    return [350, ok(y, 480)];
  };
  g.label("water tank", [300, 500], [0, -120], { at: at("tank") });
  g.label("float", floatAt, [-170, -40], { at: at("float") });
  g.label("flap", [430, 673], [-190, 60], { at: at("flap") });
  g.label("toilet bowl", [640, 960], [120, 0], { at: at("bowl") });
  g.label("trap pipe", [700, 1200], [-260, 60], { at: at("pipe") });
  g.label("tap", [ok(S.geo.tap.x, 580), ok(S.geo.tap.y, 330)], [-110, -60], { at: at("tap") });
}
