function draw(g, t) {
  const ramp = (t, a, b) => {
    if (t <= a) return 0;
    if (t >= b) return 1;
    const u = (t - a) / (b - a);
    return u * u * (3 - 2 * u);
  };
  const P = S.geo.person;
  const hand = S.pushPoint(S.handleTurn(t));
  // Start at P.x (870) so the body stays inside x 40..1040; step 50 px toward the toilet during line 1.
  const walk = -50 * ramp(t, 0.3, 2.6);
  const pushK = ramp(t, 2.8, 3.2) - ramp(t, 5.4, 5.9);
  g.at({ id: "person" }, g => {
    man(g, {
      x: P.x + walk,
      y: P.y,
      h: P.h,
      turn: P.turn,
      shirt: S.col.shirt,
      hair: "#3b2a20",
      skin: "#f1c9a5",
      style: "short",
      face: { mood: ["calm", "happy", ramp(t, 11.8, 12.6)] },
      do: [point(pushK, hand)]
    });
  });
}
