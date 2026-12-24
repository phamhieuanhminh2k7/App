// Compressor: the humming box at the bottom. Spins when on, glows hot when the gas is squeezed.
// From line 13 it visibly slows, dims and stops as the thermostat switches it off;
// from line 14 it visibly wakes up again and starts to spin.
function draw(g, t) {
  const c = S.geo.compressor;
  const on = S.on(t);
  const hot = S.hotK(t);

  const a = line(13).s;
  const b = line(13).e;
  const k13 = rr(t, a, b);
  const restart = rr(t, line(14).s, line(14).s + 0.6);

  // how much the machine is running: 1 = full, 0 = stopped
  let running;
  if (t < a) running = on ? 1 : 0;
  else if (t < b) running = 1 - k13;
  else running = on ? restart : 0;

  const shake = running > 0.01 ? wave(t, 0.08, 3) * running : 0;

  // fan angle: full speed before line 13, slows to a stop over line 13, spins again from line 14
  const D = b - a;
  const F = k => k - k * k * k + (k * k * k * k) / 2; // integral of the slowing speed
  let spin;
  if (t < a) spin = t * 720;
  else if (t < b) spin = 720 * (a + D * F(k13));
  else spin = 720 * (a + D * 0.5) + (on ? (t - line(14).s) * 720 * restart : 0);

  // body dims as it stops, lights back up as it restarts
  let dimK;
  if (t < a) dimK = on ? 0 : 1;
  else if (t < b) dimK = k13;
  else dimK = on ? 1 - restart : 1;

  g.at({ x: c.x, y: c.y, id: "compressor" }, g => {
    // feet on the floor of the machine
    g.rect(-150, 118, 40, 30, { fill: "#333", round: 6 });
    g.rect(150, 118, 40, 30, { fill: "#333", round: 6 });

    // pipe ports where the coolant enters and leaves
    g.circle(-200, 0, 26, { fill: "#4d5560" });
    g.circle(200, 0, 26, { fill: "#4d5560" });

    // hot glow while the gas is squeezed
    if (hot > 0.05) {
      g.glow(60, 0, 90 + 110 * hot, S.col.hot);
    }

    // main body, fades to dark as it stops, shakes while running
    const body = tint(S.col.compressor, dark(S.col.compressor), dimK);
    g.rect(shake, 0, 400, 200, {
      fill: [light(body), body],
      round: 30,
      shade: true,
    });

    // cylinder that holds the gas, tinted hot as the gas is squeezed
    const cyl = tint(S.col.compressor, S.col.hot, hot);
    g.circle(60 + shake, 0, 62, { fill: cyl, shade: true });

    // motor fan on the left, turning while running, slowing to a stop over line 13
    g.circle(-90 + shake, 0, 62, { fill: "#4d5560" });
    for (let i = 0; i < 3; i++) {
      const ang = ((spin + i * 120) * Math.PI) / 180;
      g.line(
        [
          [-90 + shake, 0],
          [-90 + shake + Math.cos(ang) * 50, Math.sin(ang) * 50],
        ],
        { w: 12, color: "#c9d1db" }
      );
    }
    g.circle(-90 + shake, 0, 10, { fill: "#c9d1db" });
  });

  // label, shown while the compressor works (line 6), kept inside the picture
  g.label("pump", [c.x, c.y], [0, -150], { at: line(6).s });
}
