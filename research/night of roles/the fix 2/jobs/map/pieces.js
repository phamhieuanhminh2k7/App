(function(){
"use strict";
var D = Math.PI / 180, RE = 6371, S = {};
var COL = {one:"#f9c036", two:"#2fcb86", point:"#f74a3f", guest:"#b07afa", neutral:"#ffffff"};
var DIM = {one:"#968351", two:"#2c8476", guest:"#5b4a86", neutral:"#aebbd0"};
var ASLEEP = "#3e5476", NEAR = "#2c4264", AWAKE = ["#5f7ea5", "#7293ba", "#4e6b90"];
var WATER = "#6fa3dc", DARK = "#0F1117";

function clamp(v, a, b){ return Math.max(a, Math.min(b, v)); }
function hash(s){ var h = 2166136261, i; s = String(s); for(i = 0; i < s.length; i++){ h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } h ^= h >>> 13; h = Math.imul(h, 1540483477); h ^= h >>> 15; return (h >>> 0) / 4294967296; }
function wrap(d){ return ((d + 540) % 360) - 180; }
function vec(ll){ var a = ll[1] * D, o = ll[0] * D; return [Math.cos(a) * Math.cos(o), Math.cos(a) * Math.sin(o), Math.sin(a)]; }
function view(p, kit){
  var lo = p.lon * D, la = p.lat * D, sl = Math.sin(lo), cl = Math.cos(lo), sa = Math.sin(la), ca = Math.cos(la);
  return {R: RE * kit.W / Math.exp(p.lnw), cx: kit.W / 2, cy: kit.H * 0.40,
    e: [-sl, cl, 0], n: [-sa * cl, -sa * sl, ca], c: [ca * cl, ca * sl, sa]};
}
function dot3(a, b){ return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
function pv(V, v){
  var x = dot3(v, V.e), y = dot3(v, V.n), z = dot3(v, V.c);
  if(z < 0){ var l = Math.hypot(x, y) || 1; x /= l; y /= l; }
  return [V.cx + V.R * x, V.cy - V.R * y, z];
}
function pll(V, ll){ return pv(V, vec(ll)); }
function lerp(a, b, f){ return [a[0] + wrap(b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; }
function pathLen(pts){ var L = [0], i; for(i = 1; i < pts.length; i++) L.push(L[i-1] + Math.hypot(wrap(pts[i][0] - pts[i-1][0]) * Math.cos(pts[i][1] * D), pts[i][1] - pts[i-1][1])); return L; }
function along(pts, L, f){
  var d = clamp(f, 0, 1) * L[L.length-1], i = 1;
  while(i < L.length - 1 && L[i] < d) i++;
  return lerp(pts[i-1], pts[i], (d - L[i-1]) / ((L[i] - L[i-1]) || 1));
}
function resample(pts, n){ var L = pathLen(pts), o = [], i; for(i = 0; i < n; i++) o.push(along(pts, L, i / (n - 1))); return o; }
function inside(q, ring){
  var c = false, i, j;
  for(i = 0, j = ring.length - 1; i < ring.length; j = i++)
    if((ring[i][1] > q[1]) !== (ring[j][1] > q[1]) && q[0] < (ring[j][0] - ring[i][0]) * (q[1] - ring[i][1]) / (ring[j][1] - ring[i][1]) + ring[i][0]) c = !c;
  return c;
}

/* ---------- the world ---------- */
function ringArea(r){ var a = 0, i, j; for(i = 0, j = r.length - 1; i < r.length; j = i++) a += (r[j][0] * r[i][1] - r[i][0] * r[j][1]) * Math.cos((r[i][1] + r[j][1]) / 2 * D); return Math.abs(a) / 2 * 111.2 * 111.2; }
function prepare(kit){
  var C = kit.assets.world.countries;
  S.C = C; S.geo = {};
  Object.keys(C).forEach(function(code){
    var best = null, ba = -1, total = 0;
    var polys = C[code].polys.map(function(poly){
      var a = ringArea(poly[0]); total += a;
      if(a > ba){ ba = a; best = poly[0]; }
      return poly.map(function(r){
        var vs = r.map(vec), m = [0, 0, 0];
        vs.forEach(function(v){ m[0] += v[0]; m[1] += v[1]; m[2] += v[2]; });
        var l = Math.hypot(m[0], m[1], m[2]) || 1; m = [m[0]/l, m[1]/l, m[2]/l];
        var rad = 0; vs.forEach(function(v){ rad = Math.max(rad, Math.acos(clamp(dot3(v, m), -1, 1))); });
        return {v: vs, m: m, rad: rad};
      });
    });
    var ref = best[0][0], xs = best.map(function(q){ return ref + wrap(q[0] - ref); }), ys = best.map(function(q){ return q[1]; });
    var bb = [Math.min.apply(null, xs), Math.min.apply(null, ys), Math.max.apply(null, xs), Math.max.apply(null, ys)];
    S.geo[code] = {polys: polys, main: best, bb: bb, mid: [(bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2], area: total};
  });
}

/* ---------- facts and targets ---------- */
function factPoints(row){
  var i, c, pts;
  for(i = 1; i < row.length; i++){
    c = String(row[i]).trim();
    if(/^-?\d+(\.\d+)?\s*,\s*-?\d+(\.\d+)?(\s*;|$)/.test(c)){
      pts = c.split(";").map(function(s){ return s.split(",").map(Number); }).filter(function(q){ return q.length === 2 && isFinite(q[0]) && isFinite(q[1]); });
      return {pts: pts, col: i};
    }
  }
  return null;
}
function one(kit, tok){
  var t = tok.trim(), low = t.toLowerCase(), C = S.C, k, i;
  if(!t) return null;
  if(C[t]) return {type: "country", code: t, name: C[t].name};
  for(i = 0; i < kit.facts.length; i++){
    var row = kit.facts[i];
    if(String(row[0]).toLowerCase() !== low) continue;
    var m = row.join(" | ").match(/country\s+([A-Z]{2})/);
    if(m && C[m[1]]) return {type: "country", code: m[1], name: C[m[1]].name};
    var f = factPoints(row);
    if(f && f.pts.length) return {type: f.pts.length > 1 ? "course" : "point", pts: f.pts, id: row[0], name: f.pts.length > 1 ? "" : String(row[f.col + 1] || "")};
  }
  for(k in C) if(C[k].name && C[k].name.toLowerCase() === low) return {type: "country", code: k, name: C[k].name};
  return null;
}
function resolve(kit, target){
  var o = String(target || "").split(/[,;+]/).map(function(s){ return one(kit, s); }).filter(Boolean);
  if(!o.length && S.thing) o = [one(kit, S.thing)];
  return o;
}
function centre(it){
  if(it.type === "country") return S.geo[it.code].mid;
  if(it.type === "point") return it.pts[0];
  return along(it.pts, pathLen(it.pts), 0.5);
}
function boundsOf(items){
  var pts = [];
  items.forEach(function(it){
    if(it.type === "country"){ var b = S.geo[it.code].bb; pts.push([b[0], b[1]], [b[2], b[3]]); }
    else pts = pts.concat(it.pts);
  });
  if(!pts.length) pts = [[0, 0]];
  var ref = pts[0][0], xs = pts.map(function(q){ return ref + wrap(q[0] - ref); }), ys = pts.map(function(q){ return q[1]; });
  return [Math.min.apply(null, xs), Math.min.apply(null, ys), Math.max.apply(null, xs), Math.max.apply(null, ys)];
}
function isThing(code){ return code === S.thing; }
function sideOf(code){ return isThing(code) ? "point" : (S.sides[code] || null); }
function fillFor(code, bright){ var s = sideOf(code); if(!s) return AWAKE[0]; return (s === "point" || bright) ? COL[s] : DIM[s]; }
function textOf(call){ return (JSON.stringify(call.settings || {}) + " " + (call.idea || "")).toLowerCase(); }
function colourWord(text, dflt){
  var m = text.match(/"(?:colour|color|side|whose)[^"]*":\s*"(one|two|point|guest|neutral)/);
  return m ? COL[m[1]] : dflt;
}
function landing(call, kit){ var w = call.settings && call.settings.landing_word; return (typeof w === "number" && kit.words[w]) ? kit.t(w) : call.t0; }
function norm(s){ return String(s).toLowerCase().replace(/['’]s\b/g, "").replace(/[^\p{L}\p{N} ]/gu, "").trim(); }
function waterRow(kit, pts){
  var i, f;
  for(i = 0; i < kit.facts.length; i++){
    if(!/water|river/i.test(kit.facts[i].join(" "))) continue;
    f = factPoints(kit.facts[i]);
    if(!f || f.pts.length < 2) continue;
    if(!pts) return f.pts;
    var a = f.pts[0], b = f.pts[f.pts.length - 1], s = pts[0], e = pts[pts.length - 1];
    if((String(a) === String(s) && String(b) === String(e)) || (String(a) === String(e) && String(b) === String(s))) return f.pts;
  }
  return null;
}

/* ---------- camera ---------- */
function camFor(kit, items, level){
  var b = boundsOf(items), lat = (b[1] + b[3]) / 2, lon = wrap((b[0] + b[2]) / 2);
  var w = (b[2] - b[0]) * 111 * Math.cos(lat * D), h = (b[3] - b[1]) * 111, fit = Math.max(w / 0.7, h / 0.66), wide;
  if(level === "globe") return {lon: lon - 6, lat: clamp(lat * 0.6, -40, 40), lnw: Math.log(14000)};
  var near = S.thing && items.every(function(it){
    if(it.code) return it.code === S.thing;
    return it.pts.every(function(q){ return inside(q, S.geo[S.thing].main); });
  });
  if(near){
    var t = S.geo[S.thing].bb;
    lat = (t[1] + t[3]) / 2; lon = wrap((t[0] + t[2]) / 2);
    w = (t[2] - t[0]) * 111 * Math.cos(lat * D); h = (t[3] - t[1]) * 111;
    wide = clamp(Math.max(w / (level === "region" ? 0.46 : 0.52), h / 0.6), 350, 11000);
  } else if(level === "close") wide = clamp(fit * 1.05, 450, 11000);
  else if(level === "ground") wide = clamp(fit, 250, 9000);
  else wide = clamp(fit * 1.12, 800, 12000);
  if(level === "region" && wide < 9000) lat += 0.035 * (1920 / 1080) * wide / 111;
  return {lon: lon, lat: lat, lnw: Math.log(wide)};
}
function fits(kit, cam, items){
  var V = view(cam, kit), b = boundsOf(items);
  return [[b[0], b[1]], [b[2], b[3]], [b[0], b[3]], [b[2], b[1]]].every(function(q){
    var p = pll(V, q); return p[2] > 0 && p[0] > kit.W * 0.02 && p[0] < kit.W * 0.98 && p[1] > kit.H * 0.05 && p[1] < kit.H * 0.70;
  });
}
function drifted(cam, dt){
  if(cam.lnw > Math.log(9000)) return {lon: cam.lon + Math.min(20, 1.8 * dt), lat: cam.lat, lnw: cam.lnw};
  return {lon: cam.lon, lat: cam.lat, lnw: cam.lnw - Math.min(0.14, 0.018 * dt)};
}
function planCamera(kit){
  var calls = kit.calls.slice().sort(function(a, b){ return a.n - b.n; });
  var first = calls[0] || {settings: {}, target: ""};
  var opensGlobe = /globe/i.test(String(kit.head.opens || "")) || first.name === "Globe";
  var level = opensGlobe ? "globe" : ((first.settings || {}).view || "region");
  var start = camFor(kit, resolve(kit, opensGlobe ? S.thing : first.target), level);
  var cur = start, since = 0, moves = [];
  calls.forEach(function(c){
    var items = resolve(kit, c.target), st = c.settings || {}, text = textOf(c);
    var want = st.view && st.view !== "same" ? st.view : null;
    var now = drifted(cur, Math.max(0, c.t0 - since)), isGlobe = now.lnw > Math.log(9000), to = null;
    if(c.name === "Vehicle" && S.thing && !items.some(function(i){ return i.type === "course"; }) && items.some(function(i){ return i.code === S.thing; }))
      items = items.filter(function(i){ return i.code === S.thing; });
    if(c.name === "Travel") to = camFor(kit, items, want || "region");
    else if(c.name === "Globe"){
      if(!isGlobe) to = camFor(kit, items, "globe");
      else if(/turn/.test(text)) to = {lon: now.lon + 70, lat: now.lat, lnw: now.lnw};
    } else if(c.name !== "Stay"){
      var needs = /Owners|Outline|Size|Course|Vehicle|Moving/.test(c.name);
      if((needs && isGlobe) || (!isGlobe && !fits(kit, now, items)))
        to = camFor(kit, items, want && want !== "globe" ? want : "region");
      if(to && !fits(kit, to, items)) to = camFor(kit, items, "region");
    }
    if(!to) return;
    var t = Math.max(c.t0, since);
    if(t > kit.length - 0.5) return;
    var from = drifted(cur, Math.max(0, t - since));
    to.lon = from.lon + wrap(to.lon - from.lon);
    var dur = /whole/.test(String(st.pace)) ? clamp(c.t1 - t, 1.1, 2.6) : clamp(c.t1 - t, 1.1, 1.8);
    moves.push({t: t, end: t + dur, dur: dur, from: from, to: to, prev: cur, since: since});
    cur = to; since = t + dur;
  });
  return {start: start, moves: moves, last: cur, since: since};
}
function scheduleCamera(kit, plan){
  var at = 0, cam = plan.start;
  function hold(until){
    var dt = until - at; if(dt < 0.1) return;
    var d = drifted(cam, dt);
    kit.to("map", {lon: d.lon, lnw: d.lnw}, at, dt, "linear");
  }
  plan.moves.forEach(function(m){
    hold(m.t);
    var inward = m.to.lnw < m.from.lnw;
    kit.to("map", {lnw: m.to.lnw}, m.t, m.dur, "inout");
    kit.to("map", {lon: m.to.lon, lat: m.to.lat}, m.t, m.dur, inward ? "out" : "inout");
    at = m.end; cam = m.to;
  });
  hold(kit.length);
}
function nextMove(kit, t){ for(var i = 0; i < S.moves.length; i++) if(S.moves[i].t > t + 0.05) return S.moves[i].t; return kit.length + 2; }
function settle(t){ S.moves.forEach(function(m){ if(t > m.t - 0.1 && t < m.end) t = m.end; }); return t; }

/* ---------- labels ---------- */
function overlap(a, b){ return a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1]; }
function saidSpans(kit, text){
  var want = norm(text).split(/\s+/), out = [], i, j;
  if(!/\p{L}/u.test(want.join(""))) return out;
  function chunkOf(w){ for(var c = 0; c < S.chunks.length; c++) if(w >= S.chunks[c][0] && w <= S.chunks[c][1]) return c; return -1; }
  for(i = 0; i + want.length <= kit.words.length; i++){
    for(j = 0; j < want.length; j++) if(norm(kit.words[i + j].w) !== want[j]) break;
    if(j < want.length) continue;
    var a = chunkOf(i), b = chunkOf(i + want.length - 1);
    if(a < 0 || b < 0) continue;
    out.push([kit.t(S.chunks[a][0]), b + 1 < S.chunks.length ? kit.t(S.chunks[b + 1][0]) : kit.length + 2]);
  }
  return out;
}
function label(kit, id, ll, text, at, until, o){
  o = o || {};
  at = settle(at);
  var spans = saidSpans(kit, text), key = norm(text);
  if(!S.shown[key]){
    var t0 = at;
    spans = spans.filter(function(s){ return !(s[0] <= t0 + 0.4 && s[1] > t0); });
  }
  spans.forEach(function(s){ if(s[0] < at + 0.45 && s[1] > at) at = settle(s[1]); });
  var end = Math.min(until || kit.length + 2, nextMove(kit, at) - 0.25);
  if(end - at < 0.5 || at > kit.length - 0.3) return null;
  if(S.labels.some(function(l){ return l.text === text && l.t0 < end && l.t1 > at; })) return null;
  var size = o.size || 68, w = kit.measure(text, size) * 1.08 + 12;
  while(w > kit.W * 0.84 && size > 36){ size -= 4; w = kit.measure(text, size) * 1.08 + 12; }
  var V = view(kit.get("map", at + 0.05), kit), p = pll(V, ll);
  if(p[2] < 0.05) return null;
  var x = clamp(p[0], kit.W * 0.07 + w / 2, kit.W * 0.93 - w / 2);
  var offs = o.offs || [0, -95, 95, -190, 190, -285, 285, -380], y = null, box, i;
  for(i = 0; i < offs.length; i++){
    var yy = clamp(p[1] + offs[i], kit.H * 0.23, kit.H * 0.58);
    box = [x - w / 2, yy - size * 0.65, x + w / 2, yy + size * 0.65];
    if(!S.labels.some(function(l){ return l.t0 < end && l.t1 > at && overlap(l.box, box); })){ y = yy; break; }
  }
  if(y === null) return null;
  S.labels.push({text: text, t0: at, t1: end + 0.25, box: box});
  S.shown[key] = 1;
  var props = {a: 1, x: p[0], y: p[1], pin: ["map", ll], dx: x - p[0], dy: y - p[1], text: text, size: size, color: o.color || "#ffffff",
    align: "center", weight: o.weight || "bold", font: o.font || "Barlow Semi Condensed", outline: DARK, olw: 10, z: 60, strike: 0};
  kit.add(id, "text", props, at, {how: o.how || "drop", dur: 0.35});
  spans.forEach(function(s){
    if(s[0] <= at || s[0] >= end) return;
    kit.to(id, {a: 0}, s[0] - 0.1, 0.1);
    if(s[1] < end - 0.4) kit.to(id, {a: 1}, s[1], 0.15);
  });
  if(end <= kit.length) kit.remove(id, end, 0.25);
  return id;
}
function letters(call, kit){
  var s = String((call.row && call.row.letters) || "").trim();
  if(!s || /^Name$/.test(call.name)) return;
  var at = settle(landing(call, kit)), items = resolve(kit, call.target), it = items[items.length - 1];
  if(!/\d/.test(s)){
    var named = items.filter(function(q){ return q.name && q.name.toLowerCase() === s.toLowerCase(); })[0] || it;
    if(named) label(kit, "name_" + call.n, centre(named), s.toUpperCase(), at, null);
    return;
  }
  var until = nextMove(kit, at) - 0.25;
  kit.calls.forEach(function(c){ if(c.n > call.n && c.row && /\d/.test(c.row.letters || "")) until = Math.min(until, landing(c, kit) - 0.25); });
  if(until - at < 0.5) until = Math.min(kit.length + 2, at + 1.2);
  var year = /^\d{4}$/.test(s), side = items[0] && items[0].code ? sideOf(items[0].code) : null;
  var m = s.match(/^(\d+(?:\.\d+)?)(\s?\D{0,6})$/), id = "value_" + call.n;
  var size = year ? 170 : 140;
  while(kit.measure(s, size) > kit.W * 0.82 && size > 50) size -= 6;
  var props = {x: kit.W / 2, y: kit.H * 0.165, size: size, color: year && side ? COL[side] : "#ffffff", align: "center", weight: "900", outline: DARK, olw: 16, z: 70};
  if(m && !year){ props.num = 0; props.dec = (m[1].split(".")[1] || "").length; props.pre = ""; props.suf = m[2]; }
  else props.text = s;
  kit.add(id, "text", props, at, {how: "pop", dur: 0.3});
  if(m && !year) kit.to(id, {num: Number(m[1])}, at, 1.1, "out");
  if(until <= kit.length) kit.remove(id, until, 0.2);
}

/* ---------- flowing water ---------- */
function flow(kit, pts, at, until){
  if(at > kit.length - 0.3 || until - at < 0.5) return;
  var key = [String(pts[0]), String(pts[pts.length - 1])].sort().join("|"), k = -1, i;
  for(i = 0; i < S.flows.length; i++) if(S.flows[i].key === key) k = i;
  if(k < 0){
    k = S.flows.length; S.flows.push({key: key, path: resample(pts, 60)});
    var o = {}; o["fa" + k] = 0; o["fp" + k] = 0; kit.to("map", o, 0, 0.001);
    var p = {}; p["fp" + k] = kit.length - at; kit.to("map", p, at, kit.length - at, "linear");
  }
  var a = {}; a["fa" + k] = 1; kit.to("map", a, at, 0.3);
  if(until <= kit.length){ var f = {}; f["fa" + k] = 0; kit.to("map", f, until, 0.25); }
}
function drops(ctx, V, path, phase, alpha, W){
  var q = path.map(function(a){ return pll(V, a); }), L = [0], i;
  for(i = 1; i < q.length; i++) L.push(L[i-1] + Math.hypot(q[i][0] - q[i-1][0], q[i][1] - q[i-1][1]));
  var total = L[L.length - 1], gap = W * 0.07, r = W * 0.012, d, j = 1;
  if(total < 1) return;
  ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = WATER; ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 3;
  for(d = (phase * W * 0.12) % gap; d < total; d += gap){
    while(j < L.length - 1 && L[j] < d) j++;
    if(q[j][2] <= 0) continue;
    var f = (d - L[j-1]) / ((L[j] - L[j-1]) || 1);
    ctx.save();
    ctx.translate(q[j-1][0] + (q[j][0] - q[j-1][0]) * f, q[j-1][1] + (q[j][1] - q[j-1][1]) * f);
    ctx.rotate(Math.atan2(q[j][1] - q[j-1][1], q[j][0] - q[j-1][0]));
    ctx.beginPath(); ctx.arc(0, 0, r, -Math.PI * 0.65, Math.PI * 0.65); ctx.lineTo(-r * 2.1, 0); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.restore();
  }
  ctx.restore();
}

/* ---------- the map ---------- */
var grain = null;
function makeGrain(){
  var c = document.createElement("canvas"); c.width = c.height = 256;
  var g = c.getContext("2d"), d = g.createImageData(256, 256), i, h = 12345;
  for(i = 0; i < d.data.length; i += 4){ h = (Math.imul(h, 1103515245) + 12345) >>> 0; var v = (h >>> 16) & 255; d.data[i] = d.data[i+1] = d.data[i+2] = v > 127 ? 255 : 0; d.data[i+3] = 9; }
  g.putImageData(d, 0, 0); return c;
}
function addRing(path, V, vs){
  for(var i = 0; i < vs.length; i++){ var p = pv(V, vs[i]); if(i) path.lineTo(p[0], p[1]); else path.moveTo(p[0], p[1]); }
  path.closePath();
}
function line(ctx, V, pts, part, color, lw, alpha, dash){
  if(part <= 0.001 || alpha <= 0.01) return;
  var q = pts.map(function(a){ return pll(V, a); }), i, total = 0;
  for(i = 1; i < q.length; i++) total += Math.hypot(q[i][0] - q[i-1][0], q[i][1] - q[i-1][1]);
  var left = total * part;
  ctx.save(); ctx.globalAlpha = alpha; ctx.lineCap = "round"; ctx.lineJoin = "round";
  ctx.beginPath(); ctx.moveTo(q[0][0], q[0][1]);
  for(i = 1; i < q.length && left > 0; i++){
    var d = Math.hypot(q[i][0] - q[i-1][0], q[i][1] - q[i-1][1]), f = d > left ? left / d : 1;
    if(q[i][2] > 0) ctx.lineTo(q[i-1][0] + (q[i][0] - q[i-1][0]) * f, q[i-1][1] + (q[i][1] - q[i-1][1]) * f);
    else ctx.moveTo(q[i][0], q[i][1]);
    left -= d;
  }
  if(dash) ctx.setLineDash(dash);
  ctx.strokeStyle = color; ctx.globalAlpha = alpha * 0.3; ctx.lineWidth = lw * 2.6; ctx.stroke();
  ctx.globalAlpha = alpha; ctx.lineWidth = lw; ctx.stroke();
  ctx.restore();
}
function vehicle(ctx, type, carries){
  ctx.fillStyle = "#ffffff"; ctx.strokeStyle = DARK; ctx.lineWidth = 3;
  function box(x, y, w, h, c){ ctx.fillStyle = c || "#ffffff"; ctx.fillRect(x, y, w, h); ctx.strokeRect(x, y, w, h); }
  function poly(a){ ctx.beginPath(); a.forEach(function(q, i){ if(i) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  if(type === "plane") poly([[30,0],[6,-6],[-2,-32],[-12,-32],[-8,-6],[-22,-5],[-28,-14],[-32,-14],[-30,0],[-32,14],[-28,14],[-22,5],[-8,6],[-12,32],[-2,32],[6,6]]);
  else if(type === "ship") poly([[34,0],[16,-13],[-30,-13],[-30,13],[16,13]]);
  else if(type === "train"){ box(-44,-10,26,20); box(-14,-10,26,20); box(16,-11,30,22); }
  else if(type === "walker" || type === "rider" || type === "pack"){
    if(type !== "walker") box(-20,-9,40,18,"#aebbd0");
    ctx.fillStyle = "#ffffff"; ctx.beginPath(); ctx.arc(type === "pack" ? 26 : 0, 0, 11, 0, 7); ctx.fill(); ctx.stroke();
  } else { box(-30,-14,40,28,"#aebbd0"); box(12,-12,18,24); box(23,-9,4,18,"#2c4264"); }
  if(carries === "goods"){ box(-24,-8,14,16,"#fbde75"); box(-8,-8,14,16,"#aebbd0"); }
  if(carries === "people"){ [-20,-4].forEach(function(x){ ctx.fillStyle = "#ffffff"; ctx.beginPath(); ctx.arc(x,0,7,0,7); ctx.fill(); ctx.stroke(); }); }
  if(carries === "building") poly([[-26,12],[-26,-12],[-10,-12],[0,0],[-10,12]]);
}
var MAP = {
  draw: function(ctx, p, kit){
    var W = kit.W, H = kit.H, V = view(p, kit), R = V.R, wide = Math.exp(p.lnw), half = Math.hypot(W / 2, H * 0.6), i;
    ctx.save();
    ctx.fillStyle = "#000409"; ctx.fillRect(0, 0, W, H);
    if(R < half){ ctx.fillStyle = "#9fb2d0"; for(i = 0; i < 90; i++){ ctx.globalAlpha = 0.2 + 0.4 * hash("a" + i); ctx.fillRect(hash("x" + i) * W, hash("y" + i) * H, 3, 3); } ctx.globalAlpha = 1; }
    ctx.beginPath(); ctx.arc(V.cx, V.cy, R, 0, Math.PI * 2); ctx.fillStyle = "#0a1b30"; ctx.fill();
    var cap = half < R ? Math.asin(half / R) : Math.PI / 2;
    var shapes = [], land = new Path2D();
    Object.keys(S.geo).forEach(function(code){
      var path = new Path2D(), any = false;
      S.geo[code].polys.forEach(function(poly){
        var o = poly[0];
        if(Math.acos(clamp(dot3(o.m, V.c), -1, 1)) > cap + o.rad) return;
        if(!o.v.some(function(v){ return dot3(v, V.c) > 0; })) return;
        poly.forEach(function(r){ addRing(path, V, r.v); }); any = true;
      });
      if(any){ shapes.push([code, path]); land.addPath(path); }
    });
    ctx.lineJoin = "round";
    ctx.strokeStyle = "rgba(80,140,230,0.13)"; ctx.lineWidth = 18; ctx.stroke(land);
    ctx.strokeStyle = "rgba(100,165,245,0.24)"; ctx.lineWidth = 7; ctx.stroke(land);
    shapes.forEach(function(s){
      var c = p["c_" + s[0]] || ASLEEP;
      if(String(c).toLowerCase() === ASLEEP && wide < 6000) c = NEAR;
      ctx.fillStyle = c; ctx.fill(s[1], "evenodd");
      ctx.strokeStyle = "rgba(205,220,240,0.42)"; ctx.lineWidth = 1.6; ctx.stroke(s[1]);
    });
    var step = wide < 1500 ? 2 : wide < 5000 ? 5 : 15, span = Math.min(90, cap / D + step), la, lo;
    var lat0 = Math.round(p.lat / step) * step, lon0 = Math.round(p.lon / step) * step, lspan = Math.min(180, span / Math.max(0.2, Math.cos(p.lat * D)));
    ctx.strokeStyle = "rgba(190,210,240,0.07)"; ctx.lineWidth = 1.5; ctx.beginPath();
    function grat(a, first){ var q = pll(V, a); if(q[2] <= 0) return true; if(first) ctx.moveTo(q[0], q[1]); else ctx.lineTo(q[0], q[1]); return false; }
    var br;
    for(la = lat0 - Math.ceil(span / step) * step; la <= lat0 + span; la += step){ if(Math.abs(la) >= 90) continue; br = true; for(lo = -lspan; lo <= lspan; lo += step) br = grat([lon0 + lo, la], br); }
    for(lo = lon0 - Math.ceil(lspan / step) * step; lo <= lon0 + lspan; lo += step){ br = true; for(la = -span; la <= span; la += step) br = grat([lo, clamp(lat0 + la, -89, 89)], br); }
    ctx.stroke();
    /* copies at true size */
    S.sizes.forEach(function(z, k){
      var n = p["cop" + k] || 0, al = p["copa" + k] || 0;
      if(n <= 0 || al <= 0.01) return;
      for(var j = 0; j < Math.min(z.spots.length, Math.ceil(n)); j++){
        var f = clamp(n - j, 0, 1), c = z.spots[j], path = new Path2D();
        z.shape.forEach(function(d, m){
          var lat = c[1] + d[1] * f / 111.2, q = pll(V, [c[0] + d[0] * f / (111.2 * Math.cos(lat * D)), lat]);
          if(m) path.lineTo(q[0], q[1]); else path.moveTo(q[0], q[1]);
        });
        path.closePath(); ctx.globalAlpha = al * 0.9; ctx.fillStyle = z.color; ctx.fill(path);
        ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 2; ctx.stroke(path); ctx.globalAlpha = 1;
      }
    });
    S.outlines.forEach(function(code){
      var part = p["o_" + code] || 0, al = p["oa_" + code] || 0;
      if(part > 0 && al > 0) line(ctx, V, S.geo[code].main.concat([S.geo[code].main[0]]), part, p["oc_" + code], 9, al);
    });
    S.courses.forEach(function(c, k){
      var part = p["k" + k] || 0, al = p["ka" + k] || 0, mo = p["km" + k] || 0, pts = c.pts;
      if(c.other && mo > 0){
        var a = resample(c.pts, 40), b = resample(c.other, 40);
        pts = a.map(function(q, j){ return lerp(q, b[j], mo); });
        ctx.globalAlpha = 0.25 * mo * al; ctx.fillStyle = "#ffffff"; ctx.beginPath();
        a.concat(pts.slice().reverse()).forEach(function(q, j){ var s = pll(V, q); if(j) ctx.lineTo(s[0], s[1]); else ctx.moveTo(s[0], s[1]); });
        ctx.fill(); ctx.globalAlpha = 1;
        if(c.second) line(ctx, V, c.pts, part, p["kc" + k], 9, al);
      }
      line(ctx, V, pts, part, p["kc" + k], 10, al, (p["kb" + k] || 0) > 0.5 ? [40, 30] : null);
    });
    S.streams.forEach(function(m, k){
      var f = p["m" + k] || 0, al = p["ma" + k] || 0;
      if(al <= 0.01) return;
      var a0 = pll(V, m.path[0]);
      ctx.globalAlpha = al; ctx.setLineDash([12, 10]); ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(a0[0], a0[1], 46, 0, 7); ctx.stroke(); ctx.setLineDash([]);
      for(var j = 0; !m.water && j < 28; j++){
        var t = m.once ? clamp(f, 0, 1) : clamp(f * 1.8 - j / 28 * 0.8, 0, 1);
        var q = pll(V, along(m.path, m.L, t)), ang = hash("m" + j) * 6.283, r = hash("r" + j) * 34;
        ctx.fillStyle = m.color; ctx.strokeStyle = DARK; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.arc(q[0] + Math.cos(ang) * r, q[1] + Math.sin(ang) * r, 9, 0, 7); ctx.fill(); ctx.stroke();
      }
      ctx.globalAlpha = 1;
    });
    S.flows.forEach(function(m, k){
      var al = p["fa" + k] || 0;
      if(al > 0.01) drops(ctx, V, m.path, p["fp" + k] || 0, al, W);
    });
    S.rides.forEach(function(v, k){
      var f = p["v" + k] || 0, al = p["va" + k] || 0;
      if(al <= 0.01) return;
      if(v.trail) line(ctx, V, v.pts, p["vt" + k] || 0, "#ffffff", 5, al * 0.8, [16, 14]);
      var gap = v.queue ? 0.28 : 0.14;
      for(var j = v.count - 1; j >= 0; j--){
        var raw = f * (1 + (v.count - 1) * gap) - j * gap;
        if(v.queue && raw <= 0) continue;
        var t = clamp(raw, 0, v.queue ? 1 - j * 0.2 : 1);
        var a = pll(V, along(v.pts, v.L, t)), a1 = pll(V, along(v.pts, v.L, Math.max(0, t - 0.01))), a2 = pll(V, along(v.pts, v.L, Math.min(1, t + 0.01)));
        ctx.save(); ctx.globalAlpha = al; ctx.translate(a[0], a[1]); ctx.rotate(Math.atan2(a2[1] - a1[1], a2[0] - a1[0])); ctx.scale(W / 1080 * 1.5, W / 1080 * 1.5); vehicle(ctx, v.type, v.carries); ctx.restore();
      }
    });
    if(!grain) grain = makeGrain();
    ctx.fillStyle = ctx.createPattern(grain, "repeat"); ctx.fillRect(0, 0, W, H);
    var g = ctx.createRadialGradient(W / 2, H * 0.45, W * 0.45, W / 2, H * 0.45, H * 0.66);
    g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,0.45)");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.restore();
  },
  box: function(){ return [0, 0, 1080, 1920]; },
  project: function(p, point){
    var W = 1080, H = 1920, q = pll(view(p, {W: W, H: H}), point);
    return [q[0], q[1]];
  }
};
MAP.parts = function(p, kit){ var out = [], kit_look = kit.look; Object.keys(S.geo).forEach(function(code){ var c = String(p["c_" + code] || ""); if(c && ["one","two","point","guest","one_dim","two_dim"].some(function(n){ return String(kit_look[n] || "").toLowerCase() === c.toLowerCase(); })) out.push({key: "c_" + code, name: "the country " + (S.geo[code].name || code), colour: c}); }); return out; };
KINDS.map = MAP;
KINDS.mapdot = {
  draw: function(ctx, p){
    var f = p.phase - Math.floor(p.phase);
    ctx.save(); var base = ctx.globalAlpha;
    ctx.globalAlpha = base * (1 - f); ctx.strokeStyle = p.color; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.arc(p.x, p.y, p.r * (1 + 2.2 * f), 0, 7); ctx.stroke();
    ctx.globalAlpha = base; ctx.fillStyle = p.color; ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 7); ctx.fill();
    ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 5; ctx.stroke(); ctx.restore();
  },
  box: function(p){ return [p.x - p.r, p.y - p.r, p.x + p.r, p.y + p.r]; },
  project: function(p){ return [p.x, p.y]; }
};

/* ---------- what stands before all calls ---------- */
PIECES.always.push(function(kit){
  S = {labels: [], courses: [], rides: [], streams: [], flows: [], sizes: [], outlines: [], sides: {}, moves: [], chunks: [], shown: {}};
  prepare(kit);
  MAP.box = function(){ return [0, 0, kit.W, kit.H]; };
  var th = String(kit.head.thing || "");
  var m = th.match(/\b([A-Z]{2})\b/);
  S.thing = m && S.C[m[1]] ? m[1] : null;
  String(kit.head.sides || "").replace(/(one|two|guest)\s*=\s*([A-Z]{2})/g, function(a, s, c){ S.sides[c] = s; return a; });
  var codes = {};
  kit.calls.forEach(function(c){ resolve(kit, c.target).forEach(function(it){ if(it.code) codes[it.code] = 1; }); });
  if(S.thing) codes[S.thing] = 1;
  S.outlines = Object.keys(codes);
  var plan = planCamera(kit);
  S.moves = plan.moves;
  var props = {lon: plan.start.lon, lat: plan.start.lat, lnw: plan.start.lnw, z: 0};
  var awake = /awake/i.test(String(kit.head.opens || "")) && !kit.calls.some(function(c){ return c.name === "Globe"; });
  Object.keys(S.C).forEach(function(c){ props["c_" + c] = awake ? AWAKE[Math.floor(hash(c) * 3)] : ASLEEP; });
  S.outlines.forEach(function(c){ props["o_" + c] = 0; props["oa_" + c] = 0; props["oc_" + c] = "#ffffff"; });
  kit.add("map", "map", props, 0, {how: "none"});
  scheduleCamera(kit, plan);

  var far = Math.log(9000), landT = plan.start.lnw < far ? 0.2 : null;
  if(landT === null) for(var i = 0; i < plan.moves.length; i++) if(plan.moves[i].to.lnw < far){ landT = plan.moves[i].t + plan.moves[i].dur * 0.6; break; }

  var thingAt = landT;
  if(S.thing){
    var first = norm(th.split(/[,=]/)[0].trim().split(/\s+/)[0]);
    var w = kit.words.filter(function(x){ return norm(x.w) === first; })[0];
    if(w) thingAt = landT === null ? w.s : Math.min(w.s, landT);
    if(thingAt !== null){ var o = {}; o["c_" + S.thing] = COL.point; kit.to("map", o, thingAt, 0.5); }
  }
  if(landT !== null) Object.keys(S.sides).forEach(function(code){
    if(code === S.thing || !S.C[code]) return;
    var owned = kit.calls.some(function(c){
      if(c.name !== "Owners") return false;
      var t = landing(c, kit);
      return t < landT + 5 && resolve(kit, c.target).some(function(it){ return it.code === code; });
    });
    if(owned) return;
    var at = landT, spans = String(S.C[code].name || "");
    var name = norm(spans).split(/\s+/)[0];
    kit.words.some(function(x){ if(x.s >= landT && x.s < landT + 3 && norm(x.w) === name){ at = x.s; return true; } return false; });
    var q = {}; q["c_" + code] = DIM[S.sides[code]]; kit.to("map", q, at, 0.7);
  });

  var pairs = [];
  kit.calls.forEach(function(c){ ((c.row && c.row.captions) || []).forEach(function(q){ pairs.push(q); }); });
  pairs.sort(function(a, b){ return a[0] - b[0] || a[1] - b[1]; });
  var chunks = [], next = 0, n = kit.words.length;
  function fill(to){ while(next < to){ var e = Math.min(next + 2, to) - 1; chunks.push([next, e]); next = e + 1; } }
  pairs.forEach(function(q){
    if(q[1] < next || q[0] >= n) return;
    fill(q[0]);
    var a = Math.max(q[0], next), b = Math.min(q[1], n - 1);
    chunks.push([a, b]); next = b + 1;
  });
  fill(n);
  S.chunks = chunks;
  chunks.forEach(function(q, i){
    var text = kit.words.slice(q[0], q[1] + 1).map(function(x){ return x.w; }).join(" ");
    var size = 74; while(kit.measure(text, size) > kit.W * 0.84 && size > 50) size -= 3;
    var pr = {text: text, size: size};
    if(!i) kit.add("caption", "text", {x: kit.W / 2, y: kit.H * 0.645, text: text, size: size, color: "#ffffff", align: "center", weight: "900", font: "Noto Sans", outline: DARK, olw: 14, maxw: kit.W * 0.86, z: 100}, kit.t(q[0]), {how: "pop", dur: 0.12});
    else kit.to("caption", pr, kit.t(q[0]), 0.001);
  });
});

/* ---------- the pieces ---------- */
PIECES["Globe"] = function(call, kit){
  var text = textOf(call), items = resolve(kit, call.target), named = {};
  items.forEach(function(it){ if(it.code) named[it.code] = 1; });
  var codes = Object.keys(S.C), sleep = /put to sleep|go dark/.test(text), some = /wake some/.test(text);
  var but = /all but|stays dark|except/.test(text);
  if(!/stand still|"turn/.test(text) || /wake|light/.test(text)){
    var at = call.t0, spread = clamp(call.t1 - call.t0, 0.8, 2.2);
    codes.forEach(function(c){
      if(but && named[c]) return;
      if(some && !named[c]) return;
      var o = {}; o["c_" + c] = sleep ? ASLEEP : (some ? fillFor(c, true) : AWAKE[Math.floor(hash(c) * 3)]);
      kit.to("map", o, at + hash("w" + c) * spread, 0.35);
    });
  }
  letters(call, kit);
};

PIECES["Stay"] = function(call, kit){
  var i, pts = waterRow(kit, null);
  if(pts) for(i = call.first; i <= call.last && kit.words[i]; i++){
    if(norm(kit.words[i].w) === "water"){
      var at = settle(kit.t(i));
      flow(kit, pts, at, nextMove(kit, at) - 0.2);
      break;
    }
  }
  letters(call, kit);
};

PIECES["Travel"] = function(call, kit){ letters(call, kit); };

PIECES["Marker"] = function(call, kit){
  var text = textOf(call), items = resolve(kit, call.target), at = settle(landing(call, kit));
  var st = call.settings || {}, goes = /fade|gone|drain/.test(String(st.out));
  var several = /several|one by one|drops|dots/.test(text), it = items[items.length - 1];
  if(!it){ kit.fault("Marker call " + call.n + " has no place to find."); return; }
  var spots = [];
  if(several && it.code){
    var g = S.geo[it.code], b = g.bb, k;
    for(k = 0; k < 300 && spots.length < 7; k++){
      var q = [b[0] + hash(call.n + "x" + k) * (b[2] - b[0]), b[1] + hash(call.n + "y" + k) * (b[3] - b[1])];
      if(inside(q, g.main)) spots.push(q);
    }
  } else if(several && items.length > 1) spots = items.map(centre);
  if(!spots.length) spots = [centre(it)];
  var many = spots.length > 1;
  var color = colourWord(text, many ? "#ffffff" : (it.code ? COL[sideOf(it.code) || "point"] : COL.point));
  var end = Math.min(nextMove(kit, at) - 0.2, goes ? Math.max(call.t1, at + 0.7) : kit.length + 2);
  var gap = many ? Math.min(0.35, Math.max(0.1, (call.t1 - at) / (spots.length + 1))) : 0;
  spots.forEach(function(ll, i){
    var id = "dot_" + call.n + "_" + i, t = at + i * gap;
    if(t > end - 0.3) return;
    var p = pll(view(kit.get("map", t), kit), ll);
    kit.add(id, "mapdot", {x: p[0], y: p[1], pin: ["map", ll], r: many ? 14 : 24, color: color, phase: 0, z: 40}, t, {how: many ? "drop" : "pop", dur: 0.3});
    var life = Math.min(end, kit.length) - t;
    kit.to(id, {phase: life * 0.9}, t, life, "linear");
    if(end <= kit.length) kit.remove(id, many && goes ? Math.min(end, t + 1.4) : end, 0.2);
  });
  if(/question/.test(text) && !/\?/.test((call.row || {}).letters || ""))
    label(kit, "ask_" + call.n, spots[0], "?", at, end, {size: 130, weight: "900", offs: [-110, 120, -210]});
  else if(/dot with name/.test(text) && it.name && !((call.row || {}).letters))
    label(kit, "dotname_" + call.n, spots[0], it.name.toUpperCase(), at, end, {offs: [-90, 90, -180, 180]});
  letters(call, kit);
};

PIECES["Owners"] = function(call, kit){
  var text = textOf(call), items = resolve(kit, call.target).filter(function(i){ return i.code; });
  if(!items.length){ kit.fault("Owners call " + call.n + " names no area that the map knows."); return; }
  var at = landing(call, kit), bright = /bright/.test(text) && !/dimmed/.test(text);
  var st = Object.assign({}, call.settings || {}); delete st["in"]; delete st.out;
  var what = (JSON.stringify(st) + " " + (call.idea || "")).toLowerCase();
  var drain = /\bdrain(s|ed)?\b|\blos(e|es|t)\b|\bbare\b/.test(what);
  items.forEach(function(it, i){
    var o = {}, col = colourWord(text, fillFor(it.code, bright));
    if(drain) col = ASLEEP;
    else if(/change hands/.test(text) && !/"(colour|color|side|whose)/.test(text)) col = COL.guest;
    o["c_" + it.code] = col;
    kit.to("map", o, at + i * 0.25, 0.9);
    if(/names on/.test(text) && !(call.row || {}).letters) label(kit, "own_" + call.n + "_" + i, centre(it), it.name.toUpperCase(), at + 0.3, null);
  });
  letters(call, kit);
};

function ring(kit, code, color, at, goes, end){
  var o = {};
  if(!goes){
    kit.to("map", (o["o_" + code] = 0, o["oc_" + code] = color, o), Math.max(0, at - 0.02), 0.001);
    var a = {}; a["oa_" + code] = 1; kit.to("map", a, at, 0.15);
    var p = {}; p["o_" + code] = 1; kit.to("map", p, at, 1.2, "inout");
  }
  if(goes || end <= kit.length){ var f = {}; f["oa_" + code] = 0; kit.to("map", f, goes ? at : end, 0.3); }
}
PIECES["Outline"] = function(call, kit){
  var text = textOf(call), items = resolve(kit, call.target).filter(function(i){ return i.code; });
  if(!items.length){ kit.fault("Outline call " + call.n + " names no area that the map knows."); return; }
  var at = settle(landing(call, kit));
  if(at > call.t1 - 0.3) at = settle(call.t0);
  items.forEach(function(it){
    var side = sideOf(it.code), color = colourWord(text, side && side !== "point" ? COL[side] : "#ffffff");
    var end = Math.min(nextMove(kit, at) - 0.2, /fade|gone/.test(String((call.settings || {}).out)) ? call.t1 + 0.3 : kit.length + 2);
    ring(kit, it.code, color, at, /"goes/.test(text), end);
  });
  letters(call, kit);
};

PIECES["Name"] = function(call, kit){
  var text = textOf(call), items = resolve(kit, call.target), it = items[0];
  if(!it){ kit.fault("Name call " + call.n + " has no place for its name."); return; }
  var s = String((call.row && call.row.letters) || (call.settings || {}).name || it.name || "").trim();
  if(!s){ kit.fault("Name call " + call.n + " has no name to write."); return; }
  var water = /"water/.test(text), at = landing(call, kit);
  var o = water ? {color: WATER, font: "Gelasio", weight: "italic", size: 70} : {};
  var alive = S.labels.filter(function(l){ return l.text === (water ? s : s.toUpperCase()) && l.t0 <= at && l.t1 > at; }).length;
  if(alive) return;
  var until = /fade|gone/.test(String((call.settings || {}).out)) ? call.t1 + 0.3 : null;
  var id = label(kit, "name_" + call.n, centre(it), water ? s : s.toUpperCase(), at, until, o);
  if(id && /cross/.test(text)) kit.to(id, {strike: 1, strikeColor: COL.point}, settle(at) + 0.5, 0.5);
};

PIECES["Size against size"] = function(call, kit){
  var text = textOf(call), items = resolve(kit, call.target).filter(function(i){ return i.code; });
  if(items.length < 2){ kit.fault("Size against size call " + call.n + " needs two areas."); return; }
  function area(code){
    var i, m;
    for(i = 0; i < kit.facts.length; i++){
      var s = kit.facts[i].join(" | ");
      if(new RegExp("country\\s+" + code + "\\b").test(s) && (m = s.match(/area\s+([\d.]+)\s*km/))) return Number(m[1]);
    }
    return S.geo[code].area;
  }
  items.sort(function(a, b){ return area(a.code) - area(b.code); });
  var small = items[0].code, big = items[items.length - 1].code, G = S.geo[small], B = S.geo[big];
  var given = String((call.row || {}).letters || "").match(/(\d+(\.\d+)?)/);
  var count = clamp(Math.floor(given ? Number(given[1]) : area(big) / area(small)), 1, 200);
  var single = /lay over|side by side/.test(text);
  var mid = G.mid, shape = G.main.map(function(q){ return [wrap(q[0] - mid[0]) * 111.2 * Math.cos(q[1] * D), (q[1] - mid[1]) * 111.2]; });
  var spots = [];
  if(single) spots = [/side by side/.test(text) ? [B.bb[2] + (G.bb[2] - G.bb[0]), B.mid[1]] : B.mid];
  else {
    var step = Math.sqrt(area(big) / count) * 1.15, tries = 0;
    while(tries++ < 60){
      spots = [];
      var dy = step / 111.2, lat, lon;
      for(lat = B.bb[3] - dy / 2; lat > B.bb[1]; lat -= dy){
        var dx = step / (111.2 * Math.cos(lat * D));
        for(lon = B.bb[0] + dx / 2; lon < B.bb[2]; lon += dx) if(inside([lon, lat], B.main)) spots.push([lon, lat]);
      }
      if(spots.length >= count) break;
      step *= 0.96;
    }
    spots = spots.slice(0, count);
  }
  var k = S.sizes.length, side = sideOf(small);
  S.sizes.push({spots: spots, shape: shape, color: side ? COL[side] : "#ffffff"});
  var at = settle(landing(call, kit)), dur = clamp(spots.length / 12, 0.8, 2.8), end = nextMove(kit, at) - 0.25;
  if(end - at < dur + 0.3) dur = Math.max(0.5, end - at - 0.3);
  var a = {}; a["cop" + k] = 0; a["copa" + k] = 0; kit.to("map", a, 0, 0.001);
  var b = {}; b["copa" + k] = 1; kit.to("map", b, at, 0.15);
  var c = {}; c["cop" + k] = spots.length; kit.to("map", c, at, dur, "linear");
  if(end <= kit.length){ var f = {}; f["copa" + k] = 0; kit.to("map", f, end, 0.25); }
  ring(kit, big, "#ffffff", at, false, end);
  if(!/times not shown/.test(text)) letters(call, kit);
};

function routeBetween(kit, items){
  var c = items.filter(function(i){ return i.type === "course"; })[0];
  if(c) return {pts: c.pts, real: true};
  if(items.length < 2) return null;
  var a = centre(items[0]), b = centre(items[items.length - 1]), i;
  function near(p, q){ return Math.hypot(wrap(p[0] - q[0]), p[1] - q[1]) < 0.8; }
  for(i = 0; i < kit.facts.length; i++){
    var f = factPoints(kit.facts[i]);
    if(!f || f.pts.length < 2) continue;
    var s = f.pts[0], e = f.pts[f.pts.length - 1];
    if(near(s, a) && near(e, b)) return {pts: f.pts, real: true};
    if(near(e, a) && near(s, b)) return {pts: f.pts.slice().reverse(), real: true};
  }
  return {pts: [a, b], real: false};
}

function outward(kit, items, at){
  var a = items.filter(function(i){ return i.code === S.thing; })[0] || items.filter(function(i){ return i.code; })[0];
  if(!a) return null;
  var b = items.filter(function(i){ return i !== a; })[0];
  var from = centre(a), to = b ? centre(b) : [from[0] - 1, from[1]];
  var dx = wrap(to[0] - from[0]), dy = to[1] - from[1], d = Math.hypot(dx, dy);
  if(d < 0.01){ dx = -1; dy = 0; d = 1; }
  dx /= d; dy /= d;
  var g = S.geo[a.code], step = Math.max(g.bb[2] - g.bb[0], g.bb[3] - g.bb[1]) / 60, exit = step, i;
  for(i = 1; i < 200; i++){ exit = i * step; if(!inside([from[0] + dx * exit, from[1] + dy * exit], g.main)) break; }
  var reach = exit * 2.6, V = view(kit.get("map", at + 0.1), kit);
  function end(){ return [from[0] + dx * reach, from[1] + dy * reach]; }
  for(i = 0; i < 20 && reach > exit * 1.3; i++){
    var p = pll(V, end());
    if(p[0] > kit.W * 0.1 && p[0] < kit.W * 0.9 && p[1] > kit.H * 0.12 && p[1] < kit.H * 0.60) break;
    reach *= 0.93;
  }
  return [from, end()];
}

PIECES["Vehicle"] = function(call, kit){
  var text = textOf(call), items = resolve(kit, call.target), r = routeBetween(kit, items);
  var at = settle(call.t0), st = call.settings || {}, dur = clamp(call.t1 - at, 1.5, 4);
  var pts = r ? r.pts : null, real = !!(r && r.real);
  if(!real){
    var out = outward(kit, items, at);
    if(out){ pts = out; kit.fault("Vehicle call " + call.n + " has no real course; it rides a straight dashed line outward."); }
  }
  if(!pts){ kit.fault("Vehicle call " + call.n + " has no course to ride."); return; }
  var said = text.match(/plane|ship|train|truck|walker|rider|pack/);
  var carries = text.match(/"carries[^"]*":\s*"(goods|people|building)/);
  var k = S.rides.length;
  S.rides.push({pts: pts, L: pathLen(pts), type: said ? said[0] : "truck", carries: carries ? carries[1] : "", count: !real ? 4 : (/a line|"line/.test(text) ? 3 : 1), queue: !real, trail: !/trail off|"trail":\s*(false|"off)/.test(text)});
  var o = {}; o["v" + k] = 0; o["va" + k] = 0; o["vt" + k] = 0; kit.to("map", o, 0, 0.001);
  var s = {}; s["va" + k] = 1; kit.to("map", s, at, 0.2);
  function go(v, t, d, trail){ var q = {}; q["v" + k] = v; if(trail) q["vt" + k] = v; kit.to("map", q, t, d, real ? "inout" : "linear"); }
  var far = /stops short/.test(text) ? 0.65 : 1;
  if(/comes back/.test(text)){ go(far, at, dur / 2, true); go(0, at + dur / 2, dur / 2); }
  else if(/again and again/.test(text)){ go(1, at, dur / 2, true); var z = {}; z["v" + k] = 0; kit.to("map", z, at + dur / 2, 0.001); go(1, at + dur / 2 + 0.01, dur / 2 - 0.01); }
  else go(far, at, dur, true);
  var end = Math.min(nextMove(kit, at) - 0.2, /fade|gone/.test(String(st.out)) ? at + dur + 0.2 : kit.length + 2);
  if(end <= kit.length){ var f = {}; f["va" + k] = 0; kit.to("map", f, end, 0.3); }
  letters(call, kit);
};

PIECES["Course"] = function(call, kit){
  var text = textOf(call), items = resolve(kit, call.target);
  var lines = items.filter(function(i){ return i.type === "course"; }).map(function(i){ return {id: i.id, pts: i.pts}; });
  if(!lines.length) lines = items.filter(function(i){ return i.code; }).map(function(i){ return {id: i.code, pts: S.geo[i.code].main.concat([S.geo[i.code].main[0]])}; });
  if(!lines.length && items.length > 1){ var r = routeBetween(kit, items); if(r.real) lines = [{id: call.target, pts: r.pts}]; }
  if(!lines.length){ kit.fault("Course call " + call.n + " has no real course to draw."); return; }
  var at = settle(call.t0), dur = clamp(call.t1 - at, 1, 2);
  var erase = /"erase|erased/.test(text), move = /"move|moved/.test(text), brk = /"break|broken/.test(text);
  var trace = /trace/.test(text), second = /second course/.test(text);
  var color = colourWord(text, "#ffffff");
  var main = lines[0], k = -1, i;
  for(i = 0; i < S.courses.length; i++) if(S.courses[i].id === main.id) k = i;
  var fresh = k < 0;
  if(fresh){
    k = S.courses.length; S.courses.push({id: main.id, pts: main.pts, other: null, second: false});
    var o = {}; o["k" + k] = 0; o["ka" + k] = 0; o["kc" + k] = color; o["km" + k] = 0; o["kb" + k] = 0; kit.to("map", o, 0, 0.001);
  }
  function set(key, v, t, d){ var q = {}; q[key + k] = v; kit.to("map", q, t, d); }
  if(fresh){ set("ka", 1, at, 0.15); if(erase) set("k", 1, at, 0.1); else set("k", 1, at, dur); }
  else set("kc", color, at, 0.4);
  if((move || second) && lines[1]){ S.courses[k].other = lines[1].pts; S.courses[k].second = second; set("km", 1, fresh ? at + dur : at, dur); }
  else if(move || second) kit.fault("Course call " + call.n + " has only one course, so nothing moves or lies beside it.");
  if(erase) set("k", 0, at + 0.15, dur);
  if(brk) set("kb", 1, at + (fresh ? dur : 0), 0.3);
  if(trace) set("ka", 0.35, at + (fresh ? dur : 0), 0.6);
  else if(!fresh && !erase) set("ka", 1, at, 0.3);
  if(!erase && !brk && waterRow(kit, main.pts)) flow(kit, main.pts, at + dur, kit.length + 2);
  letters(call, kit);
};

PIECES["Moving away"] = function(call, kit){
  var text = textOf(call), items = resolve(kit, call.target), r = routeBetween(kit, items);
  if(!r){ kit.fault("Moving away call " + call.n + " needs a place to leave and a place to reach."); return; }
  if(!r.real) kit.fault("Moving away call " + call.n + " has no real course between its places; the stream goes straight.");
  var k = S.streams.length, water = /water/.test(text) || !!(r.real && waterRow(kit, r.pts));
  S.streams.push({path: r.pts, L: pathLen(r.pts), once: /at once/.test(text), water: water, color: "#ffffff"});
  var at = settle(call.t0), dur = clamp(call.t1 - at, 1.2, 3.5);
  var o = {}; o["m" + k] = 0; o["ma" + k] = 0; kit.to("map", o, 0, 0.001);
  var a = {}; a["ma" + k] = 1; kit.to("map", a, at, 0.2);
  var m = {}; m["m" + k] = 1; kit.to("map", m, at, dur, "linear");
  if(/comes back/.test(text)){ var b = {}; b["m" + k] = 0; kit.to("map", b, at + dur, dur, "linear"); }
  var end = nextMove(kit, at) - 0.2;
  if(end <= kit.length){ var f = {}; f["ma" + k] = 0; kit.to("map", f, end, 0.3); }
  if(water) flow(kit, r.pts, at, end);
  letters(call, kit);
};
})();