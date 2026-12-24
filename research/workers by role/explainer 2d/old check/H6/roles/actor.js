function pushK(t) {
  return ease(t, 2.9, 3.9) - ease(t, 4.8, 5.6);
}

function draw(g, t) {
  const P = S.geo.person;
  g.at({ id: "person" }, g => {
    man(g, {
      id: "person",
      x: P.x,
      y: 1320,
      h: 720,
      turn: 1,
      shirt: S.col.shirt,
      skin: S.col.skin,
      hair: S.col.hair,
      style: "long",
      face: {
        mood: ["calm", "happy", ease(t, 5.5, 6.5)],
        blink: false
      },
      do: [push(pushK(t), t)]
    });
  });
}
