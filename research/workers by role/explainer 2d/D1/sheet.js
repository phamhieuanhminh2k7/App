// SHARED SHEET: places, colours, names. No timing here. y is DOWN. Each S.art.X draws inside g.at({ id: "X" }, ...) in picture numbers.
S.col = {
  water: "#3f9fe0", wall: ["#f6ecd9", "#eadcc2"], floor: "#b98a62", china: "#ffffff", inside: "#dce6ea", line: "#3b4652",
  metal: "#aeb9c2", chain: "#6b747d", flap: "#d9534a", float: "#f2a33a", shirt: "#4f9d69", hair: "#4a2f22", skin: "#f0b893", text: "#2b2b33",
};
S.geo = {
  groundY: 1340,
  tank: { x0: 340, y0: 570, x1: 780, y1: 952 },                        // outer shell, 12 thick; open cut view
  tankWater: [[352, 610], [768, 610], [768, 940], [352, 940]],         // level() polygon; floor y 940
  neck: { x0: 430, x1: 510, y0: 940, y1: 1025 },                       // drain channel tank -> bowl (part of the bowl drawing)
  bowl: [[350, 1020], [640, 1020], [640, 1090], [610, 1180], [590, 1220], [470, 1220], [390, 1170]], // inside, also level() polygon
  bowlOuter: [[332, 1008], [662, 1008], [662, 1095], [625, 1200], [600, 1245], [580, 1340], [420, 1340], [430, 1235], [370, 1180]],
  pipe: [[595, 1190], [660, 1190], [730, 1070], [800, 1070], [860, 1190], [860, 1360]], // centre line, starts inside the bowl
  pipeW: 60,                                                           // inner bottom of the bend is y 1100
  pivot: [340, 640], tipLen: 80, leverLen: 130, turnDeg: 18,
  flap: { hinge: [510, 934], len: 80, h: 14, openDeg: 70 },            // closed: lies on the floor from x 430 to 510, over the neck
  floatX: 680, floatR: 38,
  tap: { body: [750, 622], mouth: [738, 650] },                        // on the tank's right wall (x 768); float rod goes body -> float middle
  person: { x: 180, y: 1340, h: 760 },                                 // faces right; hand goes to handleTip(turn)
  levels: { tankFull: 0.75, tankLow: 0.2, bowlRest: 0.59, bowlHigh: 0.8, bowlLow: 0.15, pipeRest: 0.25, pipeFull: 1 },
};
// water surface y, exactly as level() computes it
S.geo.surf = (pts, k) => {
  const ys = pts.map(p => p[1]), top = Math.min(...ys), bot = Math.max(...ys);
  return bot + 14 - k * (bot - top + 28);
};
// tank: full 685.5, low 882.4 (float bottom 920, above floor 940). bowl: rest 1099.5 (= bend), high 1052, low 1200.
// turn 0..1: outer tip goes down, inner lever end goes up (rest [260,640] and [470,640])
S.geo.handleTip = turn => {
  const a = turn * S.geo.turnDeg * Math.PI / 180;
  return [340 - 80 * Math.cos(a), 640 + 80 * Math.sin(a)];
};
S.geo.leverEnd = turn => {
  const a = turn * S.geo.turnDeg * Math.PI / 180;
  return [340 + 130 * Math.cos(a), 640 - 130 * Math.sin(a)];
};
// up 0..1: middle of the flap, where the chain's lower end hangs (closed [470,927])
S.geo.flapRing = up => {
  const a = up * S.geo.flap.openDeg * Math.PI / 180;
  return [510 - 40 * Math.cos(a) - 7 * Math.sin(-a), 934 - 40 * Math.sin(a) - 7 * Math.cos(a)];
};
// CHAIN: from leverEnd(turn) to flapRing(up). Clock keeps flapUp and handleTurn moving together while the handle is pushed;
// after the handle returns the flap may stay up: the chain then sags (slack curve).
// DRAWINGS define, MOTION calls in this order (far to near):
// S.art.room(g)  S.art.pipe(g)  S.art.pipewater(g, k, t)  S.art.bowl(g)  S.art.bowlwater(g, k, pour, t)
// S.art.tank(g)  S.art.tankwater(g, k)  S.art.tap(g, open)  S.art.tapflow(g, open, surfaceY, t)  S.art.float(g, y)
// S.art.flap(g, up)  S.art.chain(g, turn, up)  S.art.handle(g, turn)  S.art.person(g, t, push)
// pipewater: fill the centre line from its start to fraction k (width pipeW - 12); rest 0.25 stands in the first rise.
// bowlwater: pour 0..1 = stream from [470,952] down to the bowl surface, drawn inside bowlwater (MOTION: pour > 0 while tank drains).
// pipe: empty pipe only. float: ball plus rod to tap.body. tapflow: from tap.mouth straight down to surfaceY, nothing if open = 0.
// person: push 0..1 = arm reaching to handleTip(push). Labels: keep y 250..520 or beside parts, never y 1385..1515.
