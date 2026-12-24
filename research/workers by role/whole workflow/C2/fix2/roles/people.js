// people file: Mia and the queue. Only the people zone is drawn here.

function draw(g, t) {
  const L = (n) => line(n);
  const mood = (t < L(5).s) ? "calm"
    : (t < L(6).s) ? "calm"
    : (t < L(10).s) ? "worried"
    : (t < L(11).s) ? "scared"
    : (t < L(13).s) ? "calm"
    : "happy";

  // Mia: visible from second 0 to the end, stands at the door at the start
  g.at({ id: "mia" }, g => {
    const go = path(t, S.mia.x, [0, 0], [at("fears"), S.mia.x]);
    man(g, {
      id: "mia",
      x: S.mia.x,
      y: S.mia.y,
      h: S.mia.h,
      shirt: S.col.mia,
      hair: "#3a2a1f",
      skin: "#f2c9a0",
      style: "long",
      face: { mood: mood, talk: talking(t, L(1).s, L(13).e) },
      do: [
        point(land(t, "savings", "ease", .6), [S.door.x, 1200]),
        think(land(t, "fears"), t)
      ]
    });
  });

  // Ev 02: Mia at the door with her savings book
  g.at({ id: "ev_02" }, g => {
    if (t < S.ev("ev_02") - .25) return;
    g.rect(640, 1250, 60, 40, { fill: S.col.paper, round: 4 });
  });

  // Ev 05: only two people wait at the counter
  g.at({ id: "ev_05" }, g => {
    if (t < S.ev("ev_05") - .25) return;
    man(g, { id: "q1", x: 560, y: S.ground, h: 160, shirt: S.col.people, hair: "#222", skin: "#e0b48a", style: "short", face: { mood: "calm" }, do: [] });
    man(g, { id: "q2", x: 640, y: S.ground, h: 160, shirt: S.col.people, hair: "#555", skin: "#d9a777", style: "short", face: { mood: "calm" }, do: [] });
  });

  // Ev 08: Mia's face tightens on the rumour
  g.at({ id: "ev_08" }, g => {
    if (t < S.ev("ev_08") - .25) return;
    g.face(S.mia.x, S.mia.y - 600, 90, { mood: "worried" });
  });

  // Ev 09: first people rush through the door with bags, the queue of several grows from the two at the counter
  g.at({ id: "ev_09" }, g => {
    if (t < S.ev("ev_09") - .25) return;
    const k = ease(t, S.ev("ev_09"), S.ev("ev_09") + .8);
    man(g, { id: "f1", x: mix(980, 600, k), y: S.ground, h: 170, shirt: S.col.people, hair: "#333", skin: "#c99a70", style: "short", face: { mood: "scared" }, do: [] });
    man(g, { id: "f2", x: mix(1010, 680, k), y: S.ground, h: 170, shirt: S.col.people, hair: "#111", skin: "#e8bd95", style: "short", face: { mood: "scared" }, do: [] });
    man(g, { id: "f3", x: mix(1040, 760, k), y: S.ground, h: 170, shirt: S.col.people, hair: "#444", skin: "#b98a62", style: "short", face: { mood: "scared" }, do: [] });
  });

  // Ev 11: long queue forms outside the bank, filling the street in front of the bank
  g.at({ id: "ev_11" }, g => {
    if (t < S.ev("ev_11") - .25) return;
    const k = ease(t, S.ev("ev_11"), S.ev("ev_11") + 1.2);
    for (let i = 0; i < 7; i++) {
      const x = mix(1010, 540 + i * 80, k);
      man(g, { id: "qq" + i, x: x, y: S.ground, h: 170, shirt: S.col.people, hair: ["#222", "#555", "#333"][i % 3], skin: "#d9a777", style: "short", face: { mood: "worried" }, do: [] });
    }
  });

  // Ev 16: Mia relaxes, calm by the door
  g.at({ id: "ev_16" }, g => {
    if (t < S.ev("ev_16") - .25) return;
    g.face(S.mia.x, S.mia.y - 600, 90, { mood: "calm" });
  });

  // Ev 18/19: Mia holds her money, crowd thins, calm people stay near the bank
  g.at({ id: "ev_18" }, g => {
    if (t < S.ev("ev_18") - .25) return;
    const k = ease(t, S.ev("ev_18"), S.ev("ev_18") + 1);
    for (let i = 0; i < 4; i++) {
      man(g, { id: "calm" + i, x: mix(860 + i * 70, 620 + i * 90, k), y: S.ground, h: 170, shirt: S.col.people, hair: "#444", skin: "#e0b48a", style: "short", face: { mood: "calm" }, do: [] });
    }
  });

  g.at({ id: "ev_19" }, g => {
    if (t < S.ev("ev_19") - .25) return;
    g.face(S.mia.x, S.mia.y - 600, 90, { mood: "calm" });
  });
}
