// Coordinates are the picture's own (no g.at offsets). Side view: tank top left, bowl under it, trap behind (LEFT of) bowl, person on the RIGHT facing left.
// Draw order far to near: shell(wall, floor, tank, bowl, pipe), tankwater, bowlwater, pipewater, flap, chain/handle, float/tap/tapflow, person, labels.
S.col = { bg:["#f6ecd9","#efe0c4"], floor:"#b98a62", porcelain:"#ffffff", inside:"#e4eef2", edge:"#4a5560", water:"#4aa8ea",
  pipe:"#c9d3da", flap:"#d9534a", float:"#f29b38", arm:"#7d8790", tap:"#5f6b75", chain:"#444c55", handle:"#aab4bd",
  shirt:"#6fae5a", skin:"#e8b48f", hair:"#4a3226", text:"#243038", plate:"#ffffff" };
S.geo = {
  groundY:1320,
  tank:{ x0:150, y0:500, x1:650, y1:860 }, // INNER space; walls (18 thick) are drawn outside it; open cut face, lid above y0
  // water polygons for level(): tank = the 4 corners of geo.tank; bowl = geo.bowl
  bowl:[[360,950],[720,950],[705,1045],[645,1120],[540,1150],[430,1140],[375,1095]], // inner shape; porcelain wall and foot go outside it
  neck:{ x0:420, x1:510, y0:860, y1:950 }, // outlet channel tank->bowl, under the flap; shell draws it inside "bowl"; bowlwater pours through it
  pipe:{ pts:[[405,1105],[340,1120],[290,1080],[250,1000],[200,975],[160,1010],[145,1100],[145,1320]], w:70, inner:52 }, // starts at bowl; crest at [200,975]
  handle:{ pivot:[625,570], inLen:155, outLen:85, deg:25 }, // on the right wall; lever inside goes left, knob outside goes right
  flap:{ hinge:[405,854], len:110, th:14, attach:65, deg:55 }, // closed: lies flat on tank floor, x 405..515; attach = distance from hinge to chain
  float:{ x:300, r:55 }, // arm from tap.armFrom to the float's middle
  tap:{ x:150, y:530, armFrom:[195,535], nozzle:[205,550] }, // on the left wall; tapflow falls from nozzle to the water surface
  person:{ x:885, y:1320, h:840, turn:-1 }
};
(function(){
  const cl = v => Math.max(0, Math.min(1, v));
  const sm = (t,a,b) => { const k = cl((t-a)/(b-a)); return k*k*(3-2*k); };
  const run = (t, v0, steps) => steps.reduce((v,[a,b,to]) => v + (to - v) * sm(t,a,b), v0); // steps do not overlap
  S.tankK = t => run(t, .75, [[5.9,8.4,.2],[14.6,17.2,.26],[17.2,19.3,.75]]);
  S.bowlK = t => run(t, .5, [[6.1,8.4,.8],[11.8,13.6,.08],[14.8,18.8,.5]]);
  S.pipeK = t => run(t, .25, [[8.8,10.7,.7],[10.7,11.5,1],[12.9,13.9,.25]]); // share of pipe.pts length filled, counted from the bowl end
  S.handleTurn = t => run(t, 0, [[3.5,4.3,1],[5.8,6.5,0]]);
  S.flapUp = t => run(t, 0, [[4.0,4.9,1],[13.1,13.9,0]]);
  S.tapOpen = t => run(t, 0, [[14.2,14.7,1],[19.0,19.6,0]]);
  S.surfaceY = (k, top, bottom) => bottom + 14 - k * (bottom - top + 28); // same as level()
  S.floatY = t => S.surfaceY(S.tankK(t), S.geo.tank.y0, S.geo.tank.y1);
  const rad = d => d * Math.PI / 180;
  // inner lever end (chain top), rises when pushed
  S.chainTop = t => { const h = S.geo.handle, a = rad(h.deg*S.handleTurn(t)); return [h.pivot[0]-h.inLen*Math.cos(a), h.pivot[1]-h.inLen*Math.sin(a)]; };
  // outer knob: the person's hand is here while pushing (3.5 to 5.8)
  S.knob = t => { const h = S.geo.handle, a = rad(h.deg*S.handleTurn(t)); return [h.pivot[0]+h.outLen*Math.cos(a), h.pivot[1]+h.outLen*Math.sin(a)]; };
  // chain bottom, on the flap
  S.chainEnd = t => { const f = S.geo.flap, a = rad(f.deg*S.flapUp(t)); return [f.hinge[0]+f.attach*Math.cos(a), f.hinge[1]-f.attach*Math.sin(a)-f.th/2]; };
})();
