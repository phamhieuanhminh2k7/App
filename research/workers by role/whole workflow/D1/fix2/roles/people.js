function draw(g, t) {
  const live = id => t >= S.ev(id) - .25;
  const runK = ease(t, S.ev("ev_12"), S.ev("ev_12") + .6);
  const runX = S.mia.x - 20 * runK;
  const leaveK = ease(t, S.ev("ev_18"), S.ev("ev_18") + .9);
  const backK = ease(t, S.ev("ev_21"), S.ev("ev_21") + .8);
  const moodAt = t < S.ev("ev_05") ? "calm" : t < S.ev("ev_10") ? "worried" : "scared";

  // Mia at her home spot, the whole video until she leaves the counter (ev_18)
  if (t < S.ev("ev_18") - .25) {
    man(g, {
      id: "mia",
      x: runX,
      y: S.mia.y,
      h: S.mia.h,
      shirt: S.col.mia,
      hair: "#3a2a20",
      skin: "#f2c9a0",
      style: "long",
      face: { mood: moodAt, talk: talking(t, line(2).s, line(2).e) },
      do: [point(ease(t, S.ev("ev_02"), S.ev("ev_02") + .6), [S.door.x, 900])]
    });
  }

  // Group "people": a calm watcher at the far end, always there
  g.at({ id: "people" }, g => {
    man(g, {
      id: "watcher",
      x: 1030,
      y: S.ground,
      h: 230,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "calm", talk: null },
      do: [wavePose(0, t)]
    });
  });

  // ev_02: Mia deposits a stack of coins
  g.at({ id: "ev_02" }, g => {
    if (!live("ev_02")) return;
    const x = mix(S.mia.x + 50, 580, ease(t, S.ev("ev_02"), S.ev("ev_02") + .8));
    for (let i = 0; i < 5; i++) {
      g.circle(x, 1000 - i * 18, 20, { fill: S.col.money, line: 0 });
    }
  });

  // ev_05: only a few people step up to the counter
  g.at({ id: "ev_05" }, g => {
    if (!live("ev_05")) return;
    const k = ease(t, S.ev("ev_05"), S.ev("ev_05") + .8);
    man(g, {
      id: "step0",
      x: mix(1000, 740, k),
      y: S.ground,
      h: 240,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "worried", talk: null },
      do: []
    });
    man(g, {
      id: "step1",
      x: mix(1040, 792, k),
      y: S.ground,
      h: 240,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "worried", talk: null },
      do: []
    });
  });

  // ev_06: the rest of the crowd stays seated, calm
  g.at({ id: "ev_06" }, g => {
    if (!live("ev_06")) return;
    man(g, {
      id: "seat0",
      x: 948,
      y: S.ground,
      h: 230,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "calm", talk: null },
      do: [sitPose(1)]
    });
  });

  // ev_10: the first people at the counter receive full stacks of coins
  g.at({ id: "ev_10" }, g => {
    if (!live("ev_10")) return;
    [740, 792].forEach(x => {
      for (let i = 0; i < 4; i++) {
        g.circle(x + 28, 1100 - i * 16, 18, { fill: S.col.money, line: 0 });
      }
    });
  });

  // ev_11: later people get empty hands
  g.at({ id: "ev_11" }, g => {
    if (!live("ev_11")) return;
    man(g, {
      id: "later0",
      x: 844,
      y: S.ground,
      h: 235,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "sad", talk: null },
      do: [shrug(1)]
    });
    man(g, {
      id: "later1",
      x: 896,
      y: S.ground,
      h: 235,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "sad", talk: null },
      do: [shrug(1)]
    });
  });

  // ev_12: everyone runs to the door, Mia among them
  g.at({ id: "ev_12" }, g => {
    if (!live("ev_12")) return;
    const k = ease(t, S.ev("ev_12"), S.ev("ev_12") + .8);
    man(g, {
      id: "run0",
      x: mix(1040, 555, k),
      y: S.ground,
      h: 230,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "scared", talk: null },
      do: [push(k, t)]
    });
    man(g, {
      id: "run1",
      x: mix(1000, 600, k),
      y: S.ground,
      h: 230,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "scared", talk: null },
      do: [push(k, t)]
    });
  });

  // ev_13: the line at the door grows longer
  g.at({ id: "ev_13" }, g => {
    if (!live("ev_13")) return;
    man(g, {
      id: "grow0",
      x: 1000,
      y: S.ground,
      h: 240,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "worried", talk: null },
      do: [wavePose(0, t)]
    });
  });

  // ev_18: Mia leaves the counter with empty hands
  g.at({ id: "ev_18" }, g => {
    if (!live("ev_18")) return;
    man(g, {
      id: "mia_leave",
      x: runX + 120 * leaveK - 120 * backK,
      y: S.ground,
      h: 270,
      shirt: S.col.mia,
      hair: "#3a2a20",
      skin: "#f2c9a0",
      style: "long",
      face: { mood: backK > .5 ? "calm" : "sad", talk: null },
      do: [shrug(leaveK * (1 - backK))]
    });
  });

  // ev_21: Mia calmly keeps her money, with no reason to run
  g.at({ id: "ev_21" }, g => {
    if (!live("ev_21")) return;
    g.tick(800, 900, 40, pop(t, S.ev("ev_21")));
  });
}

function drawTop(g, t) {
  const live = id => t >= S.ev(id) - .25;

  // ev_15: passers-by see the line and walk over to join
  g.at({ id: "ev_15" }, g => {
    if (!live("ev_15")) return;
    const k = ease(t, S.ev("ev_15"), S.ev("ev_15") + .8);
    man(g, {
      id: "passer",
      x: mix(1040, 1010, k),
      y: S.ground,
      h: 230,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "shocked", talk: null },
      do: [wavePose(k, t)]
    });
  });
}
