function draw(g, t) {
  const pk = ease(t, 2.9, 3.1) * (1 - ease(t, 5.4, 5.6));
  const hand = S.handEnd(t);
  g.at({ id: "person" }, g => {
    man(g, {
      x: 165, y: 1340, h: 820,
      arm: 420,
      shirt: S.col.shirt, skin: S.col.skin, hair: S.col.hair,
      face: { mood: ["calm", "happy", ease(t, 13.8, 14.6)] },
      do: [point(pk, hand)]
    });
  });
}
