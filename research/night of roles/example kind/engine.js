// The scene pieces, drawn on a canvas 1920x1080. draw(t) is a pure function of time. Code works out every size, place and second.
// window.setup(job) once, then window.frame(t) -> jpeg, window.boxes(t) -> what lies where (for the checks).
const W = 1920, H = 1080, SANS = "Bahnschrift", SERIF = "Georgia";
const cv = document.createElement("canvas"); cv.width = W; cv.height = H; document.body.appendChild(cv);
const out = cv.getContext("2d");
const sc = new OffscreenCanvas(W, H), g = sc.getContext("2d");
const layer = new OffscreenCanvas(W, H), lg = layer.getContext("2d");
let J, IMG = {}, BOXES = [];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = x => 1 - Math.pow(1 - clamp(x), 3), back = x => { x = clamp(x); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const lerp = (a, b, u) => a + (b - a) * u;
const rnd = i => { const x = Math.sin(i * 127.1 + 31.7) * 43758.5453; return x - Math.floor(x); };
const box = (kind, x, y, w, h, name) => BOXES.push({ kind, x: Math.round(x), y: Math.round(y), w: Math.round(w), h: Math.round(h), name });
const S = i => J.words[i].s, clean = w => w.replace(/[.,?!]+$/, "");

// ---------- the speaker: a STAND-IN. Real footage replaces these three: room(), person(ctx) (a cut-out frame) and FACE() ----------
const VIEWS = [{ x: 960, y: 430, r: 150 }, { x: 1230, y: 420, r: 140 }, { x: 700, y: 420, r: 140 }];
function faceBox(V, z) { const cx = 960 + (V.x - 960) * z, cy = 470 + (V.y - 470) * z, r = V.r * z; return { x: cx - r * .82, y: cy - r, w: r * 1.64, h: r * 2.1 }; }
function room(c) {
  c.fillStyle = "#060607"; c.fillRect(0, 0, W, H);
  const r = c.createRadialGradient(960, 420, 60, 960, 420, 900); r.addColorStop(0, "#23252b"); r.addColorStop(1, "rgba(6,6,7,0)"); c.fillStyle = r; c.fillRect(0, 0, W, H);
}
function person(c, V, z, t) {
  c.save(); c.translate(960, 470); c.scale(z, z); c.translate(-960, -470);
  const x = V.x + Math.sin(t * 1.7) * 6, y = V.y + Math.sin(t * 2.3) * 4, r = V.r;
  const body = c.createLinearGradient(0, y, 0, y + r * 5); body.addColorStop(0, "#8b8d93"); body.addColorStop(1, "#4b4d53"); c.fillStyle = body;
  c.beginPath(); c.moveTo(x - r * 2.5, 1250); c.bezierCurveTo(x - r * 2.4, y + r * 1.9, x - r * 1.5, y + r * 1.45, x - r * .5, y + r * 1.3);
  c.lineTo(x + r * .5, y + r * 1.3); c.bezierCurveTo(x + r * 1.5, y + r * 1.45, x + r * 2.4, y + r * 1.9, x + r * 2.5, 1250); c.fill();
  c.fillStyle = "#7d7f86"; c.fillRect(x - r * .38, y + r * .8, r * .76, r * .65);
  const head = c.createRadialGradient(x - r * .3, y - r * .35, r * .2, x, y, r * 1.3); head.addColorStop(0, "#b4b6bc"); head.addColorStop(1, "#6d6f76"); c.fillStyle = head;
  c.beginPath(); c.ellipse(x, y + r * .05, r * .82, r * 1.05, 0, 0, 7); c.fill();
  c.restore();
}
function placeholderMarks(c, V, z) {
  const f = faceBox(V, z); c.save(); c.strokeStyle = "rgba(255,255,255,.28)"; c.setLineDash([10, 10]); c.lineWidth = 2; c.strokeRect(f.x, f.y, f.w, f.h);
  c.font = `600 22px ${SANS}`; c.fillStyle = "rgba(255,255,255,.45)"; c.textAlign = "center"; c.fillText("STAND-IN  ·  face box", f.x + f.w / 2, f.y + f.h * .55); c.restore();
}
function footage(c, V, z, t, behind) {
  room(c); if (behind) behind(c);
  person(c, V, z, t);
  c.fillStyle = "#101114"; c.fillRect(0, 985, W, 95); c.fillStyle = "#1c1d21"; c.fillRect(0, 985, W, 4);
  placeholderMarks(c, V, z);
  const f = faceBox(V, z); box("face", f.x, f.y, f.w, f.h);
}
// ---------- the page, the words ----------
function page(c) { const r = c.createRadialGradient(960, 480, 100, 960, 540, 1250); r.addColorStop(0, "#f6f6f7"); r.addColorStop(1, "#cfd0d4"); c.fillStyle = r; c.fillRect(0, 0, W, H); }
function blue(c, x, w) { const gr = c.createLinearGradient(x, 0, x + w, 0); gr.addColorStop(0, "#232f96"); gr.addColorStop(1, "#2f76b6"); return gr; }
const ZONE = { top: [160, 70, 1600, 300, "center"], bottom: [210, 730, 1500, 320, "center"], left: [90, 180, 720, 720, "left"], right: [1110, 180, 720, 720, "left"], center: [260, 250, 1400, 580, "center"] };
const NARROW = .84;
function font(c, kind, px) { c.kind = kind; if (kind === "run") c.font = `600 ${px}px ${SANS}`; else c.font = `${kind === "slant" ? "italic " : ""}400 ${px}px ${SERIF}`; }
const wide = (c, text) => c.measureText(text).width * (c.kind === "run" ? NARROW : 1);
function write(c, text, x, y) { if (c.kind !== "run") return c.fillText(text, x, y); c.save(); c.translate(x, y); c.scale(NARROW, 1); c.fillText(text, 0, 0); c.restore(); }
// the sentence in a zone: running words in lines, the big word huge on its own line, the slanted word italic. Words appear one by one.
function words(c, m, t, zone, onPage, opt = {}) {
  const [zx, zy, zw, zh, align] = ZONE[zone]; const ink = onPage ? "#17181c" : "#fff";
  const run = opt.run || (onPage ? 66 : 62), list = [];
  for (let i = m.from; i <= m.to; i++) {
    if (opt.skip && opt.skip.includes(i)) continue;
    const big = m.big === i && !opt.nobig, slant = !big && m.slant === i;
    list.push({ i, big, kind: big ? (m.slant === i ? "slant" : "serif") : slant ? "slant" : "run", text: big ? clean(J.words[i].w) : J.words[i].w });
  }
  if (!list.length) return;
  let bigpx = opt.bigpx || (onPage ? 250 : 170);
  for (const w of list) if (w.big) { font(c, w.kind, bigpx); const n = wide(c, w.text); if (n > zw) bigpx = Math.floor(bigpx * zw / n); }
  const lines = []; let line = [], used = 0;
  for (const w of list) {
    w.px = w.big ? bigpx : w.kind === "slant" ? Math.round(run * 1.18) : run; font(c, w.kind, w.px); w.w = wide(c, w.text); w.gap = run * .26;
    if (w.big) { if (line.length) lines.push(line); lines.push([w]); line = []; used = 0; continue; }
    if (line.length && (used + w.w > zw || line.length >= (zw < 900 ? 4 : 7))) { lines.push(line); line = []; used = 0; }
    line.push(w); used += w.w + w.gap;
  }
  if (line.length) lines.push(line);
  const lh = l => l[0].big ? bigpx * .98 : run * 1.22, total = lines.reduce((a, l) => a + lh(l), 0);
  let y = zone === "bottom" ? zy + zh - total - 20 : zone === "top" ? zy : zy + (zh - total) / 2;
  if (!onPage) { c.save(); c.shadowColor = "rgba(0,0,0,.85)"; c.shadowBlur = 24; }
  for (const l of lines) {
    const n = l.reduce((a, w) => a + w.w + w.gap, -l[l.length - 1].gap); let x = align === "center" ? zx + (zw - n) / 2 : zx; const h = lh(l);
    for (const w of l) {
      const age = t - S(w.i), a = age >= 0 ? ease(age / .14) : (age > -.2 ? .22 : 0);
      if (a > 0) {
        c.save(); c.globalAlpha = a; font(c, w.kind, w.px); c.textBaseline = "alphabetic";
        c.fillStyle = w.big ? (onPage ? blue(c, x, w.w) : "#fff") : ink;
        const base = y + h * (w.big ? .82 : .78); const dy = (1 - ease(age / .18)) * (w.big ? 50 : 14);
        if (w.big && age >= 0 && age < .16) c.filter = `blur(${(1 - age / .16) * 14}px)`;
        write(c, w.text, x, base + dy); c.restore();
        box("word", x, base - w.px * .74, w.w, w.px * .96, w.text);
      }
      x += w.w + w.gap;
    }
    y += h;
  }
  if (!onPage) c.restore();
}
function label(c, text, x, y, px, o = {}) {
  c.save(); font(c, o.kind || "run", px); c.textAlign = "center"; c.textBaseline = "middle"; const n = wide(c, text);
  c.globalAlpha = o.a ?? 1; c.fillStyle = o.color || "#17181c"; write(c, text, x, y); c.restore(); box(o.of || "word", x - n / 2, y - px * .5, n, px, text);
}
function card(c, x, y, w, h, fill = "#fff", r = 22) { c.save(); c.shadowColor = "rgba(20,22,40,.22)"; c.shadowBlur = 40; c.shadowOffsetY = 18; c.fillStyle = fill; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); c.restore(); }
function thing(c, name, x, y, h, o = {}) {                 // a grey object standing on the point (x, y); h = its height on screen
  const im = IMG[name]; if (!im) return; let w = h * im.width / im.height; const maxw = o.maxw || 1700; if (w > maxw) { h *= maxw / w; w = maxw; }
  c.save(); c.globalAlpha = o.a ?? 1; if (o.filter) c.filter = o.filter; c.drawImage(im, x - w / 2, y - h, w, h); c.restore();
  if (!o.quiet) box("thing", x - w / 2 + w * .08, y - h + h * .05, w * .84, h * .9, name);
  return { w, h };
}
const freeSide = V => V.x > 960 ? "left" : "right";
function picRegion(place) { return { left: [1060, 1010, 800, 920], right: [860 - 0, 1010, 800, 920], top: [960, 1050, 1500, 690], bottom: [960, 760, 1500, 700] }[place] || [960, 1050, 1500, 690]; }
// where the picture stands when the words are at `place`: [centre x, floor y, widest, tallest]
function beside(place) { return place === "left" ? [1370, 990, 880, 820] : place === "right" ? [550, 990, 880, 820] : place === "bottom" ? [960, 740, 1500, 650] : [960, 1040, 1500, 660]; }
const NUMBER = /^(one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|hundred|thousand|million|\d[\d,]*)$/i;
function numberWords(m, on) { const out = [on]; for (let i = on + 1; i <= m.to && NUMBER.test(clean(J.words[i].w)); i++) out.push(i); return out; }

// ---------- the pieces. Each: (c, m, t, u) where m = the moment (with m.set = the worker's settings), u = seconds since it began ----------
const PIECES = {
  talk(c, m, t, u) { const z = 1 + u * .012; footage(c, m.V, z, t); words(c, m, t, m.at === "top" ? "bottom" : (m.at === "left" || m.at === "right") ? freeSide(m.V) : "bottom", false); },
  punch_in(c, m, t, u) { const z = 1.34 + u * .015; footage(c, m.V, z, t); words(c, m, t, "bottom", false); },
  words_beside(c, m, t, u) { footage(c, m.V, 1 + u * .012, t); words(c, m, t, freeSide(m.V), false, { run: 70 }); },
  word_behind(c, m, t, u) {
    const V = m.V, word = m.set.word || clean(J.words[m.big ?? m.to].w); const on = m.big ?? m.from;
    footage(c, V, 1.02 + u * .012, t, cc => {
      let px = 520; font(cc, "serif", px); const n = cc.measureText(word).width; if (n > 1780) px *= 1780 / n; font(cc, "serif", px);
      const a = ease((t - S(on)) / .2); if (t < S(on) - .02) return; cc.save(); cc.globalAlpha = .72 * a; cc.fillStyle = "#e8e8ec"; cc.textAlign = "center";
      cc.fillText(word, 960, V.y + px * .08 + (1 - a) * 60); cc.restore();
      box("behind", 960 - cc.measureText(word).width / 2, V.y - px * .65, cc.measureText(word).width, px * .9, word);
    });
    words(c, m, t, "bottom", false, { skip: [on], nobig: true });
  },
  big_word(c, m, t, u) { page(c); words(c, { ...m, big: m.big ?? m.to }, t, "center", true, { bigpx: 330, run: 74 }); },
  face_brackets(c, m, t, u) {
    const z = 1.08 + u * .01; footage(c, m.V, z, t); const f = faceBox(m.V, z), on = m.set.on ?? m.from, k = back((t - S(on)) / .28);
    if (t >= S(on)) { const pad = 40 + (1 - k) * 220; c.save(); c.strokeStyle = "#fff"; c.lineWidth = 6;
      for (const [sx, sy] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const x = sx ? f.x + f.w + pad : f.x - pad, y = sy ? f.y + f.h + pad * .5 : f.y - pad * .5, dx = sx ? -70 : 70, dy = sy ? -70 : 70; c.beginPath(); c.moveTo(x + dx, y); c.lineTo(x, y); c.lineTo(x, y + dy); c.stroke(); }
      c.restore(); if (m.set.label) label(c, m.set.label.toUpperCase(), f.x + f.w / 2, Math.min(f.y + f.h + 95, 800), 46, { color: "#fff", a: k }); }
    words(c, m, t, "bottom", false);
  },
  pop_tags(c, m, t, u) {
    const z = 1 + u * .012; footage(c, m.V, z, t); const f = faceBox(m.V, z), spots = [[f.x - 200, f.y + 40], [f.x + f.w + 200, f.y - 10], [f.x - 230, f.y + 270]];
    (m.set.tags || []).slice(0, 3).forEach((tg, k) => { if (t < S(tg.on)) return; const s = back((t - S(tg.on)) / .22); c.save(); font(c, "run", 54); const n = wide(c, tg.text) + 56; const [x, y] = spots[k];
      c.translate(x, y); c.scale(s, s); c.rotate((k % 2 ? 1 : -1) * .025); c.fillStyle = "#fff"; c.fillRect(-n / 2, -46, n, 92); c.restore(); label(c, tg.text, x, y + 3, 54, { of: "label" }); box("card", x - n / 2, y - 46, n, 92, "tag"); });
    words(c, m, t, "bottom", false);
  },
  counting_card(c, m, t, u) {
    const z = 1 + u * .012; footage(c, m.V, z, t); const f = faceBox(m.V, z), right = m.V.x <= 960, w = 560, h = 300;
    const x = right ? Math.min(W - w - 60, f.x + f.w + 90) : Math.max(60, f.x - w - 90), y = 260, s = m.set, on = s.on ?? m.from, a = ease(u / .25);
    const k = clamp((t - S(on)) / Math.max(.6, Math.min(1.5, m.e - S(on) - .3))), from = +s.from || 0, to = +s.to || 0, val = Math.round(lerp(from, to, ease(k)));
    c.save(); c.translate(0, (1 - a) * 50); c.globalAlpha = a; card(c, x, y, w, h, "#17181d");
    c.fillStyle = "#9a9ca6"; font(c, "run", 40); write(c, s.label || "", x + 40, y + 70);
    c.fillStyle = "#fff"; font(c, "serif", 116); const txt = val.toLocaleString("en-US"); c.fillText(txt, x + 40, y + 190); const tw = c.measureText(txt).width;
    font(c, "run", 40); c.fillStyle = "#9a9ca6"; write(c, s.unit || "", x + 58 + tw, y + 190);
    const frac = val / Math.max(from, to, 1); c.fillStyle = "#33343b"; c.fillRect(x + 40, y + 235, w - 80, 14); c.fillStyle = to < from ? "#e0404a" : "#3d7be0"; c.fillRect(x + 40, y + 235, (w - 80) * frac, 14); c.restore();
    box("card", x, y, w, h, "number card"); words(c, m, t, "bottom", false);
  },
  tick_list(c, m, t, u) {
    page(c); const items = (m.set.items || []).slice(0, 6), n = items.length, h = Math.min(140, 760 / Math.max(n, 1)), place = m.at === "left" ? "left" : m.at === "right" ? "right" : "left";
    const x = place === "left" ? 1010 : 130, w = 780, y0 = 540 - n * h / 2;
    items.forEach((it, k) => { const a = ease((u - k * .07) / .3), y = y0 + k * h + (1 - a) * 40; c.save(); c.globalAlpha = a; card(c, x, y, w, h - 24, "#fff", 20);
      const done = t >= S(it.on) + .12, r = (h - 24) * .26, cx = x + 56, cy = y + (h - 24) / 2; c.fillStyle = done ? "#2f62c0" : "#d9dade"; c.beginPath(); c.arc(cx, cy, r * (done ? 1 + .35 * Math.sin(Math.PI * clamp((t - S(it.on) - .12) / .25)) : 1), 0, 7); c.fill();
      if (done) { c.strokeStyle = "#fff"; c.lineWidth = 6; c.beginPath(); c.moveTo(cx - r * .45, cy); c.lineTo(cx - r * .1, cy + r * .38); c.lineTo(cx + r * .5, cy - r * .35); c.stroke(); }
      c.fillStyle = "#17181c"; font(c, "run", 48); c.textBaseline = "middle"; write(c, it.text, x + 110, cy + 2); c.restore(); box("card", x, y, w, h - 24, "row " + it.text); });
    words(c, m, t, place, true);
  },
  name_badges(c, m, t, u) {
    page(c); const roles = (m.set.roles || []).slice(0, 2), n = roles.length;
    roles.forEach((r, k) => { const cx = n === 1 ? 960 : 600 + k * 720, on = r.on ?? m.from, p = back((t - Math.min(S(on), m.s + .1 + k * .25)) / .4), w = 470, h = 560;
      c.save(); c.translate(cx, 360); c.scale(Math.max(.02, p), 1); c.rotate((k ? 1 : -1) * .02); card(c, -w / 2, 0, w, h, "#fff", 26); c.fillStyle = "#d4d5da"; c.beginPath(); c.roundRect(-55, 26, 110, 18, 9); c.fill();
      thing(c, "standing-man", 0, 400, 330, { quiet: true }); c.fillStyle = "#2f62c0"; c.fillRect(-w / 2, 418, w, 9); c.restore();
      if (t >= S(on)) label(c, r.text, cx, 360 + 495, 68, { kind: "serif", color: "#232f96", a: ease((t - S(on)) / .2) }); box("card", cx - w / 2, 360, w, h, "badge"); });
    words(c, m, t, "top", true, { run: 56 });
  },
  flow_drawing(c, m, t, u) {
    page(c); const nodes = (m.set.nodes || []).slice(0, 3), xs = [360, 960, 1560], y = 600;
    nodes.forEach((nd, k) => { if (k && t >= S(nd.on) - .25) { c.strokeStyle = "#2f62c0"; c.lineWidth = 8; c.beginPath(); c.moveTo(xs[k - 1] + 150, y); c.lineTo(lerp(xs[k - 1] + 150, xs[k] - 150, ease((t - S(nd.on) + .25) / .35)), y); c.stroke(); } });
    nodes.forEach((nd, k) => { if (t < S(nd.on)) return; const s = back((t - S(nd.on)) / .3); c.save(); c.translate(xs[k], y); c.scale(s, s); card(c, -150, -150, 300, 300, "#fff", 150); thing(c, nd.obj || "standing-man", 0, 105, 210, { quiet: true, maxw: 250 }); c.restore();
      box("thing", xs[k] - 140, y - 140, 280, 280, nd.obj); label(c, nd.label, xs[k], y + 215, 54, { of: "label" }); });
    words(c, m, t, "top", true);
  },
  head_labels(c, m, t, u) {
    const z = 1.02 + u * .008; const labs = (m.set.labels || []).slice(0, 8), f = faceBox(m.V, z); footage(c, m.V, z, t);
    const hx = f.x + f.w / 2, hy = f.y + f.h * .25;
    labs.forEach((l, k) => { if (t < S(l.on) - .1) return; const side = k % 2, row = Math.floor(k / 2), x = side ? Math.min(1720, f.x + f.w + 330) : Math.max(200, f.x - 330), y = 200 + row * 160 + side * 30, a = ease((t - S(l.on) + .1) / .35);
      c.save(); c.strokeStyle = "#3d7be0"; c.lineWidth = 4; const ex = side ? f.x + f.w + 6 : f.x - 6; c.beginPath(); c.moveTo(ex, hy); const x2 = lerp(ex, side ? x - 110 : x + 110, a), y2 = lerp(hy, y, a); c.bezierCurveTo(lerp(ex, x2, .5), hy, lerp(ex, x2, .5), y2, x2, y2); c.stroke(); c.restore();
      if (a > .7) { font(c, "run", 44); const n = Math.max(200, wide(c, l.text) + 50), xc = clamp(x, n / 2 + 40, W - n / 2 - 40); card(c, xc - n / 2, y - 42, n, 84, "#fff", 14); label(c, l.text, xc, y + 2, 44, { of: "label" }); box("card", xc - n / 2, y - 42, n, 84, "label " + l.text); } });
    words(c, m, t, "bottom", false);
  },
  speaker_page(c, m, t, u) {
    page(c); const word = m.set.word || clean(J.words[m.big ?? m.to].w), on = m.big ?? m.from;
    if (t >= S(on) - .05) { let px = 560; font(c, "run", px); const n = wide(c, word); if (n > 1700) px *= 1700 / n; font(c, "run", px); const a = ease((t - S(on) + .05) / .25); c.save(); c.globalAlpha = a; c.textAlign = "center"; const w = wide(c, word); c.fillStyle = blue(c, 960 - w / 2, w); write(c, word, 960, 540 + (1 - a) * 80); c.restore(); box("behind", 960 - w / 2, 540 - px * .75, w, px * .8, word); }
    lg.clearRect(0, 0, W, H); person(lg, VIEWS[0], .92 + u * .01, t);
    c.save(); c.filter = "grayscale(1) brightness(1.02) contrast(1.15) drop-shadow(0px 10px 30px rgba(0,0,0,.35))"; c.drawImage(layer, 0, 40); c.restore();
    placeholderMarks(c, VIEWS[0], .92); const f = faceBox(VIEWS[0], .92); box("face", f.x, f.y + 40, f.w, f.h);
    words(c, m, t, "top", true, { skip: [on], nobig: true });
  },
  speaker_crowd(c, m, t, u) {
    const count = clamp(+m.set.count || 12, 6, 24);
    lg.clearRect(0, 0, W, H); person(lg, VIEWS[0], 1, t);
    footage(c, VIEWS[0], 1, t, cc => { for (let k = count - 1; k >= 0; k--) { const row = Math.floor(k / 8), col = k % 8, a = ease((u - .1 - row * .2 - rnd(k) * .25) / .3), s = .46 - row * .07;
      cc.save(); cc.globalAlpha = a * (.95 - row * .22); cc.filter = "grayscale(1) sepia(1) hue-rotate(190deg) saturate(4) brightness(.55)"; const x = 120 + col * 240 + (row % 2) * 120 + rnd(k + 9) * 40, y = 560 - row * 120 + (1 - a) * 60;
      cc.translate(x, y); cc.scale(s * 1.25, s * 1.25); cc.drawImage(layer, -VIEWS[0].x, -VIEWS[0].y); cc.restore(); } box("thing", 0, 200, 1920, 500, "crowd of copies"); });
    words(c, m, t, "bottom", false);
  },
  speaker_army(c, m, t, u) {
    const s = m.set, on = s.on ?? m.from;
    footage(c, VIEWS[0], 1.02 + u * .01, t, cc => {
      const im = s.obj || "army-in-rows";
      for (let row = 0; row < 3; row++) for (let k = 0; k < 4; k++) { const a = ease((u - row * .12 - k * .04) / .3); thing(cc, im, 250 + k * 470 + (row % 2) * 120 - 60, 470 + row * 190 + (1 - a) * 80, 250 + row * 40, { a: a * (.35 + row * .2), filter: "brightness(.62)", quiet: true, maxw: 460 }); }
      box("thing", 0, 250, 1920, 650, im);
      if (t >= S(on) && s.number) { const k = back((t - S(on)) / .3); cc.save(); cc.textAlign = "center"; font(cc, "run", 380); cc.translate(960, 420); cc.scale(k, k); cc.fillStyle = "rgba(225,226,232,.82)"; write(cc, s.number, 0, 0); const n = wide(cc, s.number); cc.restore(); box("behind", 960 - n / 2, 140, n, 300, s.number); }
    });
    words(c, m, t, "bottom", false, { nobig: true });
  },
  one_object(c, m, t, u) {
    page(c); const s = m.set, on = s.on ?? m.from, place = m.at || "top"; let [cx, fy, mw, mh] = beside(place); const d = t - S(on);
    let h = mh, y = fy, x = cx, scale = 1, a = ease(u / .25), blurpx = 0;
    if (s.act === "fall") { const k = clamp(d / .35); y = d < 0 ? -200 : lerp(-100, fy, k * k); blurpx = d >= 0 && k < 1 ? 10 * k : 0; if (d > .35) y += Math.sin((d - .35) * 30) * 14 * Math.exp(-(d - .35) * 9); }
    else if (s.act === "rise") y = fy + (1 - ease(u / .9)) * 420;
    else if (s.act === "grow") scale = .45 + .55 * back(d / .5);
    else if (s.act === "shrink") scale = 1 - .62 * ease(d / .6);
    else if (s.act === "shake") x += d > 0 && d < .7 ? Math.sin(d * 55) * 26 * (1 - d / .7) : 0;
    else y += (1 - a) * 60;
    thing(c, s.obj, x, y, h * scale * (1 + u * .012), { maxw: mw * scale, filter: blurpx > .5 ? `blur(${blurpx}px)` : "" });
    words(c, m, t, place, true);
  },
  object_row(c, m, t, u) {
    page(c); const s = m.set, n = clamp(+s.count || 3, 2, 5), on = s.on ?? m.from; const place = m.at === "right" ? "right" : "left", cx = place === "left" ? 1360 : 560, span = 920, h = Math.min(600, span / n * 2.3);
    for (let k = 0; k < n; k++) { const a = ease((u - k * .09) / .28); thing(c, s.obj || "standing-man", cx - span / 2 + (k + .5) * span / n, 900 + (1 - a) * 90, h, { a, maxw: span / n * 1.05 }); }
    words(c, m, t, place, true, { skip: s.number ? numberWords(m, on) : [], nobig: true, run: 70 });
    if (s.number && t >= S(on)) { const k = back((t - S(on)) / .3); label(c, s.number, place === "left" ? 440 : 1480, 780, 300 * Math.max(.1, k), { kind: "serif", color: "#232f96" }); }
  },
  giant_tiny(c, m, t, u) {
    page(c); const s = m.set, on = s.on ?? m.from, k = ease(u / .8);
    thing(c, s.big_obj || "pile-of-paper", 1380, 1060 + (1 - k) * 500, 1050, { maxw: 760 });
    thing(c, s.small_obj || "standing-man", 860, 1000, 170, { a: ease(u / .3), maxw: 260 });
    words(c, m, t, "left", true, { skip: s.number ? numberWords(m, on) : [], nobig: true });
    if (s.number && t >= S(on)) label(c, s.number, 330, 880, 250 * Math.max(.1, back((t - S(on)) / .3)), { kind: "serif", color: "#232f96" });
  },
  shape_of_many(c, m, t, u) {
    page(c); const s = m.set, shape = s.shape || "infinity", N = 90, pts = [];
    for (let i = 0; i < N; i++) { const q = i / N; let x, y;
      if (shape === "arrow") { if (q < .5) { x = -520 + q * 2 * 1040; y = 190 - q * 2 * 360; } else if (q < .75) { x = 520 - (q - .5) * 4 * 260; y = -170 - (q - .5) * 4 * 20; } else { x = 520 - (q - .75) * 4 * 60; y = -170 + (q - .75) * 4 * 250; } }
      else if (shape === "question") { if (q < .72) { const a = Math.PI * (1 + q / .72 * 1.5); x = Math.cos(a) * 210; y = -110 + Math.sin(a) * 170; } else if (q < .9) { x = 0; y = 60 + (q - .72) / .18 * 130; } else { const a = (q - .9) * 10 * 6.283; x = Math.cos(a) * 32; y = 300 + Math.sin(a) * 22; } }
      else if (shape === "circle") { x = Math.cos(q * 6.283) * 520; y = Math.sin(q * 6.283) * 260; }
      else { const a = q * 6.283, d = 1 + Math.sin(a) ** 2; x = 700 * Math.cos(a) / d; y = 700 * Math.sin(a) * Math.cos(a) / d; }
      pts.push([x + (rnd(i) - .5) * 26, y + (rnd(i + 99) - .5) * 26]); }
    const place = m.at === "top" ? "top" : "bottom", cy = place === "top" ? 690 : 430;
    pts.map((p, i) => [p, i]).sort((a, b) => a[0][1] - b[0][1]).forEach(([p, i]) => { const run = ease((u - rnd(i + 5) * .5) / .6), sx = rnd(i + 1) * 2400 - 1200, sy = rnd(i + 2) * 1400 - 700;
      thing(c, i % 3 ? "standing-man" : "standing-woman", 960 + lerp(sx, p[0], run), cy + lerp(sy, p[1], run) + 45, 100, { quiet: true, a: Math.min(1, run * 2) }); });
    box("thing", 960 - 540, cy - 300, 1080, 600, "shape " + shape + " of standing-man standing-woman");
    words(c, m, t, place, true, { bigpx: 190 });
  },
  tangle_arrow(c, m, t, u) {
    page(c); const s = m.set, on = s.on ?? m.to, word = s.word || clean(J.words[on].w), k = clamp((t - m.s) / Math.max(.4, (S(on) - m.s) * .7));
    c.save(); c.strokeStyle = "#1b1c22"; c.lineWidth = 6; c.lineCap = "round"; c.beginPath();
    for (let i = 0; i <= 420 * ease(k); i++) { const q = i / 420, x = 480 + Math.cos(q * 74) * (190 + 90 * Math.sin(q * 23)) + Math.sin(q * 131) * 30, y = 600 + Math.sin(q * 61) * (130 + 60 * Math.cos(q * 17)); i ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke();
    const a = ease((t - S(on) + .35) / .4); if (a > 0) { c.strokeStyle = "#2f62c0"; c.lineWidth = 12; const x1 = 700, x2 = lerp(x1, 1750, a); c.beginPath(); c.moveTo(x1, 600); c.lineTo(x2, 600); c.moveTo(x2 - 60, 550); c.lineTo(x2, 600); c.lineTo(x2 - 60, 650); c.stroke(); } c.restore();
    box("thing", 200, 390, 560, 420, "tangle");
    words(c, m, t, "top", true, { skip: [on], nobig: true });
    if (t >= S(on)) label(c, word, 1230, 760, 200 * (.8 + .2 * back((t - S(on)) / .3)), { kind: "serif", color: "#232f96" });
  },
  phone_playing(c, m, t, u) {
    page(c); const s = m.set, on = s.on ?? m.from, info = J.info["phone-blank-screen"], im = IMG["phone-blank-screen"], h = 960, w = h * im.width / im.height, x = 960 - w / 2, y = 80 + (1 - ease(u / .35)) * 500;
    c.drawImage(im, x, y, w, h); box("thing", x, y, w, h, "phone-blank-screen");
    const q = (info.marks || {}).screen || [[84, 72], [616, 72], [616, 952], [84, 952]]; const k = w / info.W;
    const P = q.map(p => [x + p[0] * k, y + p[1] * k]);
    const sx = Math.min(...P.map(p => p[0])), sx2 = Math.max(...P.map(p => p[0])), sy = Math.min(...P.map(p => p[1])), sy2 = Math.max(...P.map(p => p[1]));
    c.save(); c.beginPath(); c.moveTo(...P[0]); for (const p of P.slice(1)) c.lineTo(...p); c.clip(); const sk = (sy2 - sy) / H; c.translate((sx + sx2) / 2 - 960 * sk, sy); c.scale(sk, sk); room(c); person(c, VIEWS[0], 1, t); c.restore();
    c.fillStyle = "#3d7be0"; c.fillRect(sx + 30, sy2 - 50, (sx2 - sx - 60) * clamp(u / (m.e - m.s)), 8);
    const side = [s.left_word, s.right_word].filter(Boolean).map(x => x.toLowerCase().split(/\s+/)).flat(), twice = [];
    for (let i = m.from; i <= m.to; i++) if (side.includes(clean(J.words[i].w).toLowerCase())) twice.push(i);
    words(c, m, t, "left", true, { skip: twice, nobig: true, run: 62 });
    if (s.right_word && t >= S(on)) label(c, s.right_word, 1500, 540, 150, { kind: "serif", color: "#232f96", a: ease((t - S(on)) / .2) });
    if (s.left_word && t >= S(on)) label(c, s.left_word, 440, 880, 110, { kind: "serif", color: "#232f96", a: ease((t - S(on)) / .2) });
  },
  still_place(c, m, t, u) {
    c.fillStyle = "#08090b"; c.fillRect(0, 0, W, H); const s = m.set, obj = s.obj || "desk-with-computer", z = 1 + u * .03;
    c.save(); c.translate(960, 420); c.scale(z, z); c.translate(-960, -420);
    for (let row = 0; row < 5; row++) { const h = 120 + row * 70, n = 8 - row, gap = 2000 / n; for (let k = 0; k < n; k++) thing(c, obj, -40 + gap * (k + .5), 470 + row * row * 28 + row * 55, h, { quiet: true, a: .25 + row * .13, filter: "brightness(.5)", maxw: gap * .95 }); }
    c.restore(); box("thing", 0, 350, 1920, 700, obj);
    words(c, m, t, "top", false, { run: 76, bigpx: 200 });
  },
};

// ---------- the film: one moment at a time, with its way in ----------
function momentAt(t) { let k = 0; while (k + 1 < J.moments.length && t >= J.moments[k + 1].s) k++; return k; }
function scene(k, t) { const m = J.moments[k]; BOXES = []; g.save(); g.clearRect(0, 0, W, H); (PIECES[m.agent] || PIECES.talk)(g, m, t, Math.max(0, t - m.s)); g.restore(); return m; }
function mark() { out.save(); out.strokeStyle = "rgba(140,142,150,.9)"; out.lineWidth = 3; out.beginPath(); out.arc(1850, 66, 24, 0, 7); out.stroke(); out.font = `700 26px ${SANS}`; out.fillStyle = "rgba(140,142,150,.95)"; out.textAlign = "center"; out.textBaseline = "middle"; out.fillText("Q", 1850, 68); out.restore(); }
function render(t) {
  const k = momentAt(t), m = scene(k, t), u = t - m.s, next = J.moments[k + 1];
  let dx = 0, smear = 0;
  if (next && next.in === "whip" && next.s - t < .16) { const q = 1 - (next.s - t) / .16; dx = -900 * q * q; smear = 160 * q; }   // leaves to the left, speeding up
  if (m.in === "whip" && u < .16) { const q = 1 - u / .16; dx = 900 * q * q; smear = 160 * q; }                                   // comes from the right, slowing down
  out.save(); out.fillStyle = "#000"; out.fillRect(0, 0, W, H);
  if (smear > 4) { for (let i = 0; i < 6; i++) { out.globalAlpha = 1 / (i + 1); out.drawImage(sc, dx + (i / 5 - .5) * smear, 0); } }
  else if (m.in === "blur" && u < .26 && k) { const q = 1 - u / .26, z = 1 + .08 * q; out.filter = `blur(${28 * q}px)`; out.translate(960, 540); out.scale(z, z); out.drawImage(sc, -960, -540); }
  else out.drawImage(sc, 0, 0);
  out.restore();
  if (m.in === "flash" && u < .16 && k) { out.save(); out.globalAlpha = u < .08 ? 1 : 1 - (u - .08) / .08; out.fillStyle = "#fff"; const gw = 700 + u * 5000; out.fillRect(960 - gw / 2, 540 - gw * .28, gw, gw * .56); out.restore(); }
  mark();
}
window.setup = async job => {
  J = job; J.moments.forEach(m => { m.V = VIEWS[m.view || 0]; m.set = m.set || {}; });
  for (const [k, url] of Object.entries(job.assets)) { const im = new Image(); im.src = url; await im.decode(); IMG[k] = im; }
  return true;
};
window.frame = t => { render(t); return cv.toDataURL("image/jpeg", .92).split(",")[1]; };
window.boxes = t => { render(t); return BOXES; };
