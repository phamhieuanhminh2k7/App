function draw(g, t) {
  // Hand pushes the handle in line 2 (3.0-3.8), holds, lets go at the flap close (13.4-14.2).
  const push = S.handleTurn(t);
  // Body leans toward the tank while pushing.
  const lean = ease(t, 2.6, 3.8) * (1 - ease(t, 13.4, 14.2));
  // Calm while the toilet is quiet; a small smile once the flush has started.
  const smile = ease(t, 3.8, 4.6) * (1 - ease(t, 13.4, 14.2));

  g.at({ id: "person" }, g => {
    man(g, {
      x: 930,
      y: 1340,
      h: 720,
      turn: -1,
      shirt: S.col.shirt,
      skin: S.col.skin,
      hair: S.col.hair,
      style: "long",
      face: { mood: ["calm", "happy", smile] },
      do: [
        point(push, [830, 420]),
        leanBy(lean, 6)
      ]
    });
  });
}
