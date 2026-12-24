function draw(g, t) {
  // Line 1 (0.3-2.6): the person walks in and stops at the toilet, looking left at the handle.
  const go = path(t, 720, [0, 880], [2.6, 820, -1]);

  // Line 2 (3.0-5.6): the hand pushes the handle down, then lets it go.
  const k = ease(t, 3.0, 3.8) - ease(t, 4.8, 5.6);

  g.at({ id: "person" }, g => {
    man(g, {
      id: "person",
      go,
      y: 1100,
      h: 720,
      shirt: "#e8604c",
      hair: "#3b2a20",
      skin: "#f1c27d",
      style: "long",
      face: { mood: t > 4.6 ? "happy" : "calm" },
      do: [push(k, t)]
    });
  });
}
