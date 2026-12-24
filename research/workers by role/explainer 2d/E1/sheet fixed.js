// Frame order, back to front: shell, tankwater, bowlwater, pipewater, flap, chain, float/tap/tapflow, handle, person, labels.
// All coordinates are picture coordinates; draw named groups without x,y offsets (or convert). Narrator line times are the scene times.
S.geo = {
  groundY: 1320,
  // tank = INNER water space; shell draws walls (16 thick) outside it, open hole in floor under the flap
  tank: { x0: 420, y0: 500, x1: 880, y1: 820 },
  tankPts: [[420, 500], [880, 500], [880, 820], [420, 820]],  // use for level()
  hole: { x0: 560, x1: 620, y: 820 },
  // short duct from the tank hole into the bowl (shell draws it; bowlwater draws the water falling in it during line 3, inside bowlwater group)
  duct: { pts: [[590, 828], [590, 875], [500, 900], [485, 945]], w: 44 },
  // inner bowl shape, open at top; use for level()
  bowl: [[440, 920], [740, 920], [732, 1030], [695, 1100], [630, 1135], [530, 1125], [470, 1055]],
  // trap centre line, starts inside the bowl's lower right, goes over the bend, down to the floor; behind the bowl
  pipe: { pts: [[670, 1095], [755, 1112], [805, 1070], [835, 1000], [880, 970], [925, 1000], [940, 1070], [940, 1320]], w: 64 },
  handle: { pivot: [420, 560], knobLen: 75, armLen: 140, maxDeg: 22 },  // lever through the left tank wall
  flap: { hinge: [545, 814], len: 95, h: 14, maxDeg: 65 },  // closed: lies flat to the right of the hinge, over the hole
  float: { x: 770, r: 36 },  // float arm: straight rod from tap.armPivot to [x, S.floatY(t)]
  tap: { x: 880, y: 515, armPivot: [855, 515], mouth: [835, 530] },  // body on right wall; stream falls straight from mouth to tank surface
  person: { x: 210, y: 1320, h: 760 },  // faces right; hand on S.knob(t) in line 2
  labelZones: [[60, 200, 1020, 450], [380, 1180, 860, 1300]]  // free areas [x0,y0,x1,y1]
};
S.col = {
  bg: ["#fdf1dc", "#f7e2bd"], ground: "#c9a27a",
  water: "#4aa8ea",  // ALL water, including stream and duct
  china: "#ffffff", inside: "#e6eef2", outline: "#3b3f4a",
  handle: "#c3c9d1", chain: "#7d838f", flap: "#e8604c",
  float: "#ffb52e", arm: "#8a8f99", tap: "#9aa3ad",
  shirt: "#5bb37a", skin: "#f0bd91", hair: "#5a3a28",
  label: "#2d2f38", plate: "#ffffff"
};
(() => {
  // piecewise smooth values: [second, value] stops
  const k = (t, st) => {
    if (t <= st[0][0]) return st[0][1];
    for (let i = 1; i < st.length; i++) {
      const [a, p] = st[i - 1], [b, q] = st[i];
      if (t <= b) { const u = (t - a) / (b - a); return p + (q - p) * u * u * (3 - 2 * u); }
    }
    return st[st.length - 1][1];
  };
  S.tankK = t => k(t, [[6.1, .5], [8.4, .15], [14.8, .15], [17.2, .22], [19.2, .5]]);
  S.bowlK = t => k(t, [[6.3, .45], [8.4, .85], [11.9, .85], [13.7, .06], [14.5, .06], [19.3, .45]]);
  // pipe water is drawn along pipe.pts from fraction S.pipeTail(t) to fraction S.pipeK(t); nothing if front <= tail
  S.pipeK = t => t < 13.95 ? k(t, [[8.9, .2], [11.2, 1]]) : k(t, [[14.5, 0], [16.5, .2]]);
  S.pipeTail = t => t < 13.95 ? k(t, [[12.4, 0], [13.9, 1]]) : 0;
  S.handleTurn = t => k(t, [[3.4, 0], [4.1, 1], [5.6, 1], [6.3, 0]]);
  S.flapUp = t => k(t, [[3.8, 0], [4.8, 1], [8.4, 1], [9.1, 0]]);
  S.tapOpen = t => k(t, [[14.5, 0], [15.0, 1], [18.8, 1], [19.4, 0]]);
  // level() surface formula with top 500, bottom 820
  S.surfaceY = t => { const g = S.geo.tank; return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28); };
  S.floatY = t => S.surfaceY(t);
  const rad = d => d * Math.PI / 180;
  // handle: rotate by -maxDeg*turn about pivot: knob (left) goes down, inner arm end (right) goes up
  S.knob = t => { const h = S.geo.handle, a = rad(h.maxDeg * S.handleTurn(t)); return [h.pivot[0] - h.knobLen * Math.cos(a), h.pivot[1] + h.knobLen * Math.sin(a)]; };
  S.armEnd = t => { const h = S.geo.handle, a = rad(h.maxDeg * S.handleTurn(t)); return [h.pivot[0] + h.armLen * Math.cos(a), h.pivot[1] - h.armLen * Math.sin(a)]; };
  // chain runs from S.armEnd(t) to S.flapTip(t); flap drawn from hinge to this tip
  S.flapTip = t => { const f = S.geo.flap, a = rad(f.maxDeg * S.flapUp(t)); return [f.hinge[0] + f.len * Math.cos(a), f.hinge[1] - f.len * Math.sin(a)]; };
})();
