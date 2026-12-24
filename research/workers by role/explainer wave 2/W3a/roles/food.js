// Food and thermostat parts only. Other workers draw the rest of the scene.
function draw(g, t) {
  // Local copy so this file does not depend on the shared sheet's scope.
  const ramp = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));

  const f = S.geo.food;
  const th = S.geo.thermostat;

  // The warm bowl of soup inside the fridge. Steam rises while it gives its heat away (line 2).
  const steamK = ramp(t, line(2).s, line(2).e);
  const steamFade = 1 - ramp(t, line(2).e, line(2).e + 2);
  const steamAlpha = Math.max(0, steamK * steamFade);

  g.at({ id: "food" }, g => {
    // Bowl body: bottom half of a wide round bowl with a flat rim.
    const bowl = [];
    for (let i = 0; i <= 16; i++) {
      const a = (i / 16) * Math.PI;
      bowl.push([f.x - 150 * Math.cos(a), f.y + 10 + 70 * Math.sin(a)]);
    }
    g.shape([[f.x - 150, f.y - 40], ...bowl, [f.x + 150, f.y - 40]], {
      fill: ["#f4f6f8", "#d9dee3"],
      soft: true
    });

    // Soup surface, warm orange.
    g.oval(f.x, f.y - 40, 280, 44, { fill: [light(S.col.food), S.col.food] });

    // Soup chunks so the warm food reads clearly.
    g.circle(f.x - 60, f.y - 42, 14, { fill: "#c96b2c" });
    g.circle(f.x + 40, f.y - 38, 11, { fill: "#c96b2c" });
    g.circle(f.x + 5, f.y - 46, 9, { fill: "#f3c27a" });

    // Steam: wavy lines rising from the soup, orange-red for warmth.
    if (steamAlpha > 0) {
      const col = `rgba(232,80,46,${steamAlpha.toFixed(3)})`;
      for (let i = -1; i <= 1; i++) {
        const x0 = f.x + i * 70;
        const wob = wave(t, 1.2, 14);
        g.line(
          [
            [x0, f.y - 70],
            [x0 + wob, f.y - 110],
            [x0 - wob, f.y - 150]
          ],
          { w: 10, color: col, soft: true }
        );
      }
    }
  });

  // Thermostat on the inside wall, enlarged so it reads clearly.
  // Its dial turns cold-to-warm; the light shows the compressor state.
  const on = S.on(t);
  const lightCol = on ? S.col.hot : S.col.cold;

  // Dial turns from cold to warm as the thermostat acts:
  // line 13 (stops the compressor) turns it toward cold, line 14 (starts it) turns it back to warm.
  const turnToCold = ramp(t, line(13).s, line(13).e);
  const turnToWarm = ramp(t, line(14).s, line(14).e);
  const needle = -50 + 100 * on + (-100 * turnToCold + 100 * turnToWarm) * 0; // base state from on
  const dialTurn = (-50 + 100 * turnToWarm - 100 * turnToCold) * (1 - on) + (50 - 100 * turnToCold + 100 * turnToWarm) * on;

  // Glow pulse while the thermostat acts (lines 13 and 14).
  const actK = Math.max(turnToCold, turnToWarm);

  // Whole thermostat nudges and tilts while it acts, so the change is seen.
  const pressK = Math.sin(Math.PI * actK);
  const tiltDeg = 6 * pressK * (turnToWarm > 0 && turnToCold === 0 ? 1 : -1);

  g.at({ x: th.x, y: th.y - 14 * pressK, s: 1.5, r: tiltDeg, id: "thermostat" }, g => {
    if (actK > 0) {
      g.glow(0, 0, 110, `rgba(58,143,216,${(0.35 * actK).toFixed(3)})`);
    }

    g.rect(0, 0, th.w, th.h, { fill: ["#ffffff", "#e6eaee"], round: 14 });
    g.circle(0, -20, 42, { fill: "#fafafa", line: 6, color: S.col.text });

    // Needle on the dial, turning with the thermostat action.
    const rad = (dialTurn - 90) * Math.PI / 180;
    g.line(
      [
        [0, -20],
        [Math.cos(rad) * 34, -20 + Math.sin(rad) * 34]
      ],
      { w: 8, color: S.col.black }
    );

    // Status light: blue while cooling, orange-red while the compressor runs.
    g.circle(0, 58, 14, { fill: lightCol });
  });
}
