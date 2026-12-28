// The kit of the team: one global object K. Every function that shows something is K.name(box, {...}) and gives back t => ... ;
// a layer ends with: return K.all(a, b, c). What is seen depends on t alone.
const K = (() => {
const W = 1280, H = 720;
const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
const P = (t, a, b) => b <= a ? (t >= b ? 1 : 0) : cl((t - a) / (b - a));
const lerp = (a, b, p) => a + (b - a) * p;
const ease = { out: p => 1 - Math.pow(1 - p, 3), out5: p => 1 - Math.pow(1 - p, 5), io: p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2, soft: p => p * p * (3 - 2 * p) };
// a value that changes: [[second, value], ...], smooth and never past its points
function keys(k, t) {
  const n = k.length; if (t <= k[0][0]) return k[0][1]; if (t >= k[n - 1][0]) return k[n - 1][1]; let i = 0; while (t > k[i + 1][0]) i++;
  const d = j => j < 0 || j >= n - 1 ? null : (k[j + 1][1] - k[j][1]) / (k[j + 1][0] - k[j][0]);
  const m = j => { const a = d(j - 1), b = d(j); if (a === null || b === null) return 0; return a * b <= 0 ? 0 : 2 * a * b / (a + b); };
  const h = k[i + 1][0] - k[i][0], u = (t - k[i][0]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * k[i][1] + (u3 - 2 * u2 + u) * h * m(i) + (-2 * u3 + 3 * u2) * k[i + 1][1] + (u3 - u2) * h * m(i + 1);
}
const val = (v, t) => Array.isArray(v) ? keys(v, t) : v;
function rng(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function cv(w, h) { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); const g = c.getContext('2d'); g.c = c; return g; }
const wipe = g => { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.filter = 'none'; g.shadowColor = 'rgba(0,0,0,0)'; g.clearRect(0, 0, g.c.width, g.c.height); };
const rgb = c => Array.isArray(c) ? c : (c = c.replace('#', ''), c.length === 3 && (c = [...c].map(x => x + x).join('')), [0, 2, 4].map(i => parseInt(c.slice(i, i + 2), 16)));
const mix = (a, b, p) => { a = rgb(a); b = rgb(b); return `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], p))).join(',')})`; };
const node = (tag, css, name) => { const e = document.createElement(tag); e.style.cssText = 'position:absolute;left:0;top:0;' + (css || ''); if (name) e.dataset.name = name; return e; };

const COLOR = { orange: '#f4792b', hot: '#ff6210', white: '#faf9f4', cream: '#fae8cc', ink: '#160a06', rust: '#80370f', paper: '#fffaf0', brown: '#5a210a', copper: '#e28c4e' };
const LOOK = {
  plain: 'none', warm: 'saturate(.5) sepia(.22) brightness(1.2) contrast(1.1)', photo: 'sepia(.36) saturate(.95) brightness(1.15)', cold2warm: 'sepia(.5) saturate(1.05) brightness(1.4) contrast(1.1) hue-rotate(-10deg)',
  studio: 'saturate(1.05) sepia(.1) brightness(1.05) contrast(1.12)', dim: 'saturate(.4) brightness(.58) contrast(1.2)', grey: 'grayscale(1) contrast(1.15) brightness(1.1)', olive: 'sepia(1) saturate(1.5) hue-rotate(12deg) brightness(.42) contrast(1.15)', night: 'saturate(.7) brightness(.7) contrast(1.1)'
};

// ---------- pictures ----------
const cache = new Map(), good = {};
async function img(src) {
  if (cache.has(src)) { const v = cache.get(src); cache.delete(src); cache.set(src, v); return v; }
  const i = new Image(); i.src = self.base + src; await i.decode(); cache.set(src, i); if (cache.size > 26) cache.delete(cache.keys().next().value); return i;
}
const num = n => 'f' + String(n).padStart(5, '0');
// a second behind the end of the clip gives its last picture
async function frame(clip, sec) {
  const at = k => img(`frames/${clip}/${num(k)}.jpg`), n = Math.min(good[clip] || 1e9, Math.max(1, Math.round(sec * 30) + 1));
  try { return await at(n); } catch (e) { }
  try { await at(1); } catch (e) { throw new Error('K: there is no clip called ' + clip); }
  let a = 1, b = n; while (b - a > 1) { const m = a + b >> 1; try { await at(m); a = m; } catch (e) { b = m; } } good[clip] = a; return at(a);
}
function cover(g, i, crop, x, y, w, h) { const [sx, sy, sw, sh] = crop || [0, 0, 1280, 720], r = w / h; let cw = sw, ch = sw / r; if (ch > sh) { ch = sh; cw = sh * r; } g.drawImage(i, sx + (sw - cw) / 2, sy + (sh - ch) / 2, cw, ch, x, y, w, h); }

// ---------- scenes and the passages between them ----------
const passes = [];
function passage(o) { passes.push({ kind: 'fade', dur: .6, y: 392, h: 214, side: 'top', ...o }); passes.sort((a, b) => a.at - b.at); return () => { }; }
const RU = [[0, -40], [.125, 30], [.23, 110], [.39, 330], [.55, 500], [.64, 600], [.8, 760], [1, 1030]], SU = [[0, 0], [.11, .015], [.22, .075], [.33, .15], [.44, .25], [.55, .4], [.67, .55], [.78, .7], [.89, .8], [1, 1]];
function cover2(p, t, inv, s) {
  const u = P(t, p.at, p.at + p.dur), a = v => `rgba(0,0,0,${(inv ? 1 - v : v).toFixed(3)})`; let m = '';
  if (p.kind === 'round') { const ry = keys(RU, u) + 400, rx = ry * 1.3, cy = p.side === 'bottom' ? H + 400 : -400; m = `radial-gradient(ellipse ${rx.toFixed(1)}px ${ry.toFixed(1)}px at 640px ${cy}px, ${a(1)} 88%, ${a(.72)} 98%, ${a(.12)} 105%, ${a(0)} 115%)`; }
  else if (p.kind === 'slit') { const h = lerp(p.h / 2, 760, keys(SU, u)), o = ease.soft(P(u, 0, .45)), y0 = (p.y - h).toFixed(1), y1 = (p.y + h).toFixed(1); m = `linear-gradient(to bottom, ${a(0)} ${y0}px, ${a(o)} ${y0}px, ${a(o)} ${y1}px, ${a(0)} ${y1}px)`; }
  else { const e = p.kind === 'cut' ? 1 : ease.soft(u); s.opacity = inv ? 1 - e : e; return; }
  s.maskImage = m; s.webkitMaskImage = m;
}
function holder(box, o, ground) {
  // the scene of a thing is the one in which its first word is said (or in which it begins)
  const n = passes.filter(p => p.at <= (Array.isArray(o.at) && o.at.length ? Math.max(o.from, o.at[0]) : o.from) + .12).length, key = n + (o.through ? 't' : ground ? 'g' : 'o'); box._k = box._k || {}; if (box._k[key]) return box._k[key];
  const d = node('div', `width:${W}px;height:${H}px;z-index:${o.through ? 500 : n * 2 + (ground ? 0 : 1)}`); box.appendChild(d); let last = null;
  const inn = n > 0 ? passes[n - 1] : null, out = o.through ? null : passes[n];
  return box._k[key] = {
    d, out, show(t) {
      if (t === last) return; last = t; const s = d.style; s.opacity = 1; s.maskImage = s.webkitMaskImage = 'none'; s.display = 'block';
      if (inn && t < inn.at || out && t >= out.at + out.dur) { s.display = 'none'; return; }
      if (inn && t < inn.at + inn.dur) cover2(inn, t, false, s); else if (out && t >= out.at && !ground) cover2(out, t, true, s);
    }
  };
}
// everything shown goes through here: when it is there, when it leaves, which scene it belongs to
function part(box, o, el, draw, ground) {
  let h = null; if (o.to === undefined) o.to = Infinity;
  return async t => {
    if (!h) { h = holder(box, o, ground); h.d.appendChild(el); }
    h.show(t); const q = h.out, stays = o.to === Infinity || q && o.to >= q.at + q.dur - .02, end = q && stays ? q.at + q.dur : o.to;
    if (t < o.from - 1e-6 || t >= end) { el.style.display = 'none'; return; }
    await ready; el.style.display = 'block'; await draw(t, stays ? 0 : P(t, o.to - (o.leave ?? .24), o.to));
  };
}
const start = o => { o.from = o.from ?? (Array.isArray(o.at) && o.at.length ? o.at[0] - .1 : 0); return o; };
const all = (...f) => { f = f.flat().filter(x => typeof x === 'function'); return async t => { for (const x of f) await x(t); }; };
const pose = (el, { a = 1, blur = 0, s = 1, x = 0, y = 0 }) => { el.style.opacity = a; el.style.filter = blur > .3 ? `blur(${blur.toFixed(1)}px)` : 'none'; el.style.transform = `translate(${x.toFixed(2)}px,${y.toFixed(2)}px) scale(${s.toFixed(4)})`; };

// ---------- letters ----------
const FONT = { tall: { f: px => `${px}px KTall`, cap: .7, sp: .012 }, wide: { f: px => `800 ${px}px KWide`, cap: .7, sp: -.02 }, plain: { f: (px, w) => `${w || 500} ${px}px KPlain`, cap: .727, sp: -.034 }, serif: { f: px => `${px}px KSerif`, cap: .7, sp: .007 } };
const ms = cv(8, 8);
function lay(str, font, sp) {
  ms.font = font; ms.letterSpacing = sp + 'px'; const L = []; let w = 0;
  for (let i = 0; i < str.length; i++) { if (str[i] === ' ') { w++; continue; } L.push({ ch: str[i], x: ms.measureText(str.slice(0, i + 1)).width - ms.measureText(str[i]).width, w }); }
  const n = {}; for (const l of L) l.k = (n[l.w] = (n[l.w] || 0) + 1) - 1; for (const l of L) l.n = n[l.w];
  return { L, font, width: ms.measureText(str).width - sp, words: w + 1 };
}
function type(o, text) { // size = height of the capitals in px
  const F = FONT[o.font] || FONT.tall; let px = o.size / F.cap; const mk = () => lay(text, F.f(px, o.weight), F.sp * px); let T = mk(); if (o.max && T.width > o.max) { px *= o.max / T.width; T = mk(); } T.cap = px * F.cap; T.px = px; return T;
}
const tidy = s => String(s).replace(/'/g, '\u2019').replace(/\s+/g, ' ').trim();
function times(o, n) { const a = (o.at || []).slice(0, n); while (a.length < n) a.push(a.length ? a[a.length - 1] + .28 : o.from); return a.map(x => x - .04); }
function arrive(g, T, x, y, t, at, o) {
  const { step = .045, dur = .34, dy = 14, bl = 7, hot, color, late = .12, tone = .32, glow = 0, shadow = 0 } = o; g.save(); g.font = T.font; g.letterSpacing = '0px'; g.textBaseline = 'alphabetic';
  for (const l of T.L) {
    const s = at[l.w] + l.k * Math.min(step, .45 / l.n), p = P(t, s, s + dur); if (p <= 0) continue; const e = ease.out(p), c = ease.soft(P(t, s + late, s + late + tone)), b = (1 - e) * bl;
    g.globalAlpha = Math.pow(e, 1.3); g.filter = b > .35 ? `blur(${b.toFixed(1)}px)` : 'none'; g.fillStyle = mix(hot, color, c);
    if (glow) { g.shadowColor = `rgba(255,90,10,${(.95 * (1 - c)).toFixed(2)})`; g.shadowBlur = glow; } else if (shadow) { g.shadowColor = `rgba(12,5,0,${shadow})`; g.shadowBlur = 24; g.shadowOffsetY = 5; }
    g.fillText(l.ch, x + l.x, y + (1 - e) * dy);
  } g.restore();
}
function words(box, o) {
  o = start({ font: 'tall', size: 105, x: 640, y: 90, align: 'center', color: COLOR.cream, hot: COLOR.copper, glow: 0, shadow: .7, max: 1200, push: .02, step: .055, name: 'words', ...o }); const text = tidy(o.text), wrap = node('div', '', o.name), pad = 70; let T, g, at, key; wrap.dataset.text = text;
  return part(box, o, wrap, (t, out) => {
    if (!T) {
      T = type(o, text); at = times(o, T.words); const w = Math.ceil(T.width), h = Math.ceil(T.cap), l = o.align === 'left' ? o.x : o.align === 'right' ? o.x - w : o.x - w / 2;
      wrap.style.left = l + 'px'; wrap.style.top = o.y + 'px'; wrap.style.width = w + 'px'; wrap.style.height = h + 'px'; g = cv(w + pad * 2, h + pad * 2); g.c.style.cssText = `position:absolute;left:${-pad}px;top:${-pad}px`; wrap.appendChild(g.c);
    }
    const k = t > at[at.length - 1] + 1.6 ? 'stands' : t; if (k !== key) { key = k; wipe(g); arrive(g, T, pad, pad + T.cap, t, at, { step: o.step, dy: o.size * .15, bl: 9, hot: o.hot, color: o.color, glow: o.glow ? 34 : 0, shadow: o.shadow, late: o.glow ? .24 : .12 }); }
    pose(wrap, { a: 1 - ease.soft(out), blur: out * 8, s: 1 + o.push * P(t, o.from, o.from + 4) - .05 * out });
  });
}
function label(box, o) {
  o = start({ font: 'tall', size: 36, x: 60, y: 160, align: 'left', fill: COLOR.orange, color: COLOR.ink, hot: '#6b2c0c', max: 1100, pad: null, tilt: true, push: .015, then: [], name: 'label', ...o });
  const wrap = node('div', 'transform-origin:0 50%', o.name), edge = 26; let T, g, at, h, px, W0;
  const texts = [[null, tidy(o.text)], ...o.then.map(([s, x]) => [s, tidy(x)])];
  return part(box, o, wrap, (t, out) => {
    if (!T) {
      T = texts.map(x => type(o, x[1])); at = times(o, T[0].words); const small = /[a-z]/.test(texts.map(x => x[1]).join('')); h = o.h || Math.round(T[0].cap * (small ? 1.95 : 1.45)); px = o.pad ?? Math.round(T[0].cap * .42); W0 = T.map(x => x.width + px * 2); const wm = Math.ceil(Math.max(...W0));
      wrap.style.left = (o.align === 'right' ? o.x - W0[0] : o.align === 'center' ? o.x - W0[0] / 2 : o.x) + 'px'; wrap.style.top = o.y + 'px'; wrap.style.height = h + 'px'; g = cv(wm + edge * 2, h + edge * 2); g.c.style.cssText = `position:absolute;left:${-edge}px;top:${-edge}px`; wrap.appendChild(g.c);
    }
    const a0 = at[0] - .04, grow = cl(at[at.length - 1] - at[0] + .15, .4, .9); let w = lerp(26, W0[0], ease.out(P(t, a0, a0 + grow))), hh = lerp(8, h, ease.out(P(t, a0 + .04, a0 + .24))), i = 0, r = 0;
    for (let j = 1; j < texts.length; j++) { const p = P(t, texts[j][0] - .1, texts[j][0] + .24); if (p > 0) { i = j; r = ease.io(p); } } if (i) w = lerp(W0[i - 1], W0[i], r); wrap.style.width = Math.round(w) + 'px'; wrap.dataset.text = texts[i][1];
    wipe(g); g.save(); g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowBlur = 15; g.shadowOffsetY = 3; g.fillStyle = o.fill; g.fillRect(edge, edge + (h - hh) / 2, w, hh); g.restore(); g.save(); g.beginPath(); g.rect(edge, edge + (h - hh) / 2, w, hh); g.clip(); const base = edge + h / 2 + T[0].cap / 2;
    if (!i) arrive(g, T[0], edge + px, base, t, at, { step: .036, dur: .27, dy: h * .36, bl: 4, hot: o.hot, color: o.color, late: .06, tone: .22 });
    else for (const [k, off] of [[i - 1, -r * h], [i, (1 - r) * h]]) { if (k === i - 1 && r >= 1) continue; g.font = T[k].font; g.letterSpacing = '0px'; g.fillStyle = o.color; for (const l of T[k].L) g.fillText(l.ch, edge + px + l.x, base + off); } g.restore();
    const tl = o.tilt ? (1 - ease.out(P(t, a0, a0 + .6))) * 2 : 0; pose(wrap, { a: 1 - ease.soft(out), blur: out * 9, s: 1 + o.push * P(t, o.from, o.from + 5) }); if (tl > .02) wrap.style.transform += ` skewY(${tl.toFixed(2)}deg)`;
  });
}
function band(box, o) {
  o = { y: 392, h: 214, size: 54, x: 560, name: 'band', leave: .3, ...o }; o.words = o.words.flatMap(([w, a, b]) => { const L = tidy(w).split(' '), d = (b - a) / L.length; return L.map((x, i) => [x, a + d * i, a + d * (i + 1)]); }); o.from = o.from ?? o.words[0][1] - .2; const w = node('div', `width:${W}px;overflow:hidden`, o.name), g = cv(W, o.h); w.appendChild(g.c); g.c.style.position = 'absolute'; let T, mid, K0;
  return part(box, o, w, (t, out) => {
    if (!T) { T = type({ font: 'plain', weight: 600, size: o.size }, tidy(o.words.map(x => x[0]).join(' '))); mid = []; ms.font = T.font; ms.letterSpacing = '0px'; for (const l of T.L) { const e = l.x + ms.measureText(l.ch).width; const m = mid[l.w] = mid[l.w] || [1e9, 0]; m[0] = Math.min(m[0], l.x); m[1] = Math.max(m[1], e); } K0 = o.words.map((x, i) => [(x[1] + x[2]) / 2, (mid[i][0] + mid[i][1]) / 2]); const z = K0[K0.length - 1]; K0.push([z[0] + 1, z[1] + 110]); }
    const h = o.h * keys([[0, 0], [.07, .03], [.17, .13], [.27, .27], [.37, .54], [.51, .84], [.61, .94], [.8, 1]], t - o.from); w.style.top = o.y - h / 2 + 'px'; w.style.height = h + 'px'; g.c.style.top = h / 2 - o.h / 2 + 'px'; wipe(g);
    let q = g.createLinearGradient(0, 0, 0, o.h); q.addColorStop(0, 'rgba(176,86,16,.93)'); q.addColorStop(.5, 'rgba(158,74,12,.93)'); q.addColorStop(1, 'rgba(134,60,10,.93)'); g.fillStyle = q; g.fillRect(0, 0, W, o.h); q = g.createRadialGradient(500, o.h / 2, 20, 500, o.h / 2, 720); q.addColorStop(0, 'rgba(255,140,50,.16)'); q.addColorStop(1, 'rgba(40,14,0,.3)'); g.fillStyle = q; g.fillRect(0, 0, W, o.h);
    let s = 0, n = 0; for (let k = -8; k <= 8; k++) { const e = Math.exp(-k * k / 22), u = t + k * .035; let i = 0; while (i < K0.length - 2 && u > K0[i + 1][0]) i++; s += lerp(K0[i][1], K0[i + 1][1], P(u, K0[i][0], K0[i + 1][0])) * e; n += e; }
    const x = o.x - s / n, a = P(t, o.from + .3, o.from + .5); g.font = T.font; g.letterSpacing = '0px';
    if (a > 0) for (const l of T.L) { const X = x + l.x; if (X < -90 || X > W + 20) continue; const [, b, e] = o.words[l.w], on = P(t, b - .1, b + .1), off = P(t, e + .12, e + .5); g.globalAlpha = a * lerp(lerp(.4, 1, on), .7, off * on); g.fillStyle = mix([246, 196, 150], [255, 250, 240], on * (1 - off * .55)); g.fillText(l.ch, X, o.h / 2 + T.cap / 2 - 3); } g.globalAlpha = 1;
    w.style.borderTop = w.style.borderBottom = h > 1 ? '1.6px solid rgba(255,176,104,.72)' : 'none'; pose(w, { a: 1 - out });
  });
}

// ---------- footage ----------
function clip(box, o) {
  o = start({ x: 0, y: 0, w: W, h: H, start: 0, speed: 1, still: false, crop: null, mirror: false, look: 'plain', blur: 0, light: 1, zoom: null, shift: 0, name: 'clip', ...o }); const full = o.w >= W && o.h >= H && o.ground !== false, el = node('canvas', '', full ? 'ground ' + o.name : o.name); el.width = o.w; el.height = o.h; el.style.left = o.x + 'px'; el.style.top = o.y + 'px'; const g = el.getContext('2d'); g.c = el; const look = LOOK[o.look] || (o.look === 'plain' ? '' : o.look), zoom = o.zoom || [[o.from, 1], [o.from + 5, 1.05]]; let made = null;
  return part(box, o, el, async (t, out) => {
    const i = await frame(o.src, o.start + (o.still ? 0 : (t - o.from) * o.speed)); if (made !== i) { made = i; wipe(g); const z = o.blur ? 1 + o.blur / 200 : 1; g.setTransform(o.mirror ? -z : z, 0, 0, z, o.w / 2 + (o.mirror ? 1 : -1) * o.w / 2 * z, o.h / 2 - o.h / 2 * z); g.filter = [look === 'none' ? '' : look, o.blur ? `blur(${o.blur}px)` : ''].join(' ').trim() || 'none'; cover(g, i, o.crop, 0, 0, o.w, o.h); }
    const l = val(o.light, t), s = full ? Math.max(1, val(zoom, t)) : val(zoom, t), most = full ? (s - 1) * W / 2 : 1e4; pose(el, { a: (full ? 1 : P(t, o.from, o.from + .25)) * (1 - out), s, x: cl(val(o.shift, t), -most, most) }); el.style.filter = l !== 1 ? `brightness(${l.toFixed(3)})` : 'none';
  }, full);
}
function photo(box, o) {
  o = start({ x: 300, y: 180, w: 232, h: 194, start: 0, speed: .8, crop: null, look: 'photo', leave: .4, name: 'photo', ...o }); const el = node('canvas', 'box-shadow:0 12px 26px rgba(0,0,0,.5)', o.name); el.width = o.w; el.height = o.h; el.style.left = o.x - o.w / 2 + 'px'; el.style.top = o.y - o.h / 2 + 'px'; const g = el.getContext('2d'); g.c = el; const look = LOOK[o.look] || o.look;
  return part(box, o, el, async (t, out) => {
    const i = await frame(o.src, o.start + (t - o.from) * o.speed); wipe(g); g.filter = look; cover(g, i, o.crop, 0, 0, o.w, o.h); g.filter = 'none'; g.globalCompositeOperation = 'soft-light'; g.fillStyle = 'rgba(255,170,90,.28)'; g.fillRect(0, 0, o.w, o.h);
    const p = P(t, o.from, o.from + .62), e = ease.out5(p), age = t - o.from, q = out * out; pose(el, { a: cl(p * 4) * (1 - ease.soft(P(out, .3, 1))), blur: (1 - e) * 7, s: lerp(.38, 1, e) * (1 + .012 * age) * (1 + q * .3), x: (o.x - 640) * (.012 * age + q * .42), y: (o.y - 380) * (.02 * age + q * .85) + (1 - e) * 26 });
  });
}

// ---------- the man at the microphone ----------
const FG = cv(W, H), FL = cv(W, H), MC = cv(W, H); let micArt = null;
function man(box, o) {
  o = start({ src: 'man_cut', clip: 'man_at_microphone', start: 0, x: 640, size: .9, looks: 'left', grey: 0, line: 0, light: 1.3, mic: true, name: 'man', ...o }); const wrap = node('div', '', o.name), g0 = cv(W, H); g0.c.style.position = 'absolute'; wrap.appendChild(g0.c);
  return part(box, o, wrap, async (t, out) => {
    const n = cl(Math.round((o.start + t - o.from) * 30) + 1, 1, o.frames || 510), X = val(o.x, t), s = val(o.size, t), grey = cl(val(o.grey, t)), line = cl(val(o.line, t)), light = val(o.light, t) * lerp(1, 1.32, grey), d = o.looks === 'left' ? -1 : 1;
    const i = await img(`${o.src}/${num(n)}.png`), j = grey > 0 ? await img(`frames/${o.clip}/${num(n)}.jpg`) : null, mi = o.mic && !micArt ? await img(`frames/man_at_microphone/${num(1)}.jpg`) : null; if (mi) micArt = microphone(mi);
    // from here on nothing waits: the work canvases are shared
    const g = FG, top = 750 + Math.max(0, s - .9) * 330 - 720 * s; wipe(g); if (d < 0) g.setTransform(-s, 0, 0, s, X + 458 * s, top); else g.setTransform(s, 0, 0, s, X - 458 * s, top); const f = `brightness(${light.toFixed(3)}) contrast(1.1) saturate(.7) grayscale(${grey.toFixed(3)})`; g.filter = f;
    if (j) { wipe(MC); MC.filter = 'url(#k-close)'; MC.drawImage(i, 0, 0, 754, 720, 0, 0, 754, 720); MC.filter = 'none'; if (o.src === 'man_cut' && o.patch && n > 168 && n < 268) { MC.lineWidth = 46; MC.lineCap = 'round'; MC.strokeStyle = '#000'; MC.beginPath(); MC.moveTo(268, 150); MC.quadraticCurveTo(296, 46, 420, 24); MC.lineTo(500, 26); MC.stroke(); } MC.globalCompositeOperation = 'source-in'; MC.drawImage(j, 0, 0); g.globalAlpha = Math.min(1, grey * 2); g.drawImage(MC.c, 0, 0); g.globalAlpha = 1; }
    g.drawImage(i, 0, 0, 754, 720, 0, 0, 754, 720); g.filter = 'none'; g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-atop'; const q = g.createLinearGradient(0, top + 430 * s, 0, top + 640 * s); q.addColorStop(0, 'rgba(8,7,7,0)'); q.addColorStop(1, `rgba(8,7,7,${lerp(.74, .86, grey)})`); g.fillStyle = q; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'source-over';
    if (o.mic) arm(g, X, s, top, d, grey);
    wipe(g0); if (line > 0) { wipe(MC); MC.drawImage(FG.c, 0, 0); MC.globalCompositeOperation = 'source-in'; MC.fillStyle = '#fff'; MC.fillRect(0, 0, W, H); wipe(FL); FL.filter = 'url(#k-edge)'; FL.drawImage(MC.c, 0, 0); FL.filter = 'none'; g0.save(); g0.globalAlpha = line; g0.shadowColor = 'rgba(0,0,0,.45)'; g0.shadowBlur = 22; g0.shadowOffsetY = 4; g0.drawImage(FL.c, 0, 0); g0.restore(); }
    g0.save(); g0.shadowColor = `rgba(0,0,0,${.5 * (1 - line)})`; g0.shadowBlur = 30; g0.drawImage(FG.c, 0, 0); g0.restore();
    const l = Math.round(X - 210 * s), y = Math.round(top + 6); wrap.style.left = l + 'px'; wrap.style.top = y + 'px'; wrap.style.width = Math.round(420 * s) + 'px'; wrap.style.height = H - y + 'px'; g0.c.style.left = -l + 'px'; g0.c.style.top = -y + 'px'; wrap.style.opacity = 1 - out;
  });
}
function microphone(i) {
  const m = cv(280, 660); m.translate(-740, 0); m.fillStyle = m.strokeStyle = '#000'; m.beginPath(); m.roundRect(809, 132, 145, 505, [66, 66, 66, 66]); m.fill(); m.lineWidth = 15; m.beginPath(); m.moveTo(782, 304); m.lineTo(782, 170); m.bezierCurveTo(786, 105, 830, 74, 879, 74); m.bezierCurveTo(930, 74, 972, 105, 976, 170); m.lineTo(976, 304); m.stroke();
  m.beginPath(); m.roundRect(762, 296, 46, 48, 8); m.roundRect(954, 294, 48, 50, 8); m.fill(); m.beginPath(); m.roundRect(858, 30, 44, 52, 6); m.fill(); m.globalCompositeOperation = 'source-in'; m.filter = 'brightness(1.25) saturate(.75) contrast(1.05)'; m.drawImage(i, 0, 0); return m.c;
}
function arm(g, X, s, top, d, grey) {
  const k = s * .7, x1 = X + d * 318 * s, my = top + 322 * s, x0 = x1 + d * 880 * s, y0 = my + 150 * s, y1 = my + 4 * s; g.lineCap = 'round'; const ln = (dy, w, c) => { g.strokeStyle = c; g.lineWidth = w * s; g.beginPath(); g.moveTo(x0, y0 + dy * s); g.lineTo(x1, y1 + dy * s); g.stroke(); }; ln(0, 17, '#0c0c0d'); ln(-4, 3, '#4d4c4c'); ln(3, 2, '#242424');
  const jx = lerp(x0, x1, .72), jy = lerp(y0, y1, .72), l2 = (o, w, c) => { g.strokeStyle = c; g.lineWidth = w * s; g.beginPath(); g.moveTo(jx + d * 170 * s, jy + (4 + o) * s); g.lineTo(jx - d * 8 * s, jy + (o - 26) * s); g.lineTo(x1 + d * 30 * s, y1 + (o - 16) * s); g.stroke(); }; l2(0, 11, '#0c0c0d'); l2(-3, 2, '#444');
  g.fillStyle = '#141415'; g.beginPath(); g.arc(jx, jy - 10 * s, 19 * s, 0, 7); g.fill(); g.strokeStyle = '#5d5b59'; g.lineWidth = 2 * s; g.beginPath(); g.arc(jx, jy - 10 * s, 11 * s, 0, 7); g.stroke(); g.fillStyle = '#101011'; g.beginPath(); g.roundRect(x1 - 24 * s, y1 - 26 * s, 48 * s, 58 * s, 9 * s); g.fill(); g.filter = `grayscale(${grey})`; g.drawImage(micArt, x1 - 139 * k, my, 280 * k, 660 * k); g.filter = 'none';
}

// ---------- people ----------
// cut by hand out of the clip street_people_backs: [picture, height of the whole person, y of the head, outline]
const STREET = {
  woman_long_hair: [1, 900, 21, [615, 21, 645, 28, 669, 46, 690, 85, 700, 132, 706, 168, 718, 196, 747, 206, 763, 224, 786, 290, 790, 340, 794, 404, 800, 450, 796, 490, 799, 560, 791, 676, 746, 680, 738, 690, 742, 720, 505, 720, 500, 674, 503, 580, 512, 492, 500, 492, 480, 545, 470, 595, 462, 640, 441, 640, 431, 602, 434, 540, 440, 470, 446, 436, 455, 394, 460, 301, 464, 290, 474, 244, 500, 218, 512, 216, 524, 177, 531, 115, 549, 66, 572, 34, 593, 23]],
  man_dark_shirt: [406, 735, 14, [401, 14, 424, 16, 441, 38, 443, 74, 435, 96, 470, 113, 506, 136, 532, 174, 538, 206, 512, 228, 502, 236, 504, 301, 498, 394, 494, 437, 484, 519, 475, 592, 460, 654, 447, 719, 386, 712, 374, 633, 364, 530, 352, 416, 341, 404, 337, 352, 322, 344, 306, 300, 302, 250, 292, 236, 295, 177, 326, 136, 362, 114, 370, 95, 360, 64, 362, 33, 377, 18]],
  woman_backpack: [481, 765, 47, [563, 47, 590, 50, 612, 65, 624, 90, 622, 112, 612, 132, 611, 158, 640, 174, 651, 203, 668, 275, 680, 310, 672, 334, 690, 365, 699, 404, 697, 437, 673, 489, 670, 519, 652, 540, 629, 520, 627, 602, 618, 720, 467, 720, 467, 581, 462, 499, 460, 440, 440, 490, 420, 488, 416, 450, 422, 396, 430, 330, 421, 306, 427, 268, 441, 229, 462, 198, 505, 177, 515, 157, 513, 105, 521, 69, 539, 52]],
  man_cap_bag: [436, 755, 33, [509, 33, 533, 38, 549, 60, 552, 90, 547, 112, 549, 132, 607, 152, 627, 188, 631, 250, 656, 301, 656, 340, 640, 396, 624, 478, 596, 466, 598, 540, 588, 623, 583, 653, 583, 720, 526, 720, 531, 664, 464, 653, 456, 720, 400, 720, 392, 633, 367, 571, 377, 499, 392, 447, 413, 406, 421, 363, 411, 280, 419, 208, 442, 172, 483, 152, 488, 126, 475, 105, 473, 79, 483, 48]],
  woman_skirt: [346, 800, 12, [559, 12, 595, 28, 613, 64, 613, 126, 621, 160, 646, 167, 662, 208, 677, 291, 701, 384, 705, 406, 690, 489, 684, 500, 656, 470, 648, 520, 640, 575, 597, 592, 600, 654, 592, 720, 514, 720, 494, 592, 440, 581, 447, 489, 468, 385, 461, 363, 424, 345, 416, 275, 440, 185, 471, 160, 497, 146, 504, 95, 517, 43, 538, 18]],
  man_backpack: [136, 712, 28, [122, 28, 153, 38, 167, 69, 165, 118, 152, 134, 178, 177, 194, 229, 202, 296, 194, 334, 180, 352, 196, 447, 194, 499, 175, 581, 161, 654, 156, 718, 88, 718, 82, 654, 62, 540, 52, 437, 41, 355, 44, 347, 8, 326, 5, 250, 49, 219, 55, 146, 80, 126, 101, 110, 86, 95, 80, 69, 93, 41]],
  man_white_shirt: [136, 650, 81, [317, 81, 348, 87, 363, 115, 363, 146, 358, 165, 399, 182, 425, 229, 446, 280, 455, 311, 450, 332, 420, 362, 414, 385, 424, 440, 411, 466, 391, 474, 389, 560, 383, 650, 378, 716, 336, 718, 330, 640, 314, 560, 300, 640, 292, 712, 252, 714, 247, 654, 252, 540, 257, 396, 260, 373, 250, 322, 242, 270, 245, 208, 265, 182, 301, 167, 291, 152, 278, 126, 281, 100, 296, 85]],
  man_tshirt: [121, 503, 118, [609, 118, 630, 131, 634, 157, 630, 179, 674, 203, 699, 275, 686, 325, 686, 396, 720, 520, 706, 540, 684, 512, 680, 520, 668, 535, 673, 617, 650, 621, 644, 540, 618, 535, 600, 560, 560, 530, 558, 597, 536, 597, 522, 520, 522, 437, 528, 390, 536, 310, 545, 291, 555, 229, 576, 198, 596, 182, 588, 157, 591, 131]]
};
const LINE = { man_arms_crossed: ['man_standing_silhouette.svg', 0, 0, 1, 1], man_front: ['silhouette_of_man_standing_and_facing_forward.svg', 0, 0, 1, 1], man_front_bag: ['silhouette_of_man_standing_and_facing_forward.svg', 0, 0, 1, 1], man_coat: ['silhouette_of_a_standing_man.svg', 62 / 205, 5 / 290, 90 / 205, 275 / 290], woman_coat: ['silhouette_of_a_woman.svg', 32 / 205, 2 / 290, 136 / 205, 280 / 290], woman_walking: ['silhouette_of_a_woman_walking.svg', 50 / 210, 9 / 297, 122 / 210, 237 / 297] };
const WEAR = {
  man_coat: [[[.1, .22], [.2, .185], [.4, .165], [.6, .165], [.8, .185], [.9, .22], [.96, .47], [.82, .47], [.8, .33], [.8, .56], [.2, .56], [.2, .33], [.18, .47], [.04, .47]], [[.18, .6], [.49, .6], [.47, .96], [.24, .96]], [[.51, .6], [.82, .6], [.76, .96], [.53, .96]]], woman_coat: [[[.33, .2], [.44, .17], [.56, .17], [.67, .2], [.65, .38], [.73, .62], [.27, .62], [.35, .38]], [[.02, .47], [.24, .47], [.26, .63], [0, .63]], [[.36, .05], [.64, .05], [.7, .24], [.3, .24]]],
  man_front_bag: [[[.66, .38], [1, .38], [1, .52], [.64, .52]], [[.3, .2], [.35, .19], [.8, .39], [.76, .4]]], woman_walking: [[[.36, .165], [.5, .145], [.62, .18], [.72, .35], [.76, .6], [.2, .61], [.26, .33]], [[.08, .46], [.35, .46], [.35, .62], [.08, .62]], [[.1, .46], [.4, .2], [.43, .2], [.13, .46]]]
};
const made = {};
async function sprite(shape, tone) { // tone: black, left, right (lit from that side)
  const key = shape + tone; if (made[key]) return made[key];
  if (LINE[shape]) {
    const [u, a, b, c, d] = LINE[shape], i = await img('silhouettes/' + u), nw = i.naturalWidth || 1856, nh = i.naturalHeight || 4284, hh = 720, w = Math.round(hh * c * nw / (d * nh)), g = cv(w, hh); g.drawImage(i, -a / c * w, -b / d * hh, w / c, hh / d); g.lineJoin = 'round'; g.lineWidth = 8;
    for (const pt of WEAR[shape] || []) { g.beginPath(); pt.forEach((p, j) => g[j ? 'lineTo' : 'moveTo'](p[0] * w, p[1] * hh)); g.closePath(); g.fill(); g.stroke(); } g.globalCompositeOperation = 'source-in'; const q = g.createLinearGradient(0, 0, w, hh); q.addColorStop(0, '#1a1a1a'); q.addColorStop(.5, '#0b0b0b'); q.addColorStop(1, '#050505'); g.fillStyle = q; g.fillRect(0, 0, w, hh); return made[key] = { c: g.c, h: hh, w, ch: hh, up: 0 };
  }
  if (!STREET[shape]) throw new Error('K: there is no person called ' + shape);
  const [f, hh, top, pt] = STREET[shape], i = await img(`frames/street_people_backs/${num(f)}.jpg`); return made[key] = cutPerson(i, hh, top, pt, tone);
}
function cutPerson(i, hh, top, pt, tone) {
  let x0 = 1e9, x1 = 0, y1 = 0; for (let j = 0; j < pt.length; j += 2) { x0 = Math.min(x0, pt[j]); x1 = Math.max(x1, pt[j]); y1 = Math.max(y1, pt[j + 1]); } const w = x1 - x0 + 16, h = y1 - top + 16, ox = x0 - 8, oy = top - 8, n = pt.length / 2, X = j => pt[(j + n) % n * 2] - ox, Y = j => pt[(j + n) % n * 2 + 1] - oy, g = cv(w, h);
  g.filter = 'blur(0.9px)'; g.beginPath(); g.moveTo((X(-1) + X(0)) / 2, (Y(-1) + Y(0)) / 2); for (let j = 0; j < n; j++) g.quadraticCurveTo(X(j), Y(j), (X(j) + X(j + 1)) / 2, (Y(j) + Y(j + 1)) / 2); g.fillStyle = '#000'; g.fill(); g.globalCompositeOperation = 'source-in'; g.filter = tone === 'black' ? 'grayscale(1) brightness(.15)' : 'grayscale(.35) sepia(.4) brightness(.76) contrast(1.16)'; g.drawImage(i, -ox, -oy); g.filter = 'none';
  if (tone !== 'black') {
    g.globalCompositeOperation = 'source-atop'; g.beginPath(); for (let j = 0; j < n; j++) g[j ? 'lineTo' : 'moveTo'](X(j), Y(j)); g.closePath(); g.lineJoin = 'round'; g.strokeStyle = 'rgba(16,8,4,.8)'; g.filter = 'blur(3px)'; g.lineWidth = 11; g.stroke(); g.filter = 'none'; g.fillStyle = 'rgba(84,40,18,.24)'; g.fillRect(0, 0, w, h);
    let q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, 'rgba(20,9,4,.05)'); q.addColorStop(.4, 'rgba(18,8,4,.34)'); q.addColorStop(1, 'rgba(8,4,2,.92)'); g.fillStyle = q; g.fillRect(0, 0, w, h); const r = tone === 'right'; q = g.createLinearGradient(r ? w : 0, 0, r ? w * .1 : w * .9, 0); q.addColorStop(0, 'rgba(255,176,104,.36)'); q.addColorStop(.3, 'rgba(190,104,50,.12)'); q.addColorStop(.55, 'rgba(10,4,2,.3)'); q.addColorStop(1, 'rgba(6,3,1,.72)'); g.fillStyle = q; g.fillRect(0, 0, w, h);
  } return { c: g.c, h: hh, w, ch: h, up: 8 };
}
function figure(box, o) {
  o = start({ shape: 'man_arms_crossed', x: 200, y: 200, h: 420, mirror: false, enter: 0, dur: .72, tone: 'black', leave: .3, name: 'figure', ...o }); const wrap = node('div', '', o.name); let ready2 = false;
  return part(box, o, wrap, async (t, out) => {
    if (!ready2) { ready2 = true; const s = await sprite(o.shape, o.tone), k = o.h / s.h, w = Math.ceil(s.w * k), h = Math.ceil(s.ch * k), g = cv(w, h); g.drawImage(s.c, 0, 0, w, h); wrap.style.left = o.x - w / 2 + 'px'; wrap.style.top = o.y - s.up * k + 'px'; wrap.style.width = w + 'px'; wrap.style.height = h + 'px'; g.c.style.cssText = 'position:absolute;left:0;top:0;' + (o.mirror ? 'transform:scaleX(-1);' : '') + (o.edge ? `filter:drop-shadow(1.4px 0 0 ${o.edge}) drop-shadow(-1.4px 0 0 ${o.edge}) drop-shadow(0 -1.4px 0 ${o.edge})` : ''); if (o.y + o.h < 760) wrap.appendChild(node('div', `left:${w / 2 - o.h * .17}px;top:${Math.min(o.h - 15, 734 - o.y)}px;width:${o.h * .34}px;height:22px;background:radial-gradient(closest-side,rgba(0,0,0,.34),rgba(0,0,0,0))`)); wrap.appendChild(g.c); }
    const p = o.enter ? P(t, o.from, o.from + o.dur) : 1, e = ease.out(p); pose(wrap, { a: Math.min(1, p * 3.2) * (1 - out), blur: (1 - e) * 7 + (o.h > 650 ? 1.6 : 0), x: o.enter * (1 - e) + Math.sin(t * .9 + o.x) * 3, y: o.enter ? -Math.abs(Math.sin((t - o.from) * 9)) * 7 * (1 - e) : 0 });
  });
}
function crowd(box, o) {
  // second version (28 December 2026): every person has a place of his own, three rows deep, and a thin edge of wall light, so that black before black can still be told apart
  o = { count: 20, first: 2, keep: [390, 900], seed: 7, tone: 'black', edge: '#e4e3df', name: 'crowd', ...o }; o.from = o.from ?? 0; const r = rng(o.seed), kinds = Object.keys(LINE), big = Object.keys(STREET), [a, b] = o.gather || [o.from + .5, o.from + 3.5], list = [], side = [[], []];
  for (let i = 0; i < o.count; i++) side[i % 2].push(i);
  side.forEach((L, s) => { const left = s === 0, n = L.length, rows = n < 4 ? 1 : n < 8 ? 2 : 3, w = left ? o.keep[0] + 5 : W - o.keep[1] + 5;
    L.forEach((i, k) => { const row = i < o.first ? 1 : k % rows, inRow = L.filter((q, m) => (q < o.first ? 1 : m % rows) === row), m = inRow.indexOf(i), step = w / inRow.length, off = step * (m + .5 + (row === 1 ? 0 : row === 0 ? -.28 : .28)) + (r() - .5) * step * .25, d = off, x = left ? o.keep[0] - 30 - d : o.keep[1] + 30 + d, h = [350, 430, 540][rows === 1 ? 1 : row] + r() * 34, hy = [286, 262, 232][rows === 1 ? 1 : row] + (r() - .5) * 26;
      const shape = row === 2 && m % 2 === 1 ? big[(Math.floor(r() * big.length))] : kinds[(i * 5 + s + Math.floor(i / 6)) % kinds.length]; list.push({ row, shape, x, y: hy, h, mirror: r() < .5, tone: o.tone, edge: o.edge, from: i < o.first ? o.from : lerp(a, b, (i - o.first) / Math.max(1, o.count - o.first - 1)), to: o.to, enter: i < o.first ? 0 : (left ? -1 : 1) * (i % 4 === 3 ? 140 : 300), name: o.name + ' ' + (i + 1) }); }); });
  return all(list.sort((p, q) => p.h - q.h).map(p => figure(box, p)));
}

// ---------- places that are drawn ----------
const noise = (w, h, seed, lo, hi) => { const g = cv(w, h), d = g.createImageData(w, h), r = rng(seed); for (let i = 0; i < d.data.length; i += 4) { const v = lo + (hi - lo) * (r() + r()) / 2; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); return g.c; };
let fine = null; const fineOf = () => fine = fine || noise(640, 360, 77, 0, 255);
function wall(box, o) {
  o = start({ floor: 620, tile: 105, zoom: null, name: 'wall', ...o }); const g = cv(1500, 844), el = g.c; el.style.cssText = 'position:absolute;left:-110px;top:-68px'; el.dataset.name = 'ground ' + o.name; let drawn = false; const F = o.floor + 68, zoom = o.zoom || [[o.from, 1], [o.from + 6, 1.03]];
  return part(box, o, el, (t, out) => {
    if (!drawn) {
      drawn = true; let q = g.createRadialGradient(750, 330, 80, 750, 360, 900); q.addColorStop(0, '#f1f0ec'); q.addColorStop(.6, '#e2e1dd'); q.addColorStop(1, '#bdbcb8'); g.fillStyle = q; g.fillRect(0, 0, 1500, 844); g.lineWidth = 1.4; const ln = (a, b, c, d) => { for (const [s, k] of [['rgba(120,120,116,.23)', 0], ['rgba(255,255,255,.5)', 1.6]]) { g.strokeStyle = s; g.beginPath(); g.moveTo(a + (a === c ? k : 0), b + (b === d ? k : 0)); g.lineTo(c + (a === c ? k : 0), d + (b === d ? k : 0)); g.stroke(); } }; for (let x = 15; x < 1500; x += o.tile) ln(x, 0, x, F); for (let y = 30; y < F; y += o.tile) ln(0, y, 1500, y);
      g.globalCompositeOperation = 'overlay'; g.globalAlpha = .16; g.drawImage(fineOf(), 0, 0, 1500, 844); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; q = g.createLinearGradient(0, F, 0, 844); q.addColorStop(0, '#a3a29f'); q.addColorStop(.12, '#b2b1ae'); q.addColorStop(1, '#7c7b78'); g.fillStyle = q; g.fillRect(0, F, 1500, 844 - F); q = g.createLinearGradient(0, F - 33, 0, F); q.addColorStop(0, 'rgba(60,60,58,0)'); q.addColorStop(1, 'rgba(60,60,58,.28)'); g.fillStyle = q; g.fillRect(0, F - 33, 1500, 33);
    } pose(el, { a: 1 - out, s: Math.max(1, val(zoom, t)) });
  }, true);
}
// a panelled hall with an open door, 1600 x 900
let hallArt = null;
function hall() {
  if (hallArt) return hallArt; const g = cv(1600, 900), r = rng(5), fy = 730, l = 682, rr = 918, tp = 170, cw = 40; let q; const down = (y0, y1, c) => { const q = g.createLinearGradient(0, y0, 0, y1); c.forEach((v, i) => q.addColorStop(i / (c.length - 1), v)); return q; };
  g.fillStyle = down(0, 760, ['#1a0b05', '#3d1b0c', '#2a1208']); g.fillRect(0, 0, 1600, 900);
  const pan = (x, y, w, h) => { for (let k = 0; k < 4; k++) { const o = k * 5; g.lineWidth = 5; g.strokeStyle = ['#120703', '#5a2c15', '#1a0a05', '#4a2311'][k]; g.beginPath(); g.moveTo(x + o, y + h - o); g.lineTo(x + o, y + o); g.lineTo(x + w - o, y + o); g.stroke(); g.strokeStyle = ['#6a3519', '#160804', '#53280f', '#1c0b05'][k]; g.beginPath(); g.moveTo(x + o, y + h - o); g.lineTo(x + w - o, y + h - o); g.lineTo(x + w - o, y + o); g.stroke(); } const q = g.createLinearGradient(x, y, x + w, y + h); q.addColorStop(0, 'rgba(110,52,24,.32)'); q.addColorStop(1, 'rgba(14,5,2,.45)'); g.fillStyle = q; g.fillRect(x + 20, y + 20, w - 40, h - 40); };
  for (const s of [-1, 1]) for (let k = 0; k < 4; k++) { const c = 800 + s * (262 + k * 172); pan(c - 74, 150, 148, 330); pan(c - 74, 506, 148, 190); } for (const [y, h] of [[104, 16], [486, 12], [704, 30]]) { g.fillStyle = down(y, y + h, ['#6b361b', '#3a190b', '#0f0502']); g.fillRect(0, y, 1600, h); }
  g.save(); g.globalCompositeOperation = 'overlay'; for (let k = 0; k < 1500; k++) { const x = r() * 1600, y = r() * 740, h = 60 + r() * 260; g.strokeStyle = r() < .5 ? `rgba(0,0,0,${.05 + r() * .14})` : `rgba(255,180,120,${.03 + r() * .09})`; g.lineWidth = .6 + r() * 1.8; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + r() * 5 - 2.5, y + h * .3, x + r() * 6 - 3, y + h * .6, x + r() * 4 - 2, y + h); g.stroke(); } g.restore();
  g.fillStyle = down(fy, 900, ['#5a2f17', '#231007']); g.fillRect(0, fy, 1600, 170); for (let k = -26; k <= 26; k++) { g.strokeStyle = 'rgba(10,4,2,.6)'; g.lineWidth = 1.6; g.beginPath(); g.moveTo(800 + k * 46, fy); g.lineTo(800 + k * 108, 900); g.stroke(); }
  g.save(); g.globalCompositeOperation = 'screen'; g.filter = 'blur(12px)'; g.fillStyle = down(fy, 900, ['rgba(255,170,90,.36)', 'rgba(200,100,40,.05)']); g.beginPath(); g.moveTo(690, fy); g.lineTo(910, fy); g.lineTo(1080, 900); g.lineTo(520, 900); g.fill(); g.restore();
  const c = ['#150804', '#5b2d15', '#3a1a0b', '#74401f', '#2a1107', '#4c2511']; for (const [x, cc] of [[l - cw, c], [rr, c.slice().reverse()]]) { q = g.createLinearGradient(x, 0, x + cw, 0); cc.forEach((v, i) => q.addColorStop(i / 5, v)); g.fillStyle = q; g.fillRect(x, tp - cw, cw, fy - tp + cw); }
  g.fillStyle = down(tp - cw, tp, ['#6d391c', '#2c1308', '#5a2d15', '#371809', '#1a0a04']); g.fillRect(l - cw, tp - cw, rr - l + cw * 2, cw); g.fillStyle = down(tp - cw - 34, tp - cw, ['#7a4323', '#3b1a0c', '#64331a', '#1a0a04']); g.fillRect(l - cw - 26, tp - cw - 34, rr - l + cw * 2 + 52, 34); g.fillStyle = 'rgba(255,176,98,.55)'; g.fillRect(l - 4, tp, 4, fy - tp); g.fillRect(rr, tp, 4, fy - tp); g.clearRect(l, tp, rr - l, fy - tp);
  for (const s of [-1, 1]) { const x = 800 + s * 272, y = 295; g.save(); g.globalCompositeOperation = 'screen'; for (const [R, o] of [[230, .55], [90, .6]]) { q = g.createRadialGradient(x, y - 10, 0, x, y - 10, R); q.addColorStop(0, `rgba(255,160,70,${o})`); q.addColorStop(.4, `rgba(200,90,25,${o * .35})`); q.addColorStop(1, 'rgba(90,30,5,0)'); g.fillStyle = q; g.fillRect(x - 240, y - 250, 480, 480); } g.restore(); g.fillStyle = '#8a6231'; g.fillRect(x - 3, y + 18, 6, 38); g.fillStyle = down(y - 26, y + 22, ['#ffdfa0', '#ffeec4', '#f5b765']); g.beginPath(); g.moveTo(x - 15, y - 26); g.lineTo(x + 15, y - 26); g.lineTo(x + 24, y + 22); g.lineTo(x - 24, y + 22); g.fill(); }
  g.globalCompositeOperation = 'source-atop'; q = g.createRadialGradient(800, 480, 140, 800, 480, 860); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(.5, 'rgba(5,2,1,.42)'); q.addColorStop(1, 'rgba(4,2,1,.9)'); g.fillStyle = q; g.fillRect(0, 0, 1600, 900); return hallArt = g.c;
}
const CU = [[0, 0], [.36, .013], [.48, .087], [.58, .143], [.68, .218], [.78, .32], [.88, .465], [.98, .615], [1.08, .76], [1.2, .87], [1.43, .95], [1.98, .985], [3.28, 1.03]];
function doorway(box, o) {
  o = start({ out: null, dur: 1.4, start: 0, crop: null, look: 'warm', middle: 640, glow: [], people: 50, crowd_light: 1.35, walk: null, name: 'doorway', ...o }); if (o.out === null) o.out = o.from + 1.3; if (o.walk === null) o.walk = o.out + 1.2; const g = cv(W, H), el = g.c; el.style.cssText = 'position:absolute;left:0;top:0'; el.dataset.name = 'ground ' + o.name; let room = null, who = null;
  const setup = async () => {
    const i = await frame(o.src, o.start), s = cv(W, H); cover(s, i, o.crop, 0, 0, W, H); const r = cv(W, 1120), look = LOOK[o.look] || o.look; r.filter = look; r.drawImage(s.c, 0, 0, W, 4, 0, 0, W, 402); r.drawImage(s.c, 0, 400); r.filter = 'none'; r.globalCompositeOperation = 'multiply'; r.fillStyle = 'rgb(255,218,194)'; r.fillRect(0, 0, W, 1120); r.globalCompositeOperation = 'screen'; let q; for (const [x, y, R] of o.glow) { q = r.createRadialGradient(x, y + 400, 0, x, y + 400, R); q.addColorStop(0, 'rgba(255,158,66,.46)'); q.addColorStop(.35, 'rgba(225,115,38,.2)'); q.addColorStop(1, 'rgba(120,50,10,0)'); r.fillStyle = q; r.fillRect(0, 0, W, 1120); } r.globalCompositeOperation = 'multiply'; q = r.createLinearGradient(0, 60, 0, 560); q.addColorStop(0, '#1c120c'); q.addColorStop(1, '#fff'); r.fillStyle = q; r.fillRect(0, 0, W, 1120); q = r.createLinearGradient(0, 820, 0, 1120); q.addColorStop(0, '#fff'); q.addColorStop(1, '#6b5648'); r.fillStyle = q; r.fillRect(0, 0, W, 1120);
    const names = Object.keys(STREET), R = rng(11), L = []; for (const [row, n, x0, dx, f, b] of [[0, 9, 172, 56, 1, .55], [1, 7, 196, 70, 1.24, .75], [2, 5, 226, 92, 1.55, .9], [3, 3, 322, 138, 1.98, .8], [4, 2, 410, 190, 2.55, .5]]) for (const sd of [-1, 1]) for (let j = 0; j < n; j++) L.push({ k: names[(j * 3 + row * 2 + (sd > 0 ? 1 : 0)) % names.length], x: sd * (x0 + j * dx + (j % 2) * 11), f: f + (j % 2) * .07, m: (j % 2 === 0) === (sd > 0), b: b - .03 * j, ph: R() * 6, v: .6 + R() * .5, keep: R() });
    who = L.filter(p => p.keep < o.people / 52).sort((a, b) => a.f - b.f); for (const p of who) p.s = await sprite(p.k, (p.x < 0) !== p.m ? 'right' : 'left'); room = r.c;
  };
  return part(box, o, el, async (t, out) => {
    if (!room) await setup(); const c = keys(CU, (t - o.out) * 1.4 / o.dur), c1 = Math.min(1, c), slow = .03 * P(t, o.from, o.from + 1.7), s = (1 + slow) / (1 + c), yb = lerp(722 + slow * 300, 662, c1), cx = lerp(640, o.middle, c1); wipe(g); g.fillStyle = '#050201'; g.fillRect(0, 0, W, H); g.drawImage(room, 640 - cx * s, yb - 1120 * s, W * s, 1120 * s);
    if (c > .004) {
      const S = 1.21 / (.21 + c), ox = 640 - 800 * S, oy = 380 - 470 * S, b = cl((S - 1.25) * 1.6, 0, 7), vx = Math.max(0, -ox / S - 8), vy = Math.max(0, -oy / S - 8), vw = Math.min(1600 - vx, W / S + 16), vh = Math.min(900 - vy, H / S + 16); g.filter = (b > .5 ? `blur(${b.toFixed(1)}px) ` : '') + `brightness(${lerp(.5, 1, cl(c * 1.15)).toFixed(3)})`; g.drawImage(hall(), vx, vy, vw, vh, ox + vx * S, oy + vy * S, vw * S, vh * S); g.filter = 'none';
      for (const p of who) { const wk = P(t, o.walk, o.walk + 2), f = p.f * (1 - .085 * wk * p.v), d = 1.21 / f - 1 + c; if (d < .12) continue; const S = 1.21 / d; if (S > 7) continue; const x = 640 + p.x / p.f * S * (1 - .03 * wk * p.v) + Math.sin(t * 3.3 * p.v + p.ph) * 2.4 * S * wk, u = Math.pow(c1, 2.2), top = lerp(300, 180, u) + lerp(15, 140, u) * S + Math.sin(t * 6.6 * p.v + p.ph) * 3.2 * S * wk; if (x < -220 * S || x > W + 220 * S) continue; const k = 330 * S / p.s.h, bl = cl((S / p.f - 1.12) * 5, 0, 9) + cl((p.f - 1.7) * 1.8, 0, 2); g.save(); g.globalAlpha = P(d, .12, .24); g.translate(x, top); if (p.m) g.scale(-1, 1); g.filter = (bl > .4 ? `blur(${bl.toFixed(1)}px) ` : '') + `brightness(${(p.b * o.crowd_light * lerp(1.25, 1, c1)).toFixed(2)})`; g.drawImage(p.s.c, -p.s.w * k / 2, -8 * k, p.s.w * k, p.s.ch * k); g.restore(); }
      const v = g.createLinearGradient(0, 0, 0, 330); v.addColorStop(0, `rgba(8,3,1,${.5 * c1})`); v.addColorStop(1, 'rgba(8,3,1,0)'); g.fillStyle = v; g.fillRect(0, 0, W, 330);
    } const e = g.createRadialGradient(640, 340, 300, 640, 360, 800); e.addColorStop(0, 'rgba(0,0,0,0)'); e.addColorStop(1, 'rgba(0,0,0,.45)'); g.fillStyle = e; g.fillRect(0, 0, W, H); el.style.opacity = 1 - out;
  }, true);
}

// ---------- light and grain ----------
function light(box, o) {
  o = start({ kind: 'edges', color: '#46200a', amount: .6, side: 'left', x: 640, y: 360, r: 420, reach: 860, soft: .5, leave: .4, name: '', ...o }); const c = rgb(o.kind === 'edges' ? '#000000' : o.color).join(','), a = v => `rgba(${c},${v})`, el = node('div', `width:${W}px;height:${H}px;pointer-events:none`);
  el.style.background = o.kind === 'side' ? `linear-gradient(to ${o.side === 'left' ? 'right' : 'left'}, ${a(1)} 0, ${a(.86)} ${o.reach * .45}px, ${a(.42)} ${o.reach * .75}px, ${a(0)} ${o.reach}px)` : o.kind === 'glow' ? `radial-gradient(circle ${o.r}px at ${o.x}px ${o.y}px, ${a(1)}, ${a(.4)} 35%, ${a(0)})` : `radial-gradient(circle 800px at 640px 350px, ${a(0)} 37%, ${a(1)})`;
  return part(box, o, el, (t, out) => { el.style.opacity = val(o.amount, t) * ease.soft(P(t, o.from, o.from + o.soft)) * (1 - out); });
}
function grain(box, o) {
  o = { amount: .06, ...o }; box.style.mixBlendMode = 'overlay'; const g = cv(640, 360); g.c.style.cssText = `position:absolute;left:0;top:0;width:${W}px;height:${H}px`; box.appendChild(g.c); let G = null, last = -1;
  return t => { G = G || [1, 2, 3, 4, 5].map(s => noise(640, 360, s, 60, 196)); const i = Math.round(t * 30) % 5; if (i !== last) { last = i; g.drawImage(G[i], 0, 0); } g.c.style.opacity = val(o.amount, t); };
}
// own drawing, when nothing above does it
function draw(box, o, fn) {
  o = start({ x: 0, y: 0, w: 400, h: 300, name: 'drawing', ...o }); const el = node('canvas', '', o.name); el.width = o.w; el.height = o.h; el.style.left = o.x + 'px'; el.style.top = o.y + 'px'; const g = el.getContext('2d'); g.c = el;
  return part(box, o, el, async (t, out) => { wipe(g); g.save(); await fn(g, t, t - o.from); g.restore(); const e = ease.out(P(t, o.from, o.from + .4)); pose(el, { a: e * (1 - out), blur: (1 - e) * 7 + out * 8, y: (1 - e) * 18 }); });
}

const ready = (async () => {
  await null; // `self` stands below
  if (!document.body) await new Promise(r => document.addEventListener('DOMContentLoaded', r, { once: true }));
  const d = document.createElement('div'); d.innerHTML = '<svg width="0" height="0" style="position:absolute"><filter id="k-edge" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="4.6"/><feComponentTransfer><feFuncA type="linear" slope="9" intercept="-1.5"/></feComponentTransfer></filter><filter id="k-close" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="9"/><feComponentTransfer><feFuncA type="linear" slope="7" intercept="-3"/></feComponentTransfer></filter></svg>'; document.body.appendChild(d.firstChild);
  await Promise.all([['KTall', 'bebasneue'], ['KWide', 'montserrat', '100 900'], ['KPlain', 'inter', '100 900'], ['KSerif', 'abrilfatface']].map(async ([n, f, w]) => { const x = new FontFace(n, `url("${self.base}fonts/${f}.ttf")`, w ? { weight: w } : {}); await x.load(); document.fonts.add(x); }));
})();
const self = { base: 'file:///D:/App/cache/night28/materials/', W, H, COLOR, LOOK, P, lerp, ease, keys, rng, mix, ready, all, passage, words, label, band, clip, photo, man, figure, crowd, wall, doorway, light, grain, draw, frame, img };
return self;
})();
if (typeof window !== 'undefined') window.K = K;
