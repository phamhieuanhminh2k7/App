function draw(g, t) {
  const P = S.geo.person;
  // Start well inside the frame and walk to the handle side, keeping the whole body within x 40 to 1040.
  const x = mix(760, 860, ease(t, 0.3, 2.6));
  const mood = t < 6.0 ? "calm" : t < 14.3 ? "worried" : "happy";
  // Arm rises toward the handle (940, 540) during line 2, then lets go.
  const reach = Math.max(0, Math.min(1, ease(t, 2.6, 3.4) - ease(t, 5.2, 5.9)));
  g.at({ id: "person" }, g => {
    man(g, {
      x: x,
      y: 1320,
      h: 720,
      shirt: S.col.person.shirt,
      skin: S.col.person.skin,
      hair: S.col.person.hair,
      style: "long",
      turn: -1,
      face: { mood: mood },
      do: [t < 6.0 ? point(reach, [940, 540]) : startle(t, 6.0)]
    });
  });
}
