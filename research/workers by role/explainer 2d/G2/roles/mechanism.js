function draw(g, t) {
  const G = S.geo, C = S.col;
  const rad = d => d * Math.PI / 180;

  // handle: knob goes down and armEnd goes up when pushed
  const hp = G.handle.pivot;
  const a = rad(S.handleTurn(t) * G.handle.deg);
  const knob = [hp[0] - G.handle.out * Math.cos(a), hp[1] + G.handle.out * Math.sin(a)];
  const armEnd = [hp[0] + G.handle.in * Math.cos(a), hp[1] - G.handle.in * Math.sin(a)];

  // flap: hinge on the tank floor, tip swings up when the flap opens
  const hinge = G.flap.hinge;
  const b = rad(S.flapUp(t) * G.flap.deg);
  const tip = [hinge[0] - G.flap.len * Math.cos(b), hinge[1] - G.flap.len * Math.sin(b)];

  // chain: fixed length, hangs in a slight curve when slack
  const CHAIN_L = 250;
  const dx = tip[0] - armEnd[0], dy = tip[1] - armEnd[1];
  const d = Math.hypot(dx, dy);
  const slack = Math.max(0, CHAIN_L - d);
  const sag = Math.sqrt(3 * d * slack / 8);
  const chainPts = [];
  for (let i = 0; i <= 8; i++) {
    const s = i / 8;
    const x = armEnd[0] + dx * s;
    const y = armEnd[1] + dy * s + 4 * sag * s * (1 - s);
    chainPts.push([x, y]);
  }

  // float: rides on the tank water surface
  const fy = S.floatY(t);

  // tap arm: from its pivot down to the float
  const ap = G.tap.armPivot;

  // fixed invisible frame so the tap group keeps the same size all the time.
  // Frame spans the full tap extent (spout, body, knob) so its bounds never change.
  const FRAME = [[740, 620], [980, 620], [980, 940], [740, 940]];

  g.at({ id: "flap" }, g => {
    g.line([hinge, tip], { w: G.flap.thick, color: C.flap, soft: false });
    g.circle(hinge[0], hinge[1], 8, { fill: C.metal });
  });

  g.at({ id: "chain" }, g => {
    g.line(chainPts, { w: 7, color: C.chain, soft: false });
  });

  g.at({ id: "float" }, g => {
    g.circle(G.float.x, fy, G.float.r, { fill: C.float, line: 0 });
  });

  g.at({ id: "tap" }, g => {
    g.shape(FRAME, { fill: null, line: 0 });
    g.line([ap, [G.float.x, fy]], { w: 10, color: C.metal, soft: false });
    g.line([[960, 655], [G.tap.wallX, G.tap.y], G.tap.spout], { w: 16, color: C.metal, soft: true });
    g.circle(966, 655, 14, { fill: C.metal, line: 0 });
  });

  g.at({ id: "handle" }, g => {
    g.line([knob, hp, armEnd], { w: 16, color: C.metal, soft: true });
    g.circle(hp[0], hp[1], 12, { fill: C.metal, line: 0 });
  });
}
