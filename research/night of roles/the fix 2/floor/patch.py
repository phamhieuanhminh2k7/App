# run once: turns the copied page.js into the one that exports rows and obeys a note's changes
p = "research/night of roles/the fix 2/floor/page.js"; s = open(p, encoding="utf-8").read()
def sub(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
# who made a thing and who changed it
sub("const T = new Map(); let order = 0; const FAULTS = [];", "const T = new Map(); let order = 0; const FAULTS = []; let CUR = { n: 0, name: \"always\" };")
sub("function set(th, k, v, t, d, e) {\n", "function set(th, k, v, t, d, e) {\n    if (t > th.born + 0.01) th.events.push({ t: +t.toFixed(2), by: CUR.n, key: k });\n")
sub("const th = { id: old ? id + \"~\" + (order) : id, kind, born: at, gone: 1e9, p: {}, n: order++ };", "const th = { id: old ? id + \"~\" + (order) : id, kind, born: at, gone: 1e9, p: {}, n: order++, owner: CUR, events: [], xf: [], map: null };")
sub("const run = (name, fn, call) => { try { fn(call, kit); }", "const run = (name, fn, call) => { CUR = call ? { n: call.n, name: call.name } : { n: 0, name: \"always\" }; try { fn(call, kit); }")
sub("    fault(s) { FAULTS.push(s); },", "    fault(s) { FAULTS.push(s); },\n    owner(name, n) { CUR = { n: n || 0, name }; },")
# recolour, moving transforms
sub("      if (!v.p.pin) continue;", "      if (v.th.map) v.p = recolour(v.p, v.th.map);\n      if (!v.p.pin) continue;")
sub("    out.sort((a, b) =>", "    for (const v of out) { const x = xform(v.th, t); if (x && x.a < 1) v.p.a *= x.a; }\n    out.sort((a, b) =>")
sub("  function visible(t) {", r'''  function recolour(v, map, key) {
    if (typeof v === "string") return map[v.toLowerCase()] || v;
    if (Array.isArray(v)) return v.length && typeof v[0] === "number" ? v : v.map(x => recolour(x, map));
    if (v && typeof v === "object" && key !== "data") { const o = {}; for (const k in v) o[k] = recolour(v[k], map, k); if (key === undefined) o.recolor = map; return o; }
    return v;
  }
  // what a note did to a thing's place at this second: {k, cx, cy, dx, dy, a}
  function xform(th, t) {
    if (!th.xf.length) return null;
    let r = { k: 1, cx: 0, cy: 0, dx: 0, dy: 0, a: 1 };
    for (const x of th.xf) {
      if (x.op === "scale") { r.k = x.k; r.cx = x.cx; r.cy = x.cy; }
      if (x.op === "shift") { r.dx += x.dx; r.dy += x.dy; }
      if (x.op === "enter") {
        const q = Math.max(0, Math.min(1, (t - x.at) / x.dur)), m = 1 - ease[x.ease || "out"](q);
        r.dx += m * x.dx; r.dy += m * x.dy; r.a *= t < x.at ? 0 : Math.min(1, q * 4);
      }
    }
    return r;
  }
  function visible(t) {''')
sub("      try {\n        c.globalAlpha", "      try {\n        const x = xform(th, t); if (x) { c.translate(x.dx, x.dy); if (x.k !== 1) { c.translate(x.cx, x.cy); c.scale(x.k, x.k); c.translate(-x.cx, -x.cy); } }\n        c.globalAlpha")
sub("  const boxOf = (c, th, p) => {", "  const boxOf = (c, th, p, t) => {")
sub("    return b;\n  };", "    const x = t == null ? null : xform(th, t);\n    if (x) b = [x.cx + (b[0] - x.cx) * x.k + x.dx, x.cy + (b[1] - x.cy) * x.k + x.dy, x.cx + (b[2] - x.cx) * x.k + x.dx, x.cy + (b[3] - x.cy) * x.k + x.dy];\n    return b;\n  };")
sub("try { b = boxOf(c, th, p); }", "try { b = boxOf(c, th, p, t); }")
sub("size: Math.round(p.size * p.scale),", "size: Math.round(p.size * p.scale * ((xform(th, t) || { k: 1 }).k)),")
sub("things.push({ id: th.id, kind: th.kind, b, a: +p.a.toFixed(2),", "things.push({ id: th.id, kind: th.kind, b, a: +p.a.toFixed(2), col: colours(p, th),")
sub("words.push({ id: th.id, txt: textOf(p),", "words.push({ id: th.id, col: colours(p, th), txt: textOf(p),")
# the shapes kind: a drawing recorded as lists of primitives, one list a step of its state s
sub("    group: { draw() { }, box: p => [0, 0, 0, 0] }\n  };", r'''    group: { draw() { }, box: p => [0, 0, 0, 0] },
    shapes: {
      draw(c, p) {
        const L = shapesAt(p), m = p.recolor || {}, col = n => { const h = (p.pal && p.pal[n]) || n; return m[String(h).toLowerCase()] || h; };
        const k = p.size / 1000; c.translate(p.x, p.y); c.scale(k, k); const base = c.globalAlpha;
        for (const q of L) {
          const [type, a, colour, alpha, turn] = q; c.save(); c.globalAlpha = base * alpha; c.fillStyle = c.strokeStyle = col(colour);
          if (type === "r") { const [x, y, w, h, rd] = a; c.translate(x, y); c.rotate(turn * Math.PI / 180); c.beginPath(); c.roundRect(-w / 2, -h / 2, w, h, Math.max(0, Math.min(rd, w / 2, h / 2))); c.fill(); }
          if (type === "c") { c.beginPath(); c.arc(a[0], a[1], Math.max(0, a[2]), 0, 7); c.fill(); }
          if (type === "p") { c.beginPath(); a.forEach((v, i) => i ? c.lineTo(v[0], v[1]) : c.moveTo(v[0], v[1])); c.closePath(); c.fill(); }
          if (type === "l") { c.lineWidth = a[4]; c.lineCap = "round"; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(a[2], a[3]); c.stroke(); }
          if (type === "o") { const [x, y, rx, ry, th, start, part] = a; c.lineWidth = th; c.beginPath(); c.ellipse(x, y, rx, ry, turn * Math.PI / 180, start * Math.PI / 180, (start + 360 * part) * Math.PI / 180); c.stroke(); }
          if (type === "t") { c.translate(a[1], a[2]); c.rotate(turn * Math.PI / 180); c.font = a[3] + "px Impact"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(a[0], 0, 0); }
          c.restore();
        }
      },
      box(p) {
        let X0 = 1e9, Y0 = 1e9, X1 = -1e9, Y1 = -1e9; const add = (x, y) => { X0 = Math.min(X0, x); Y0 = Math.min(Y0, y); X1 = Math.max(X1, x); Y1 = Math.max(Y1, y); };
        for (const [type, a, , alpha] of shapesAt(p)) {
          if (alpha < 0.3) continue;
          if (type === "r") { add(a[0] - a[2] / 2, a[1] - a[3] / 2); add(a[0] + a[2] / 2, a[1] + a[3] / 2); }
          if (type === "c") { add(a[0] - a[2], a[1] - a[2]); add(a[0] + a[2], a[1] + a[2]); }
          if (type === "p") a.forEach(v => add(v[0], v[1]));
          if (type === "l") { add(a[0], a[1]); add(a[2], a[3]); }
          if (type === "o") { add(a[0] - a[2], a[1] - a[3]); add(a[0] + a[2], a[1] + a[3]); }
          if (type === "t") { add(a[1] - a[3], a[2] - a[3] / 2); add(a[1] + a[3], a[2] + a[3] / 2); }
        }
        const k = p.size / 1000; return X0 > X1 ? [p.x, p.y, p.x, p.y] : [p.x + X0 * k, p.y + Y0 * k, p.x + X1 * k, p.y + Y1 * k];
      }
    }
  };
  function shapesAt(p) { const F = (kit.assets.drawings || {})[p.set]; if (!F) return []; return F[Math.max(0, Math.min(F.length - 1, Math.round(p.s || 0)))]; }
  function colours(p, th) {
    const seen = new Set(), walk = v => { if (typeof v === "string") { if (hex(v)) seen.add(v.toLowerCase()); } else if (Array.isArray(v)) { if (v.length < 80) v.forEach(walk); } else if (v && typeof v === "object") for (const k in v) if (k !== "recolor" && k !== "data") walk(v[k]); };
    walk(p);
    if (th.kind === "shapes") for (const [, , n, alpha] of shapesAt(p)) { const h = (p.pal && p.pal[n]) || n, m = p.recolor || {}; if (alpha > 0.3) seen.add(String(m[String(h).toLowerCase()] || h).toLowerCase()); }
    return [...seen].slice(0, 12);
  }''')
# the changes of a note, laid over what the pieces scheduled
sub("    window.__frame = t => frame(c, t);", r'''    for (const f of data.fixes || []) { try { applyFix(f); } catch (e) { FAULTS.push("fix " + f.op + ": " + e.message); } }
    window.__rows = () => [...T.values()].map(th => {
      const end = Math.min(th.gone, data.length), times = []; for (let t = th.born; t <= end + 1e-6; t += 0.25) times.push(t); times.push(Math.max(th.born, end - 0.3));
      let box = null, mid = null, texts = [], cols = new Set(), size = 0, seen = 0, first = null, last = null;
      for (const t of times) {
        const v = visible(t).find(x => x.th === th); if (!v) continue;
        let b; try { b = boxOf(c, th, v.p, t); } catch (e) { continue; }
        if (first == null) first = t; last = t; seen++;
        box = box ? [Math.min(box[0], b[0]), Math.min(box[1], b[1]), Math.max(box[2], b[2]), Math.max(box[3], b[3])] : b.slice();
        if (!mid && t >= th.born + Math.min(1.2, (end - th.born) / 2)) mid = b;
        if (th.kind === "text") { const s = textOf(v.p); if (s.trim() && texts[texts.length - 1] !== s) texts.push(s); size = Math.max(size, v.p.size * v.p.scale); }
        for (const x of colours(v.p, th)) cols.add(x);
      }
      if (!seen) return null;
      return { id: th.id, kind: th.kind, owner: th.owner, born: +th.born.toFixed(2), gone: +end.toFixed(2), first, last, box: box.map(Math.round), mid: (mid || box).map(Math.round), texts, colours: [...cols], size: Math.round(size), events: th.events.slice(0, 40), order: th.n };
    }).filter(Boolean);
    window.__frame = t => frame(c, t);''')
sub("  return { start, kit };", r'''  function applyFix(f) {
    if (f.op === "ground") { kit.look = Object.assign({}, kit.look, { ground: f.colour }); return; }
    if (f.op === "add") { CUR = { n: -1, name: "note" }; kit.add(f.id, f.kind, f.props, f.at, { how: f.how || "fade" }); for (const k of f.keys || []) kit.to(f.id, k.p, k.t, k.d, "inout"); if (f.gone < kit.length) kit.remove(f.id, f.gone - 0.2, 0.2); return; }
    for (const id of f.ids) {
      for (const th of [...T.values()].filter(x => x.id === id)) {
        if (f.op === "scale" || f.op === "shift" || f.op === "enter") th.xf.push(f);
        if (f.op === "recolor") th.map = Object.assign({}, th.map, f.map);
        if (f.op === "hide") th.born = th.gone = 1e9;
        if (f.op === "until") { const a = th.p.a; th.p.a = a.filter(s => !(s.v === 0 && s.t >= th.gone - 0.6)); th.gone = f.t; }
        if (f.op === "text") for (const s of th.p.text || []) s.v = String(s.v).split(new RegExp(f.old.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "i")).join(f.text);
        if (f.op === "time") {
          if (f.at == null) { const b = th.born; th.born = Math.max(0, b + f.dt); for (const k in th.p) for (const s of th.p[k]) if (s.t >= 0 && s.t < b + 0.9) s.t = Math.max(0, s.t + f.dt); }
          else for (const k in th.p) { for (const s of th.p[k]) if (s.t >= 0 && Math.abs(s.t - f.at) < 0.3) s.t = Math.max(th.born, s.t + f.dt); th.p[k].sort((a, b) => a.t - b.t); }
        }
        if (f.op === "stretch") for (const k in th.p) { const L = th.p[k]; L.forEach((s, i) => { if (s.d > 0) { s.d = s.d * f.f; const n = L[i + 1]; if (n && s.t + s.d > n.t && f.f > 1) s.d = Math.max(0.05, n.t - s.t); } }); }
        if (f.op === "ease") for (const k in th.p) for (const s of th.p[k]) if (f.from.includes(s.e) && s.d > 0) s.e = f.to;
      }
    }
  }
  return { start, kit };''')
open(p, "w", encoding="utf-8", newline="\n").write(s)
