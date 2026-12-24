(() => {
  const G = S.geo, P = S.pts, C = S.col;
  S.art = S.art || {};
  const A = S.art;

  // ---------- helpers (drawings only) ----------
  const lerp = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
  const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);

  // ---------- BACKGROUND (no id) ----------
  A.bg = g => {
    g.fill(C.bg);
    g.rect(60, 670, 120, 1340, { fill: C.inside, line: 0 });       // wall on the left
    g.rect(540, 1630, 1080, 580, { fill: C.floor, line: 0 });      // floor from groundY 1340 down
  };

  // ---------- TANK (china walls, inside colour, floor with the hole gap) ----------
  A.tank = g => g.at({ id: "tank" }, g => {
    g.rect(340, 679, 416, 386, { fill: C.inside, line: 0 });       // inside 132..548 x 486..872
    g.rect(126, 680, 12, 400, { fill: C.china, line: 0 });         // left wall 120..132
    g.rect(554, 680, 12, 400, { fill: C.china, line: 0 });         // right wall 548..560
    g.rect(340, 486, 440, 12, { fill: C.china, line: 0 });         // top rim
    g.rect(205, 876, 170, 8, { fill: C.china, line: 0 });          // floor left of hole 120..290
    g.rect(480, 876, 160, 8, { fill: C.china, line: 0 });          // floor right of hole 400..560
  });

  // ---------- BOWL (bowl, neck and pedestal) ----------
  A.bowl = g => g.at({ id: "bowl" }, g => {
    g.shape(G.bowl, { fill: C.inside, line: 0 });
    g.line([...G.bowl, G.bowl[0]], { w: 24, color: C.china, soft: true });
    g.shape(G.neck, { fill: C.china, line: 0 });
    g.shape(G.foot, { fill: C.china, line: 0 });
  });

  // ---------- PIPE (trap body) ----------
  A.pipe = g => g.at({ id: "pipe" }, g => {
    g.line(P.pipe.pts, { w: P.pipe.w, color: C.pipe, soft: true });
  });

  // ---------- TANK WATER (inside the tank shape only) ----------
  A.tankwater = (g, k) => g.at({ id: "tankwater" }, g => {
    g.level(G.tankPoly, { k, color: C.water });
  });

  // ---------- BOWL WATER (inside the bowl; optional pour through the neck) ----------
  A.bowlwater = (g, k, pour = 0) => g.at({ id: "bowlwater" }, g => {
    g.level(G.bowl, { k, color: C.water });
    if (pour > 0) {
      const y = P.bowl.surface(k);
      g.line([[345, 878], [345, y]], { w: 22, color: C.water, soft: true, draw: pour });
    }
  });

  // ---------- PIPE WATER (first k share of the trap centre line, width w-16) ----------
  A.pipewater = (g, k) => {
    if (k <= 0) return;
    const pts = P.pipe.pts, target = k * P.pipe.length;
    const sub = [pts[0]];
    let acc = 0;
    for (let i = 1; i < pts.length; i++) {
      const d = dist(pts[i - 1], pts[i]);
      if (acc + d <= target) {
        sub.push(pts[i]);
        acc += d;
      } else {
        sub.push(lerp(pts[i - 1], pts[i], d ? (target - acc) / d : 0));
        break;
      }
    }
    g.at({ id: "pipewater" }, g => {
      g.line(sub, { w: P.pipe.w - 16, color: C.water, soft: true });
    });
  };

  // ---------- HANDLE (one stiff lever through the right wall) ----------
  A.handle = (g, turn) => g.at({ id: "handle" }, g => {
    g.line([P.handle.innerEnd(turn), P.handle.pivot, P.handle.tip(turn)],
      { w: 22, color: C.handle, soft: true });
    g.circle(P.handle.pivot[0], P.handle.pivot[1], 16, { fill: C.handle, line: 0 });
  });

  // ---------- CHAIN (handle inner end to flap end, sags when slack) ----------
  A.chain = (g, turn, up) => g.at({ id: "chain" }, g => {
    const a = S.armEnd(turn), b = S.flapEnd(up);
    const sag = Math.max(0, G.chainLen - dist(a, b)) * 0.4;
    const m1 = lerp(a, b, 1 / 3), m2 = lerp(a, b, 2 / 3);
    g.line([a, [m1[0], m1[1] + sag], [m2[0], m2[1] + sag], b],
      { w: 6, color: C.chain, soft: true });
  });

  // ---------- FLAP (rubber flap hinged at the hole's left edge) ----------
  A.flap = (g, up) => g.at({ id: "flap" }, g => {
    g.line([P.flap.hinge, P.flap.end(up)], { w: 14, color: C.flap, soft: true });
  });

  // ---------- FLOAT (ball on the tank water, rod to pivot) ----------
  // Note: at low water the ball bottom sits about 9 below the inside floor (sheet conflict).
  A.float = (g, y) => g.at({ id: "float" }, g => {
    g.line([[P.float.x, y], P.float.pivot], { w: 8, color: C.line, soft: true });
    g.circle(P.float.x, y, P.float.r, { fill: C.float, line: 0 });
  });

  // ---------- TAP (pipe through the left wall, outlet above the water) ----------
  A.tap = g => g.at({ id: "tap" }, g => {
    g.line(P.tap.pipe, { w: 14, color: C.tap, soft: true });
  });

  // ---------- TAP FLOW (falls straight down from the outlet; nothing when closed) ----------
  A.tapflow = (g, open, surfaceY) => {
    if (open <= 0) return;
    g.at({ id: "tapflow" }, g => {
      g.line([P.tap.outlet, [P.tap.outlet[0], surfaceY]],
        { w: 12, color: C.water, soft: true, draw: open });
    });
  };

  // ---------- PERSON (drawn person; hand follows the reach and the handle turn) ----------
  A.person = (g, t) => g.at({ id: "person" }, g => {
    const pe = P.person;
    const reach = S.reach(t), turn = S.handleTurn(t);
    const hand = pe.hand(reach, turn);
    g.rect(820, 1210, 55, 260, { fill: C.pants, line: 0 });        // left leg
    g.rect(890, 1210, 55, 260, { fill: C.pants, line: 0 });        // right leg
    g.rect(855, 955, 150, 250, { fill: C.shirt, round: 40, line: 0 }); // body x 780..930
    g.line([pe.shoulder, hand], { w: 40, color: C.shirt, soft: true }); // arm
    g.circle(855, 680, 64, { fill: C.hair, line: 0 });             // hair
    g.circle(855, 692, 60, { fill: C.skin, line: 0 });             // head
    g.face(855, 700, 84, { mood: "calm" });
    g.circle(hand[0], hand[1], 22, { fill: C.skin, line: 0 });     // hand
  });
})();
