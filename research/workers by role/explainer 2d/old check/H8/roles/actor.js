function draw(g, t) {
  // Stands in frame beside the toilet. Steps in a little during line 1.
  const go = path(t, 720, [0, 850], [2.6, 840]);

  // Raises the arm to the handle during line 2, lets go after.
  const reachK = S.handleTurn(t);

  // Watches the flush, then cheers when the float rises.
  const cheerK = bump(t, 18.0, 2.0);

  const mood = t > 14 ? "happy" : "calm";

  g.at({ id: "person" }, g => {
    man(g, {
      go,
      y: 1290,
      h: 720,
      arm: 380,
      shirt: "#e8604c",
      hair: "#3b2a1e",
      skin: "#e8b48c",
      style: "long",
      face: { mood },
      do: [point(reachK, [880, 430]), cheer(cheerK, t)]
    });
  });
}
