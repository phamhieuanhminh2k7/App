// ROOM: ground, empty tank, bowl and bent pipe, and their labels.
function draw(g, t) {
  // Ground first (painted over the whole picture).
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground.y, S.col.ground, { hill: 30 });

  // Far to near: pipe (behind the bowl), then bowl, then tank.
  g.at({ id: "pipe" }, g => {
    const P = S.geo.pipe;
    const h = P.w / 2;                 // half width of the tube
    // Outer wall of the bent tube.
    g.line([[420 - h, 1000], [420 - h, 1140 + h], [760 + h, 1140 + h], [760 + h, 1000]],
      { w: 10, color: "#6f7b86", fill: null });
    // Inner wall of the bent tube.
    g.line([[420 + h, 1000], [420 + h, 1140 - h], [760 - h, 1140 - h], [760 - h, 1000]],
      { w: 10, color: "#6f7b86", fill: null });
  });

  g.at({ id: "bowl" }, g => {
    const B = S.geo.bowl;
    const closed = B.concat([B[0]]);   // close the glass outline
    g.line(closed, { w: 12, color: "#6f7b86", fill: null });
  });

  g.at({ id: "tank" }, g => {
    const T = S.geo.tank;
    const o = S.geo.outlet;
    const left = o.x - o.w / 2;        // the hole in the floor
    const right = o.x + o.w / 2;
    // Open box: left wall and floor up to the hole.
    g.line([[T.x0, T.y0], [T.x0, T.y1], [left, T.y1]], { w: 14, color: S.col.tank, fill: null });
    // Floor after the hole and right wall, open at the top.
    g.line([[right, T.y1], [T.x1, T.y1], [T.x1, T.y0]], { w: 14, color: S.col.tank, fill: null });
    // Dark edge so the light tank reads against the sky.
    g.line([[T.x0, T.y0], [T.x0, T.y1], [left, T.y1]], { w: 4, color: "#6f7b86", fill: null });
    g.line([[right, T.y1], [T.x1, T.y1], [T.x1, T.y0]], { w: 4, color: "#6f7b86", fill: null });
  });
}

// Labels lie over everybody. At most 3 here, 1 to 3 words each, inside x 40 to 1040,
// never on the subtitle band y 1385 to 1515.
function drawTop(g, t) {
  g.label("Tank", [240, 260], [-100, -60], { at: at("tank") });
  g.label("Bowl", [300, 880], [-200, 0], { at: at("bowl") });
  g.label("Trap pipe", [385, 1140], [-170, 0], { at: at("pipe") });
}
