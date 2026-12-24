function draw(g, t) {
  const reach = ease(t, 2.6, 3.2) - ease(t, 5.8, 6.4);
  const mood = t < 6.4 ? "calm" : t < 17.2 ? "happy" : "proud";
  const pushing = t >= 2.6 && t < 6.4;

  g.at({ id: "person" }, g => {
    man(g, {
      x: 820,
      y: 1340,
      h: 900,
      shirt: S.col.shirt,
      hair: "#3b2a20",
      skin: "#f1c9a5",
      style: "long",
      face: { mood: mood, blink: !pushing },
      do: [
        t < 6.4 ? leanBy(reach, -14) : cheer(ease(t, 17.2, 18.0), t),
        t < 6.4 ? point(reach, [800, 440]) : cheer(ease(t, 17.2, 18.0), t)
      ]
    });
  });
}
