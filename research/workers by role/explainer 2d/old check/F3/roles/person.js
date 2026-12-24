function draw(g, t) {
  const px = mix(900, 780, ease(t, 0.3, 2.6));
  const kp = ease(t, 2.8, 3.4) - ease(t, 4.8, 5.6);
  const mood = ["calm", "happy", ease(t, 5.6, 6.0)];

  g.at({ id: "person" }, g => {
    man(g, {
      x: px,
      y: 1230,
      h: 720,
      turn: -1,
      shirt: "#e8604c",
      skin: "#f1c9a5",
      hair: "#4a3323",
      style: "long",
      face: { mood: mood },
      do: [point(kp, [690, 395]), leanBy(kp, 20)]
    });

    // Reaching arm: carries the hand up to the handle so the figure's top reaches y 400 at 4s.
    if (kp > 0) {
      const sh = [px + 10, 700];
      const hand = [652, mix(700, 399, kp)[1] === undefined ? 399 : mix(700, 399, kp)];
      const hx = mix(sh[0], 652, kp);
      const hy = mix(sh[1], 399, kp);
      g.line([sh, [hx, hy]], { w: 40, color: "#f1c9a5", soft: true });
      g.circle(hx, hy, 30, { fill: "#f1c9a5" });
    }
  });
}
