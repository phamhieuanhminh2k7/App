// THE APP'S OWN PLAYER (fixed template, variant c). It reads LOOK_SHEET, TABLE and PARTS. The same file for every video.
const ROWS = TABLE.rows;
const P_ = p => p === undefined || p === null ? [0, 0] : Array.isArray(p) ? p : (LOOK_SHEET.places || {})[p] || (() => { throw Error(`there is no place named "${p}"`); })();
const C_ = c => c === undefined || c === null ? undefined : (LOOK_SHEET.colors || {})[c] || (String(c)[0] === "#" ? c : (() => { throw Error(`there is no colour named "${c}"`); })());
function T_(x) {
  if (x === "start") return 0; if (x === "end") return TIMES.length;
  const m = /^(\d+)(\.end)?(?::([^+]+?))?([+-]\d+(?:\.\d+)?)?$/.exec(String(x).trim());
  if (!m) throw Error(`"${x}" is not a time (write "6", "6.end", "6:word" or "6:word+0.5")`);
  const [, n, isEnd, word, off] = m, base = word ? at(`${n}:${word}`) : isEnd ? line(+n).e : from(+n);
  return base + (off ? +off : 0);
}
const R_ = ROWS.map((r, i) => {
  try {
    if (r.part && !PARTS[r.part]) throw Error(`there is no part "${r.part}"`);
    const a = T_(r.from ?? "start"), b = T_(r.to ?? "end");
    const first = { place: P_(r.place), size: r.size ?? 1, color: C_(r.color), state: { ...(r.state || {}) } };
    const steps = (r.changes || []).map(c => ({ at: T_(c.at), c })).sort((x, y) => x.at - y.at);
    return { r, i, a, b, first, steps, lens: r.lens ? { to: P_(r.lens.target), r: r.lens.r || 240 } : null, point: r.point === undefined ? null : P_(r.point) };
  } catch (e) { throw Error(`row ${i + 1} of the TABLE: ${e.message}`); }
});
function now_(R, t) {
  let v = { place: R.first.place.slice(), size: R.first.size, color: R.first.color, state: { ...R.first.state } };
  for (const { at: a, c } of R.steps) {
    if (t < a) break;
    const k = ease(t, a, a + (c.over ?? .4));
    if (c.place !== undefined) v.place = mix(v.place, P_(c.place), k);
    if (c.size !== undefined) v.size = mix(v.size, c.size, k);
    if (c.color !== undefined) v.color = v.color ? tint(v.color, C_(c.color), k) : C_(c.color);
    for (const [key, val] of Object.entries(c.state || {})) v.state[key] = typeof val === "number" && typeof v.state[key] === "number" ? mix(v.state[key], val, k) : val;
  }
  return v;
}
scene(0, TIMES.length, (g, t) => {
  g.fill((LOOK_SHEET.colors || {}).background || "#e9e2d4");
  for (const R of R_) {
    if (t < R.a || t >= R.b) continue;
    const r = R.r, v = now_(R, t), fade = clamp(lin(t, R.a, R.a + .2), 0, 1), L = LOOK_SHEET.sizes || {}, col = LOOK_SHEET.colors || {};
    if (r.word !== undefined) { const k = pop(t, R.a); if (r.word && k > .02) g.at({ x: v.place[0], y: v.place[1], s: k }, g => g.text(r.word, 0, 0, { size: (L.word || 110) * v.size, color: v.color || col.word || "#24303c", plate: col.plate || "#ffffff" })); continue; }
    if (r.label !== undefined) { const p = R.point || v.place; g.label(r.label, p, [v.place[0] - p[0], v.place[1] - p[1]], { at: R.a, size: (L.label || 52) * v.size }); continue; }
    const s = { ...v.state, t, k: t - R.a, color: v.color, colors: col }, id = r.as || r.part;
    if (R.lens) { const k = pop(t, R.a + .1); if (k > .02) g.lens(v.place[0], v.place[1], R.lens.r * k * v.size, g => g.at({ id }, g => PARTS[r.part](g, s)), { to: R.lens.to }); }
    else g.at({ x: v.place[0], y: v.place[1], s: v.size, a: fade, id }, g => PARTS[r.part](g, s));
  }
});
