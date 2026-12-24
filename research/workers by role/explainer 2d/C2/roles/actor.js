function draw(g, t) {
  const P = S.geo.person;
  const X = 820; // moved left so the figure stays inside the right edge (x 1080)

  // Push: the arm goes out toward the handle during line 2 (3.0-5.6), then comes back.
  const pushK = ease(t, 3.0, 3.6) * (1 - ease(t, 4.8, 5.6));

  // Before the push, think while the question is asked; after the push, celebrate the finished flush.
  const pose = t < 3.0
    ? think(t, 0.3)
    : (t < 5.8
      ? push(pushK, t)
      : cheer(ease(t, 17.2, 18.0), t));

  // Face: calm, worried at the rush of water (around 6.0), then happy once the tank refills.
  const mood = ["calm", "worried", bump(t, 6.0, 2.4)];
  const happy = ease(t, 17.0, 18.0);

  man(g, {
    id: "person",
    x: X,
    y: P.y,
    h: P.h,
    turn: -1,
    shirt: S.col.shirt,
    hair: S.col.hair,
    skin: S.col.skin,
    style: "short",
    face: { mood: happy > 0.5 ? "happy" : mood },
    blink: true,
    do: [pose]
  });
}
