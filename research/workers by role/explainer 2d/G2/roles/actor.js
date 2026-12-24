function draw(g, t) {
  const x = 270 - 60 * (1 - ease(t, 0.3, 2.6));
  man(g, {
    id: "person",
    x: x,
    y: 1320,
    h: 720,
    shirt: "#5aa36f",
    hair: "#4a3326",
    skin: "#f1c29b",
    face: { mood: ["calm", "happy", ease(t, 14.0, 16.0)] },
    do: [push(S.handleTurn(t), t)]
  });
}
