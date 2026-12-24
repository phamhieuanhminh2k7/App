function draw(g, t) {
  const x = S.geo.person.x - 80 * ease(t, 0.3, 2.6);
  const reach = ease(t, 3.0, 4.4) * (1 - ease(t, 5.6, 6.6));
  g.at({ id: "person" }, g => {
    man(g, {
      x: x,
      y: S.geo.ground.y,
      h: S.geo.person.h,
      turn: -1,
      arm: 520,
      shirt: S.col.person,
      hair: "#3b2a20",
      skin: "#f1c9a5",
      style: "long",
      face: { mood: ["calm", "happy", ease(t, 16.8, 18)] },
      do: [
        leanBy(reach, 8),
        point(reach, [S.geo.handle.end.x, S.geo.handle.end.y])
      ]
    });
  });
}
