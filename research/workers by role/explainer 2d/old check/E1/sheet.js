// LAYOUT: side view. Person at left faces right; tank upper right; bowl under it; bent pipe to the right of the bowl. Absolute coordinates.
S.geo = {
  groundY: 1320,
  tank: { x0: 440, y0: 560, x1: 900, y1: 880 },   // inner space; tank water = level(g, S.geo.tankPts, {k: S.tankK(t)})
  tankPts: [[440, 560], [900, 560], [900, 880], [440, 880]],
  wall: 16,   // shell walls are drawn OUTSIDE the inner spaces; tank top is open
  neck: { x0: 535, x1: 605, y0: 880, y1: 960 },   // channel from the flap hole to the bowl; shell draws walls, bowlwater draws the falling water (only while flapUp > 0 and tankK > .17)
  bowl: [[330, 960], [650, 960], [650, 1140], [630, 1220], [460, 1230], [370, 1160]],   // inner shape; bowl water = level() on this. Pedestal below down to groundY
  pipe: { pts: [[620, 1180], [720, 1190], [770, 1130], [800, 1050], [850, 1030], [900, 1060], [920, 1150], [920, 1320]], w: 80 },   // w = inner width; water is 80 wide on the same soft line
  handle: { pivot: [440, 640], grip: [-80, 0], inner: [130, 0], deg: -22 },   // offsets from pivot; rotate by deg * S.handleTurn(t). Grip is outside the tank (left)
  flap: { hinge: [610, 876], len: 80, thick: 16, ring: [-40, -10], deg: 60 },   // at rest lies from hinge to the LEFT on the floor; rotate by +deg * S.flapUp(t)
  float: { x: 730, r: 38, armPivot: [860, 590] },   // arm: straight line from armPivot to [x, S.floatY(t)]
  tap: { pos: [880, 590], nozzle: [830, 605] },   // tap sits on the right tank wall; stream falls straight from nozzle to the water surface (S.surfY(t))
  person: { x: 190, y: 1320, h: 820 }   // hand reaches S.gripPos(t)
};
S.col = {
  bg: ["#fdf1dc", "#f6e3c3"], ground: "#c9a77c",
  water: "#4aa8ea",   // the ONE water blue, opaque, for every water
  porcelain: "#ffffff", inside: "#e8eef2", outline: "#33404d",
  flap: "#d9534a", float: "#f29a38", arm: "#8a96a3", chain: "#5d6773", handle: "#b8c2cc", tap: "#7d8a96",
  shirt: "#6fbf73", skin: "#f0b98d", hair: "#5a3b2a", label: "#24303c", plate: "#ffffff"
};
S.sm = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
S.handleTurn = t => S.sm(t, 3.2, 3.8) - S.sm(t, 5.6, 6.3);
S.flapUp = t => S.sm(t, 3.7, 4.6) - S.sm(t, 12.6, 13.4);
S.tankK = t => 0.70 - 0.54 * S.sm(t, 6.0, 8.5) + 0.06 * S.sm(t, 15.0, 17.2) + 0.48 * S.sm(t, 17.2, 19.3);
S.bowlK = t => 0.52 + 0.26 * S.sm(t, 6.3, 8.4) - 0.72 * S.sm(t, 11.8, 13.7) + 0.46 * S.sm(t, 14.6, 19.3);
// pipe water fills the centre line from fraction S.pipeTail(t) to S.pipeK(t) (0 = bowl end, 1 = floor end); draw nothing if pipeK - pipeTail < .01
S.pipeK = t => t < 13.95 ? 0.22 + 0.78 * S.sm(t, 8.8, 11.2) : 0.22 * S.sm(t, 14.3, 16.0);
S.pipeTail = t => t < 13.95 ? S.sm(t, 12.0, 13.9) : 0;
S.tapOpen = t => S.sm(t, 14.6, 15.1) - S.sm(t, 19.1, 19.6);
S.surfY = t => 880 + 14 - S.tankK(t) * (880 - 560 + 28);
S.floatY = t => S.surfY(t);
S.turnPt = (o, p, deg) => { const a = deg * Math.PI / 180; return [o[0] + p[0] * Math.cos(a) - p[1] * Math.sin(a), o[1] + p[0] * Math.sin(a) + p[1] * Math.cos(a)]; };
S.gripPos = t => S.turnPt(S.geo.handle.pivot, S.geo.handle.grip, S.geo.handle.deg * S.handleTurn(t));
S.chainTop = t => S.turnPt(S.geo.handle.pivot, S.geo.handle.inner, S.geo.handle.deg * S.handleTurn(t));
S.chainBottom = t => S.turnPt(S.geo.flap.hinge, S.geo.flap.ring, S.geo.flap.deg * S.flapUp(t));
// chain: from S.chainTop(t) to S.chainBottom(t); let it sag when the ends are closer than 236.  Labels: free space is y 120..520.
