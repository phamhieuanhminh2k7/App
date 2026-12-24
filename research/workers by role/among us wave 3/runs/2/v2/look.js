const TAU = Math.PI * 2;
const INK = '#10121c';
const FONT = '"Arial Black", Arial, sans-serif';

const num = (v, d) => (Number.isFinite(v) ? v : d);
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, num(v, a)));
const ease = p => 1 - Math.pow(1 - clamp(p), 3);
const back = p => { const q = clamp(p) - 1; return 1 + 2.7 * q * q * q + 1.7 * q * q; };
const hash = n => { const v = Math.sin(n * 127.1 + 31.7) * 43758.5453; return v - Math.floor(v); };

function rr(c, x, y, w, h, r) {
  w = Math.max(0, w); h = Math.max(0, h);
  r = Math.max(0, Math.min(r, w / 2, h / 2));
  c.beginPath();
  c.moveTo(x + r, y);
  c.arcTo(x + w, y, x + w, y + h, r);
  c.arcTo(x + w, y + h, x, y + h, r);
  c.arcTo(x, y + h, x, y, r);
  c.arcTo(x, y, x + w, y, r);
  c.closePath();
}
function paint(c, fill, stroke, lw) {
  if (fill) { c.fillStyle = fill; c.fill(); }
  if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw || 5; c.lineJoin = 'round'; c.lineCap = 'round'; c.stroke(); }
}
function box(c, x, y, w, h, r, fill, stroke, lw) { rr(c, x, y, w, h, r); paint(c, fill, stroke, lw); }
function circ(c, x, y, r, fill, stroke, lw) { c.beginPath(); c.arc(x, y, Math.max(0, r), 0, TAU); paint(c, fill, stroke, lw); }
function oval(c, x, y, rx, ry, fill, stroke, lw) { c.beginPath(); c.ellipse(x, y, Math.max(0, rx), Math.max(0, ry), 0, 0, TAU); paint(c, fill, stroke, lw); }
function poly(c, pts, fill, stroke, lw) {
  c.beginPath();
  pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])));
  c.closePath();
  paint(c, fill, stroke, lw);
}
function line(c, pts, colour, lw) {
  c.beginPath();
  pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])));
  c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = colour; c.lineWidth = lw; c.stroke();
}
function setFont(c, size) { c.font = '900 ' + size + 'px ' + FONT; }
function fit(c, text, size, max) {
  setFont(c, size);
  const w = c.measureText(text).width;
  if (w > max) size = size * max / w;
  setFont(c, size);
  return size;
}
function label(c, text, x, y, size, fill, max, align) {
  text = String(text == null ? '' : text);
  size = fit(c, text, size, max || 2000);
  c.textAlign = align || 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
  c.strokeStyle = INK; c.lineWidth = Math.max(4, size * 0.18);
  c.strokeText(text, x, y);
  c.fillStyle = fill; c.fillText(text, x, y);
}
function wrap(c, text, size, max) {
  setFont(c, size);
  const out = [];
  let cur = '';
  String(text == null ? '' : text).split(' ').forEach(word => {
    const next = cur ? cur + ' ' + word : word;
    if (cur && c.measureText(next).width > max) { out.push(cur); cur = word; } else cur = next;
  });
  if (cur) out.push(cur);
  return out;
}
function stars(c, t, n) {
  for (let i = 0; i < n; i++) {
    const x = hash(i) * 1080, y = hash(i + 500) * 1920;
    const a = 0.25 + 0.45 * (0.5 + 0.5 * Math.sin(t * (0.6 + hash(i + 9)) + i));
    circ(c, x, y, 1 + hash(i + 77) * 2.2, 'rgba(205,220,255,' + a.toFixed(3) + ')');
  }
}

function head(c, x, y, r, colour, dead) {
  c.save();
  circ(c, x, y, r, dead ? '#666a75' : colour, INK, Math.max(3, r * 0.16));
  box(c, x - r * 0.5, y - r * 0.4, r * 1.3, r * 0.75, r * 0.35, dead ? '#9a9ea8' : '#bff1ff', INK, Math.max(2, r * 0.12));
  line(c, [[x - r * 0.25, y - r * 0.18], [x + r * 0.2, y - r * 0.18]], '#fff', Math.max(2, r * 0.13));
  c.restore();
}

function worker(c, colour, o) {
  const state = o.state || 'stand', ph = num(o.phase, 0), f = o.facing < 0 ? -1 : 1;
  const walk = state === 'walk', kill = state === 'kill', task = state === 'task';
  const step = walk ? Math.sin(ph * 10) : 0;
  const bob = walk ? -Math.abs(Math.cos(ph * 10)) * 6 : Math.sin(ph * 2.5) * 1.8;
  c.save();
  oval(c, 0, 31, 44, 11, 'rgba(0,0,0,0.35)');
  c.scale(f, 1);
  [-1, 1].forEach(s => {
    const lx = s * 15 + s * step * 9, ly = walk ? Math.min(0, s * step) * 10 : 0;
    box(c, lx - 9, 3 + ly, 18, 20, 7, colour, INK, 5);
    box(c, lx - 12, 17 + ly, 28, 14, 7, '#3a3f55', INK, 5);
  });
  c.translate(kill ? 12 : 0, bob);
  if (kill) c.rotate(0.18);
  // back arm
  line(c, [[-24, -16], [-37, walk ? 1 - step * 9 : 1]], INK, 20);
  line(c, [[-24, -16], [-37, walk ? 1 - step * 9 : 1]], colour, 11);
  // torso
  box(c, -29, -32, 58, 48, 21, colour, INK, 6);
  box(c, -26, -5, 52, 18, 9, 'rgba(0,0,0,0.22)');
  box(c, -27, -3, 54, 8, 3, '#2b3044');
  box(c, -5, -5, 14, 12, 3, '#ffd657', INK, 3);
  // helmet
  line(c, [[-14, -80], [-21, -94]], INK, 7);
  circ(c, -22, -96, 7, kill ? '#ff3048' : '#ffd657', INK, 3);
  circ(c, 0, -53, 35, colour, INK, 6);
  c.beginPath(); c.arc(0, -53, 31, 0.35, Math.PI - 0.1); c.quadraticCurveTo(-4, -30, 29, -42); paint(c, 'rgba(0,0,0,0.2)');
  box(c, -14, -69, 48, 31, 15, kill ? '#280812' : '#bff1ff', INK, 5);
  if (kill) {
    poly(c, [[-7, -62], [8, -55], [-5, -52]], '#ff2c3c');
    poly(c, [[29, -62], [14, -55], [28, -52]], '#ff2c3c');
    line(c, [[-3, -46], [4, -42], [10, -46], [16, -42], [23, -46]], '#ff8890', 3);
  } else {
    box(c, -9, -55, 38, 12, 6, 'rgba(40,120,170,0.35)');
    line(c, [[-5, -62], [10, -63]], '#fff', 5);
  }
  circ(c, -19, -73, 5, 'rgba(255,255,255,0.55)');
  circ(c, -25, -51, 8, '#3a3f55', INK, 3);
  // front arm
  let hx = 37, hy = walk ? 1 + step * 9 : 1;
  if (task) { hx = 48; hy = -15 + Math.sin(ph * 14) * 6; }
  if (kill) { hx = 46; hy = -17; }
  if (task) {
    line(c, [[8, -13], [39, -2 - Math.sin(ph * 14) * 5]], INK, 18);
    line(c, [[8, -13], [39, -2 - Math.sin(ph * 14) * 5]], colour, 9);
  }
  line(c, [[22, -17], [hx, hy]], INK, 21);
  line(c, [[22, -17], [hx, hy]], colour, 11);
  circ(c, hx, hy, 9, '#e8ecf5', INK, 4);
  if (kill) {
    poly(c, [[hx + 5, hy - 10], [hx + 50, hy - 3], [hx + 5, hy + 7]], '#e9f4ff', INK, 4);
    line(c, [[hx + 9, hy - 3], [hx + 38, hy - 3]], '#8aa0b8', 3);
    line(c, [[hx + 5, hy - 15], [hx + 5, hy + 12]], INK, 8);
    [-30, -12, 8].forEach((y, i) => line(c, [[-70 - i * 5, y], [-45, y]], 'rgba(255,90,100,0.8)', 5));
  }
  if (task) {
    for (let i = 0; i < 6; i++) {
      const a = i * 1.05 + ph * 7, d = 10 + 12 * hash(i + Math.floor(ph * 9));
      line(c, [[60 + Math.cos(a) * 6, -15 + Math.sin(a) * 6], [60 + Math.cos(a) * d, -15 + Math.sin(a) * d]], i % 2 ? '#fff6a8' : '#ffad33', 4);
    }
  }
  c.restore();
}

function starBurst(c, x, y, r1, r2, n, fill, rot) {
  const pts = [];
  for (let i = 0; i < n * 2; i++) {
    const a = rot + i * Math.PI / n, r = i % 2 ? r1 : r2 * (0.75 + 0.25 * hash(i));
    pts.push([x + Math.cos(a) * r, y + Math.sin(a) * r]);
  }
  poly(c, pts, fill);
}

const PROPS = {
  table(c, t, on) {
    box(c, -42, 8, 10, 40, 4, '#59372a', INK, 4); box(c, 32, 8, 10, 40, 4, '#59372a', INK, 4);
    oval(c, 0, 8, 55, 28, '#80503a', INK, 5);
    oval(c, 0, 1, 55, 28, '#c48a56', INK, 5);
    box(c, -36, -14, 30, 24, 3, '#f4f1df', INK, 3);
    [-8, -2, 4].forEach(y => line(c, [[-31, y], [-12, y]], '#7b86a0', 2));
    box(c, 13, -24, 17, 23, 5, '#e35b62', INK, 3);
    circ(c, 33, -13, 6, null, INK, 3);
    line(c, [[19, -30], [23 + Math.sin(t * 3) * 3, -40]], 'rgba(255,255,255,0.6)', 3);
    oval(c, 14, 12, 14, 7, '#dce5ee', INK, 3); circ(c, 14, 10, 4, on ? '#7dff9b' : '#ff9d42');
  },
  console(c, t, on) {
    poly(c, [[-48, 48], [-40, -4], [40, -4], [48, 48]], '#4a5673', INK, 5);
    box(c, -42, -49, 84, 46, 7, '#323a52', INK, 5);
    box(c, -35, -43, 70, 33, 4, on ? '#0d5b55' : '#132c45');
    const pts = [];
    for (let i = 0; i <= 12; i++) pts.push([-32 + i * 64 / 12, -27 + Math.sin(i * 1.4 + t * (on ? 8 : 2)) * 9]);
    line(c, pts, on ? '#7dffc4' : '#56b9e8', 3);
    poly(c, [[-42, 0], [42, 0], [47, 22], [-47, 22]], '#7885a6', INK, 4);
    for (let i = 0; i < 5; i++) circ(c, -30 + i * 15, 11, 5, on && Math.sin(t * 9 + i * 2) > 0 ? '#fff37a' : ['#e65361', '#55c97c', '#e8b23f'][i % 3], INK, 2);
    [31, 38].forEach(y => line(c, [[-24, y], [24, y]], '#2b3248', 4));
  },
  engine(c, t, on) {
    box(c, -53, 30, 106, 19, 5, '#383d4e', INK, 4);
    box(c, -47, -34, 94, 68, 24, '#8a94a8', INK, 5);
    box(c, -42, 8, 84, 22, 11, 'rgba(0,0,0,0.22)');
    [-31, 31].forEach(x => box(c, x - 8, -38, 16, 76, 5, '#c97938', INK, 4));
    circ(c, 0, 0, 23, '#222737', INK, 5);
    const a = t * (on ? 9 : 1);
    for (let i = 0; i < 4; i++) { const q = a + i * TAU / 4; line(c, [[0, 0], [Math.cos(q) * 17, Math.sin(q) * 17]], on ? '#ffcf55' : '#a9b2c6', 8); }
    circ(c, 0, 0, 6, '#eef', INK, 3);
    box(c, -18, -50, 36, 16, 4, '#555e75', INK, 4);
    if (on) for (let i = 0; i < 3; i++) { const q = (t * 1.4 + i / 3) % 1; circ(c, -5 + i * 7, -52 - q * 22, 4 + q * 8, 'rgba(230,235,245,' + (0.7 * (1 - q)).toFixed(2) + ')'); }
  },
  crate(c, t, on) {
    const one = (x, y, w, h, col) => {
      box(c, x, y, w, h, 5, col, INK, 5);
      box(c, x + 7, y + 7, w - 14, h - 14, 2, null, '#70441f', 4);
      line(c, [[x + 9, y + h - 9], [x + w - 9, y + 9]], '#70441f', 6);
      [[x + 7, y + 7], [x + w - 7, y + 7], [x + 7, y + h - 7], [x + w - 7, y + h - 7]].forEach(p => circ(c, p[0], p[1], 2.5, '#e7d0a0'));
    };
    one(-52, -8, 58, 56, '#bd7c3d'); one(5, 3, 48, 45, '#a96d37'); one(-28, -50, 49, 42, '#d29550');
    box(c, 15, 17, 28, 15, 2, on && Math.sin(t * 7) > 0 ? '#8dffac' : '#f3e7bd', INK, 3);
  },
  bed(c, t, on) {
    box(c, -55, -34, 14, 80, 5, '#77839d', INK, 4); box(c, 43, -5, 12, 51, 5, '#77839d', INK, 4);
    box(c, -46, 2, 94, 29, 8, '#eef3fb', INK, 5);
    box(c, -39, -13, 30, 20, 9, '#fff', INK, 4);
    box(c, -10, -3, 57, 34, 9, '#4d9fc4', INK, 4);
    line(c, [[2, 0], [2, 28]], '#c4edf7', 7);
    box(c, 7, -49, 44, 31, 5, '#263047', INK, 4);
    const s = (t * (on ? 3 : 1)) % 1 * 6;
    line(c, [[12, -33], [20 + s, -33], [24 + s, -43], [29 + s, -24], [33 + s, -33], [46, -33]], on ? '#71ff99' : '#66c9da', 3);
    line(c, [[29, -18], [29, -5]], INK, 4);
  },
  reactor(c, t, on) {
    const k = 0.5 + 0.5 * Math.sin(t * (on ? 9 : 2.5));
    box(c, -48, 27, 96, 22, 7, '#454c62', INK, 5);
    box(c, -31, -40, 62, 70, 17, on ? '#2c8f83' : '#286273', INK, 5);
    circ(c, 0, -6, 18 + k * 7, 'rgba(95,255,215,0.45)');
    circ(c, 0, -6, 13 + k * 3, on ? '#d8fff0' : '#69dfc7');
    c.beginPath(); c.ellipse(0, -6, 27, 9, t, 0, TAU); paint(c, null, '#c9fff4', 3);
    box(c, -39, -50, 78, 17, 6, '#a5afc3', INK, 4); box(c, -39, 22, 78, 15, 6, '#a5afc3', INK, 4);
    [-42, 42].forEach(x => { line(c, [[x, -30], [x, 30]], INK, 13); line(c, [[x, -30], [x, 30]], '#e2a53d', 6); });
    [-25, 0, 25].forEach(x => circ(c, x, 39, 4, k > 0.5 ? '#8fffd0' : '#e45460'));
  },
  screen(c, t, on) {
    line(c, [[0, 15], [0, 43]], INK, 17); line(c, [[0, 15], [0, 43]], '#77819a', 8);
    box(c, -29, 38, 58, 11, 5, '#505a73', INK, 4);
    box(c, -55, -49, 110, 70, 8, '#2b3249', INK, 5);
    box(c, -47, -41, 94, 54, 3, on ? '#1b5e8f' : '#152d4b');
    for (let i = 0; i < 5; i++) { const h = 8 + 25 * (0.5 + 0.5 * Math.sin(i * 2.1 + t * (on ? 6 : 1))); box(c, -40 + i * 10, 8 - h, 7, h, 1, ['#60e2ff', '#8dffad'][i % 2]); }
    circ(c, 28, -15, 15, null, '#ffd45e', 4);
    line(c, [[28, -15], [28 + Math.cos(t * 2) * 14, -15 + Math.sin(t * 2) * 14]], '#ffd45e', 3);
    circ(c, 45, 17, 2.5, on ? '#7dff9b' : '#ff6570');
  },
  tank(c, t, on) {
    [-30, 30].forEach(x => box(c, x - 6, 30, 12, 19, 3, '#454c62', INK, 4));
    box(c, -38, -50, 76, 91, 28, '#a7d8e4', INK, 5);
    c.save(); rr(c, -34, -46, 68, 83, 24); c.clip();
    const pts = [[-36, 40]];
    for (let i = 0; i <= 8; i++) pts.push([-36 + i * 9, -12 + Math.sin(i + t * (on ? 7 : 2)) * 4]);
    pts.push([36, 40]);
    poly(c, pts, on ? '#43d989' : '#3598c5');
    for (let i = 0; i < 6; i++) circ(c, -22 + hash(i) * 44, 35 - ((t * (on ? 1.1 : 0.3) + hash(i + 3)) % 1) * 45, 3 + hash(i + 6) * 3, 'rgba(255,255,255,0.65)');
    c.restore();
    [-27, 20].forEach(y => box(c, -41, y, 82, 9, 3, '#68748f', INK, 3));
    line(c, [[-24, -35], [-24, 9]], 'rgba(255,255,255,0.65)', 6);
    circ(c, 42, 6, 11, '#f4f4ef', INK, 4); line(c, [[42, 6], [48, on ? -1 : 9]], '#d63845', 3);
  },
  plant(c, t, on) {
    const sway = Math.sin(t * 1.7) * 3;
    [[-37, -12], [-24, -40], [0, -48], [25, -36], [39, -10], [-12, -23], [14, -19]].forEach((p, i) => {
      const x = p[0] + sway * (i % 2 ? 1 : -1), y = p[1];
      line(c, [[0, 18], [x, y]], '#2f7145', 6);
      c.save(); c.translate(x, y); c.rotate(Math.atan2(y - 18, x));
      oval(c, 0, 0, 19, 11, i % 2 ? '#58bd63' : '#3da35b', INK, 4);
      line(c, [[-12, 0], [11, 0]], '#a6e58b', 2);
      c.restore();
    });
    poly(c, [[-33, 14], [33, 14], [24, 49], [-24, 49]], '#c76d48', INK, 5);
    box(c, -38, 9, 76, 13, 5, '#e18a5c', INK, 4);
    circ(c, 0, 34, 7, on ? '#fff079' : '#f1b08a');
    if (on) for (let i = 0; i < 4; i++) { const q = (t + i / 4) % 1; circ(c, -30 + i * 20, -45 + q * 45, 3.5, '#8de5ff'); }
  },
  wires(c, t, on) {
    box(c, -53, -49, 106, 98, 8, '#7d879c', INK, 5);
    box(c, -43, -39, 86, 78, 4, '#242a3c', INK, 3);
    const cols = ['#ff5263', '#4ba8ff', '#ffd64c', '#69dc79'];
    cols.forEach((col, i) => {
      const y = -28 + i * 19, y2 = -28 + ((i + 2) % 4) * 19;
      c.beginPath(); c.moveTo(-35, y); c.bezierCurveTo(-5, y, 3, y2, 35, y2); paint(c, null, col, 6);
      circ(c, -36, y, 7, col, INK, 3); circ(c, 36, y2, 7, col, INK, 3);
    });
    [[-47, -43], [47, -43], [-47, 43], [47, 43]].forEach(p => circ(c, p[0], p[1], 3, '#e4e9f2'));
    if (on) starBurst(c, Math.sin(t * 5) * 12, 0, 5, 18, 7, '#fff8a8', t * 8);
  }
};

const LOOK = {
  background(ctx, t) {
    t = num(t, 0);
    const g = ctx.createLinearGradient(0, 0, 1080, 1920);
    g.addColorStop(0, '#080b1c'); g.addColorStop(0.55, '#111332'); g.addColorStop(1, '#070916');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
    [[200, 430, 520, '80,60,170'], [930, 1450, 620, '30,110,150']].forEach(n => {
      const r = ctx.createRadialGradient(n[0], n[1], 0, n[0], n[1], n[2]);
      r.addColorStop(0, 'rgba(' + n[3] + ',0.25)'); r.addColorStop(1, 'rgba(' + n[3] + ',0)');
      ctx.fillStyle = r; ctx.fillRect(0, 0, 1080, 1920);
    });
    stars(ctx, t, 150);
  },

  corridor(ctx, r) {
    const { x, y, w, h } = r, across = w >= h;
    ctx.fillStyle = '#495169'; ctx.fillRect(x, y, w, h);
    const len = across ? w : h;
    for (let d = 20; d < len - 10; d += 40) {
      if (across) line(ctx, [[x + d, y + 14], [x + d, y + h - 14]], '#3b4258', 5);
      else line(ctx, [[x + 14, y + d], [x + w - 14, y + d]], '#3b4258', 5);
    }
    [0, 1].forEach(s => {
      if (across) {
        const yy = y + s * (h - 14);
        box(ctx, x, yy, w, 14, 0, '#8b96b4');
        line(ctx, [[x, y + s * h], [x + w, y + s * h]], INK, 6);
        line(ctx, [[x + 8, y + (s ? h - 22 : 22)], [x + w - 8, y + (s ? h - 22 : 22)]], '#e0ad45', 4);
      } else {
        const xx = x + s * (w - 14);
        box(ctx, xx, y, 14, h, 0, '#8b96b4');
        line(ctx, [[x + s * w, y], [x + s * w, y + h]], INK, 6);
        line(ctx, [[x + (s ? w - 22 : 22), y + 8], [x + (s ? w - 22 : 22), y + h - 8]], '#e0ad45', 4);
      }
    });
  },

  room(ctx, r, o) {
    const { x, y, w, h } = r, meeting = o && o.meeting;
    const name = String(r.name || '').toUpperCase();
    let k = 0;
    for (let i = 0; i < name.length; i++) k += name.charCodeAt(i);
    const pal = [['#56647f', '#5e6d8a'], ['#526f73', '#5a797d'], ['#6b5d79', '#746683'], ['#706456', '#7a6d5e']][k % 4];
    ctx.save();
    ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip();
    ctx.fillStyle = pal[0]; ctx.fillRect(x, y, w, h);
    for (let i = 0; i * 65 < w; i++) for (let j = 0; j * 65 < h; j++) {
      const px = x + i * 65, py = y + j * 65;
      if ((i + j) % 2) box(ctx, px, py, 65, 65, 0, pal[1]);
      box(ctx, px + 3, py + 3, 59, 59, 5, null, 'rgba(20,24,40,0.22)', 2);
      circ(ctx, px + 10, py + 10, 2.5, 'rgba(255,255,255,0.18)');
    }
    ctx.restore();
    if (meeting) {
      const cx = x + w / 2, cy = y + h * 0.56;
      oval(ctx, cx, cy, 145, 95, 'rgba(25,30,52,0.3)', 'rgba(210,225,255,0.45)', 8);
      oval(ctx, cx, cy, 105, 66, 'rgba(120,170,220,0.2)', 'rgba(210,225,255,0.3)', 4);
      for (let i = 0; i < 8; i++) circ(ctx, cx + Math.cos(i * TAU / 8) * 165, cy + Math.sin(i * TAU / 8) * 112, 13, 'rgba(25,30,52,0.45)');
    }
    box(ctx, x + 13, y + 13, w - 26, 24, 0, 'rgba(0,0,0,0.2)');
    box(ctx, x + 8, y + 8, w - 16, h - 16, 12, null, '#929dbb', 18);
    box(ctx, x, y, w, h, 16, null, INK, 7);
    box(ctx, x + 17, y + 17, w - 34, h - 34, 6, null, INK, 4);
    [[x + 9, y + 9], [x + w - 9, y + 9], [x + 9, y + h - 9], [x + w - 9, y + h - 9]].forEach(p => circ(ctx, p[0], p[1], 6, '#ffd45e', INK, 3));
    setFont(ctx, 46);
    const tw = Math.min(w - 50, ctx.measureText(name).width + 44);
    box(ctx, x + w / 2 - tw / 2, y + h - 86, tw, 60, 14, 'rgba(15,18,34,0.78)', '#b9c5e4', 3);
    label(ctx, name, x + w / 2, y + h - 55, 46, '#fff', Math.max(40, w - 80));
  },

  prop(ctx, kind, x, y, t, active) {
    t = num(t, 0);
    ctx.save(); ctx.translate(x, y);
    oval(ctx, 0, 45, 58, 13, 'rgba(0,0,0,0.3)');
    if (active) {
      const k = 0.5 + 0.5 * Math.sin(t * 6);
      const g = ctx.createRadialGradient(0, 0, 10, 0, 0, 90);
      g.addColorStop(0, 'rgba(255,238,110,' + (0.55 + 0.25 * k) + ')'); g.addColorStop(1, 'rgba(255,238,110,0)');
      circ(ctx, 0, 0, 90, g);
    }
    (PROPS[kind] || PROPS.crate)(ctx, t, !!active);
    if (active) for (let i = 0; i < 4; i++) {
      if (Math.sin(t * 8 + i * 1.7) > -0.2) starBurst(ctx, [-58, 58, -48, 50][i], [-30, -38, 30, 24][i], 3, 11, 4, '#fff6a0', 0);
    }
    ctx.restore();
  },

  crew(ctx, o) {
    o = o || {};
    const zoom = clamp(o.zoom || 1, 0.1, 5), colour = o.colour || '#e44';
    worker(ctx, colour, o);
    if (o.state === 'task') {
      const p = clamp(o.progress);
      box(ctx, -45, -128, 90, 18, 8, '#1b2033', INK, 5);
      if (p > 0) box(ctx, -41, -124, 82 * p, 10, 4, '#62ee7e');
    }
    const size = Math.max(30, 22 / zoom);
    label(ctx, o.name || '', 0, 36 + size * 0.65, size, colour);
  },

  body(ctx, o) {
    o = o || {};
    const zoom = clamp(o.zoom || 1, 0.1, 5), colour = o.colour || '#e44';
    oval(ctx, 2, 8, 82, 34, '#54092f', '#ce285a', 5);
    circ(ctx, -66, 27, 12, '#54092f'); circ(ctx, 72, -9, 10, '#54092f'); circ(ctx, 90, 17, 5, '#8b1242');
    [[30, -2], [34, 17]].forEach((p, i) => {
      line(ctx, [[p[0], p[1]], [p[0] + 30, p[1] + (i ? 8 : -8)]], INK, 23);
      line(ctx, [[p[0], p[1]], [p[0] + 30, p[1] + (i ? 8 : -8)]], colour, 13);
      circ(ctx, p[0] + 34, p[1] + (i ? 9 : -9), 11, '#3a3f55', INK, 5);
    });
    box(ctx, -17, -19, 58, 43, 20, colour, INK, 6);
    box(ctx, -12, 6, 48, 14, 7, 'rgba(0,0,0,0.25)');
    line(ctx, [[5, 8], [-7, 35]], INK, 20); line(ctx, [[5, 8], [-7, 35]], colour, 10);
    circ(ctx, -8, 36, 9, '#e8ecf5', INK, 4);
    circ(ctx, -37, -5, 35, colour, INK, 6);
    box(ctx, -63, -22, 49, 34, 15, '#c7e4ed', INK, 5);
    [-51, -28].forEach(x => {
      line(ctx, [[x - 6, -13], [x + 6, -1]], INK, 5);
      line(ctx, [[x + 6, -13], [x - 6, -1]], INK, 5);
    });
    line(ctx, [[-35, -41], [-28, -28], [-40, -20], [-32, -8], [-41, 4], [-36, 12]], INK, 5);
    line(ctx, [[-28, -28], [-14, -26]], INK, 3);
    poly(ctx, [[-15, -55], [-2, -48], [-13, -40]], '#d9f7ff', INK, 3);
    const size = Math.max(30, 22 / zoom);
    label(ctx, o.name || '', 0, 43 + size * 0.65, size, colour);
  },

  darkness(ctx, holes, strength, t) {
    const total = 0.88 * clamp(strength);
    if (total <= 0) { ctx.fillStyle = 'rgba(2,3,10,0)'; ctx.fillRect(0, 0, 1080, 1920); return; }
    const N = 12, a = 1 - Math.pow(1 - total, 1 / N);
    for (let k = 0; k < N; k++) {
      const s = 0.62 + 0.5 * k / (N - 1);
      ctx.save();
      (holes || []).forEach((h, i) => {
        const r = Math.max(0, num(h.r, 0) * s * (1 + 0.012 * Math.sin(num(t, 0) * 4 + i)));
        ctx.beginPath();
        ctx.rect(-10, -10, 1100, 1940);
        ctx.moveTo(h.x + r, h.y);
        ctx.arc(h.x, h.y, r, 0, TAU);
        ctx.clip('evenodd');
      });
      ctx.fillStyle = 'rgba(2,3,10,' + a + ')';
      ctx.fillRect(0, 0, 1080, 1920);
      ctx.restore();
    }
  },

  killFlash(ctx, x, y, p, zoom) {
    p = clamp(p);
    const s = clamp(zoom || 1, 0.5, 1.8), a = 1 - p, grow = 0.45 + ease(p) * 0.8;
    ctx.save();
    const g = ctx.createRadialGradient(540, 960, 420, 540, 960, 1100);
    g.addColorStop(0, 'rgba(220,0,30,0)'); g.addColorStop(1, 'rgba(230,0,35,' + 0.85 * a + ')');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
    ctx.globalAlpha = a;
    starBurst(ctx, x, y, 80 * s * grow, 240 * s * grow, 13, '#e70f35', 0.2);
    starBurst(ctx, x, y, 40 * s * grow, 130 * s * grow, 9, '#ffcf52', 0.6);
    starBurst(ctx, x, y, 18 * s, 65 * s * grow, 7, '#fff', 0);
    [-55, 0, 55].forEach(d => {
      const u = d * s, L = 190 * s * grow;
      poly(ctx, [[x - L + u, y - L], [x + u + 14 * s, y - 14 * s], [x + L + u, y + L], [x + u - 14 * s, y + 14 * s]], '#fff', '#b3002a', 6);
    });
    ctx.restore();
  },

  taskBar(ctx, fraction) {
    const f = clamp(fraction);
    box(ctx, 30, 90, 1020, 80, 22, '#1b2137', '#c9d4f2', 6);
    label(ctx, 'TASKS', 145, 132, 46, '#fff', 200);
    box(ctx, 260, 106, 766, 48, 12, '#353e59', INK, 5);
    ctx.save(); rr(ctx, 264, 110, 758, 40, 9); ctx.clip();
    ctx.fillStyle = '#42d66b'; ctx.fillRect(264, 110, 758 * f, 40);
    ctx.fillStyle = 'rgba(255,255,255,0.28)'; ctx.fillRect(264, 114, 758 * f, 10);
    for (let i = 1; i < 10; i++) line(ctx, [[264 + i * 75.8, 108], [264 + i * 75.8, 152]], INK, 4);
    ctx.restore();
  },

  alert(ctx, text, p) {
    p = clamp(p);
    const e = back(p * 3), pulse = 0.5 + 0.5 * Math.sin(p * 30);
    ctx.fillStyle = 'rgba(190,0,25,' + (0.08 + 0.12 * pulse) * Math.min(1, p * 4) + ')';
    ctx.fillRect(0, 0, 1080, 1920);
    ctx.translate((e - 1) * 1100, 0);
    box(ctx, -20, 785, 1120, 290, 0, pulse > 0.5 ? '#dc1834' : '#b90f2b', INK, 10);
    [792, 1030].forEach(y => {
      ctx.save(); ctx.beginPath(); ctx.rect(0, y, 1080, 38); ctx.clip();
      ctx.fillStyle = '#ffd33d'; ctx.fillRect(0, y, 1080, 38);
      for (let x = -80; x < 1150; x += 80) poly(ctx, [[x, y + 38], [x + 38, y], [x + 76, y], [x + 38, y + 38]], INK);
      ctx.restore();
    });
    [95, 985].forEach(x => {
      poly(ctx, [[x, 875], [x + 62, 985], [x - 62, 985]], '#ffd33d', INK, 8);
      label(ctx, '!', x, 950, 66, '#fff', 50);
    });
    label(ctx, text, 540, 932, 92, '#fff', 730);
  },

  voteTable(ctx, o) {
    o = o || {};
    const rows = o.rows || [], p = clamp(o.p), t = num(o.t, 0);
    ctx.fillStyle = 'rgba(5,7,18,' + 0.6 * p + ')'; ctx.fillRect(0, 0, 1080, 1920);
    ctx.translate(0, (1 - ease(p)) * 1700);
    box(ctx, 30, 260, 1020, 1180, 42, '#dfe6f5', INK, 12);
    box(ctx, 48, 278, 984, 124, 28, '#303b63', INK, 6);
    label(ctx, o.title || '', 540, 342, 68, '#fff', 920);
    rows.slice(0, 8).forEach((r, i) => {
      const y = 416 + i * 126, mid = y + 59;
      const lead = r.leading && !r.dead;
      box(ctx, 52, y, 976, 118, 22, r.dead ? '#8c909d' : lead ? '#ffe36b' : '#fff', lead ? '#f06b18' : '#59647f', lead ? 9 + 3 * Math.sin(t * 7) : 4);
      head(ctx, 115, mid, 39, r.colour || '#888', r.dead);
      const name = String(r.name || '');
      label(ctx, name, 176, mid - (r.voters && r.voters.length ? 22 : 0), 50, r.dead ? '#d3d5dc' : '#fff', 500, 'left');
      (r.voters || []).forEach((col, j) => {
        const gap = Math.min(52, 600 / Math.max(1, r.voters.length));
        head(ctx, 198 + j * gap, mid + 30, 21, col);
      });
      if (r.voted && !r.dead) {
        circ(ctx, 815, mid, 33, '#2fb75d', INK, 5);
        line(ctx, [[799, mid], [811, mid + 13], [833, mid - 13]], '#fff', 10);
      }
      box(ctx, 885, y + 14, 120, 90, 18, lead ? '#f06b18' : '#303b63', INK, 5);
      label(ctx, String(num(r.votes, 0)), 945, mid + 2, 64, '#fff', 100);
      if (r.dead) {
        line(ctx, [[76, y + 22], [154, y + 96]], '#e11f3d', 14);
        line(ctx, [[154, y + 22], [76, y + 96]], '#e11f3d', 14);
      }
    });
  },

  eject(ctx, o) {
    o = o || {};
    const p = clamp(o.p), t = num(o.t, 0), colour = o.colour || '#e44';
    ctx.fillStyle = '#050718'; ctx.fillRect(0, 0, 1080, 1920);
    stars(ctx, t, 190);
    for (let i = 0; i < 18; i++) {
      const x = (hash(i + 40) * 1400 - t * (80 + hash(i) * 160)) % 1400;
      const xx = (x + 1400) % 1400 - 160, y = hash(i + 80) * 1920;
      line(ctx, [[xx, y], [xx + 40 + hash(i) * 60, y]], 'rgba(160,190,255,0.3)', 3);
    }
    const x = 100 + p * 880, y = 650 + Math.sin(p * Math.PI) * -100;
    ctx.save();
    ctx.translate(x, y); ctx.rotate(p * 7 + t * 0.8); ctx.scale(2.6, 2.6); ctx.translate(0, 33);
    ctx.save(); ctx.translate(0, -31); ctx.scale(1, 0.01); ctx.restore();
    worker(ctx, colour, { state: 'walk', phase: t * 0.6, facing: 1 });
    ctx.restore();
    label(ctx, o.name || '', 540, 1050, 72, colour, 960);
    const full = String(o.line || '');
    const lines = wrap(ctx, full, 64, 960);
    let left = Math.floor(full.length * clamp(p * 1.5));
    lines.forEach((l, i) => {
      const size = fit(ctx, l, 64, 980);
      const w = ctx.measureText(l).width;
      const part = l.slice(0, Math.max(0, left));
      left -= l.length + 1;
      if (part) label(ctx, part, 540 - w / 2, 1200 + i * 86, size, '#fff', 1000, 'left');
    });
  },

  caption(ctx, text, p, t) {
    p = clamp(p);
    if (!text) text = ' ';
    ctx.globalAlpha = Math.min(1, p * 4);
    const s = Math.max(0.01, 0.5 + 0.5 * back(p));
    ctx.translate(540, 1600 + Math.sin(num(t, 0) * 3) * 3);
    ctx.scale(s, s);
    const size = fit(ctx, String(text), 80, 940);
    const w = Math.min(1040, ctx.measureText(String(text)).width + 80);
    box(ctx, -w / 2, -74, w, 148, 38, 'rgba(10,12,26,0.86)', '#ffd45e', 6);
    label(ctx, text, 0, 2, size, '#fff', 940);
  },

  ending(ctx, o) {
    o = o || {};
    const p = clamp(o.p), t = num(o.t, 0), colour = o.colour || '#e44';
    ctx.globalAlpha = p;
    const g = ctx.createRadialGradient(540, 850, 50, 540, 960, 1200);
    g.addColorStop(0, '#72101f'); g.addColorStop(0.55, '#2b0611'); g.addColorStop(1, '#090207');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
    for (let i = 0; i < 18; i++) {
      const a = i * TAU / 18 + t * 0.08;
      poly(ctx, [[540, 850], [540 + Math.cos(a) * 1400, 850 + Math.sin(a) * 1400], [540 + Math.cos(a + 0.12) * 1400, 850 + Math.sin(a + 0.12) * 1400]], 'rgba(255,40,60,0.07)');
    }
    for (let i = 0; i < 40; i++) {
      const y = 1920 - ((hash(i) * 1920 + t * (30 + hash(i + 2) * 60)) % 1920);
      circ(ctx, hash(i + 8) * 1080, y, 2 + hash(i + 4) * 5, 'rgba(255,90,80,0.35)');
    }
    const title = String(o.title || '');
    let lines = wrap(ctx, title, 120, 980);
    if (lines.length > 2) {
      const words = title.split(' '), m = Math.ceil(words.length / 2);
      lines = [words.slice(0, m).join(' '), words.slice(m).join(' ')];
    }
    lines.forEach((l, i) => label(ctx, l, 540, (lines.length > 1 ? 185 : 250) + i * 140, 120, '#fff', 980));
    ctx.save();
    ctx.translate(540, 920 + Math.sin(t * 2) * 8); ctx.scale(3.9, 3.9);
    worker(ctx, colour, { state: 'stand', phase: t, facing: 1 });
    ctx.translate(0, Math.sin(t * 2.5) * 1.8);
    box(ctx, -14, -69, 48, 31, 15, '#240611', INK, 5);
    const glow = 0.3 + 0.2 * Math.sin(t * 5);
    circ(ctx, -1, -56, 11, 'rgba(255,30,50,' + glow + ')');
    circ(ctx, 21, -56, 11, 'rgba(255,30,50,' + glow + ')');
    poly(ctx, [[-9, -63], [7, -55], [-5, -51]], '#ff2738');
    poly(ctx, [[30, -63], [14, -55], [27, -51]], '#ff2738');
    line(ctx, [[-4, -47], [2, -42], [7, -46], [12, -42], [17, -46], [23, -43]], '#ffd5d8', 2);
    ctx.restore();
    label(ctx, o.name || '', 540, 1120, 90, colour, 960);
    wrap(ctx, o.line, 60, 960).slice(0, 3).forEach((l, i) => label(ctx, l, 540, 1250 + i * 80, 60, '#ffe4e4', 980));
  }
};

module.exports = LOOK;