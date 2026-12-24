function draw(g, t) {
  const reach = ease(t, 2.8, 3.6) - ease(t, 5.6, 6.4);
  const mood = t < 3 ? "calm" : "happy";
  g.at({ id: "person" }, g => {
    man(g, {
      id: "person",
      x: S.geo.person.x,
      y: 1330,
      h: 720,
      shirt: S.col.person,
      hair: "#3b2a1e",
      skin: "#f1c7a0",
      style: "long",
      face: { mood: mood },
      do: [point(reach, [S.geo.handle.end.x, S.geo.handle.end.y])]
    });
  });
}
