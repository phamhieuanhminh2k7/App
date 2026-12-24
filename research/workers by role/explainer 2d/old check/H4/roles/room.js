function draw(g, t) {
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  // Bent pipe (trap): hollow tube, starts inside the bowl
  g.at({ id: "pipe" }, g => {
    const P = S.geo.pipe.pts;
    g.line(P, { w: S.geo.pipe.w + 14, color: dark(S.col.pipe), soft: true });
    g.line(P, { w: S.geo.pipe.w, color: S.col.pipe, soft: true });
    g.line(P, { w: S.geo.pipe.w - 24, color: "#eef6fa", soft: true });
  });

  // Bowl: open outline it can hold water in
  g.at({ id: "bowl" }, g => {
    const B = S.geo.bowl;
    g.line(B, { w: 22, color: dark(S.col.bowl), soft: true });
    g.line(B, { w: 12, color: S.col.bowl, soft: true });
  });

  // Tank: open box with a floor, no lid
  g.at({ id: "tank" }, g => {
    const P = [[200, 240], [200, 600], [600, 600], [600, 240]];
    g.line(P, { w: 30, color: dark(S.col.tank), soft: true });
    g.line(P, { w: 18, color: S.col.tank, soft: true });
  });
}

function drawTop(g, t) {
  g.label("Tank", [600, 300], [180, -40], { at: at("tank") });
  g.label("Bowl", [560, 760], [200, 40], { at: at("bowl") });
  g.label("Pipe", [400, 1110], [150, 40], { at: at("pipe") });
}
