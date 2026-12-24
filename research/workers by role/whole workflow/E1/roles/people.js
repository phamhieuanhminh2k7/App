function draw(g, t) {
  const C = S.col;

  // ---- Mia: visible through the whole video ----
  g.at({ id: "mia" }, g => {
    const worried = during(t, S.ev("ev_09") - 0.25, S.ev("ev_12") + 0.5);
    const mood = worried ? "worried" : (t > S.ev("ev_21") - 0.25 ? "happy" : "calm");
    const hurry = ease(t, S.ev("ev_11"), S.ev("ev_11") + 0.6);
    const x = mix(S.mia.x, 520, hurry);
    const y = S.mia.y;
    const wait = t >= S.ev("ev_21") - 0.25 ? ease(t, S.ev("ev_21") - 0.25, S.ev("ev_21") + 0.6) : 0;
    const finalX = mix(x, S.mia.x, wait);
    alive(g, {
      id: "mia_body",
      x: finalX, y, w: 170, h: 215, legs: 80,
      limb: C.mia, shirt: C.mia,
      faceAt: [0, 34],
      do: [
        shiver(worried ? 1 : 0, t),
        cheer(wait, t)
      ],
      face: { mood }
    }, g2 => g2.drop(0, 0, 86));
  });

  // ---- Others: queue, street, houses (people zone only) ----
  g.at({ id: "people" }, g => {
    // ev_07: few people at the door, calm
    g.at({ id: "ev_07" }, g2 => {
      const k = ease(t, S.ev("ev_07") - 0.25, S.ev("ev_07") + 0.5);
      alive(g2, { id: "p_a", x: mix(580, 620, k), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "calm" } }, g3 => g3.drop(0, 0, 86));
      alive(g2, { id: "p_b", x: mix(680, 720, k), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "calm" } }, g3 => g3.drop(0, 0, 86));
    });

    // ev_09: rumour, faces turn worried
    g.at({ id: "ev_09" }, g2 => {
      const k = ease(t, S.ev("ev_09") - 0.25, S.ev("ev_09") + 0.6);
      alive(g2, { id: "r_a", x: mix(540, 560, k), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "worried" } }, g3 => g3.drop(0, 0, 86));
      alive(g2, { id: "r_b", x: mix(780, 760, k), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "worried" } }, g3 => g3.drop(0, 0, 86));
      g2.bubble(660, 1180, 220, 110, [660, 1240], ease(t, S.ev("ev_09"), S.ev("ev_09") + 0.4), g3 => {}, { think: false });
    });

    // ev_10: first walks off with full bag, last has empty bag
    g.at({ id: "ev_10" }, g2 => {
      const walk = ease(t, S.ev("ev_10"), S.ev("ev_10") + 1.5);
      alive(g2, { id: "first", x: mix(420, 340, walk), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], hold: g3 => {}, face: { mood: "happy" } }, g3 => g3.drop(0, 0, 86));
      alive(g2, { id: "last", x: 930, y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "sad" } }, g3 => g3.drop(0, 0, 86));
    });

    // ev_11: others rush after Mia, forming a queue to the right
    g.at({ id: "ev_11" }, g2 => {
      const k = ease(t, S.ev("ev_11") - 0.25, S.ev("ev_11") + 0.6);
      for (let i = 0; i < 4; i++) {
        const x = mix(300 + i * 40, 560 + i * 110, k);
        alive(g2, { id: "q" + i, x, y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "worried" } }, g3 => g3.drop(0, 0, 86));
      }
    });

    // ev_12: queue spreads as more join with phones
    g.at({ id: "ev_12" }, g2 => {
      for (let i = 0; i < 6; i++) {
        const a = S.ev("ev_12") + i * 0.1;
        const kk = ease(t, a - 0.25, a + 0.4);
        const x = mix(300 + i * 130 - 80, 300 + i * 130, kk);
        alive(g2, { id: "j" + i, x, y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "worried" } }, g3 => g3.drop(0, 0, 86));
      }
    });

    // ev_21: others calmly walk away (kept inside the street, right edge under 1040)
    g.at({ id: "ev_21" }, g2 => {
      const k = ease(t, S.ev("ev_21"), S.ev("ev_21") + 1.2);
      alive(g2, { id: "c_a", x: mix(640, 880, k), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "calm" } }, g3 => g3.drop(0, 0, 86));
      alive(g2, { id: "c_b", x: mix(700, 940, k), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "calm" } }, g3 => g3.drop(0, 0, 86));
    });
  });
}
