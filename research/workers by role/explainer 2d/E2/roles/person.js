function draw(g, t) {
  const P = S.geo.person;
  // hand on the handle from 3.0 s until the handle is let go after 5.6 s
  const k = ease(t, 3.0, 3.6) * (1 - ease(t, 5.6, 6.2));

  g.at({ id: "person", x: -70 }, g => {
    man(g, {
      x: P.x,
      y: P.y,
      h: P.h,
      turn: P.turn,
      shirt: S.col.shirt,
      skin: S.col.skin,
      hair: S.col.hair,
      style: "long",
      face: { mood: ["calm", "happy", ease(t, 17.0, 19.0)] },
      do: [push(k, t)]
    });
  });
}
