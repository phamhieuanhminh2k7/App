const PEOPLE_Y = 1330;
const FRONT = [560, 670, 780, 890];
const BACK = [440, 540, 640, 740, 840, 940];

function person(g, id, x, mood) {
  alive(g, {
    id, x, y: PEOPLE_Y, w: 170, h: 215, legs: 80,
    limb: S.col.people, faceAt: [0, 34],
    face: { mood }
  }, g2 => g2.drop(0, 0, 86));
}

function bagAt(g, cx, cy, full) {
  const C = S.col;
  g.shape([[cx - 55, cy - 100], [cx + 55, cy - 100], [cx + 70, cy + 125], [cx - 70, cy + 125]], {
    fill: full ? C.money : C.paper, soft: true
  });
  if (!full) g.oval(cx, cy - 100, 110, 26, { fill: C.ink });
}

function draw(g, t) {
  const C = S.col;

  // ---- Others: drawn first, so they stand further back than Mia ----
  g.at({ id: "people" }, g => {

    // ev_09: rumour whisper between two people, faces turn worried
    g.at({ id: "ev_09" }, g2 => {
      if (t < S.ev("ev_09") - 0.25 || t >= S.ev("ev_11") - 0.25) return;
      const k = ease(t, S.ev("ev_09") - 0.25, S.ev("ev_09") + 0.6);
      person(g2, "r_a", mix(540, 560, k), "worried");
      person(g2, "r_b", mix(780, 760, k), "worried");
      g2.bubble(660, 1180, 220, 110, [660, 1240], ease(t, S.ev("ev_09"), S.ev("ev_09") + 0.4), g3 => {
        g3.text("?", 660, 1180, { size: 60, color: C.ink });
      }, { think: false });
    });

    // ev_10: first walks off with a full money bag, last holds an empty bag
    g.at({ id: "ev_10" }, g2 => {
      if (t < S.ev("ev_10") - 0.25 || t >= S.ev("ev_11") - 0.25) return;
      const walk = ease(t, S.ev("ev_10"), S.ev("ev_10") + 1.5);
      const fx = mix(420, 260, walk);
      bagAt(g2, fx - 110, 1205, true);
      person(g2, "first", fx, "happy");
      bagAt(g2, 975, 1205, false);
      person(g2, "last", 840, "sad");
    });

    // ev_12: more people with phones join, filling the back row
    g.at({ id: "ev_12" }, g2 => {
      if (t < S.ev("ev_12") - 0.25 || t >= S.ev("ev_21") - 0.25) return;
      for (let i = 0; i < 6; i++) {
        const a = S.ev("ev_12") + i * 0.1;
        const k = ease(t, a - 0.25, a + 0.4);
        person(g2, "j" + i, mix(BACK[i] - 130, BACK[i], k), "worried");
      }
    });

    // ev_11: others rush after Mia, forming the front queue to the right
    g.at({ id: "ev_11" }, g2 => {
      if (t < S.ev("ev_11") - 0.25 || t >= S.ev("ev_21") - 0.25) return;
      const k = ease(t, S.ev("ev_11") - 0.25, S.ev("ev_11") + 0.6);
      for (let i = 0; i < 4; i++) {
        person(g2, "q" + i, mix(250 + i * 30, FRONT[i], k), "worried");
      }
    });

    // ev_21: the others calmly walk away to the right
    g.at({ id: "ev_21" }, g2 => {
      if (t < S.ev("ev_21") - 0.25) return;
      const k = ease(t, S.ev("ev_21") - 0.25, S.ev("ev_21") + 1.2);
      FRONT.forEach(p => person(g2, "wf" + p, mix(p, Math.min(p + 60, 955), k), "calm"));
      BACK.forEach(p => person(g2, "wb" + p, mix(p, Math.min(p + 60, 955), k), "calm"));
    });
  });

  // ---- Mia: visible through the whole video, drawn nearest ----
  g.at({ id: "mia" }, g => {
    const worried = during(t, S.ev("ev_09") - 0.25, S.ev("ev_12") + 0.5);
    const happy = t > S.ev("ev_21") - 0.25;
    const mood = worried ? "worried" : (happy ? "happy" : "calm");
    const run = ease(t, S.ev("ev_11"), S.ev("ev_11") + 0.6);
    const back = ease(t, S.ev("ev_21") - 0.25, S.ev("ev_21") + 0.6);
    const x = mix(mix(S.mia.x, 420, run), S.mia.x, back);
    alive(g, {
      id: "mia_body",
      x, y: S.mia.y, w: 170, h: S.mia.h, legs: 100,
      limb: C.mia, shirt: C.mia,
      faceAt: [0, 34],
      do: [
        shiver(worried ? 1 : 0, t),
        cheer(back, t)
      ],
      face: { mood }
    }, g2 => g2.drop(0, 0, 86));
  });
}
