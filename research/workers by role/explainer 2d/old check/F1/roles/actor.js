function draw(g, t) {
  const k = S.handleTurn(t);
  const mood = t < 8.8 ? "calm" : t < 14.3 ? "worried" : "happy";
  g.at({ id: "person" }, g => {
    man(g, {
      x: 860,
      y: 1340,
      h: 720,
      arm: 460,
      shirt: S.col.shirt,
      hair: S.col.hair,
      skin: S.col.skin,
      style: "long",
      turn: -1,
      face: { mood },
      do: [point(k, [585, 440])]
    });
  });
}
