function draw(g, t) {
  // hand reaches for the grip while the handle is pushed, then lets go
  const reach = ease(t, 2.6, 3.0) - ease(t, 5.2, 5.8);
  const hand = S.geo.gripAt(S.handleTurn(t));
  // leans in to look at the toilet at the start, then stands straight
  const lean = ease(t, 0.3, 2.0) * (1 - ease(t, 4.6, 5.6));
  // thinking at the start, then pleased once the flush is under way
  const mood = ["think", "joy", ease(t, 4.2, 6.0)];

  g.at({ id: "person" }, g => {
    man(g, {
      id: "person",
      x: S.geo.person.x,
      y: S.geo.person.y,
      h: S.geo.person.h,
      turn: 1,
      shirt: S.col.shirt,
      pants: S.col.pants,
      skin: S.col.skin,
      hair: S.col.hair,
      style: "long",
      face: { mood: mood },
      do: [point(reach, hand), leanBy(lean, 8)]
    });
  });
}
