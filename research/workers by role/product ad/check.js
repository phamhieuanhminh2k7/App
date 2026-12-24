// node check.js video.js [--json out.json]   : steps the whole video without a browser and finds faults
const fs = require('fs'), vm = require('vm');
const file = process.argv[2], j = process.argv.indexOf('--json');
const faults = new Map();
const add = (type, id, msg, t) => { const k = type + '|' + id; if (!faults.has(k)) faults.set(k, { type, id, msg, at: t, frames: 0 }); faults.get(k).frames++; };
const PAL = ['#f6f1e7', '#1f2a24', '#c8643c', '#3e8e55', '#3b86c8'], IDS = ['bg', 'product', 'headline', 'sub', 'pic1', 'pic2', 'pic3', 'price', 'button'];
const SOLID = IDS.slice(1), MOMENTS = ['hook', 'p1', 'p2', 'p3', 'price', 'end'], MOVES = ['rise', 'drop', 'slide_left', 'slide_right', 'pop', 'fade'];
var more, info2; let ratio = null, spec = null, summary = '', shapes, ids, T = 0;
const ctx = { video: s => { spec = s; }, Math, console: { log() {} } };
function finish() {
  const out = { n: faults.size, faults: [...faults.values()], summary, ratio, more: typeof more === 'undefined' ? [] : [...more.values()], info2: typeof info2 === 'undefined' ? null : info2 };
  if (j > 0) fs.writeFileSync(process.argv[j + 1], JSON.stringify(out, null, 1));
  else { console.log(out.n + ' faults'); for (const f of out.faults) console.log(f.type, f.id, f.msg, 't=' + f.at); }
  process.exit(0);
}
try { vm.createContext(ctx); vm.runInContext(fs.readFileSync(file, 'utf8'), ctx, { timeout: 5000 }); }
catch (e) { add('CODE', 'code', 'the file does not run: ' + e.message, 0); finish(); }
for (const [n, m] of Object.entries(ctx.ROLE_ERRORS || {})) add('CODE', 'role:' + n, m, 0);
if (!spec || typeof spec.draw !== 'function' || !Array.isArray(spec.timeline)) { add('CODE', 'code', 'video({timeline, draw}) was not called', 0); finish(); }
const TL = spec.timeline;
// ---- recording kit
let stack = [], tf = [0, 0, 1];
const P = (x, y) => [tf[0] + x * tf[2], tf[1] + y * tf[2]];
function rec(type, pts, o, color, extra) {
  o = o || {};
  const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  const s = { type, path: stack.slice(), x0: Math.min(...xs), y0: Math.min(...ys), x1: Math.max(...xs), y1: Math.max(...ys), color: String(color || '#000000').toLowerCase(), alpha: o.alpha === undefined ? 1 : +o.alpha, ...extra };
  if (![s.x0, s.y0, s.x1, s.y1, s.alpha].every(Number.isFinite)) { add('CODE', stack[0] || 'code', `a ${type} got a number that is not a number`, T); return; }
  if (s.alpha <= 0.05 || (type !== 'text' && (s.x1 - s.x0 < 0.5 && s.y1 - s.y0 < 0.5))) return;
  s.order = shapes.length; shapes.push(s);
}
const g = {
  group(n, fn) { stack.push(String(n)); try { fn(); } finally { stack.pop(); } },
  at(x, y, s, fn) { const old = tf.slice(), p = P(x, y); tf = [p[0], p[1], old[2] * (s === undefined ? 1 : s)]; try { fn(); } finally { tf = old; } },
  rect(x, y, w, h, o) { rec('rect', [P(x, y), P(x + w, y + h)], o, o && o.fill); },
  circle(x, y, r, o) { rec('circle', [P(x - r, y - r), P(x + r, y + r)], o, o && o.fill); },
  ellipse(x, y, rx, ry, o) { const a = ((o && o.turn) || 0) * Math.PI / 180, ex = Math.hypot(rx * Math.cos(a), ry * Math.sin(a)), ey = Math.hypot(rx * Math.sin(a), ry * Math.cos(a)); rec('ellipse', [P(x - ex, y - ey), P(x + ex, y + ey)], o, o && o.fill); },
  poly(pts, o) { rec('poly', pts.map(p => P(p[0], p[1])), o, o && o.fill); },
  line(x1, y1, x2, y2, o) { const w = ((o && o.width) || 4) / 2; rec('line', [P(Math.min(x1, x2) - w, Math.min(y1, y2) - w), P(Math.max(x1, x2) + w, Math.max(y1, y2) + w)], o, o && o.stroke); },
  text(str, x, y, size, o) { str = String(str); const w = str.length * size * 0.58; rec('text', [P(x - w / 2, y - size / 2), P(x + w / 2, y + size / 2)], o, (o && o.fill) || '#1f2a24', { text: str, size: size * tf[2] }); },
};
const frames = [];
for (let i = 0; i < 200; i++) {
  T = i / 10; shapes = []; stack = []; tf = [0, 0, 1];
  try { ctx.__lead_step__ = () => spec.draw(T, g); vm.runInContext('__lead_step__()', ctx, { timeout: 2000 }); }
  catch (e) { add('CODE', 'code', 'draw throws: ' + e.message, T); }
  for (const [n, m] of Object.entries(ctx.ROLE_ERRORS || {})) add('CODE', 'role:' + n, m, T);
  frames.push(shapes);
}
const hit = (a, b) => Math.max(0, Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0)) * Math.max(0, Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0));
const box = l => l.length ? { x0: Math.min(...l.map(s => s.x0)), y0: Math.min(...l.map(s => s.y0)), x1: Math.max(...l.map(s => s.x1)), y1: Math.max(...l.map(s => s.y1)) } : null;
const R = v => Math.round(v);
// ---- timeline
if (TL.map(m => m.name).join() !== MOMENTS.join()) add('TIME', 'timeline', 'the moments must be exactly ' + MOMENTS.join(', '), 0);
const MIN = { hook: 2, p1: 3, p2: 3, p3: 3, price: 2, end: 2.5 };
TL.forEach((m, i) => {
  const len = m.to - m.from;
  if (MIN[m.name] && len < MIN[m.name] - 0.001) add('TIME', 'timeline', `moment ${m.name} is ${len.toFixed(1)} s, needs ${MIN[m.name]}`, m.from);
  if (m.name === 'hook' && len > 3.51) add('TIME', 'timeline', 'hook longer than 3.5 s', m.from);
  if (i === 0 ? Math.abs(m.from) > 0.001 : Math.abs(m.from - TL[i - 1].to) > 0.001) add('TIME', 'timeline', `gap or overlap before ${m.name}`, m.from);
  if (i === TL.length - 1 && Math.abs(m.to - 20) > 0.001) add('TIME', 'timeline', `the video ends at ${m.to}, not 20`, m.to);
  if (!MOVES.includes(m.move)) add('MOVE', 'timeline', `${m.name} has no move of the list`, m.from);
  if (i && m.move === TL[i - 1].move) add('MOVE', 'timeline', `${TL[i - 1].name} and ${m.name} both say ${m.move}`, m.from);
});
// ---- every frame
let ref = null; const texts = {};
frames.forEach((fr, i) => {
  const t = i / 10;
  for (const s of fr) {
    const top = s.path[0];
    if (!IDS.includes(top)) add('GROUP', top || 'none', `a shape outside the named groups (${s.path.join('/') || 'no group'})`, t);
    if (!PAL.includes(s.color)) add('COLOUR', top || 'none', `colour ${s.color} is not one of the five`, t);
    if (top === 'bg') continue;
    if (s.x0 < 39 || s.x1 > 1041 || s.y0 < 79 || s.y1 > 1841) add('OUT', top || 'none', `${s.text ? '"' + s.text + '"' : s.type} reaches x ${R(s.x0)}..${R(s.x1)} y ${R(s.y0)}..${R(s.y1)}`, t);
    if (s.text !== undefined) {
      if (s.size < 43.5 && s.alpha > 0.5) add('SMALL', top, `"${s.text}" is only ${R(s.size)} high`, t);
      if (s.alpha >= 0.8) (texts[s.text] = texts[s.text] || { n: 0, top }).n++;
      for (const m of s.text.match(/\$\s?\d+[.,]?\d*|\d+\s?(\$|dollars)/gi) || []) if (m.replace(/[.,]$/, '') !== '$24') add('FACT', top, `price written "${m}", must be $24`, t);
      if (/sip+o/i.test(s.text) && !s.text.includes('SIPPO')) add('FACT', top, `name written wrong in "${s.text}"`, t);
    }
  }
  const solid = fr.filter(s => SOLID.includes(s.path[0]));
  for (let a = 0; a < solid.length; a++) for (let b = a + 1; b < solid.length; b++) {
    const A = solid[a], B = solid[b], ga = A.path[0], gb = B.path[0];
    if (ga !== gb) { if (hit(A, B) > 250) add('OVERLAP', [ga, gb].sort().join('+'), `${ga} (x ${R(A.x0)}..${R(A.x1)} y ${R(A.y0)}..${R(A.y1)}) lies on ${gb} (x ${R(B.x0)}..${R(B.x1)} y ${R(B.y0)}..${R(B.y1)})`, t); }
    else if (A.text !== undefined && B.text !== undefined && hit(A, B) > 250) add('OVERLAP', ga + '+' + gb, `"${A.text}" lies on "${B.text}"`, t);
  }
  // words must be seen against what is under them
  for (const s of fr) if (s.text !== undefined && s.alpha > 0.8) {
    const under = fr.filter(u => u.order < s.order && u.text === undefined && u.alpha > 0.8 && u.x0 <= (s.x0 + s.x1) / 2 && u.x1 >= (s.x0 + s.x1) / 2 && u.y0 <= (s.y0 + s.y1) / 2 && u.y1 >= (s.y0 + s.y1) / 2).pop();
    const ground = under ? under.color : '#f6f1e7';
    if (ground === s.color) add('UNSEEN', s.path[0], `"${s.text}" has the same colour as what is under it`, t);
  }
  // the product is one thing everywhere
  const prod = fr.filter(s => s.path[0] === 'product'), body = box(prod.filter(s => s.path.includes('body')));
  const mom = TL.find(m => t >= m.from && t < m.to);
  if (mom && t - mom.from > 0.45) {
    if (!body) add('PRODUCT', 'product', `no product (no shape in product/body) in ${mom.name}`, t);
    else { const all = box(prod); if (all.y1 - all.y0 < 349) add('PRODUCT', 'product', `the product is only ${R(all.y1 - all.y0)} high in ${mom.name}`, t); }
  }
  if (body && body.x1 - body.x0 > 20) {
    const bw = body.x1 - body.x0, bh = body.y1 - body.y0, sig = { ratio: bw / bh };
    for (const part of ['body', 'rim', 'window', 'plant']) sig[part] = prod.filter(s => s.path.includes(part)).map(s => [s.type, s.color, (s.x0 - body.x0) / bw, (s.y0 - body.y0) / bh, (s.x1 - s.x0) / bw, (s.y1 - s.y0) / bh]);
    if (!ref && t >= 0.8) { ref = sig; for (const part of ['rim', 'window', 'plant']) if (!sig[part].length) add('PRODUCT', 'product', `the product has no ${part}`, t); }
    else if (ref && (!mom || t - mom.from > 0.45)) {
      if (Math.abs(sig.ratio / ref.ratio - 1) > 0.03) add('PRODUCT', 'product', `the body's proportion changes (${ref.ratio.toFixed(2)} to ${sig.ratio.toFixed(2)})`, t);
      for (const part of ['body', 'rim', 'window', 'plant']) {
        const same = sig[part].length === ref[part].length && sig[part].every((v, k) => v[0] === ref[part][k][0] && v[1] === ref[part][k][1] && [2, 3, 4, 5].every(q => Math.abs(v[q] - ref[part][k][q]) < 0.05));
        if (!same) add('PRODUCT', 'product', `the ${part} looks different in ${mom ? mom.name : t}`, t);
      }
    }
  }
});
for (const [s, v] of Object.entries(texts)) { const need = 0.6 + s.length / 14; if (v.n / 10 < need - 0.05) add('READ', v.top, `"${s}" is readable ${(v.n / 10).toFixed(1)} s, needs ${need.toFixed(1)}`, 0); }
// ---- each moment
const during = m => frames.slice(Math.max(0, Math.round(m.from * 10)), Math.min(200, Math.round(m.to * 10)));
const words = (fr, top) => fr.flatMap(f => f.filter(s => s.text !== undefined && s.alpha > 0.8 && (!top || s.path[0] === top)).map(s => s.text)).join(' | ');
const NEED = { p1: [/30[\s-]?days?/i, 'pic1'], p2: [/window/i, 'pic2'], p3: [/no batter|no plug/i, 'pic3'] };
for (const m of TL) {
  const fr = during(m); if (!fr.length) continue;
  if (NEED[m.name]) {
    const [re, pic] = NEED[m.name];
    if (!re.test(words(fr, 'headline'))) add('WORDS', 'headline', `the headline of ${m.name} does not say ${re.source}`, m.from);
    const late = fr.slice(5), states = new Set(late.map(f => JSON.stringify(f.filter(s => s.path[0] === pic).map(s => [R(s.x0), R(s.y0), R(s.x1), R(s.y1), s.color, s.text]))));
    if (late.filter(f => f.some(s => s.path[0] === pic)).length < 20) add('PICTURE', pic, `${pic} is not on screen for 2 s in ${m.name}`, m.from);
    else if (states.size < 5) add('PICTURE', pic, `${pic} does not move in ${m.name}`, m.from);
  }
  if (m.name === 'hook' && !/SIPPO/.test(words(fr))) add('WORDS', 'headline', 'the name SIPPO is not in the hook', m.from);
  if (m.name === 'price' && !/\$24/.test(words(fr))) add('WORDS', 'price', '$24 is not in the price moment', m.from);
  if (m.name === 'end') {
    if (!/SIPPO/.test(words(fr))) add('WORDS', 'headline', 'the name SIPPO is not in the end', m.from);
    if (!/\$24/.test(words(fr))) add('WORDS', 'price', '$24 is not in the end', m.from);
    if (!words(fr, 'button')) add('WORDS', 'button', 'no button with words in the end', m.from);
    if (!fr.some(f => f.some(s => s.path[0] === 'button' && s.text === undefined))) add('WORDS', 'button', 'the button has no shape', m.from);
  }
  // the entrance really made by the moment's leading words
  const lead = m.name === 'price' ? 'price' : m.name === 'end' ? 'button' : 'headline';
  const i0 = Math.round(m.from * 10);
  const get = i => { const l = (frames[i] || []).filter(s => s.path[0] === lead && s.text !== undefined); const b = box(l); return b && { cx: (b.x0 + b.x1) / 2, cy: (b.y0 + b.y1) / 2, h: l[0].size, a: Math.max(...l.map(s => s.alpha)) }; };
  let a = null; for (let k = i0; k <= i0 + 2 && !a; k++) a = get(k);
  const b = get(i0 + 5);
  if (!a || !b) { add('MOVE', lead, `${m.name}: no ${lead} words in the first 0.5 s`, m.from); continue; }
  const dx = b.cx - a.cx, dy = b.cy - a.cy, grow = b.h / a.h;
  const seen = grow > 1.12 ? 'pop' : Math.abs(dy) > 15 && Math.abs(dy) >= Math.abs(dx) ? (dy < 0 ? 'rise' : 'drop') : Math.abs(dx) > 15 ? (dx < 0 ? 'slide_left' : 'slide_right') : b.a - a.a > 0.15 ? 'fade' : 'none';
  m.seen = seen;
  if (seen !== m.move) add('MOVE', lead, `${m.name} says ${m.move} but its ${lead} does ${seen} (between ${m.from} s and ${(m.from + 0.5).toFixed(1)} s)`, m.from);
}
TL.forEach((m, i) => { if (i && m.seen && m.seen !== 'none' && m.seen === TL[i - 1].seen) add('MOVE', 'timeline', `${TL[i - 1].name} and ${m.name} really make the same move ${m.seen}`, m.from); });
ratio = ref && ref.ratio;
// ---- added after wave 1 ran: things the first checks could not see (not counted in n, listed apart)
more = new Map(); const add2 = (type, msg, t) => { if (!more.has(type)) more.set(type, { type, msg, at: t, frames: 0 }); more.get(type).frames++; };
info2 = { pic1Shapes: 0, picSize: {} };
frames.forEach((fr, i) => {
  const t = i / 10, p = fr.filter(s => s.path[0] === 'product'), part = n => box(p.filter(s => s.path.includes(n)));
  const b = part('body'), r = part('rim'), w = part('window'), wa = part('water'), pl = part('plant');
  const inside = (a, o, m) => a.x0 >= o.x0 - m && a.x1 <= o.x1 + m && a.y0 >= o.y0 - m && a.y1 <= o.y1 + m;
  if (b && w && !inside(w, b, 3)) add2('WINDOW_OFF_BODY', `window x ${R(w.x0)}..${R(w.x1)} y ${R(w.y0)}..${R(w.y1)} is not on the body x ${R(b.x0)}..${R(b.x1)} y ${R(b.y0)}..${R(b.y1)}`, t);
  if (w && wa && !inside(wa, w, 3)) add2('WATER_OUT_OF_WINDOW', 'the water is not inside the window', t);
  if (b && r && (Math.abs(r.y1 - b.y0) > 0.12 * (b.y1 - b.y0) || r.x1 - r.x0 < (b.x1 - b.x0) * 0.95)) add2('RIM_NOT_ON_BODY', `rim bottom ${R(r.y1)}, body top ${R(b.y0)}, rim width ${R(r.x1 - r.x0)}, body ${R(b.x1 - b.x0)}`, t);
  if (r && pl && (pl.y1 < r.y0 - 20 || pl.y0 > r.y0)) add2('PLANT_NOT_IN_POT', `plant y ${R(pl.y0)}..${R(pl.y1)}, rim top ${R(r.y0)}`, t);
  for (const n of ['pic1', 'pic2', 'pic3']) { const l = fr.filter(s => s.path[0] === n), bx = box(l); if (bx) { info2.picSize[n] = Math.max(info2.picSize[n] || 0, R(Math.min(bx.x1 - bx.x0, bx.y1 - bx.y0))); if (n === 'pic1') info2.pic1Shapes = Math.max(info2.pic1Shapes, l.length); } }
});
for (const [n, v] of Object.entries(info2.picSize)) if (v < 200) add2('PICTURE_TINY_' + n, `${n} is only ${v} on its short side`, 0);
if (info2.pic1Shapes < 30 && !/\b30\b/.test(frames.flatMap(f => f.filter(s => s.path[0] === 'pic1' && s.text).map(s => s.text)).join(' '))) add2('NO_30_IN_PIC1', `pic1 has at most ${info2.pic1Shapes} shapes and no 30: thirty days are not shown`, 0);

// ---- summary for a model that sees no picture
for (const m of TL) {
  const i = Math.min(199, Math.round((m.from + m.to) / 2 * 10)), f = frames[i] || [];
  summary += `${m.name} ${m.from}-${m.to} s, move ${m.move}: ` + SOLID.map(id => { const l = f.filter(s => s.path[0] === id), b = box(l); return b ? `${id}[x${R(b.x0)}-${R(b.x1)} y${R(b.y0)}-${R(b.y1)}, ${l.length} shapes${l.some(s => s.text) ? ', "' + l.filter(s => s.text).map(s => s.text).join(' / ') + '"' : ''}]` : ''; }).filter(Boolean).join(' ') + '\n';
}
finish();
