const shirt = i => tint(S.col.people, "#ffffff", (i % 3) * .2);

function citizen(g, id, x, mood, col, gest) {
  man(g, {
    id, x, y: S.ground, h: 210, shirt: col, hair: "#4a3b2a", skin: "#e0b08a",
    style: "short", turn: .3, face: { mood }, do: gest || []
  });
}

function draw(g, t) {
  // Mia: always visible, from home to the front of the queue, then calmly away
  const go = path(t, 240, [0, 900], [S.ev("ev_09") + .6, 500], [S.ev("ev_19"), 500], [TIMES.length, 1000]);
  const miaMood = t < S.ev("ev_06") ? "calm" : t < S.ev("ev_09") ? "worried" : t < S.ev("ev_19") ? "scared" : "calm";

  g.at({ id: "mia" }, g => {
    man(g, {
      id: "mia", go, y: S.ground, h: 240, shirt: S.col.mia, hair: "#3a2416",
      skin: "#f2c9a0", style: "long", face: { mood: miaMood },
      do: [think(during(t, S.ev("ev_06"), S.ev("ev_07")), t)]
    });
  });

  // ev_04: a few stand at the door, most walk past
  g.at({ id: "ev_04" }, g => {
    const a = S.ev("ev_04") - .25;
    if (t < a) return;
    for (let i = 0; i < 4; i++) {
      const x = 1040 - ((t * 90 + i * 200) % 600);
      citizen(g, "walk" + i, x, "calm", shirt(i), null);
    }
    if (t < S.ev("ev_07") - .25) {
      citizen(g, "door0", 560, "calm", shirt(0), null);
      citizen(g, "door1", 620, "calm", shirt(1), null);
    }
  });

  // ev_07: the first two in line get their money, the rest wait worried
  g.at({ id: "ev_07" }, g => {
    const a = S.ev("ev_07") - .25;
    if (t < a || t >= S.ev("ev_19") - .25) return;
    const k = ease(t, a, a + .6);
    citizen(g, "got0", 560, "happy", shirt(0), [cheer(k, t)]);
    citizen(g, "got1", 620, "happy", shirt(1), [cheer(k, t)]);
    [680, 740, 800].forEach((x, i) => {
      citizen(g, "wait" + i, x, "worried", shirt(i + 2), null);
    });
  });

  // ev_09: Mia hurries toward the front of a growing queue
  g.at({ id: "ev_09" }, g => {
    const a = S.ev("ev_09") - .25;
    if (t < a || t >= S.ev("ev_19") - .25) return;
    [740, 800, 860].forEach((x, i) => {
      citizen(g, "hurry" + i, x, "worried", shirt(i + 1), null);
    });
  });

  // ev_11: more people see the banner and step into the queue
  g.at({ id: "ev_11" }, g => {
    const a = S.ev("ev_11") - .25;
    if (t < a || t >= S.ev("ev_19") - .25) return;
    [860, 920, 980].forEach((x, i) => {
      const xx = mix(1060, x, ease(t, a, a + 1.1));
      citizen(g, "join" + i, xx, "worried", shirt(i + 1), null);
    });
  });

  // ev_19: the crowd calms down
  g.at({ id: "ev_19" }, g => {
    const a = S.ev("ev_19") - .25;
    if (t < a) return;
    const k = ease(t, a, a + 1);
    [560, 620, 680, 740, 800, 860, 920, 980].forEach((x, i) => {
      citizen(g, "calm" + i, x, "calm", shirt(i), [shrug(k)]);
    });
  });

  // The queue group itself, drawn from the start of the video
  g.at({ id: "people" }, g => {
    if (t < S.ev("ev_04") - .25) return;
    citizen(g, "anchor", 1000, "calm", shirt(0), null);
  });
}
