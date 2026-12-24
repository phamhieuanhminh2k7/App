function draw(g, t) {
  g.at({ id: "person" }, g => {
    const thinkK = ease(t, 0.3, 1.0) - ease(t, 2.4, 2.8);
    const reachK = ease(t, 2.7, 3.3) - ease(t, 5.6, 6.2);
    const mood = ["calm", "happy", ease(t, 11.8, 13.9)];
    man(g, {
      id: "person",
      x: 210,
      y: 1320,
      h: 760,
      turn: 1,
      shirt: S.col.shirt,
      skin: S.col.skin,
      hair: S.col.hair,
      style: "long",
      face: { mood: mood },
      do: [
        leanBy(bump(t, 0.3, 2.3), 6),
        think(thinkK, t),
        point(reachK, S.knob(t))
      ]
    });
  });
}
