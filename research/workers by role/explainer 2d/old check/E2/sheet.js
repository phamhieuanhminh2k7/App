// Order back to front: shell, tankwater, bowlwater, pipewater, flap, float/tap/tapflow, chain/handle, person, labels
S.col = { water:"#4aa8ea", sky:["#fdf1dc","#f7e2c4"], floor:"#c99a6b", china:"#ffffff", inside:"#e8eef2", line:"#34404a",
  metal:"#9aa7b2", handle:"#c9d1d8", float:"#f28c38", flap:"#d9534a", chain:"#6b7680", shirt:"#6fbf73", skin:"#f2c29b", hair:"#5a3a28", label:"#ffffff" };
S.geo = {
  ground:1340,   // shell paints the whole background and floor
  tank:{ x0:360, y0:360, x1:900, y1:760 },   // INNER water space; walls go outside it, 18 thick; open top
  outlet:{ x0:455, x1:545, y:760 },   // hole in tank floor
  flushDuct:[[500,760],[500,830],[430,890],[420,940]],   // shell: duct width 54, tank hole into bowl; water in it only while pouring (bowlwater draws it)
  bowl:[[380,880],[700,880],[690,1010],[660,1075],[660,1140],[570,1150],[470,1110],[405,1020]],   // INNER shape, also the level() points; open at right between y 1075 and 1140 into the pipe
  pedestal:[[470,1140],[650,1170],[680,1340],[450,1340]],
  pipe:{ pts:[[655,1108],[725,1105],[770,1040],[800,950],[840,930],[880,955],[900,1050],[905,1200],[905,1340]], w:76 },   // centre line, starts at bowl; shell draws it hollow (outer w 100)
  handle:{ pivot:[360,420], outer:[280,420], inner:[500,430] },   // one lever through the left wall
  flap:{ hinge:[455,752], len:95, h:18 },   // closed: lies flat from hinge to the right, on the floor; opens by turning up to -70 degrees about hinge
  float:{ x:720, r:48, armFrom:[862,392] },   // float arm: straight from armFrom to the ball's middle
  tap:{ x:900, y:385, spout:[845,400] },   // on the right wall; tapflow falls straight from spout to the tank water surface (S.floatY(t))
  person:{ x:165, y:1340, h:820 },   // faces right; hand on S.handEnd(t) from about 2.9 to 5.4
  labels:{ note:"place labels in free space: top y 180..300, right of bowl above pipe x 730..1030 y 800..870, lower left of pipe" }
};
(() => {
  const sm = (t,a,b) => { const u = Math.max(0, Math.min(1, (t-a)/(b-a))); return u*u*(3-2*u); };
  const track = (t, v0, steps) => steps.reduce((v,[a,b,to]) => v + (to-v)*sm(t,a,b), v0);   // steps must not overlap
  const lerp = (p,q,k) => [p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k];
  S.handleTurn = t => track(t, 0, [[3.2,3.8,1],[5.2,5.8,0]]);
  S.flapUp = t => track(t, 0, [[3.7,4.7,1],[8.4,9.1,0]]);
  S.tankK = t => track(t, .72, [[6.0,8.6,.18],[14.8,17.2,.25],[17.2,19.3,.72]]);   // level() k with the tank rectangle
  S.bowlK = t => track(t, .5, [[6.1,8.6,.8],[8.8,11.4,.7],[11.8,13.7,.08],[14.8,19.0,.5]]);   // level() k with S.geo.bowl
  S.pipeK = t => track(t, .25, [[8.8,11.2,1],[13.2,14.2,.25]]);   // fraction of pipe length filled, from the bowl end; .25 = resting water before the bend
  S.flowing = t => sm(t,10.6,11.2) * (1 - sm(t,13.4,13.9));   // 0..1, moving streaks in bowlwater and pipewater
  S.pouring = t => sm(t,6.0,6.4) * (1 - sm(t,8.3,8.7));   // water through outlet and duct
  S.tapOpen = t => track(t, 0, [[14.4,15.0,1],[18.9,19.4,0]]);
  S.floatY = t => { const T = S.geo.tank; return T.y1 + 14 - S.tankK(t) * (T.y1 - T.y0 + 28); };
  S.handEnd = t => lerp(S.geo.handle.outer, [286,465], S.handleTurn(t));
  S.chainTop = t => lerp(S.geo.handle.inner, [495,382], S.handleTurn(t));   // handle's inner end = chain's top
  S.flapTip = t => { const F = S.geo.flap, a = -70*S.flapUp(t)*Math.PI/180; return [F.hinge[0]+F.len*Math.cos(a), F.hinge[1]+F.len*Math.sin(a)]; };   // chain's bottom; let the chain sag when slack
})();
