// THE DRESSING: the wave-2 drawing (LOOK, drawn once by Sonnet) put on the floor's table of things. Everything it shows comes from
// kit.assets.world (the replay of the story table), the plan's calls and the workers' settings. No word of one story in here.
var CAM = { cx: 500, cy: 500, z: 1 }, AT = {}, HOLES = [];
const SX = x => 540 + (x - CAM.cx) * CAM.z, SY = y => 860 + (y - CAM.cy) * CAM.z;
const world = (ctx, f) => { ctx.translate(540, 860); ctx.scale(CAM.z, CAM.z); ctx.translate(-CAM.cx, -CAM.cy); f(); };
const full = () => [0, 0, 1080, 1920];
const sbox = (x0, y0, x1, y1) => [SX(x0), SY(y0), SX(x1), SY(y1)];
const WEAR = { cap: "#39d6a4", scarf: "#ff6fae", bag: "#c08347", flower: "#ffffff" };
function wear(ctx, sort, x, y, k) {
  ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.lineJoin = "round"; ctx.lineWidth = 5; ctx.strokeStyle = "#0b0d18"; ctx.fillStyle = WEAR[sort] || "#ddd";
  if (sort === "cap") { ctx.beginPath(); ctx.arc(0, 0, 27, Math.PI, 0); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.roundRect(8, -4, 34, 9, 4); ctx.fill(); ctx.stroke(); }
  if (sort === "scarf") { ctx.beginPath(); ctx.roundRect(-30, -8, 60, 16, 8); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-18, 4); ctx.lineTo(-40, 36); ctx.lineTo(-22, 40); ctx.lineTo(-4, 8); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  if (sort === "bag") { ctx.beginPath(); ctx.moveTo(-22, -30); ctx.lineTo(16, 6); ctx.stroke(); ctx.beginPath(); ctx.roundRect(4, 0, 34, 28, 8); ctx.fill(); ctx.stroke(); }
  if (sort === "flower") { for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.arc(Math.cos(i) * 10, Math.sin(i * 1) * 10, 9, 0, 7); ctx.fill(); ctx.stroke(); } ctx.beginPath(); ctx.arc(0, 0, 7, 0, 7); ctx.fillStyle = "#ffd23f"; ctx.fill(); }
  ctx.restore();
}
const WEARAT = { cap: [0, -88, 1], scarf: [0, -26, 1], bag: [-8, -16, 1], flower: [22, -88, 1] };
function icon(ctx, name, k) {
  const n = String(name).toLowerCase(), P = (pts, f) => { ctx.beginPath(); pts.forEach((q, i) => i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1])); ctx.closePath(); ctx.fillStyle = f; ctx.fill(); ctx.stroke(); };
  const C = (x, y, r, f) => { ctx.beginPath(); ctx.arc(x, y, r, 0, 7); if (f) { ctx.fillStyle = f; ctx.fill(); } ctx.stroke(); };
  const B = (x, y, w, h, r, f) => { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fillStyle = f; ctx.fill(); ctx.stroke(); };
  ctx.save(); ctx.scale(k, k); ctx.lineWidth = 5; ctx.strokeStyle = "#0b0d18"; ctx.lineJoin = "round";
  if (/torch/.test(n)) { B(-30, -9, 40, 18, 5, "#9aa8d0"); P([[10, -14], [28, -18], [28, 18], [10, 14]], "#c9d1e6"); P([[30, -16], [52, -28], [52, 28], [30, 16]], "#ffe98a"); }
  else if (/lamp|light|lantern/.test(n)) { P([[-24, -8], [-14, -40], [14, -40], [24, -8]], "#ffd23f"); B(-5, -8, 10, 30, 3, "#9aa8d0"); B(-20, 20, 40, 10, 4, "#9aa8d0"); }
  else if (/key|card/.test(n)) { C(-18, 0, 17, "#ffd23f"); B(-2, -6, 42, 12, 4, "#ffd23f"); B(24, 4, 8, 14, 2, "#ffd23f"); }
  else if (/cup|mug|trophy/.test(n)) { P([[-22, -30], [22, -30], [15, 12], [-15, 12]], "#ffd23f"); B(-6, 12, 12, 14, 2, "#ffd23f"); B(-18, 24, 36, 9, 3, "#c98b2e"); C(28, -16, 10); C(-28, -16, 10); }
  else if (/book|log|map|note|letter|list/.test(n)) { B(-28, -34, 56, 64, 6, "#e0484f"); B(-19, -24, 38, 14, 3, "#fff3d0"); B(20, -30, 6, 56, 2, "#fff3d0"); }
  else if (/cake|bread|pie|food/.test(n)) { B(-32, -8, 64, 34, 8, "#f2b27a"); B(-32, -18, 64, 16, 8, "#ff86b0"); B(-3, -38, 6, 20, 2, "#ffffff"); C(0, -42, 5, "#ff9a2e"); }
  else if (/clock|watch|timer/.test(n)) { C(0, 0, 32, "#f6f8ff"); ctx.beginPath(); ctx.moveTo(0, -22); ctx.lineTo(0, 0); ctx.lineTo(16, 8); ctx.stroke(); }
  else if (/gem|crystal|stone|jewel|diamond/.test(n)) { P([[-30, -12], [-14, -32], [14, -32], [30, -12], [0, 32]], "#5fe0f5"); }
  else if (/fish/.test(n)) { P([[18, 0], [40, -18], [40, 18]], "#ff9a2e"); ctx.beginPath(); ctx.ellipse(-4, 0, 28, 17, 0, 0, 7); ctx.fillStyle = "#ff9a2e"; ctx.fill(); ctx.stroke(); C(-18, -4, 3, "#000"); }
  else if (/seed|plant|flower/.test(n)) { B(-18, 2, 36, 28, 5, "#c96a3a"); ctx.beginPath(); ctx.moveTo(0, 2); ctx.lineTo(0, -28); ctx.stroke(); C(-12, -28, 11, "#4fd06a"); C(12, -34, 11, "#4fd06a"); }
  else if (/coin|money|gold/.test(n)) { C(-10, 6, 20, "#ffd23f"); C(12, -10, 20, "#ffd23f"); }
  else if (/cell|battery|fuse/.test(n)) { B(-18, -30, 36, 62, 8, "#52e07a"); B(-8, -40, 16, 10, 3, "#9aa8d0"); P([[4, -18], [-10, 6], [0, 6], [-4, 22], [12, -4], [2, -4]], "#ffd23f"); }
  else { B(-28, -28, 56, 56, 8, "#c98b2e"); B(-28, -6, 56, 12, 2, "#ffd23f"); }
  ctx.restore();
}
KINDS.cam = { draw(c, p) { CAM = p; AT = {}; HOLES = []; LOOK.background(c, p.ph || 0); }, box: () => [0, 0, 0, 0] };
KINDS.corr = { draw(c, p) { world(c, () => LOOK.corridor(c, p.r)); }, box: p => sbox(p.r.x, p.r.y, p.r.x + p.r.w, p.r.y + p.r.h) };
KINDS.room = { draw(c, p) { const r = p.r; world(c, () => { LOOK.room(c, r, { meeting: r.meeting, zoom: CAM.z }); r.props.forEach((q, i) => { c.save(); LOOK.prop(c, q.kind, q.x, q.y, p.ph || 0, false); c.restore(); }); }); }, box: p => sbox(p.r.x, p.r.y, p.r.x + p.r.w, p.r.y + p.r.h) };
KINDS.actor = {
  draw(c, p) {
    AT[p.pid] = [p.wx, p.wy, p.facing]; HOLES.push({ x: SX(p.wx), y: SY(p.wy) - 40 * CAM.z, r: 140 * CAM.z });
    world(c, () => { c.translate(p.wx, p.wy); c.save(); LOOK.crew(c, { colour: p.col, name: p.nm, state: p.st, phase: p.ph, facing: p.facing, zoom: CAM.z, progress: p.prog || 0 }); c.restore();
      const w = WEARAT[p.wears]; if (w) { c.scale(p.facing < 0 ? -1 : 1, 1); wear(c, p.wears, w[0], w[1], w[2]); } });
  },
  box: p => sbox(p.wx - 45, p.wy - 100, p.wx + 45, p.wy + 40)
};
KINDS.body = { draw(c, p) { AT[p.pid] = [p.wx, p.wy, 1]; HOLES.push({ x: SX(p.wx), y: SY(p.wy), r: 120 * CAM.z }); world(c, () => { c.translate(p.wx, p.wy); LOOK.body(c, { colour: p.col, name: p.nm, zoom: CAM.z }); }); }, box: p => sbox(p.wx - 90, p.wy - 50, p.wx + 90, p.wy + 50) };
KINDS.item = {
  draw(c, p) {
    const h = p.holder && AT[p.holder]; const x = h ? h[0] + 52 * (h[2] < 0 ? -1 : 1) : p.wx, y = h ? h[1] - 18 : p.wy; p._x = x; p._y = y;
    world(c, () => { c.translate(x, y); if (p.empty) { c.setLineDash([12, 10]); c.lineWidth = 6; c.strokeStyle = "#ffffff"; c.strokeRect(-40, -44, 80, 80); c.setLineDash([]); }
      else if (p.sort) wear(c, p.sort, 0, 0, 1.3); else icon(c, p.nm, 1.15);
      if (!h && !p.sort && !p.empty) { c.font = "900 24px Arial Black"; c.textAlign = "center"; c.lineWidth = 6; c.strokeStyle = "#0b0d18"; c.strokeText(p.nm, 0, 62); c.fillStyle = "#fff"; c.fillText(p.nm, 0, 62); } });
  },
  box: p => { const h = p.holder && AT[p.holder]; const x = h ? h[0] + 52 * (h[2] < 0 ? -1 : 1) : p.wx, y = h ? h[1] - 18 : p.wy; return sbox(x - 48, y - 48, x + 48, y + 48); }
};
KINDS.ring = { draw(c, p) { const h = p.pid && AT[p.pid]; const x = h ? h[0] : p.wx, y = h ? h[1] - 35 : p.wy; world(c, () => { c.setLineDash([20, 12]); c.lineDashOffset = -(p.ph || 0) * 40; c.lineWidth = 9; c.strokeStyle = "#ffe16d"; c.beginPath(); c.arc(x, y, p.rad, 0, 7); c.stroke(); c.setLineDash([]); }); },
  box: p => { const h = p.pid && AT[p.pid]; const x = h ? h[0] : p.wx, y = h ? h[1] - 35 : p.wy; return sbox(x - p.rad, y - p.rad, x + p.rad, y + p.rad); } };
KINDS.dark = { draw(c, p) { LOOK.darkness(c, HOLES, 1, p.ph || 0); }, box: full };
KINDS.flash = { draw(c, p) { LOOK.killFlash(c, SX(p.wx), SY(p.wy) - 40 * CAM.z, p.p, CAM.z); }, box: full };
KINDS.alert = { draw(c, p) { LOOK.alert(c, p.msg, p.p); }, box: () => [0, 780, 1080, 1140] };
KINDS.board = {
  draw(c, p) {
    const d = JSON.parse(p.json); LOOK.voteTable(c, { title: d.title, rows: d.rows, p: p.p, t: p.ph });
  }, box: () => [30, 260, 1050, 1440]
};
KINDS.mark = { draw(c, p) { c.strokeStyle = "#ff2d55"; c.lineWidth = 12; c.beginPath(); c.roundRect(48, 412 + p.row * 126 - 4, 984, 124, 24); c.stroke(); }, box: p => [48, 412 + p.row * 126, 1032, 528 + p.row * 126] };
KINDS.look = {
  draw(c, p) {
    const d = JSON.parse(p.json), y = 1075;
    c.fillStyle = "#1c2350"; c.strokeStyle = d.lie ? "#ff3348" : "#ffe16d"; c.lineWidth = 9; if (d.lie) c.setLineDash([26, 16]); c.beginPath(); c.roundRect(170, y, 740, 355, 28); c.fill(); c.stroke(); c.setLineDash([]);
    c.font = "900 46px Arial Black"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = "#cfd8ff"; c.fillText(d.head || (d.lie ? "SAYS WHO?" : "IN " + d.room), 540, y + 45);
    if (d.who) { c.save(); c.translate(d.thing ? 420 : 540, y + 250); c.scale(1.65, 1.65); LOOK.crew(c, { colour: d.col, name: "", state: "stand", phase: p.ph, facing: 1, zoom: 2, progress: 0 }); const w = WEARAT[d.wears]; if (w) wear(c, d.wears, w[0], w[1], 1); c.restore(); }
    if (d.thing) { c.save(); c.translate(d.who ? 660 : 540, y + 220); if (d.empty) { c.setLineDash([14, 12]); c.lineWidth = 8; c.strokeStyle = "#fff"; c.strokeRect(-80, -80, 160, 160); c.setLineDash([]); } else icon(c, d.thing, 2.1); c.restore(); }
    if (d.sort) { c.save(); wear(c, d.sort, 540, y + 220, 3.4); c.restore(); }
  }, box: () => [170, 1075, 910, 1430]
};
KINDS.eject = { draw(c, p) { LOOK.eject(c, { name: p.nm, colour: p.col, line: p.msg, p: p.p, t: p.ph }); }, box: full };
KINDS.ending = { draw(c, p) { LOOK.ending(c, { title: p.title, name: p.nm, colour: p.col, line: p.msg, p: p.p, t: p.ph, state: p.state }); if (WEARAT[p.wears]) { c.translate(540, 1000); c.scale(3.6, 3.6); const w = WEARAT[p.wears]; wear(c, p.wears, w[0], w[1], 1); } }, box: full };

PIECES.always.push(function (kit) {
  const W = kit.assets.world, L = W.length, person = {}; W.people.forEach(p => person[p.id] = p);
  const callOf = ev => kit.calls.find(c => String(c.target).split(" ")[0] === ev);
  // the moment a worker chose inside its caption, else the plain one
  const at = (ev, keys, plain) => { const c = callOf(ev); if (c) for (const k of keys) { const w = c.settings[k]; if (Number.isInteger(w) && w >= c.first && w <= c.last) return kit.t(w); } return plain; };
  const rowsOf = k => kit.calls.map(c => c.row && c.row[k]).filter(v => v && v.length);
  const texts = k => { for (const v of rowsOf(k)) return v; return []; };
  const glide = (id, key) => kit.to(id, { [key]: L }, 0, L, "linear");
  const add = (id, kind, props, t, how, dur) => kit.add(id, kind, { ph: 0, ...props }, t, { how: how || "none", dur: dur || 0 });
  add("cam", "cam", { cx: W.cam[0][1], cy: W.cam[0][2], z: W.cam[0][3], z_: 0 }, 0); kit.to("cam", { ph: L }, 0, L, "linear");
  let prev = 0; const keys = W.cam.slice(1).filter((k, i, a) => !(a[i + 1] && a[i + 1][0] - k[0] < 1.0));
  keys.forEach(([t, x, y, z]) => { const from = Math.max(prev, t - 1.2), dur = Math.max(1.0, t - from); kit.to("cam", { cx: x, cy: y, z }, from, dur, "inout"); prev = from + dur; });
  W.corridors.forEach((r, i) => add("corr" + i, "corr", { r, z: 1 }, 0));
  W.rooms.forEach(r => add("room_" + r.id, "room", { r, z: 2, tag: "room:" + r.id }, 0));
  W.people.forEach((p, i) => {
    const T = W.track[p.id], id = "p_" + p.id, gone = W.gone[p.id];
    add(id, "actor", { pid: p.id, col: p.colour, nm: p.name, wears: p.wears, wx: T[0][1], wy: T[0][2], st: "stand", facing: 1, prog: 0, z: 20 + i * 0.1, tag: "person:" + p.id }, 0); kit.to(id, { ph: L }, 0, L, "linear");
    for (let k = 1; k < T.length; k++) kit.to(id, { wx: T[k][1], wy: T[k][2] }, T[k - 1][0], Math.max(0.001, T[k][0] - T[k - 1][0]), "linear");
    W.state[p.id].slice(1).forEach(([t, st, f], k) => { kit.to(id, { st, facing: f }, t, 0); if (st === "task") { const nx = W.state[p.id][k + 2]; kit.to(id, { prog: 0 }, t, 0); if (nx) kit.to(id, { prog: 1 }, t + .01, nx[0] - t, "linear"); } });
    if (gone != null) kit.remove(id, gone, 0.05);
  });
  W.bodies.forEach(b => { const p = person[b.p]; add("body_" + b.p, "body", { pid: b.p, col: p.colour, nm: p.name, wx: b.x, wy: b.y, z: 12, tag: "body:" + b.p }, b.t0); kit.remove("body_" + b.p, b.t1, 0.1);
    add("flash_" + b.p, "flash", { wx: b.x, wy: b.y, p: 0, z: 60, tag: "hit" }, b.t0); kit.to("flash_" + b.p, { p: 1 }, b.t0, 0.9, "linear"); kit.remove("flash_" + b.p, b.t0 + 0.9, 0.05); });
  W.things.forEach(th => {
    const id = "thing_" + th.id; add(id, "item", { nm: th.name, wx: th.home[0], wy: th.home[1], holder: "", z: 25, tag: "thing:" + th.id }, 0);
    th.lies.slice(1).forEach(([t, xy]) => { if (xy) kit.to(id, { wx: xy[0], wy: xy[1], holder: "" }, t, 0); });
    W.holds.filter(h => h.thing === th.id).forEach(h => kit.to(id, { holder: h.who }, h.t0, 0));
  });
  const dead = (pid, t) => W.gone[pid] != null && W.gone[pid] <= t;
  W.lights.forEach(([a, b], i) => { add("dark" + i, "dark", { z: 40, tag: "dark" }, a, "fade", 0.3); kit.to("dark" + i, { ph: L }, a, L, "linear"); kit.remove("dark" + i, b, 0.3); });
  // the clues: a picture and a ring
  W.clues.forEach(c => {
    const t0 = at(c.event, ["see_word", "about_word", "begin_word", "move_word"], c.t0), t = Math.min(t0, c.t1 - 1.8), th = W.things.find(x => x.id === c.what), tag = "clue:" + c.id;
    if (c.kind === "piece left") { add("piece_" + c.id, "item", { sort: c.what, nm: c.what, wx: c.x, wy: c.y, holder: "", z: 14, tag: "clueobj:" + c.id }, c.from, "fade", 0.2); }
    if (c.kind === "empty place" && th) add("empty_" + c.id, "item", { empty: true, nm: "", wx: th.home[0], wy: th.home[1], holder: "", z: 13, tag: "clueobj:" + c.id }, t, "fade", 0.2);
    const onWho = c.who && c.kind !== "piece left";
    add("ring_" + c.id, "ring", { pid: onWho ? c.who : "", wx: c.x != null ? c.x : th ? th.home[0] : 0, wy: c.y != null ? c.y : th ? th.home[1] : 0, rad: onWho ? 100 : 72, z: 35, tag }, t, "fade", 0.2);
    kit.to("ring_" + c.id, { ph: L }, t, L, "linear"); kit.remove("ring_" + c.id, c.t1, 0.1);
  });
  // the list: claims and votes
  const titles = texts("board");
  W.boards.forEach((b, n) => {
    const data = t => {
      const votes = W.votes.filter(v => v.t <= t && v.t >= b.t0 - .1 && v.t < b.t1);
      const rows = W.people.map(p => { const mine = votes.filter(v => v.for === p.id); return { name: p.name, colour: p.colour, dead: dead(p.id, b.t0), voted: votes.some(v => v.voter === p.id), voters: mine.map(v => person[v.voter].colour), votes: mine.length, leading: false }; });
      const top = Math.max(...rows.map(r => r.votes)), tops = rows.filter(r => r.votes === top).length; rows.forEach(r => r.leading = top > 0 && tops === 1 && r.votes === top);
      return JSON.stringify({ title: (votes.length ? titles[1] : titles[0]) || (votes.length ? "VOTE" : "WHO WAS IT?"), rows });
    };
    const id = "board" + n; add(id, "board", { json: data(b.t0), p: 0, z: 50, tag: "vote list" }, b.t0); kit.to(id, { ph: L }, b.t0, L, "linear"); kit.to(id, { p: 1 }, b.t0, 0.35, "out");
    W.votes.filter(v => v.t >= b.t0 - .1 && v.t < b.t1).forEach(v => {
      const c = kit.calls.find(c => c.name === "Vote" && String(c.target).split(" ")[1] === v.voter && kit.t(c.first) <= v.t && kit.end(c.last) + 1.6 >= v.t);
      const w = c && c.settings.token_word, t = Number.isInteger(w) && w >= c.first && w <= c.last ? kit.t(w) : v.t;
      const list = W.votes.filter(x => x.t <= v.t); kit.to(id, { json: data(v.t) }, t, 0);
    });
    kit.remove(id, b.t1, 0.2);
  });
  const reasons = [];
  W.votes.forEach((v, k) => { const c = v.because.map(x => W.clues.find(q => q.id === x)).filter(Boolean).sort((a, b) => (b.who === v.for) - (a.who === v.for))[0]; const b = W.boards.find(b => v.t >= b.t0 - .1 && v.t < b.t1); if (c && b) reasons.push({ t0: v.t - .3, t1: Math.min(b.t1, v.t + 1.25), clue: c.id, lie: false, who: v.voter, vote: true }); });
  W.claims.concat(reasons).forEach((cl, i) => {
    const c = W.clues.find(x => x.id === cl.clue); if (!c) return;
    const who = c.who && person[c.who], th = W.things.find(x => x.id === c.what), room = W.rooms.find(r => r.id === c.room);
    const d = { head: cl.vote ? person[cl.who].name + " GOES BY" : "", lie: cl.lie, room: room.name, who: c.who || "", col: who ? who.colour : "", wears: who ? who.wears : "", thing: th ? th.name : "", empty: c.kind === "empty place", sort: c.kind === "piece left" ? c.what : "" };
    add("look" + i, "look", { json: JSON.stringify(d), z: 55, tag: "look back window" }, cl.t0 + (cl.vote ? .3 : .35), "fade", 0.2); kit.to("look" + i, { ph: L }, cl.t0, L, "linear"); kit.remove("look" + i, cl.t1 - .05, 0.1);
    if (c.who && !cl.vote) { const row = W.people.findIndex(p => p.id === c.who); add("mark" + i, "mark", { row, z: 56, tag: "marked row" }, cl.t0 + .5, "fade", 0.2); kit.remove("mark" + i, cl.t1 - .05, 0.1); }
  });
  const stripes = texts("stripe"); let na = 0;
  const rowOf = (ev, k) => { const c = callOf(ev); return c && c.row && c.row[k]; };
  W.overlays.forEach((o, i) => {
    const id = "over" + i, p = o.p && person[o.p], d = o.t1 - o.t0;
    if (o.kind === "alert") add(id, "alert", { msg: String(stripes[na++] || "SOMETHING IS WRONG").toUpperCase(), p: 0, z: 70, tag: "alarm stripe" }, o.t0);
    if (o.kind === "eject") add(id, "eject", { nm: p.name, col: p.colour, msg: String((rowOf(o.event, "truths") || [])[0] || p.name + " was thrown out."), p: 0, z: 70, tag: "typed truth" }, o.t0, "fade", 0.2);
    if (o.kind === "ending") add(id, "ending", { nm: p.name, col: p.colour, wears: p.wears, state: W.ending === "culprit gets away" || W.ending === "culprit equals others" ? (W.deed === "attack" ? "kill" : "walk") : "stand", title: String(rowOf(o.event, "verdict") || "THE END").toUpperCase(), msg: String(((kit.facts.find(f => f[0] === o.p) || []).slice(-1)[0] || "") + ".")   /* the end card: the truth column of the culprit, by code */, p: 0, z: 80, tag: "end card" }, o.t0, "fade", 0.3);
    kit.to(id, { ph: L }, o.t0, L, "linear"); kit.to(id, { p: 1 }, o.t0, o.kind === "ending" ? 1 : d, "linear"); if (o.kind !== "ending") kit.remove(id, o.t1, 0.2);
  });
  W.captions.forEach((c, i) => {
    const lines = kit.measure(c.text, 74) > 930 ? 2 : 1, h = lines * 82 + 44, y = 1650;
    kit.add("plate" + i, "rect", { x: 50, y: y - h / 2, w: 980, h, r: 30, fill: "#0b0e22", z: 90 }, c.t0, { how: "fade", dur: 0.12 });
    kit.add("cap" + i, "text", { x: 540, y, text: c.text, size: 74, color: "#ffffff", weight: "900", maxw: 930, z: 91 }, c.t0, { how: "fade", dur: 0.12 });
    const end = i + 1 < W.captions.length ? Math.min(c.t1, W.captions[i + 1].t0 - 0.02) : c.t1;
    const ending = W.overlays.find(o => o.kind === "ending");
    if (!(ending && i === W.captions.length - 1)) { kit.remove("plate" + i, end - 0.1, 0.1); kit.remove("cap" + i, end - 0.1, 0.1); }
  });
});
["Cast reveal", "Walk", "Task", "Power cut", "Power back", "Attack", "Unmask", "Hand over", "Find", "Alarm", "Testimony", "Look back", "Vote", "Thrown out", "Nobody goes", "Regroup", "Comes back", "Quiet place", "End card"].forEach(n => PIECES[n] = function () { });
