function draw(g, t) {
  const fadeIn = (ev) => ease(t, S.ev(ev) - 0.25, S.ev(ev));
  const fadeOut = 1 - ease(t, S.ev("ev_21") - 0.5, S.ev("ev_21"));

  const miaPath = path(t, 720,
    [line(1).s, 200],
    [S.ev("ev_03"), 520],
    [S.ev("ev_12"), 1010],
    [S.ev("ev_21") - 0.25, 1010],
    [S.ev("ev_21"), 760, 0.3]);

  const miaMood = t < line(2).s ? "calm"
    : t < line(6).s ? "happy"
    : t < line(7).s ? "worried"
    : t < line(9).s ? "scared"
    : t < line(13).s ? "worried"
    : "calm";

  g.at({ id: "mia" }, g => {
    man(g, {
      id: "mia",
      go: miaPath,
      y: 1330,
      h: 330,
      shirt: "#e2553d",
      hair: "#3a2a20",
      skin: "#f1c9a5",
      style: "long",
      face: { mood: miaMood }
    });
  });

  g.at({ id: "people" }, g => {

    // Line 2: teller takes Mia's coins at the counter
    g.at({ id: "ev_03", a: fadeIn("ev_03") }, g => {
      man(g, {
        id: "teller",
        x: 380,
        y: 1300,
        h: 280,
        shirt: S.col.bankDark,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        do: [point(ease(t, S.ev("ev_03") - 0.25, S.ev("ev_03") + 0.25), [520, 1250])],
        face: { mood: "calm" }
      });
    });

    // Line 4: a few people at the counter asking for cash
    g.at({ id: "ev_08", a: fadeIn("ev_08") * fadeOut }, g => {
      man(g, {
        id: "c0",
        x: 620,
        y: 1300,
        h: 270,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        face: { mood: "calm" }
      });
      man(g, {
        id: "c1",
        x: 720,
        y: 1300,
        h: 280,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        face: { mood: "calm" }
      });
    });

    // Line 7: the queue grows on the left side of the bank
    g.at({ id: "ev_12", a: fadeIn("ev_12") * fadeOut }, g => {
      man(g, {
        id: "q2",
        x: 820,
        y: 1300,
        h: 260,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        face: { mood: "worried" }
      });
      man(g, {
        id: "q3",
        x: 920,
        y: 1300,
        h: 290,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        face: { mood: "worried" }
      });
    });

    // Line 8: front receives coins, back gets empty hands
    g.at({ id: "ev_13", a: fadeIn("ev_13") * fadeOut }, g => {
      const k13 = ease(t, S.ev("ev_13") - 0.25, S.ev("ev_13") + 0.5);
      man(g, {
        id: "front",
        x: 620,
        y: 1300,
        h: 270,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        do: [cheer(k13, t)],
        face: { mood: "happy" }
      });
      man(g, {
        id: "back1",
        x: 720,
        y: 1300,
        h: 280,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        do: [shrug(k13)],
        face: { mood: "sad" }
      });
      man(g, {
        id: "back2",
        x: 820,
        y: 1300,
        h: 260,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        do: [shrug(k13)],
        face: { mood: "sad" }
      });
      man(g, {
        id: "back3",
        x: 920,
        y: 1300,
        h: 290,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        do: [shrug(k13)],
        face: { mood: "sad" }
      });
    });

    // Line 9: the whole crowd rushes toward the counter
    g.at({ id: "ev_14", a: fadeIn("ev_14") * fadeOut }, g => {
      const k = ease(t, S.ev("ev_14"), line(9).e);
      for (let i = 0; i < 4; i++) {
        const x = 620 + i * 100 - k * 80;
        man(g, {
          id: "rush" + i,
          x: x,
          y: 1300,
          h: 280,
          shirt: S.col.people,
          hair: "#2a2a2a",
          skin: "#e8b990",
          style: "short",
          do: [push(k, t)],
          face: { mood: "scared" }
        });
      }
    });

    // Line 13: Mia sits calmly at home, the queue has gone
    g.at({ id: "ev_21", a: fadeIn("ev_21") }, g => {
      man(g, {
        id: "home",
        x: 760,
        y: 1330,
        h: 330,
        shirt: "#e2553d",
        hair: "#3a2a20",
        skin: "#f1c9a5",
        style: "long",
        do: [sitPose(ease(t, S.ev("ev_21") - 0.25, S.ev("ev_21")))],
        face: { mood: "calm" }
      });
    });

  });
}
