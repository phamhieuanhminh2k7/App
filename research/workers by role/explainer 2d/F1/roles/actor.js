function draw(g, t) {
  const reach = S.handleTurn(t);
  g.at({ id: "person" }, g => {
    man(g, {
      x: 880,
      y: 1340,
      h: S.geo.person.h,
      turn: 0,
      arm: 400,
      shirt: S.col.shirt,
      hair: S.col.hair,
      skin: S.col.skin,
      style: "short",
      face: { mood: t < 14 ? "calm" : "happy" },
      do: [point(reach, [860, 380])]
    });
  });
}
