function draw(g, t) {
  const k = S.handleTurn(t);
  const mood = t < 6 ? "calm" : t < 14 ? "worried" : "happy";
  const reach = t < 3
    ? leanBy(bump(t, 0.3, 2.3), 4)
    : point(k, S.geo.handle.end);

  g.at({ id: "person" }, g => {
    man(g, {
      id: "person",
      x: 760,
      y: S.geo.ground,
      h: S.geo.person.h,
      arm: 480,
      shirt: S.col.person,
      turn: -1,
      face: { mood },
      do: [reach],
    });
  });
}
