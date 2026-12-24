function draw(g, t) {
  const reach = S.sm(t, 2.9, 3.5) - S.sm(t, 5.8, 6.4);
  const go = path(t, 720, [0, S.geo.person.x], [2.6, S.geo.person.x]);
  const happy = t > 6.3;
  g.at({ id: "person" }, g => {
    man(g, {
      go: go,
      y: 1320,
      h: 820,
      shirt: S.col.shirt,
      hair: S.col.hair,
      skin: S.col.skin,
      style: "short",
      face: { mood: happy ? "happy" : "calm" },
      do: [point(reach, S.gripPos(t))]
    });
  });
}
