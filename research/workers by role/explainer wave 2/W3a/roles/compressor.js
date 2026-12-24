function draw(g, t) {
  // local helpers (the shared sheet's ramp/active are not visible in this file)
  const rampK = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
  const activeK = (t, a, b) => Math.max(0, Math.min(t, b) - a);

  const hot = S.hotK(t);

  // how fast the machine runs: full speed while on, easing down over line 13, up again at line 14
  let run = 0;
  if (t >= line(3).s && t < line(13).e) run = 1 - rampK(t, line(13).s, line(13).e);
  if (t >= line(14).s) run = rampK(t, line(14).s, line(14).s + 0.6);

  // turning angle: keeps counting while running, slows to a stop in line 13, stays still while off
  const a13 = line(13).s, b13 = line(13).e;
  const k13 = rampK(t, a13, b13);
  const turnedIn13 = (b13 - a13) * (k13 - (k13 * k13) / 2);
  const turned = 240 * (activeK(t, line(3).s, a13) + turnedIn13 + activeK(t, line(14).s, Infinity));

  const shake = Math.sin(t * 90) * 2.5 * run;
  const piston = Math.sin(t * 90) * 30 * run;
  const lampColor = run > 0.5 ? S.col.hot : S.col.cold;

  g.at({ x: 540, y: 1200, id: "compressor" }, g => {
    // shadow on the ground
    g.shape([[-200, 120], [200, 120], [215, 142], [-215, 142]], { fill: "rgba(0,0,0,.22)", line: 0 });

    // housing: cold grey, warming to orange-red while the gas is hot
    const body = tint("#5d6670", S.col.hot, hot * 0.35);
    g.rect(shake, 0, 380, 220, { fill: [light(body), dark(body)], round: 30 });

    // status lamp: orange-red while running, blue when stopped
    g.circle(150 + shake, -80, 20, { fill: lampColor });

    // cooling fins
    for (let i = 0; i < 6; i++) {
      const x = -150 + i * 60 + shake;
      g.line([[x, -90], [x, 90]], { w: 6, color: dark(body) });
    }

    // the crank gear: turns while running, slows and stops in line 13
    gear(g, { x: -80 + shake, y: 0, r: 70, turn: turned });

    // piston rod moving up and down while running, resting when stopped
    g.rect(80 + shake, piston, 90, 40, { fill: "#b8c0c8", round: 8 });
    g.rect(80 + shake, 0, 110, 170, { fill: null, line: 4, color: dark(body), round: 10 });

    // ports where the pipes meet the box
    g.circle(160, -110, 16, { fill: S.col.pipe });
    g.circle(190, -20, 16, { fill: tint(S.col.pipe, S.col.hot, hot) });
  });
}

function drawTop(g, t) {
  g.label("motor", [540, 1200], [-170, -170], { at: at("6:compressor") });
}
