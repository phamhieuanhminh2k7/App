function draw(g, t) {
  const P = S.geo.person;
  const hk = S.handleTurn(t);
  const lean = ease(t, 0.3, 2.6);
  let mood = "calm";
  if (t >= 6.0 && t < 14.0) mood = "happy";
  if (t >= 14.0) mood = "proud";

  man(g, {
    id: "person",
    x: P.x,
    y: P.y,
    h: P.h,
    turn: P.turn,
    shirt: S.col.shirt,
    hair: S.col.hair,
    skin: S.col.skin,
    style: "long",
    face: { mood },
    do: [leanBy(lean, 6), push(hk, t)]
  });
}
