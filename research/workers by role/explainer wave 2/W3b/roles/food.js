// Food: the warm bowl of soup inside the fridge, and the thermostat on the inside right wall.

function draw(g, t) {
  // The bowl of soup, bottom left inside the cabinet
  g.at({ id: "food", x: S.geo.food.x, y: S.geo.food.y }, g => {
    // bowl body
    g.oval(0, 30, 300, 120, { fill: S.col.food });
    // soup surface
    g.oval(0, 0, 260, 50, { fill: light(S.col.food) });
    // steam rises more while heat leaves the food (lines 2-5)
    const a = 0.4 + 0.6 * S.heatIn(t);
    for (let i = -1; i <= 1; i++) {
      const x = i * 60;
      const wob = Math.sin(t * 4 + i) * 10;
      g.line(
        [[x, -30], [x + wob, -70], [x - wob, -110]],
        { w: 8, color: tint("#ffffff", S.col.heat, 0.3), soft: true, a }
      );
    }
  });

  // The thermostat on the inside right wall
  // Its dial turns smoothly and its body gives a small click when it switches
  // (stops the compressor at line 13, starts it again at line 14).
  let k;
  if (t < line(13).s) k = S.on(t);
  else if (t < line(14).s) k = 1 - ease(t, line(13).s, line(13).s + 0.6);
  else k = ease(t, line(14).s, line(14).s + 0.6);

  const click = bump(t, line(13).s, 0.5) + bump(t, line(14).s, 0.5);
  const sc = 1 + 0.06 * click;

  g.at({ id: "thermostat", x: S.geo.thermostat.x, y: S.geo.thermostat.y, sx: sc, sy: sc }, g => {
    // body
    g.rect(0, 0, 90, 120, { fill: "#eef2f5", round: 14 });
    // dial
    g.circle(0, -20, 26, { fill: "#ffffff" });
    // needle turns smoothly: up when running, down when stopped
    const deg = mix(-120, 120, k);
    const rad = (deg * Math.PI) / 180 - Math.PI / 2;
    g.line(
      [[0, -20], [Math.cos(rad) * 20, -20 + Math.sin(rad) * 20]],
      { w: 6, color: S.col.label }
    );
    // indicator lamp: colour slides from hot (running) to cold (resting)
    g.circle(0, 42, 11, { fill: tint(S.col.cold, S.col.hot, k) });
  });
}
