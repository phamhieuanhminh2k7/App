function draw(g, t) {
  const C = S.col, G = S.geo;
  const fy = S.floatY(t);

  // float with its arm: the arm runs from the tap's pivot down to the float on the water surface
  g.at({ id: "float" }, g => {
    g.line([[G.tap.armPivot[0], G.tap.armPivot[1]], [G.float.x, fy]], { w: 12, color: C.arm, soft: true });
    g.circle(G.float.x, fy, G.float.r, { fill: C.float });
  });

  // tap: body on the tank's right wall, spout reaching into the tank
  g.at({ id: "tap" }, g => {
    g.line([[862, 522], G.tap.mouth], { w: 14, color: C.tap, soft: true });
    g.rect(885, G.tap.y, 50, 34, { fill: C.tap, round: 8 });
  });

  // water from the tap: only while the tap is open (14.0 to 19.9)
  if (t >= 14.0 && t <= 19.9) {
    const k = S.tapOpen(t);
    if (k > 0) {
      g.at({ id: "tapflow" }, g => {
        g.line([G.tap.mouth, [G.tap.mouth[0], S.surfaceY(t)]], { w: 12, color: C.water, soft: true, draw: k });
      });
    }
  }
}

function drawTop(g, t) {
  g.label("the float", t => [S.geo.float.x, S.floatY(t)], [-150, -110], { at: at("6:float") });
}
