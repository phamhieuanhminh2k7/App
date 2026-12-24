function draw(g, t) {
  const SK = "#e8c39e", HR = "#3a2e26";
  const P = (gg, id, x, y, h, o) => man(gg, Object.assign({ id, x, y, h, shirt: S.col.people, hair: HR, skin: SK, style: "short", face: { mood: "calm" } }, o || {}));
  const ev = (gg, id, fn) => {
    const a = S.ev(id) - .25;
    if (t < a) return;
    gg.at({ id }, g2 => fn(g2));
  };

  const a2 = S.ev("ev_02"), a10 = S.ev("ev_10"), a15 = S.ev("ev_15"), a22 = S.ev("ev_22");
  const mx = mix(mix(S.mia.x, 600, ease(t, a10, a10 + 1)), 500, ease(t, a15, a15 + 1.2));
  const my = mix(S.mia.y, 1325, ease(t, a15, a15 + 1.2));
  const mood = t < line(7).s ? "calm" : t < line(9).s ? "worried" : t < line(14).s ? "scared" : "calm";
  const pointK = ease(t, a2 - .4, a2 + .2);
  const shaking = during(t, line(7).s, line(9).s);
  const dis = ease(t, a22, a22 + 1.5);
  const walk = mix(740, 420, ease(t, S.ev("ev_12"), S.ev("ev_12") + 1.6));

  // Mia, visible from second 0 and walking through the whole video
  g.at({ id: "mia" }, g2 => {
    man(g2, {
      id: "mia", x: mx, y: my, h: S.mia.h, shirt: S.col.mia, hair: HR, skin: SK, style: "long",
      face: { mood },
      do: [point(pointK, [S.door.x, S.door.y]), shiver(shaking, t)]
    });
  });

  // All other people, the queue and Mia's events
  g.at({ id: "people" }, gp => {
    // ev_02: Mia holds a purse of 100 coins until she walks off to the queue
    ev(gp, "ev_02", g2 => {
      g2.at({ x: mx + 60, y: my - 120, a: 1 - ease(t, a10 - .4, a10 + .2) }, g3 => {
        g3.oval(0, 0, 90, 50, { fill: S.col.mia });
        g3.oval(0, -18, 70, 20, { fill: "#f4d35e" });
      });
    });

    // ev_05: a house owner appears, holding the loaned money
    ev(gp, "ev_05", g2 => {
      P(g2, "owner", 920, 1320, 260, { shirt: "#8a6d3b", face: { mood: "happy" } });
      g2.at({ x: 960, y: 1200 }, g3 => {
        g3.oval(0, 0, 110, 40, { fill: S.col.money });
        g3.oval(0, -14, 90, 18, { fill: "#f4d35e" });
      });
    });

    // ev_06: only two people at the counter
    ev(gp, "ev_06", g2 => {
      P(g2, "c1", 880, 1180, 245, { face: { mood: "calm" } });
      P(g2, "c2", 970, 1180, 245, { face: { mood: "calm" } });
    });

    // ev_10: Mia turns worried, a sweat drop appears, fades once she is calm
    ev(gp, "ev_10", g2 => {
      g2.at({ x: mx + 70, y: my - S.mia.h + 40, s: pop(t, a10), a: 1 - ease(t, a22 - .6, a22) }, g3 => {
        g3.circle(0, 0, 14, { fill: "#7fb8e6" });
      });
    });

    // ev_12: the first person in line is paid and walks away; the rest wait
    ev(gp, "ev_12", g2 => {
      g2.at({ a: 1 - dis }, g3 => {
        P(g3, "q1", walk, 1100, 250, { face: { mood: "happy" } });
        P(g3, "q2", 690, 1160, 250, { face: { mood: "worried" } });
        P(g3, "q3", 610, 1220, 250, { face: { mood: "worried" } });
        P(g3, "q4", 530, 1280, 250, { face: { mood: "scared" } });
      });
    });

    // ev_15: queue stretches further out; Mia joins at its end
    ev(gp, "ev_15", g2 => {
      g2.at({ a: 1 - dis }, g3 => {
        P(g3, "q5", 450, 1340, 250, { face: { mood: "worried" } });
      });
    });

    // ev_22: Mia stands calm at the door; a soft calm glow rises behind her
    ev(gp, "ev_22", g2 => {
      g2.at({ x: mx, y: my - S.mia.h / 2, a: ease(t, a22 - .5, a22 + .5) * .5 }, g3 => {
        g3.circle(0, 0, 130, { fill: "#FFFFFF", line: 0 });
      });
    });
  });
}
