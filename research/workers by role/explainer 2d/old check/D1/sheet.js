// SHARED SHEET. x right, y DOWN. Side view: wall left, tank above, bowl below (front to the right), trap behind (left of) the bowl, person on the right.
S.col = { water:"#3fa0e0", bg:["#eaf4f7","#d8e8ee"], floor:"#b9a48c", china:"#ffffff", inside:"#eef3f5", line:"#38505c",
  pipe:"#c9d3d8", handle:"#d9a62e", chain:"#6b7278", flap:"#d9534a", float:"#f28c28", tap:"#8a9aa3",
  skin:"#f0b98f", hair:"#4a3328", shirt:"#4caf78", pants:"#3d4f7a", label:"#1f333d" };
const G = S.geo = {};
G.groundY = 1340;
G.tank = { x0:120, y0:480, x1:560, y1:880, wall:12 };                       // outer box; floor line y=880
G.tankPoly = [[132,486],[548,486],[548,872],[132,872]];                      // inner space and level() shape of tankwater (top 486, bottom 872)
G.hole = { x0:290, x1:400, y:872 };                                          // opening in tank floor, under the flap
G.neck = [[300,872],[390,872],[390,945],[300,945]];                          // channel from hole down into the bowl (china, part of bowl)
G.bowl = [[290,940],[730,940],[712,1040],[645,1120],[530,1160],[420,1152],[375,1115],[290,1010]]; // inner space, level() shape (top 940, bottom 1160)
G.foot = [[420,1150],[620,1130],[590,1340],[430,1340]];                      // pedestal, drawn by bowl
G.pipe = { pts:[[400,1120],[330,1130],[270,1080],[220,1030],[170,1060],[150,1150],[150,1350]], w:60 };
// pipe starts inside the bowl at [400,1120]; crest = [220,1030] (about 0.39 of the length); ends in the floor
// surface y of a level() shape, same formula as level():
S.surfaceY = (pts,k) => { const ys = pts.map(p=>p[1]), top = Math.min(...ys), bot = Math.max(...ys); return bot+14 - k*(bot-top+28); };
// tank surface = 886-414k+... use S.surfaceY only. Bowl likewise.
G.tankLevel = { full:0.70, low:0.10 };            // surface about y 603 / y 845
G.bowlLevel = { rest:0.46, high:0.72, low:0.12 }; // surface about y 1060 / 996 / 1144
G.pipeLevel = { rest:0.30, full:1, after:0.15 };  // share of the centre line filled, counted from the bowl end
G.handle = { pivot:[560,580], outer:90, inner:210, maxDeg:30 };              // one stiff lever through the tank's right wall
S.handleTip = turn => { const a = turn*Math.PI/6; return [560+90*Math.cos(a), 580+90*Math.sin(a)]; };   // outer end goes DOWN
S.armEnd   = turn => { const a = turn*Math.PI/6; return [560-210*Math.cos(a), 580-210*Math.sin(a)]; };  // inner end goes UP
G.flap = { hinge:[290,870], len:110, maxDeg:60 };                            // closed: flat on the floor from x 290 to 400
S.flapEnd = up => { const a = up*Math.PI/3; return [290+110*Math.cos(a), 870-110*Math.sin(a)]; };
G.chainLen = 304;                                 // chain from S.armEnd(turn) to S.flapEnd(up); sags when the ends are closer
G.float = { x:235, r:36, pivot:[150,530] };       // ball centre [235, S.floatY(t)]; thin rod from ball to pivot
G.tap = { wallX:120, y:525, outlet:[170,545] };   // pipe from x 60 through the left wall to the outlet; stream falls straight down at x 170
G.person = { x:850, footY:1340, h:720, head:[855,690], headR:62, shoulder:[830,815], handRest:[790,1055], arm:310 };
// hand = mix(handRest, S.handleTip(turn), reach); at reach 1 it is ON the handle tip (about 300 from the shoulder). Body stays x 780..930.
// CLOCK also defines S.reach(t) 0..1 (the hand going to the handle and back), besides the functions in its task.
// S.handleTurn may be above 0 only while S.reach(t) is 1. S.floatY(t) = S.surfaceY(S.geo.tankPoly, S.tankK(t)).
// S.tankK and S.bowlK are the k of level() (use G.tankLevel, G.bowlLevel). S.pipeK uses G.pipeLevel.
// S.art: DRAWINGS defines these; each wraps itself in g.at({id:"NAME"}, ...) with no x,y, so MOTION never wraps them again.
S.art = S.art || {};
// S.art.bg(g)                 wall, floor at groundY, tank and bowl backs are NOT here (no id)
// S.art.tank(g)   S.art.bowl(g) (bowl, neck, pedestal)   S.art.pipe(g)      china/pipe bodies, inside colour, see-through cut
// S.art.tankwater(g,k)   S.art.bowlwater(g,k,pour)   pour 0..1 = water running through the neck into the bowl
// S.art.pipewater(g,k)        water along the first k of G.pipe.pts, width w-16
// S.art.handle(g,turn)   S.art.chain(g,turn,up)   S.art.flap(g,up)   S.art.float(g,y)
// S.art.tap(g)   S.art.tapflow(g,open,surfaceY)  draws nothing if open<=0
// S.art.person(g,t)           uses S.reach(t), S.handleTurn(t), and may move head/face with t
// MOTION's order: bg, pipe, pipewater, tank, tankwater, bowl, bowlwater, tap, tapflow, float, flap, chain, handle, person, labels.
// Labels: MOTION only; keep them at y 200..440 or x 600..1040 at y 1150..1300, pointing at the part.
