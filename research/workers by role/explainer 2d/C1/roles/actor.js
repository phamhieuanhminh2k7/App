function draw(g, t) {
  const P = S.geo.person;
  const turn = S.handleTurn(t);
  const grip = S.geo.handleAt(S.geo.grip, turn);
  const lean = ease(t, 0.3, 1.2) - ease(t, 2.6, 3.0) * 0.5;
  const calm = ease(t, 5.6, 6.4);

  g.at({ id: "person" }, g => {
    man(g, {
      x: P.x,
      y: P.y,
      h: P.h,
      turn: -1,
      shirt: S.col.shirt,
      hair: "#6b4a3a",
      skin: "#f1c7a5",
      style: "long",
      face: { mood: ["calm", "happy", calm] },
      do: [
        leanBy(lean, 6),
        point(turn, grip)
      ]
    });
  });
}
