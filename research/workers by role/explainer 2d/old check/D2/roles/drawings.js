S.art = S.art || {};
(function () {
  const C = S.col, P = S.pts;
  const closed = p => p.concat([p[0]]);

  // the first part of a polyline, from its start up to fraction k of its length
  const partial = (pts, k) => {
    const total = pts.slice(1).reduce((s, p, i) => s + Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]), 0);
    const target = k * total;
    const out = [pts[0]];
    let run = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1];
      const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (run + L <= target) { out.push(b); run += L; }
      else {
        const f = L ? (target - run) / L : 0;
        out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
        break;
      }
    }
    return out;
  };

  // background and floor (the wall is the sky-coloured back)
  S.art.back = g => {
    g.fill([C.bgTop, C.bgBot]);
    g.ground(P.groundY, C.floor, { hill: 0 });
  };

  // tank: open-topped box with 12 px walls, floor, and the outlet hole under the flap
  S.art.tank = g => g.at({ id: "tank" }, g => {
    g.shape([[130, 620], [142, 620], [142, 932], [130, 932]], { fill: C.china });   // left wall
    g.shape([[468, 620], [480, 620], [480, 932], [468, 932]], { fill: C.china });   // right wall
    g.shape([[130, 920], [480, 920], [480, 932], [130, 932]], { fill: C.china });   // floor
    g.line([[142, 620], [142, 920], [468, 920], [468, 620]], { w: 3, color: C.chinaEdge });
    g.shape([[142, 632], [468, 632], [468, 920], [142, 920]], { fill: C.inside });  // dry hollow
    g.shape([[260, 920], [340, 920], [340, 932], [260, 932]], { fill: C.inside });  // outlet hole
  });

  // tank water: same blue, filled up to tank level k
  S.art.tankwater = (g, k) => g.at({ id: "tankwater" }, g => {
    level(g, P.tank.water, { k: k, color: C.water });
  });

  // bowl: duct from the tank outlet, hollow bowl, rim and foot
  S.art.bowl = g => g.at({ id: "bowl" }, g => {
    const W = P.bowl.water;
    g.line(P.drop, { w: 52, color: C.chinaEdge });
    g.line(P.drop, { w: 44, color: C.china });
    g.shape(W, { fill: C.inside });
    g.line(closed(W), { w: 12, color: C.chinaEdge });
    g.line(P.bowl.rim, { w: 16, color: C.china });
    g.shape(P.bowl.foot, { fill: C.china });
    g.line(closed(P.bowl.foot), { w: 3, color: C.chinaEdge });
  });

  // bowl water: level k, plus the pour running down the duct when pour is above 0
  S.art.bowlwater = (g, k, pour, t) => g.at({ id: "bowlwater" }, g => {
    level(g, P.bowl.water, { k: k, color: C.water });
    if (pour > 0.01) g.line(partial(P.drop, pour), { w: 30, color: C.water });
  });

  // empty pipe: outer wall, china body, dry bore
  S.art.pipe = g => g.at({ id: "pipe" }, g => {
    g.line(P.pipe.pts, { w: P.pipe.w + 12, color: C.chinaEdge });
    g.line(P.pipe.pts, { w: P.pipe.w, color: C.china });
    g.line(P.pipe.pts, { w: P.pipe.inner, color: C.inside });
  });

  // pipe water: fills the bore from the bowl end, climbing over the crest
  S.art.pipewater = (g, k, t) => {
    const poly = P.pipeWater(k);
    if (poly.length < 3) return;
    g.at({ id: "pipewater" }, g => g.shape(poly, { fill: C.water, line: 0 }));
  };

  // handle: rigid lever pivoting on the tank's right wall
  S.art.handle = (g, turn) => g.at({ id: "handle" }, g => {
    const tip = P.handleTip(turn);
    g.line(P.handleLine(turn), { w: 14, color: C.metalDark });
    g.circle(P.handle.pivot[0], P.handle.pivot[1], 12, { fill: C.metal });
    g.circle(tip[0], tip[1], 14, { fill: C.metalDark });
  });

  // chain: taut from the handle arm down to the flap
  S.art.chain = (g, turn, up) => g.at({ id: "chain" }, g => {
    g.line([P.handleArm(turn), P.flapChainPt(up)], { w: 7, color: C.chain, dash: [14, 8] });
  });

  // flap: hinged on the tank floor, lifted by up (0 closed, 1 open)
  S.art.flap = (g, up) => g.at({ id: "flap" }, g => {
    g.line([P.flap.hinge, P.flapEnd(up)], { w: 16, color: C.flap });
    g.circle(P.flap.hinge[0], P.flap.hinge[1], 9, { fill: C.metalDark });
  });

  // float: ball centre on the tank water surface y, rod up to the tap box
  S.art.float = (g, y) => g.at({ id: "float" }, g => {
    g.line([P.float.rodFrom, [P.float.x, y]], { w: 8, color: C.metalDark });
    g.circle(P.float.x, y, P.float.r, { fill: C.float });
  });

  // tap: body fixed to the inner left wall, spout hangs under it
  S.art.tap = (g, open) => g.at({ id: "tap" }, g => {
    const b = P.tap.box;
    g.rect((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2, b.x1 - b.x0, b.y1 - b.y0, { fill: C.metal });
    g.line([[P.tap.spout[0], b.y1], P.tap.spout], { w: 10, color: C.metalDark });
  });

  // tap flow: only while the tap is open, falling from the spout to the surface
  S.art.tapflow = (g, open, surfaceY, t) => {
    if (!(open > 0.01)) return;
    g.at({ id: "tapflow" }, g => {
      g.line([P.tap.spout, [P.tap.spout[0], surfaceY]], { w: 10, color: C.water });
    });
  };

  // person: stands at the right, pushes the handle with the hand
  S.art.person = (g, t, turn) => g.at({ id: "person" }, g => {
    man(g, {
      x: P.person.x, y: P.person.y, h: P.person.h, turn: P.person.turn,
      shirt: C.shirt, hair: C.hair, skin: C.skin, style: "long",
      face: { mood: "calm" },
      do: [push(turn, t)]
    });
  });
})();
