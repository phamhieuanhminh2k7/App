// Float position: the float rides on the tank water surface, so its centre is
// S.floatY(t) - r. Before the flush (line 1) the tank is full and the float
// is high (centre about y 625). During line 6 (14.3-16.8 s) the tank is low,
// so the float sits lower (centre about y 743). In line 6 the float also sinks
// a little further as the tap starts to fill, so it visibly drops during the line.
function draw(g, t) {
  const H = S.geo.handle;
  const TAP = S.geo.tap;
  const FL = S.geo.flap;
  const FLT = S.geo.float;
  const turn = S.handleTurn(t);
  const top = S.armEnd(turn);
  const bot = S.flapTip(S.flapUp(t));
  const sink = 14 * sm(t, 14.3, 15.2) - 14 * sm(t, 19.0, 19.8);
  const fy = S.floatY(t) - FLT.r + sink;

  g.at({ id: "tap" }, g => {
    g.rect(197, 519, 56, 24, { fill: S.col.metal, round: 8 });
    g.circle(TAP.armPivot[0], TAP.armPivot[1], 8, { fill: S.col.metal });
  });

  g.at({ id: "float" }, g => {
    g.line([TAP.armPivot, [FLT.x, fy]], { w: 10, color: S.col.metal });
    g.circle(FLT.x, fy, FLT.r, { fill: S.col.float });
  });

  g.at({ id: "handle" }, g => {
    g.line([top, H.pivot, S.pushPoint(turn)], { w: 16, color: S.col.metal });
    g.circle(H.pivot[0], H.pivot[1], 12, { fill: S.col.metal });
  });

  g.at({ id: "chain" }, g => {
    g.line([top, bot], { w: 5, color: S.col.chain });
    for (let i = 0; i <= 8; i++) {
      const k = i / 8;
      g.circle(top[0] + (bot[0] - top[0]) * k, top[1] + (bot[1] - top[1]) * k, 8, { fill: S.col.chain });
    }
  });

  g.at({ id: "flap" }, g => {
    g.line([FL.hinge, bot], { w: 20, color: S.col.flap });
    g.circle(FL.hinge[0], FL.hinge[1], 9, { fill: S.col.metal });
  });
}
