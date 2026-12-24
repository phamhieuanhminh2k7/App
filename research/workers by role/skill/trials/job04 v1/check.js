// node check.js DIR  -> one line per fault: "owner | second | thing | what is wrong"; exit 1 when any. Written before any worker ran.
const fs = require('fs'), path = require('path'), S = require('./stage.js');
const dir = process.argv[2], faults = [];
const bad = (owner, t, thing, what) => faults.push(`${owner} | ${t} | ${thing} | ${what}`);
const num = v => typeof v === 'number' && isFinite(v);
function load(name) {
  try { const s = fs.readFileSync(path.join(dir, name + '.json'), 'utf8'); return JSON.parse(s.slice(s.indexOf('{'), s.lastIndexOf('}') + 1)); }
  catch (e) { bad(name, '-', 'file', 'does not parse: ' + e.message.slice(0, 80)); return null; }
}
const F = { travel: load('travel'), words: load('words'), figure: load('figure') };
const Y = S.YEARS;
// travel
let okT = false; const st = F.travel && F.travel.stops;
if (F.travel) {
  if (!Array.isArray(st) || st.length !== 5 || st.some((s, i) => s.year !== Y[i] || !num(s.arrive) || !num(s.leave))) bad('travel', '-', 'stops', 'need exactly 5 stops, years ' + Y + ' in order, numbers arrive and leave');
  else {
    okT = true;
    if (st[0].arrive !== 0) bad('travel', 0, '1867', 'first arrive must be 0');
    if (st[4].leave !== 20) bad('travel', 20, '1934', 'last leave must be 20');
    st.forEach((s, i) => {
      if (s.leave - s.arrive < 2.0 - 1e-9) bad('travel', s.arrive, String(s.year), `stays ${(s.leave - s.arrive).toFixed(2)} s, needs 2.0 or more`);
      if (i) { const g = s.arrive - st[i - 1].leave; if (g < 0.6 - 1e-9 || g > 2.5) { bad('travel', s.arrive, String(s.year), `travel before it takes ${g.toFixed(2)} s, must be 0.6 to 2.5`); if (g <= 0) okT = false; } }
    });
  }
}
// words
const need = { 1867: [/born/i, /warsaw/i], 1891: [/paris/i], 1903: [/first/i, /nobel/i], 1911: [/second/i, /nobel/i], 1934: [/\bdie[sd]\b|\bdeath\b/i] };
let okW = false; const labels = F.words && F.words.labels;
if (F.words) {
  if (!Array.isArray(labels) || labels.length !== 5) bad('words', '-', 'labels', 'need exactly 5 labels, one per year');
  else {
    okW = true;
    for (const y of Y) {
      const l = labels.filter(l => l.year === y);
      if (l.length !== 1 || typeof l[0].line !== 'string') { bad('words', '-', String(y), 'needs exactly one label with a "line"'); okW = false; continue; }
      const s = l[0].line, words = s.trim().split(/\s+/).length;
      if (s.length > 22 || s.length < 3) bad('words', '-', String(y), `"${s}" is ${s.length} letters, must be 3 to 22`);
      if (words > 4) bad('words', '-', String(y), `"${s}" has ${words} words, at most 4`);
      if (/\d/.test(s)) bad('words', '-', String(y), 'no digits in the line: code writes the year');
      for (const r of need[y]) if (!r.test(s)) bad('words', '-', String(y), `"${s}" misses ${r.source}`);
      if (okT) { const k = st.find(k => k.year === y); if (k.leave - k.arrive < words / 3 + 0.8 - 1e-9) bad('travel', k.arrive, String(y), `stay too short to read "${s}": needs ${(words / 3 + 0.8).toFixed(1)} s`); }
    }
  }
}
// figure
let okF = false; const stages = F.figure && F.figure.stages;
const ext = s => s.kind === 'circle' ? [s.x - s.r, s.y - s.r, s.x + s.r, s.y + s.r] : s.kind === 'rect' ? [s.x, s.y, s.x + s.w, s.y + s.h] :
  s.kind === 'line' ? [Math.min(s.x, s.x2), Math.min(s.y, s.y2), Math.max(s.x, s.x2), Math.max(s.y, s.y2)] :
  s.kind === 'poly' && Array.isArray(s.pts) && s.pts.length > 2 ? [Math.min(...s.pts.map(p => p[0])), Math.min(...s.pts.map(p => p[1])), Math.max(...s.pts.map(p => p[0])), Math.max(...s.pts.map(p => p[1]))] : [NaN];
if (F.figure) {
  if (!Array.isArray(stages) || stages.length !== 5 || stages.some((g, i) => g.year !== Y[i] || !Array.isArray(g.shapes))) bad('figure', '-', 'stages', 'need exactly 5 stages, years ' + Y + ' in order, each with "shapes"');
  else {
    okF = true; const height = [], hair = [], HAIR = ['hair_young', 'hair_mid', 'hair_old'];
    stages.forEach((g, i) => {
      const y = String(g.year); let top = 0, bottom = -999;
      for (const s of g.shapes) {
        const e = ext(s);
        if (!e.every(num)) { bad('figure', '-', y + ' ' + s.id, 'unknown kind or a number is missing'); okF = false; continue; }
        if (s.colour === 'paper' && ['head', 'body', 'legs', 'hair', 'prop'].includes(s.part)) bad('figure', '-', y + ' ' + s.id, 'coloured paper, the colour of the background: it cannot be seen');   // added after the look, run 1
        if (!(s.colour in S.C)) bad('figure', '-', y + ' ' + s.id, 'colour is not a name from the sheet: ' + s.colour);
        if (e[0] < -120 || e[2] > 120 || e[1] < -400 || e[3] > 0) bad('figure', '-', y + ' ' + s.id, `outside the box x -120..120, y -400..0: ${e.join(',')}`);
        if (s.part !== 'prop') { top = Math.min(top, e[1]); bottom = Math.max(bottom, e[3]); }
      }
      height[i] = -top;
      const part = p => g.shapes.filter(s => s.part === p);
      for (const p of ['head', 'hair', 'body', 'legs', 'prop']) if (!part(p).length) bad('figure', '-', y, 'has no shape with part "' + p + '"');
      if (bottom < -15) bad('figure', '-', y, `feet do not reach the ground: lowest point is y=${bottom}, must be -15 to 0`);
      const head = part('head')[0], body = part('body')[0], h = part('hair')[0];
      if (head && body && ext(head).every(num) && ext(body).every(num) && ext(head)[1] >= ext(body)[1]) bad('figure', '-', y, 'the head is not above the body');
      if (head && h && ext(head).every(num) && ext(h).every(num)) { const a = ext(head), b = ext(h); if (b[0] > a[2] || b[2] < a[0] || b[1] > a[3] || b[3] < a[1]) bad('figure', '-', y, 'the hair does not touch the head'); if (part('head').some(x => x.kind === 'circle') && h.kind === 'circle' && g.shapes.indexOf(h) > g.shapes.indexOf(head) && h.r >= head.r && Math.hypot(h.x - head.x, h.y - head.y) < 0.2 * head.r) bad('figure', '-', y, 'the hair circle is drawn after the head and hides the whole head: list hair before head, or move it up'); }
      hair[i] = h ? HAIR.indexOf(h.colour) : -1;
      if (h && hair[i] < 0) bad('figure', '-', y, 'hair colour must be hair_young, hair_mid or hair_old');
      if (i && body && body.colour !== 'dress') bad('figure', '-', y, 'the body must be colour dress in every stage after 1867');
      if (i && JSON.stringify(g.shapes) === JSON.stringify(stages[i - 1].shapes)) bad('figure', '-', y, 'is drawn exactly as the stage before');
      if (okT) { const k = st[i]; if (!num(g.prop_at) || g.prop_at < k.arrive - 1e-9 || g.prop_at > k.leave - 1.0 + 1e-9) bad('figure', k.arrive, y, `prop_at ${g.prop_at} must lie from ${k.arrive} to ${(k.leave - 1).toFixed(2)} (the camera is at this year then)`); }
    });
    if (!(height[0] < 0.65 * height[1])) bad('figure', '-', '1867', `a new baby must be much smaller: height ${height[0]} against ${height[1]} in 1891 (under 0.65 of it)`);
    for (let i = 2; i < 5; i++) if (height[i] < 0.85 * height[i - 1]) bad('figure', '-', String(Y[i]), `shrinks too much: height ${height[i]} after ${height[i - 1]}`);
    if (height[4] > height[3]) bad('figure', '-', '1934', 'old age must not be taller than 1911');
    for (let i = 1; i < 5; i++) if (hair[i] >= 0 && hair[i] < hair[i - 1]) bad('figure', '-', String(Y[i]), 'hair gets younger again');
    if (hair[0] !== 0 || hair[4] !== 2) bad('figure', '-', 'hair', '1867 must be hair_young and 1934 hair_old');
  }
}
// run, stepped
if (okT && okW && okF) {
  let last = 0, lastYear = 1867, seen = {};
  const ctx = new Proxy({}, { get: (o, k) => k in o ? o[k] : () => {}, set: (o, k, v) => (o[k] = v, true) });
  try {
    for (let n = 0; n <= 200; n++) {
      const t = n / 10, ops = S.frame(F, t); S.paint(ctx, ops);
      for (const o of ops) {
        for (const k of ['x', 'y', 'x2', 'y2', 'r', 'w', 'h']) if (k in o && !num(o[k])) bad('code', t, o.tag, 'NaN');
        if (o.tag === 'label') { const w = 0.58 * o.size * o.text.length; if (o.x - w / 2 < 40 || o.x + w / 2 > 1040) bad('words', t, o.text, 'wider than the frame'); seen[o.year] = (seen[o.year] || 0) + (o.size > 100 ? 0.1 : 0); }
      }
      if (new Set(ops.filter(o => o.tag === 'label').map(o => o.year)).size > 1) bad('travel', t, 'label', 'two years on screen');
      const f = ops.find(o => o.tag === 'fig'); if (f) { if (f.stage < last) bad('travel', t, 'figure', 'goes back in age'); last = f.stage; }
    }
    for (const y of Y) if (!(seen[y] >= 1.5)) bad('travel', '-', String(y), 'label on screen under 1.5 s');
  } catch (e) { bad('code', '-', 'run', e.message); }
}
console.log(faults.join('\n') || 'no faults');
process.exitCode = faults.length ? 1 : 0;
