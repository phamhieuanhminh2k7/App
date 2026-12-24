function person(g, o) {
  g.at({ x: o.x, y: o.y, s: o.s == null ? 1 : o.s, a: o.a == null ? 1 : o.a }, gg => {
    man(gg, {
      x: 0, y: 0, h: o.h,
      shirt: o.shirt || S.col.people,
      hair: "#2b2230", skin: "#e8b48a", style: "long",
      turn: o.turn == null ? 0.3 : o.turn,
      face: { mood: o.mood || "calm" },
      do: o.do || []
    });
  });
}

function miaX(t) {
  const a = S.ev("ev_12"), b = S.ev("ev_22");
  return S.mia.x + 340 * ease(t, a, a + 0.6) - 340 * ease(t, b, b + 0.8);
}

function miaMood(t) {
  if (t < S.ev("ev_09")) return "calm";
  if (t < S.ev("ev_12")) return "worried";
  if (t < S.ev("ev_22")) return "scared";
  return "happy";
}

function draw(g, t) {
  man(g, {
    id: "mia",
    x: miaX(t), y: S.mia.y, h: S.mia.h,
    shirt: S.col.mia, hair: "#3b2619", skin: "#f2c9a0", style: "long",
    turn: 0.3,
    face: { mood: miaMood(t) }
  });

  g.at({ id: "people" }, pg => {

    // ev_07: only a few people ask at once
    pg.at({ id: "ev_07" }, gg => {
      const a = S.ev("ev_07");
      person(gg, { x: mix(760, 440, ease(t, a, a + 1.4)), y: 1340, h: 250, mood: "calm" });
      person(gg, { x: mix(860, 500, ease(t, a + 0.2, a + 1.6)), y: 1300, h: 230, mood: "calm" });
    });

    // ev_09: bad rumour spreads, people turn worried
    pg.at({ id: "ev_09" }, gg => {
      const a = S.ev("ev_09");
      const k = ease(t, a, a + 0.5);
      person(gg, { x: 520, y: 1320, h: 250, mood: "worried" });
      person(gg, { x: 660, y: 1290, h: 235, mood: "worried" });
      person(gg, { x: 800, y: 1320, h: 250, mood: "worried" });
      gg.bubble(640, 1030, 300, 110, [640, 1070], k, b => bolt(b, [-40, -35], [40, 40]), { think: true });
    });

    // ev_10: the queue forms, the front one leaves happy
    pg.at({ id: "ev_10" }, gg => {
      const a = S.ev("ev_10");
      const xs = [430, 600, 760, 900, 1000];
      xs.forEach((x, i) => {
        const front = i === 0;
        person(gg, {
          x: front ? mix(x, x + 60, ease(t, a + 1.2, a + 2)) : x,
          y: 1340, h: 250,
          s: pop(t, a + i * 0.15),
          mood: front ? "happy" : "worried"
        });
      });
    });

    // ev_12: Mia hurries into the queue, others run in behind her
    pg.at({ id: "ev_12" }, gg => {
      const a = S.ev("ev_12");
      const k = ease(t, a, a + 0.4);
      const mxv = miaX(t);
      [1180, 1230, 1280].forEach((yy, i) => {
        gg.line([[mxv - 110, yy], [mxv - 250 - i * 20, yy]], { w: 10, color: S.col.ink, soft: true, draw: k });
      });
      [{ x0: 60, y: 1330, h: 240 }, { x0: 110, y: 1290, h: 225 }].forEach(r => {
        person(gg, {
          x: mix(r.x0, 720, ease(t, a + 0.2, a + 1.2)),
          y: r.y, h: r.h,
          mood: "scared",
          do: [leanBy(1, 12)]
        });
      });
    });

    // ev_13: newcomers point at the queue and join it, two rows
    pg.at({ id: "ev_13" }, gg => {
      const a = S.ev("ev_13");
      [640, 780, 920].forEach((x, i) => {
        person(gg, { x, y: 1275, h: 230, s: pop(t, a + i * 0.2), mood: "calm" });
      });
      person(gg, {
        x: 1000, y: 1275, h: 230,
        s: pop(t, a),
        mood: "calm",
        do: [point(ease(t, a, a + 0.5), [-300, -60])]
      });
    });

    // ev_22: the queue breaks up, people stroll away calm
    pg.at({ id: "ev_22" }, gg => {
      const a = S.ev("ev_22");
      [
        { x: 600, y: 1330, h: 250, to: 80 },
        { x: 760, y: 1290, h: 230, to: 1000 },
        { x: 900, y: 1330, h: 250, to: 1020 },
        { x: 640, y: 1275, h: 230, to: 300 }
      ].forEach(p => {
        person(gg, { x: mix(p.x, p.to, ease(t, a, a + 1.4)), y: p.y, h: p.h, mood: "calm" });
      });
    });

  });
}
