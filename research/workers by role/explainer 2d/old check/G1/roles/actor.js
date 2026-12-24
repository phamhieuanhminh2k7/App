function draw(g, t) {
  const sh = bump(t, 0.3, 2.3) * 0.35;
  const ph = S.handleTurn(t);
  g.at({ id: "person" }, g => {
    man(g, {
      id: "pat", x: 230, y: 1320, h: 860, turn: 0.8,
      shirt: S.col.shirt, hair: S.col.hair, skin: S.col.skin,
      face: { mood: ["calm", "happy", ease(t, 17.2, 19.6)] },
      do: [shrug(sh), push(ph, t), nod(t, 17.2)]
    });
  });
}
