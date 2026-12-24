const TAU = Math.PI * 2;
const INK = '#0b0d18';
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const c01 = v => clamp(+v || 0, 0, 1);
const ease = p => 1 - Math.pow(1 - c01(p), 3);
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const font = (s, heavy) => (heavy ? '900 ' : 'bold ') + Math.round(s) + 'px ' + (heavy ? '"Arial Black", Arial, sans-serif' : 'Arial, sans-serif');

function rr(ctx, x, y, w, h, r) {
  r = Math.max(0, Math.min(r, w / 2, h / 2));
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}
function paint(ctx, fill, stroke, lw) {
  if (fill) { ctx.fillStyle = fill; ctx.fill(); }
  if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 5; ctx.stroke(); }
}
function box(ctx, x, y, w, h, r, fill, stroke, lw) { rr(ctx, x, y, w, h, r); paint(ctx, fill, stroke, lw); }
function oval(ctx, x, y, rx, ry, fill, stroke, lw, rot) {
  ctx.beginPath(); ctx.ellipse(x, y, Math.max(0, rx), Math.max(0, ry), rot || 0, 0, TAU); paint(ctx, fill, stroke, lw);
}
function poly(ctx, pts, fill, stroke, lw) {
  ctx.beginPath();
  pts.forEach((q, i) => i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]));
  ctx.closePath(); paint(ctx, fill, stroke, lw);
}
function line(ctx, pts, stroke, lw) {
  ctx.beginPath();
  pts.forEach((q, i) => i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]));
  ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke();
}
function fit(ctx, text, size, maxW, heavy) {
  ctx.font = font(size, heavy);
  const w = ctx.measureText(text).width;
  if (w > maxW) size *= maxW / w;
  ctx.font = font(size, heavy);
  return size;
}
function label(ctx, text, x, y, size, fill, maxW, heavy, outline) {
  text = String(text == null ? '' : text);
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const s = fit(ctx, text, size, maxW || 2000, heavy);
  ctx.strokeStyle = outline || INK; ctx.lineWidth = Math.max(4, s * 0.18);
  ctx.strokeText(text, x, y);
  ctx.fillStyle = fill; ctx.fillText(text, x, y);
}
function wrap(ctx, text, size, maxW, maxLines) {
  const words = String(text == null ? '' : text).split(/\s+/);
  ctx.font = font(size, true);
  const lines = [''];
  words.forEach(w => {
    const i = lines.length - 1, tryIt = lines[i] ? lines[i] + ' ' + w : w;
    if (ctx.measureText(tryIt).width > maxW && lines[i] && lines.length < maxLines) lines.push(w);
    else lines[i] = tryIt;
  });
  return lines;
}
function stars(ctx, t, n) {
  for (let i = 0; i < n; i++) {
    const x = hash(i) * 1080, y = (hash(i + 500) * 1920 + t * (2 + hash(i + 9) * 5)) % 1920;
    ctx.globalAlpha = 0.25 + 0.3 * (0.5 + 0.5 * Math.sin(t * 2 + i));
    oval(ctx, x, y, 1 + hash(i + 77) * 2.4, 1 + hash(i + 77) * 2.4, i % 7 ? '#dfe8ff' : '#ffd9a0');
  }
  ctx.globalAlpha = 1;
}

/* The little space worker: feet at (0,30), faces right. */
function figure(ctx, colour, o) {
  o = o || {};
  const t = o.t || 0, state = o.state || 'stand';
  const walk = state === 'walk', kill = state === 'kill', task = state === 'task';
  const s = walk ? Math.sin(t * 11) : 0;
  const bob = walk ? -Math.abs(Math.cos(t * 11)) * 6 : Math.sin(t * 2.6) * 2;
  const boot = (x, lift) => {
    box(ctx, x - 11, 4 - lift, 20, 22, 7, colour, INK, 5);
    box(ctx, x - 13, 18 - lift, 29, 14, 7, '#333a52', INK, 5);
  };
  const arm = (x1, y1, x2, y2) => {
    line(ctx, [[x1, y1], [x2, y2]], INK, 22);
    line(ctx, [[x1, y1], [x2, y2]], colour, 12);
    oval(ctx, x2, y2, 9, 9, '#e9edf7', INK, 4);
  };
  boot(-15 + s * 11, Math.max(0, s) * 10);
  boot(15 - s * 11, Math.max(0, -s) * 10);
  ctx.save();
  ctx.translate(kill ? 12 : 0, bob);
  if (kill) ctx.rotate(0.2);
  // back arm
  if (task) arm(-18, -20, 27, -22 + Math.sin(t * 17) * 7);
  else if (kill) arm(-20, -22, -42, -32);
  else arm(-27, -22, -37 - s * 6, 0 - Math.abs(s) * 4);
  // suit
  box(ctx, -30, -36, 60, 50, 22, colour, null);
  ctx.save(); rr(ctx, -30, -36, 60, 50, 22); ctx.clip();
  ctx.fillStyle = 'rgba(0,0,20,0.28)'; ctx.fillRect(-32, -38, 20, 56); ctx.fillRect(-32, 3, 66, 14);
  ctx.restore();
  box(ctx, -30, -36, 60, 50, 22, null, INK, 6);
  box(ctx, -23, -6, 48, 9, 4, '#333a52', INK, 3);
  box(ctx, 2, -8, 13, 13, 3, '#ffd34d', INK, 3);
  // antenna
  line(ctx, [[-20, -80], [-30, -96]], INK, 7);
  oval(ctx, -31, -98, 7, 7, kill ? '#ff2a2a' : '#ffe066', INK, 4);
  // helmet
  oval(ctx, 0, -58, 38, 34, colour);
  ctx.save(); ctx.beginPath(); ctx.ellipse(0, -58, 38, 34, 0, 0, TAU); ctx.clip();
  oval(ctx, -17, -44, 34, 30, 'rgba(0,0,20,0.25)');
  oval(ctx, 8, -82, 26, 10, 'rgba(255,255,255,0.3)');
  ctx.restore();
  oval(ctx, 0, -58, 38, 34, null, INK, 6);
  box(ctx, -18, -76, 52, 34, 16, kill ? '#2a0610' : '#14213d', INK, 5);
  if (kill) {
    poly(ctx, [[-8, -68], [8, -60], [-6, -58]], '#ff3030');
    poly(ctx, [[28, -68], [13, -60], [27, -58]], '#ff3030');
    line(ctx, [[-4, -50], [2, -47], [7, -51], [12, -47], [17, -51], [23, -48]], '#ff8080', 3);
  } else {
    box(ctx, -12, -71, 40, 24, 11, '#5fd4f5');
    box(ctx, -10, -59, 36, 10, 5, '#3599cf');
    line(ctx, [[-4, -64], [8, -67]], '#ffffff', 5);
    oval(ctx, 18, -65, 3, 3, '#ffffff');
  }
  oval(ctx, -28, -57, 8, 11, '#c9d1e6', INK, 4);
  // front arm
  if (task) arm(12, -20, 46, -13 - Math.sin(t * 17) * 7);
  else if (kill) {
    arm(14, -24, 48, -22);
    poly(ctx, [[50, -33], [94, -23], [50, -14]], '#e8eef8', INK, 4);
    line(ctx, [[55, -24], [84, -23]], '#8d9ab5', 3);
    box(ctx, 45, -36, 8, 26, 3, '#ffcf3d', INK, 3);
  } else arm(26, -22, 37 + s * 6, 0 - Math.abs(s) * 4);
  ctx.restore();
}
function head(ctx, x, y, r, colour, dead) {
  const c = dead ? '#6b6f7d' : colour;
  oval(ctx, x, y, r, r * 0.92, c, INK, Math.max(3, r * 0.16));
  box(ctx, x - r * 0.45, y - r * 0.45, r * 1.35, r * 0.85, r * 0.4, dead ? '#3a3d48' : '#5fd4f5', INK, Math.max(2, r * 0.13));
  line(ctx, [[x - r * 0.2, y - r * 0.18], [x + r * 0.2, y - r * 0.25]], '#fff', Math.max(2, r * 0.13));
}

const ACCENT = { table: '#ffd166', console: '#4de1ff', engine: '#ff8a3d', crate: '#e0a458', bed: '#8ff0c8', reactor: '#7dff6b', screen: '#6ea8ff', tank: '#44e0d0', plant: '#8fe05a', wires: '#ffe14d' };

const LOOK = {
  background(ctx, t) {
    t = +t || 0;
    const g = ctx.createLinearGradient(0, 0, 1080, 1920);
    g.addColorStop(0, '#070a1c'); g.addColorStop(0.55, '#121033'); g.addColorStop(1, '#05060f');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
    [[200, 400, 520, '80,60,190'], [900, 1400, 620, '30,110,160']].forEach(n => {
      const r = ctx.createRadialGradient(n[0], n[1], 0, n[0], n[1], n[2]);
      r.addColorStop(0, 'rgba(' + n[3] + ',0.22)'); r.addColorStop(1, 'rgba(' + n[3] + ',0)');
      ctx.fillStyle = r; ctx.fillRect(0, 0, 1080, 1920);
    });
    stars(ctx, t, 170);
  },

  corridor(ctx, r) {
    const { x, y, w, h } = r, across = w >= h;
    ctx.fillStyle = '#3b4563'; ctx.fillRect(x, y, w, h);
    const len = across ? w : h;
    for (let d = 14; d < len - 8; d += 34) {
      if (across) line(ctx, [[x + d, y + 14], [x + d, y + h - 14]], '#2e3650', 6);
      else line(ctx, [[x + 14, y + d], [x + w - 14, y + d]], '#2e3650', 6);
    }
    const edges = across ? [[[x, y], [x + w, y]], [[x, y + h], [x + w, y + h]]] : [[[x, y], [x, y + h]], [[x + w, y], [x + w, y + h]]];
    edges.forEach(e => { line(ctx, e, INK, 18); line(ctx, e, '#8b96b8', 8); });
    ctx.setLineDash([18, 18]);
    line(ctx, across ? [[x + 8, y + h / 2], [x + w - 8, y + h / 2]] : [[x + w / 2, y + 8], [x + w / 2, y + h - 8]], '#d9b44a', 5);
  },

  room(ctx, r, o) {
    const { x, y, w, h } = r;
    o = o || {};
    box(ctx, x + 10, y + 16, w, h, 30, 'rgba(0,0,0,0.45)');
    const g = ctx.createLinearGradient(x, y, x, y + h);
    g.addColorStop(0, '#56648a'); g.addColorStop(1, '#414c70');
    box(ctx, x, y, w, h, 30, g);
    ctx.save(); rr(ctx, x, y, w, h, 30); ctx.clip();
    const s = 65;
    for (let j = 0; j * s < h; j++) for (let i = 0; i * s < w; i++) {
      if ((i + j) % 2) { ctx.fillStyle = 'rgba(255,255,255,0.045)'; ctx.fillRect(x + i * s, y + j * s, s, s); }
      box(ctx, x + i * s + 3, y + j * s + 3, s - 6, s - 6, 8, null, 'rgba(10,14,35,0.22)', 2);
      oval(ctx, x + i * s + 11, y + j * s + 11, 2.5, 2.5, 'rgba(220,230,255,0.25)');
    }
    ctx.fillStyle = '#2b3352'; ctx.fillRect(x, y, w, 52);
    ctx.fillStyle = '#7f8db5'; ctx.fillRect(x, y + 50, w, 7);
    for (let i = 40; i < w - 40; i += 80) box(ctx, x + i, y + 20, 40, 12, 6, '#a9e9ff', INK, 3);
    if (o.meeting) {
      const cx = x + w / 2, cy = y + h * 0.56;
      oval(ctx, cx, cy, 145, 88, 'rgba(0,0,0,0.25)');
      oval(ctx, cx, cy - 6, 135, 80, '#7a8ab5', INK, 7);
      oval(ctx, cx, cy - 10, 108, 61, '#93a3cc', '#5b698f', 5);
      oval(ctx, cx, cy - 14, 27, 17, '#c22b3d', INK, 5);
      oval(ctx, cx - 6, cy - 19, 9, 5, '#ff8b95');
    }
    ctx.restore();
    box(ctx, x, y, w, h, 30, null, INK, 22);
    box(ctx, x, y, w, h, 30, null, '#97a4c9', 10);
    const name = String(r.name || '').toUpperCase();
    const fs = fit(ctx, name, 46, w - 70, true);
    const tw = ctx.measureText(name).width;
    box(ctx, x + w / 2 - tw / 2 - 20, y + h - 45 - fs * 0.68, tw + 40, fs * 1.36, 16, 'rgba(10,13,32,0.82)', '#97a4c9', 3);
    label(ctx, name, x + w / 2, y + h - 43, 46, '#ffffff', w - 70, true);
  },

  prop(ctx, kind, x, y, t, active) {
    t = +t || 0;
    const acc = ACCENT[kind] || '#4de1ff';
    const on = k => active ? Math.sin(t * 8 + k * 2.1) > 0 : k % 3 === 0;
    ctx.translate(x, y);
    oval(ctx, 0, 45, 62, 13, 'rgba(0,0,0,0.35)');
    if (active) {
      const g = ctx.createRadialGradient(0, 0, 10, 0, 0, 95);
      g.addColorStop(0, acc); g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.save(); ctx.globalAlpha = 0.42 + 0.2 * Math.sin(t * 6); oval(ctx, 0, 0, 95, 95, g); ctx.restore();
    }
    if (kind === 'table') {
      [-38, 38].forEach(a => box(ctx, a - 7, 5, 14, 40, 4, '#6b4a34', INK, 4));
      box(ctx, -55, -10, 110, 24, 9, '#c58b52', INK, 5);
      box(ctx, -49, -7, 98, 6, 3, '#e6ad6e');
      box(ctx, -38, -30, 22, 20, 5, '#e95a5a', INK, 4);
      oval(ctx, -13, -20, 7, 8, null, INK, 4);
      oval(ctx, 22, -13, 24, 8, '#e9edf7', INK, 4);
      oval(ctx, 22, -17, 12, 7, acc, INK, 3);
      for (let i = 0; i < 3; i++) line(ctx, [[-33 + i * 7, -36], [-30 + i * 7 + Math.sin(t * 3 + i) * 3, -48]], 'rgba(255,255,255,0.6)', 3);
    } else if (kind === 'console') {
      box(ctx, -48, 0, 96, 46, 8, '#69769c', INK, 5);
      poly(ctx, [[-55, 4], [-42, -16], [42, -16], [55, 4]], '#8e9cc4', INK, 5);
      box(ctx, -38, -50, 76, 36, 7, '#202a48', INK, 5);
      line(ctx, [[-30, -26], [-18, -38], [-6, -30], [8, -43], [18, -30], [30, -34]], on(0) ? '#7dffb0' : acc, 4);
      for (let i = 0; i < 6; i++) oval(ctx, -32 + i * 13, -6, 4.5, 4, on(i) ? ['#ff5470', '#ffd34d', '#5cff8a'][i % 3] : '#39415f', INK, 2);
      for (let i = 0; i < 4; i++) box(ctx, -35 + i * 19, 14, 13, 20, 3, '#414b6e', INK, 3);
    } else if (kind === 'engine') {
      box(ctx, -55, -28, 92, 68, 18, '#8a93ad', INK, 5);
      box(ctx, -50, 14, 82, 20, 8, '#656e8a');
      box(ctx, 30, -38, 25, 86, 7, '#555d78', INK, 5);
      [-40, -16, 8].forEach(a => box(ctx, a, -48, 16, 24, 5, '#c0663a', INK, 4));
      oval(ctx, -12, 6, 27, 27, '#2b3048', INK, 5);
      const a0 = active ? t * 7 : 0.4;
      for (let i = 0; i < 4; i++) {
        const a = a0 + i * TAU / 4;
        line(ctx, [[-12, 6], [-12 + Math.cos(a) * 20, 6 + Math.sin(a) * 20]], '#c7cee3', 8);
      }
      oval(ctx, -12, 6, 7, 7, acc, INK, 3);
      for (let i = 0; i < 3; i++) box(ctx, 37, -24 + i * 22, 11, 11, 3, on(i) ? acc : '#2b3048');
    } else if (kind === 'crate') {
      const crate = (a, b, s, c) => {
        box(ctx, a, b, s, s, 6, c, INK, 5);
        box(ctx, a + 8, b + 8, s - 16, s - 16, 3, null, '#7a4f2a', 5);
        line(ctx, [[a + 10, b + s - 10], [a + s - 10, b + 10]], '#7a4f2a', 7);
      };
      crate(-55, -14, 60, '#c98f4e'); crate(6, -2, 48, '#b77d42'); crate(-30, -56, 42, '#dca560');
      box(ctx, 17, 14, 26, 15, 3, active && on(0) ? '#fff27a' : '#f2f2f2', INK, 3);
    } else if (kind === 'bed') {
      box(ctx, -56, -36, 14, 80, 6, '#aab5d4', INK, 5);
      box(ctx, 44, -6, 12, 50, 5, '#aab5d4', INK, 5);
      box(ctx, -46, 4, 94, 26, 8, '#eef2fc', INK, 5);
      box(ctx, -42, -12, 34, 20, 9, '#ffffff', INK, 4);
      box(ctx, -8, -4, 56, 30, 9, '#3fbf9b', INK, 4);
      line(ctx, [[-2, 6], [42, 6]], '#8ff0c8', 5);
      box(ctx, 4, -56, 48, 34, 6, '#1f2b45', INK, 4);
      const k = active ? Math.sin(t * 9) * 5 : 0;
      line(ctx, [[9, -38], [19, -38], [24, -49 - k], [30, -29 + k], [35, -38], [47, -38]], '#5cff8a', 3);
      box(ctx, -35, -52, 8, 24, 2, '#ff5470'); box(ctx, -43, -44, 24, 8, 2, '#ff5470');
    } else if (kind === 'reactor') {
      box(ctx, -52, 24, 104, 24, 8, '#5b6485', INK, 5);
      box(ctx, -34, -44, 68, 70, 24, '#20354a', INK, 5);
      const p = active ? 1 + 0.18 * Math.sin(t * 9) : 1;
      oval(ctx, 0, -9, 22 * p, 26 * p, '#3fcf55');
      oval(ctx, 0, -9, 11 * p, 14 * p, '#d8ffc9');
      for (let i = 0; i < 3; i++) oval(ctx, 0, -9, 30, 10, null, '#a8ff9a', 3, i * TAU / 3 + (active ? t * 2 : 0));
      box(ctx, -42, -52, 84, 16, 7, '#8b96b8', INK, 5);
      [-46, 34].forEach(a => box(ctx, a, -38, 12, 64, 5, '#8b96b8', INK, 4));
      for (let i = 0; i < 5; i++) poly(ctx, [[-42 + i * 19, 44], [-34 + i * 19, 30], [-25 + i * 19, 30], [-33 + i * 19, 44]], '#ffd34d');
    } else if (kind === 'screen') {
      box(ctx, -8, 16, 16, 26, 3, '#6b7493', INK, 4);
      box(ctx, -30, 36, 60, 12, 5, '#8b96b8', INK, 4);
      box(ctx, -56, -52, 112, 74, 9, '#39425f', INK, 5);
      box(ctx, -48, -44, 96, 58, 4, active ? '#2b62c9' : '#1d3566');
      for (let i = 0; i < 5; i++) {
        const v = 12 + 26 * Math.abs(Math.sin(i * 1.7 + (active ? t * 3 : 0)));
        box(ctx, -42 + i * 11, 9 - v, 8, v, 2, '#8fe3ff');
      }
      oval(ctx, 28, -18, 16, 16, null, '#bfe9ff', 3);
      const a = active ? t * 3 : -0.8;
      line(ctx, [[28, -18], [28 + Math.cos(a) * 16, -18 + Math.sin(a) * 16]], '#5cff8a', 4);
    } else if (kind === 'tank') {
      box(ctx, -38, -42, 76, 82, 22, 'rgba(150,230,240,0.35)', INK, 5);
      ctx.save(); rr(ctx, -34, -38, 68, 74, 19); ctx.clip();
      const lv = -16 + Math.sin(t * 3) * 3;
      ctx.fillStyle = '#1fb5b0'; ctx.fillRect(-40, lv, 80, 70);
      ctx.fillStyle = '#7df2e6'; ctx.fillRect(-40, lv, 80, 6);
      for (let i = 0; i < 6; i++) {
        const q = (hash(i) + t * (active ? 0.7 : 0.2)) % 1;
        oval(ctx, -24 + i * 9.5, 34 - q * 48, 3 + i % 3, 3 + i % 3, '#d6fffa');
      }
      ctx.restore();
      line(ctx, [[-25, -28], [-25, 18]], 'rgba(255,255,255,0.7)', 7);
      box(ctx, -45, -53, 90, 17, 7, '#8b96b8', INK, 5);
      box(ctx, -45, 32, 90, 17, 7, '#8b96b8', INK, 5);
      line(ctx, [[38, -18], [56, -18], [56, 34]], INK, 12);
      line(ctx, [[38, -18], [56, -18], [56, 34]], '#c7cee3', 5);
      oval(ctx, 0, 41, 6, 5, on(0) ? '#5cff8a' : '#39415f', INK, 2);
    } else if (kind === 'plant') {
      for (let i = 0; i < 9; i++) {
        const a = -Math.PI + 0.25 + i * 0.33, sw = Math.sin(t * (active ? 5 : 1.5) + i) * 0.07;
        const L = 34 + (i % 3) * 11, cx = Math.cos(a + sw) * L * 0.65, cy = 5 + Math.sin(a + sw) * L;
        line(ctx, [[0, 14], [cx, cy]], '#2f7a38', 5);
        oval(ctx, cx, cy, 19, 10, i % 2 ? '#4fbf4a' : '#78d957', INK, 4, a + sw);
      }
      [[-18, -33], [20, -24], [2, -48]].forEach(q => { oval(ctx, q[0], q[1], 7, 7, '#ff6fa5', INK, 3); oval(ctx, q[0], q[1], 2.5, 2.5, '#ffe066'); });
      poly(ctx, [[-36, 12], [36, 12], [26, 48], [-26, 48]], '#d46a45', INK, 5);
      box(ctx, -41, 6, 82, 14, 5, '#ee8a5f', INK, 5);
    } else {
      box(ctx, -52, -50, 104, 96, 9, '#77819f', INK, 5);
      box(ctx, -42, -40, 84, 76, 4, '#202640', INK, 4);
      ['#ff5470', '#ffd34d', '#4de1ff', '#7dff6b'].forEach((c, i) => {
        const a = -28 + i * 18, b = -28 + ((i + 2) % 4) * 18;
        ctx.beginPath(); ctx.moveTo(-40, a);
        ctx.bezierCurveTo(-5, a + 22, 5, b - 22, 40, b);
        ctx.strokeStyle = c; ctx.lineWidth = 6; ctx.stroke();
        box(ctx, -44, a - 6, 10, 12, 2, c, INK, 2); box(ctx, 34, b - 6, 10, 12, 2, c, INK, 2);
      });
      if (active) for (let i = 0; i < 6; i++) {
        const a = i + t * 9, L = 10 + 12 * Math.abs(Math.sin(t * 13 + i));
        line(ctx, [[Math.cos(a) * 6, Math.sin(a) * 6], [Math.cos(a) * L, Math.sin(a) * L]], '#fffbe0', 4);
      }
    }
    if (active) {
      for (let i = 0; i < 4; i++) {
        const a = t * 2 + i * TAU / 4, px = Math.cos(a) * 66, py = Math.sin(a) * 52 - 4;
        line(ctx, [[px - 7, py], [px + 7, py]], acc, 5);
        line(ctx, [[px, py - 7], [px, py + 7]], acc, 5);
      }
    }
  },

  crew(ctx, c) {
    const t = +c.phase || 0, z = c.zoom || 1, f = c.facing < 0 ? -1 : 1;
    oval(ctx, 0, 31, 42, 11, 'rgba(0,0,0,0.4)');
    ctx.save(); ctx.scale(f, 1);
    if (c.state === 'kill') {
      for (let i = 0; i < 3; i++) line(ctx, [[-75 - i * 6, -60 + i * 27], [-45, -60 + i * 27]], 'rgba(255,70,70,0.8)', 6);
    }
    figure(ctx, c.colour, { state: c.state, t });
    if (c.state === 'task') {
      for (let i = 0; i < 6; i++) {
        const q = (t * 2.4 + i / 6) % 1, a = -1.3 + i * 0.5;
        const px = 56 + Math.cos(a) * q * 28, py = -14 + Math.sin(a) * q * 28;
        line(ctx, [[px, py], [px + Math.cos(a) * 8, py + Math.sin(a) * 8]], i % 2 ? '#ffe45c' : '#ffffff', 4);
      }
    }
    ctx.restore();
    if (c.state === 'task') {
      const p = c01(c.progress);
      box(ctx, -52, -132, 104, 20, 9, '#1b2036', INK, 5);
      if (p > 0) box(ctx, -48, -128, 96 * p, 12, 6, '#52e07a');
    }
    const fs = Math.max(30, 22 / z);
    label(ctx, c.name, 0, 36 + fs * 0.65, fs, c.colour, 600, true);
  },

  body(ctx, c) {
    const z = c.zoom || 1;
    oval(ctx, 0, 10, 82, 33, '#4a0a2a', '#21030f', 5);
    oval(ctx, -48, 22, 28, 14, '#4a0a2a'); oval(ctx, 54, 2, 30, 17, '#4a0a2a');
    oval(ctx, 8, 14, 55, 20, '#7a1238');
    oval(ctx, -76, 36, 9, 5, '#7a1238'); oval(ctx, 82, 26, 7, 5, '#7a1238');
    // legs and arms sprawled
    [[[18, 0], [60, -14]], [[18, 8], [62, 18]], [[-8, -4], [12, -38]], [[-8, 10], [6, 36]]].forEach((l, i) => {
      line(ctx, l, INK, 23); line(ctx, l, c.colour, 13);
      oval(ctx, l[1][0], l[1][1], i < 2 ? 12 : 9, i < 2 ? 11 : 9, i < 2 ? '#333a52' : '#e9edf7', INK, 4);
    });
    box(ctx, -22, -20, 52, 40, 18, c.colour, INK, 6);
    box(ctx, 8, -18, 10, 36, 4, '#333a52', INK, 3);
    oval(ctx, -44, -5, 36, 33, c.colour, INK, 6);
    box(ctx, -67, -21, 47, 34, 15, '#1a2038', INK, 5);
    [-56, -33].forEach(a => {
      line(ctx, [[a - 6, -11], [a + 6, 1]], '#ffffff', 5);
      line(ctx, [[a + 6, -11], [a - 6, 1]], '#ffffff', 5);
    });
    line(ctx, [[-52, -37], [-44, -25], [-52, -18], [-42, -6], [-47, 8]], INK, 5);
    line(ctx, [[-44, -25], [-29, -30]], INK, 4);
    poly(ctx, [[-84, -30], [-74, -38], [-72, -25]], '#aee9ff', INK, 3);
    const fs = Math.max(30, 22 / z);
    label(ctx, c.name, 0, 46 + fs * 0.65, fs, c.colour, 600, true);
  },

  darkness(ctx, holes, strength, t) {
    const A = 0.88 * c01(strength), cell = 10, flick = 1 + 0.015 * Math.sin((+t || 0) * 9);
    const hs = (holes || []).filter(h => h && h.r > 0);
    for (let y = 0; y < 1920; y += cell) {
      let start = 0, prev = -1;
      for (let x = 0; x <= 1080; x += cell) {
        let q = -2;
        if (x < 1080) {
          let m = 1;
          for (let i = 0; i < hs.length; i++) {
            const h = hs[i], dx = x + 5 - h.x, dy = y + 5 - h.y, R = h.r * flick;
            const d2 = dx * dx + dy * dy;
            if (d2 >= R * R) continue;
            const u = c01((Math.sqrt(d2) / R - 0.5) / 0.5);
            m = Math.min(m, u * u * (3 - 2 * u));
          }
          q = Math.round(m * 48);
        }
        if (q !== prev) {
          if (prev >= 0) {
            ctx.fillStyle = 'rgba(2,3,12,' + (A * prev / 48).toFixed(4) + ')';
            ctx.fillRect(start, y, x - start, cell);
          }
          start = x; prev = q;
        }
      }
    }
  },

  killFlash(ctx, x, y, p, zoom) {
    p = c01(p);
    const a = 1 - p, k = clamp(zoom || 1, 0.5, 1.8), R = (90 + 240 * ease(p)) * (0.6 + 0.4 * k);
    const g = ctx.createRadialGradient(540, 960, 450, 540, 960, 1100);
    g.addColorStop(0, 'rgba(255,0,30,0)'); g.addColorStop(1, 'rgba(255,0,30,' + (0.75 * a) + ')');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
    ctx.globalAlpha = 0.15 + 0.85 * a;
    ctx.translate(x, y);
    const pts = [];
    for (let i = 0; i < 28; i++) {
      const an = i * TAU / 28, r = i % 2 ? R * 0.34 : R * (0.7 + 0.4 * hash(i));
      pts.push([Math.cos(an) * r, Math.sin(an) * r]);
    }
    poly(ctx, pts, 'rgba(230,20,45,0.55)', '#ff3b52', 6);
    [[-0.75, 0], [-0.55, 45], [-0.95, -45]].forEach((s, i) => {
      ctx.save(); ctx.rotate(s[0]);
      const L = R * (i ? 1 : 1.35);
      poly(ctx, [[-L, s[1]], [0, s[1] - 15 * a - 3], [L, s[1]], [0, s[1] + 15 * a + 3]], '#ffffff', '#ff1535', 7);
      ctx.restore();
    });
  },

  taskBar(ctx, fraction) {
    const f = c01(fraction);
    box(ctx, 30, 90, 1020, 80, 24, 'rgba(14,18,40,0.94)', '#9aa8d0', 6);
    label(ctx, 'TASKS', 145, 132, 46, '#ffffff', 190, true);
    box(ctx, 260, 106, 766, 48, 14, '#242b48', INK, 6);
    if (f > 0) {
      ctx.save(); rr(ctx, 264, 110, 758, 40, 11); ctx.clip();
      ctx.fillStyle = '#35c85a'; ctx.fillRect(264, 110, 758 * f, 40);
      ctx.fillStyle = '#8dffa0'; ctx.fillRect(264, 113, 758 * f, 11);
      ctx.restore();
    }
    for (let i = 1; i < 10; i++) line(ctx, [[264 + i * 75.8, 111], [264 + i * 75.8, 149]], 'rgba(8,10,24,0.75)', 5);
    label(ctx, Math.round(f * 100) + '%', 955, 133, 34, '#ffffff', 120, true);
  },

  alert(ctx, text, p) {
    p = c01(p);
    const e = ease(p * 3), pulse = 0.5 + 0.5 * Math.sin(p * 30);
    ctx.fillStyle = 'rgba(200,0,25,' + (0.08 + 0.14 * pulse) + ')'; ctx.fillRect(0, 0, 1080, 1920);
    ctx.translate((1 - e) * -1080, 0);
    ctx.fillStyle = pulse > 0.5 ? '#d91f35' : '#b31228'; ctx.fillRect(0, 780, 1080, 360);
    [780, 1090].forEach(y => {
      ctx.fillStyle = '#ffd23f'; ctx.fillRect(0, y, 1080, 50);
      ctx.save(); ctx.beginPath(); ctx.rect(0, y, 1080, 50); ctx.clip();
      for (let i = -1; i < 14; i++) {
        const a = i * 90 + (p * 360) % 90;
        poly(ctx, [[a, y + 50], [a + 50, y], [a + 95, y], [a + 45, y + 50]], INK);
      }
      ctx.restore();
    });
    const lines = wrap(ctx, text, 92, 940, 2);
    lines.forEach((l, i) => label(ctx, l, 540, 962 + (i - (lines.length - 1) / 2) * 112, 92 * (1 + 0.03 * pulse), '#ffffff', 980, true));
  },

  voteTable(ctx, v) {
    const rows = v.rows || [], t = +v.t || 0;
    ctx.fillStyle = 'rgba(3,4,14,' + 0.65 * c01(v.p) + ')'; ctx.fillRect(0, 0, 1080, 1920);
    ctx.translate(0, (1 - ease(v.p)) * 1700);
    box(ctx, 30, 260, 1020, 1180, 44, '#c9d4ee', INK, 10);
    box(ctx, 48, 278, 984, 120, 30, '#27325a', INK, 6);
    label(ctx, v.title || 'VOTE', 540, 340, 66, '#ffffff', 930, true);
    rows.slice(0, 8).forEach((r, i) => {
      const y = 412 + i * 126, lead = r.leading && !r.dead;
      box(ctx, 54, y, 972, 116, 22, r.dead ? '#8b8f9f' : lead ? '#ffe36b' : '#f6f8ff', lead ? '#ff3348' : INK, lead ? 9 + 2 * Math.sin(t * 7) : 5);
      head(ctx, 118, y + 58, 37, r.colour, r.dead);
      ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
      const name = String(r.name || '');
      fit(ctx, name, 48, 280, true);
      ctx.lineJoin = 'round'; ctx.strokeStyle = INK; ctx.lineWidth = 4;
      ctx.strokeText(name, 175, y + 40);
      ctx.fillStyle = r.dead ? '#4a4e5c' : '#161b33'; ctx.fillText(name, 175, y + 40);
      box(ctx, 175, y + 73, 90, 24, 10, r.dead ? '#5b5f6d' : r.colour, INK, 4);
      if (r.voted && !r.dead) {
        oval(ctx, 488, y + 58, 27, 27, '#2fbf5b', INK, 5);
        line(ctx, [[475, y + 58], [485, y + 69], [502, y + 47]], '#ffffff', 8);
      }
      const vs = r.voters || [], step = Math.min(55, 360 / Math.max(1, vs.length));
      vs.forEach((c, j) => head(ctx, 550 + j * step, y + 58, 26, c, false));
      const n = r.votes != null ? r.votes : vs.length;
      box(ctx, 928, y + 14, 84, 88, 18, lead ? '#d91f35' : '#27325a', INK, 5);
      label(ctx, String(n), 970, y + 60, 60, '#ffffff', 74, true);
      if (r.dead) {
        line(ctx, [[82, y + 22], [154, y + 94]], '#e0182f', 14);
        line(ctx, [[154, y + 22], [82, y + 94]], '#e0182f', 14);
      }
    });
  },

  eject(ctx, e) {
    const p = c01(e.p), t = +e.t || 0;
    ctx.fillStyle = '#05071a'; ctx.fillRect(0, 0, 1080, 1920);
    stars(ctx, t * 6, 220);
    for (let i = 0; i < 14; i++) {
      const x = 1180 - ((hash(i) * 1300 + t * 260) % 1300), y = hash(i + 3) * 1900;
      line(ctx, [[x, y], [x + 70, y]], 'rgba(190,210,255,0.3)', 3);
    }
    ctx.save();
    ctx.translate(-180 + p * 1440, 700 + Math.sin(p * 5) * 70);
    ctx.rotate(t * 2.2 + p * 4);
    ctx.scale(2.5, 2.5);
    ctx.translate(0, 33);
    figure(ctx, e.colour, { t, state: 'stand' });
    ctx.restore();
    const full = String(e.line || '');
    const lines = wrap(ctx, full, 64, 960, 3);
    let left = Math.floor(full.length * c01(p * 1.6));
    lines.forEach((l, i) => {
      const s = fit(ctx, l, 64, 980, true);
      const x = 540 - ctx.measureText(l).width / 2, y = 1200 + i * 90;
      const part = l.slice(0, Math.max(0, left));
      left -= l.length + 1;
      ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
      ctx.strokeStyle = INK; ctx.lineWidth = s * 0.18; ctx.strokeText(part, x, y);
      ctx.fillStyle = '#ffffff'; ctx.fillText(part, x, y);
    });
    label(ctx, e.name, 540, 1080, 56, e.colour, 900, true, '#dfe6ff' === e.colour ? INK : '#000000');
  },

  caption(ctx, text, p, t) {
    p = c01(p);
    const s = 0.6 + 0.4 * ease(p) + 0.12 * Math.sin(p * Math.PI);
    ctx.globalAlpha = c01(p * 3);
    ctx.translate(540, 1600 + Math.sin((+t || 0) * 3) * 3);
    ctx.scale(s, s);
    text = String(text == null ? '' : text);
    const fs = fit(ctx, text, 80, 960, true);
    const w = Math.min(1040, ctx.measureText(text).width + 70);
    box(ctx, -w / 2, -72, w, 144, 36, 'rgba(8,10,26,0.86)', 'rgba(255,255,255,0.35)', 4);
    label(ctx, text, 0, 3, fs, '#ffffff', 960, true, '#000000');
  },

  ending(ctx, e) {
    const p = c01(e.p), t = +e.t || 0;
    ctx.globalAlpha = p;
    const g = ctx.createRadialGradient(540, 880, 60, 540, 880, 1250);
    g.addColorStop(0, '#6a0d1f'); g.addColorStop(0.5, '#2a040d'); g.addColorStop(1, '#080103');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
    for (let i = 0; i < 16; i++) {
      const a = i * TAU / 16 + t * 0.12;
      poly(ctx, [[540, 880], [540 + Math.cos(a) * 1300, 880 + Math.sin(a) * 1300], [540 + Math.cos(a + 0.14) * 1300, 880 + Math.sin(a + 0.14) * 1300]], 'rgba(255,40,60,0.07)');
    }
    const title = wrap(ctx, e.title, 120, 1000, 2);
    title.forEach((l, i) => label(ctx, l, 540, (title.length > 1 ? 190 : 260) + i * 140, 120, '#ffffff', 1000, true, '#000000'));
    oval(ctx, 540, 1120, 220, 45, 'rgba(0,0,0,0.6)');
    ctx.save();
    ctx.translate(540, 1000);
    const k = 3.6 * (1 + 0.015 * Math.sin(t * 3));
    ctx.scale(k, k);
    figure(ctx, e.colour, { t, state: 'kill' });
    ctx.restore();
    label(ctx, e.name, 540, 1200, 80, e.colour, 940, true, '#000000');
    const lines = wrap(ctx, e.line, 58, 940, 3);
    lines.forEach((l, i) => label(ctx, l, 540, 1305 + i * 76, 58, '#ffd9dd', 980, true, '#000000'));
  }
};

module.exports = LOOK;