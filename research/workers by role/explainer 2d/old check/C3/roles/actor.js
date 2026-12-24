function draw(g, t) {
  const px = mix(860, 750, ease(t, 0.3, 2.6));
  const pushK = ease(t, 2.8, 3.4) - ease(t, 4.8, 5.6);
  const mood = t < 6 ? "calm" : t < 14 ? "worried" : "happy";
  g.at({ id: "person" }, g => {
    man(g, {
      x: px,
      y: 1330,
      h: 800,
      turn: -1,
      shirt: "#5aa469",
      hair: "#4a2f23",
      skin: "#f1c27d",
      style: "long",
      face: { mood: mood },
      do: [push(pushK, t)]
    });
  });
}
