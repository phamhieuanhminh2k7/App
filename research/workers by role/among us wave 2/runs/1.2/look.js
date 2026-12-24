const COL = { red:'#e5383b', blue:'#3a6ff0', green:'#2fae57', yellow:'#f6d32d', purple:'#9b59e0', orange:'#f5862e', pink:'#f472b6', cyan:'#35d6e0', white:'#eef2f7', lime:'#a3e635', brown:'#a0673c' };
const INK = '#10111c';
const col = c => COL[c] || c || '#cccccc';
const clamp = v => Math.max(0, Math.min(1, v || 0));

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
function box(ctx, x, y, w, h, r, fill, lw) {
  rr(ctx, x, y, w, h, r);
  ctx.fillStyle = fill; ctx.fill();
  if (lw !== 0) { ctx.lineWidth = lw || 5; ctx.strokeStyle = INK; ctx.stroke(); }
}
function dot(ctx, x, y, r, fill, lw) {
  ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), 0, Math.PI * 2);
  ctx.fillStyle = fill; ctx.fill();
  if (lw) { ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke(); }
}
function oval(ctx, x, y, rx, ry, fill) {
  ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
  ctx.fillStyle = fill; ctx.fill();
}
function line(ctx, pts, colour, w) {
  ctx.beginPath(); ctx.moveTo(pts[0], pts[1]);
  for (let i = 2; i < pts.length; i += 2) ctx.lineTo(pts[i], pts[i + 1]);
  ctx.strokeStyle = colour; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke();
}
function text(ctx, str, x, y, size, fill, maxW, stroke) {
  str = String(str == null ? '' : str);
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = '900 ' + size + 'px "Arial Black", sans-serif';
  if (maxW) {
    const w = ctx.measureText(str).width;
    if (w > maxW) { size = size * maxW / w; ctx.font = '900 ' + size + 'px "Arial Black", sans-serif'; }
  }
  if (stroke !== 0) {
    ctx.lineJoin = 'round'; ctx.lineWidth = stroke || size * 0.18; ctx.strokeStyle = INK;
    ctx.strokeText(str, x, y);
  }
  ctx.fillStyle = fill; ctx.fillText(str, x, y);
}

/* our little space worker: feet at (0,30), top near -92 */
function worker(ctx, colour, o) {
  const c = col(colour), phase = o.phase || 0, state = o.state || 'stand';
  const walk = state === 'walk', kill = state === 'kill', task = state === 'task';
  const s = Math.sin(phase * 11);
  const bob = walk ? -Math.abs(s) * 6 : Math.sin(phase * 3) * 1.6;
  oval(ctx, 0, 31, 40, 10, 'rgba(0,0,0,0.35)');
  ctx.save();
  if (o.facing === -1) ctx.scale(-1, 1);
  if (kill) { ctx.translate(12, 4); ctx.rotate(0.2); }
  const l = walk ? s * 9 : 0;
  box(ctx, -26 + l, 8 - Math.max(0, l) * 0.5, 22, 22, 8, '#3b4058', 5);
  box(ctx, 5 - l, 8 - Math.max(0, -l) * 0.5, 22, 22, 8, '#3b4058', 5);
  ctx.translate(0, bob);
  line(ctx, [-24, -18, -38, walk ? -2 - s * 8 : 0], INK, 18);
  line(ctx, [-24, -18, -38, walk ? -2 - s * 8 : 0], c, 9);
  box(ctx, -29, -30, 58, 46, 18, c, 6);
  rr(ctx, -26, -2, 52, 15, 7); ctx.fillStyle = 'rgba(0,0,0,0.22)'; ctx.fill();
  box(ctx, -15, -20, 30, 18, 5, '#dfe6f2', 3);
  dot(ctx, -7, -11, 3.5, '#ff5555'); dot(ctx, 3, -11, 3.5, '#44dd77');
  line(ctx, [-10, -86, -18, -102], INK, 7); dot(ctx, -19, -104, 7, c, 4);
  dot(ctx, 0, -56, 37, c, 6);
  oval(ctx, -13, -76, 13, 7, 'rgba(255,255,255,0.4)');
  box(ctx, -17, -71, 50, 34, 16, kill ? '#2a0710' : '#173048', 5);
  if (kill) {
    line(ctx, [-6, -63, 8, -56], '#ff2b2b', 7);
    line(ctx, [28, -63, 14, -56], '#ff2b2b', 7);
  } else {
    line(ctx, [-6, -62, 8, -63], '#9fe8ff', 6);
    dot(ctx, 21, -50, 3.5, '#9fe8ff');
  }
  if (kill) {
    line(ctx, [18, -14, 46, -20], INK, 20); line(ctx, [18, -14, 46, -20], c, 11);
    ctx.beginPath(); ctx.moveTo(45, -31); ctx.lineTo(96, -22); ctx.lineTo(45, -11); ctx.closePath();
    ctx.fillStyle = '#e8eef8'; ctx.fill(); ctx.lineWidth = 5; ctx.strokeStyle = INK; ctx.stroke();
    line(ctx, [50, -24, 82, -22], '#9aa6bd', 3);
  } else if (task) {
    const j = Math.sin(phase * 17) * 4;
    line(ctx, [16, -16, 46, -12 + j], INK, 19); line(ctx, [16, -16, 46, -12 + j], c, 10);
    dot(ctx, 48, -12 + j, 8, '#dfe6f2', 4);
    for (let i = 0; i < 5; i++) {
      const a = i * 1.35 + phase * 9, r = 12 + 9 * Math.abs(Math.sin(phase * 13 + i));
      line(ctx, [56 + Math.cos(a) * 6, -12 + Math.sin(a) * 6, 56 + Math.cos(a) * r, -12 + Math.sin(a) * r], '#ffe66b', 4);
    }
  } else {
    const a = walk ? s * 8 : 0;
    line(ctx, [20, -18, 37, -1 + a], INK, 18); line(ctx, [20, -18, 37, -1 + a], c, 9);
  }
  ctx.restore();
}

const FLOORS = { REACTOR:'#4a3550', BRIDGE:'#2f4a6b', COMMS:'#35566a', ENGINES:'#5a4436', CANTEEN:'#4c5570', MEDBAY:'#3f6a68', STORAGE:'#55503f', ELECTRIC:'#58502f', GARDEN:'#34593f', CARGO:'#4b465c' };

function prop(ctx, kind, x, y, t, active) {
  ctx.translate(x, y);
  t = t || 0;
  const blink = Math.sin(t * 8) > 0;
  oval(ctx, 0, 44, 58, 14, 'rgba(0,0,0,0.3)');
  if (active) {
    const g = ctx.createRadialGradient(0, 0, 10, 0, 0, 95);
    g.addColorStop(0, 'rgba(120,255,200,' + (0.55 + 0.25 * Math.sin(t * 7)) + ')');
    g.addColorStop(1, 'rgba(120,255,200,0)');
    dot(ctx, 0, 0, 95, g);
  }
  if (kind === 'table') {
    box(ctx, -40, 5, 12, 40, 3, '#6b4a2e'); box(ctx, 28, 5, 12, 40, 3, '#6b4a2e');
    box(ctx, -55, -20, 110, 34, 14, '#b9824d');
    line(ctx, [-44, -10, 40, -10], '#d9a56c', 5);
    box(ctx, -34, -38, 20, 24, 5, '#e8eef8', 4);
    dot(ctx, 16, -20, 15, '#dfe6f2', 4); dot(ctx, 16, -20, 7, active && blink ? '#7dff9a' : '#f28c4b');
  } else if (kind === 'console') {
    box(ctx, -52, -8, 104, 52, 8, '#5d6785');
    box(ctx, -44, -48, 88, 44, 8, '#2b3048');
    box(ctx, -36, -42, 72, 30, 4, active && blink ? '#8dffd0' : '#3ad0c0', 3);
    line(ctx, [-30, -22, -16, -34, -4, -26, 10, -36, 28, -24], '#0d4a48', 4);
    const cs = ['#ff5a5a', '#ffd43a', '#5aff7a', '#5aa8ff'];
    for (let i = 0; i < 4; i++) dot(ctx, -33 + i * 22, 8, 7, cs[i], 3);
    box(ctx, -38, 24, 76, 11, 4, '#c6cee0', 3);
  } else if (kind === 'engine') {
    box(ctx, -55, -35, 90, 75, 20, '#8a7f78');
    box(ctx, 28, -22, 28, 49, 7, '#5a5250');
    for (let i = 0; i < 4; i++) line(ctx, [-38 + i * 17, -27, -38 + i * 17, 31], '#5a5250', 7);
    dot(ctx, -10, 3, 22, '#35303a', 5);
    const a = t * (active ? 12 : 3);
    for (let i = 0; i < 3; i++) line(ctx, [-10, 3, -10 + Math.cos(a + i * 2.09) * 18, 3 + Math.sin(a + i * 2.09) * 18], '#ffb347', 7);
    box(ctx, -38, -50, 20, 17, 4, '#b8b0a8', 4);
  } else if (kind === 'crate') {
    box(ctx, -54, -18, 62, 62, 6, '#c89550');
    line(ctx, [-46, -10, 0, 36], '#8a5f2a', 8); line(ctx, [0, -10, -46, 36], '#8a5f2a', 8);
    box(ctx, 8, 0, 48, 44, 6, '#a87838');
    line(ctx, [14, 15, 50, 15], '#6d4a20', 6); line(ctx, [14, 29, 50, 29], '#6d4a20', 6);
    box(ctx, -34, -50, 42, 32, 5, '#dba962');
    dot(ctx, -13, -34, 7, active && blink ? '#7dff9a' : '#7a3d20', 3);
  } else if (kind === 'bed') {
    box(ctx, -56, -28, 12, 72, 4, '#8d99b5');
    box(ctx, -46, -4, 102, 34, 8, '#e8eef8');
    box(ctx, -10, -10, 66, 40, 10, '#4cb8a8');
    box(ctx, -42, -18, 30, 22, 9, '#ffffff', 4);
    line(ctx, [-36, 34, -36, 44], INK, 8); line(ctx, [46, 34, 46, 44], INK, 8);
    box(ctx, 16, -50, 34, 30, 6, '#ffffff', 4);
    line(ctx, [33, -44, 33, -26], '#e5383b', 7); line(ctx, [24, -35, 42, -35], '#e5383b', 7);
  } else if (kind === 'reactor') {
    box(ctx, -52, 24, 104, 22, 6, '#555a72');
    dot(ctx, 0, -8, 45, '#777d99', 6);
    const p = 0.5 + 0.5 * Math.sin(t * (active ? 9 : 2.5));
    dot(ctx, 0, -8, 30, '#1d3550', 4);
    dot(ctx, 0, -8, 17 + p * 8, '#4fe3ff'); dot(ctx, 0, -8, 8 + p * 3, '#e8fdff');
    for (let i = 0; i < 6; i++) dot(ctx, Math.cos(i * 1.047) * 38, -8 + Math.sin(i * 1.047) * 38, 4, '#ffd43a', 2);
  } else if (kind === 'screen') {
    box(ctx, -6, 14, 12, 28, 3, '#6a7390');
    box(ctx, -28, 36, 56, 11, 5, '#6a7390');
    box(ctx, -55, -50, 110, 68, 9, '#2b3048');
    box(ctx, -47, -42, 94, 52, 4, active && blink ? '#2a7a9a' : '#12445e', 3);
    for (let i = 0; i < 6; i++) {
      const h = 10 + 26 * Math.abs(Math.sin(i * 1.7 + t * (active ? 5 : 1)));
      box(ctx, -40 + i * 14, 5 - h, 9, h, 2, i % 2 ? '#6dffb0' : '#5ac8ff', 0);
    }
  } else if (kind === 'tank') {
    for (const dx of [-28, 28]) {
      box(ctx, dx - 24, -40, 48, 86, 22, '#c3cddd');
      box(ctx, dx - 20, -8 + Math.sin(t * 2 + dx) * 4, 40, 44, 14, '#4fc3e8', 0);
      line(ctx, [dx - 13, -26, dx - 13, 24], 'rgba(255,255,255,0.8)', 6);
      box(ctx, dx - 11, -52, 22, 14, 4, '#e5763b', 4);
    }
    if (active) for (let i = 0; i < 4; i++) dot(ctx, -34 + i * 22, 28 - ((t * 40 + i * 17) % 50), 5, '#e8fdff');
  } else if (kind === 'plant') {
    const sw = Math.sin(t * 2) * 3;
    const leaf = [[-28, -16], [26, -20], [0, -42], [-14, -30], [16, -34], [-36, 2], [36, 0]];
    for (let i = 0; i < leaf.length; i++) {
      line(ctx, [0, 16, leaf[i][0] + sw, leaf[i][1]], '#1f6b34', 6);
      dot(ctx, leaf[i][0] + sw, leaf[i][1], 15, i % 2 ? '#4fce6a' : '#2fa050', 4);
    }
    box(ctx, -38, 8, 76, 16, 5, '#d9784a');
    box(ctx, -30, 22, 60, 26, 7, '#b85a34');
    dot(ctx, 8 + sw, -20, 7, active && blink ? '#ffffff' : '#ff6f91', 3);
  } else {
    box(ctx, -48, -48, 96, 90, 8, '#6d7590');
    box(ctx, -40, -40, 80, 74, 4, '#232840', 3);
    const cs = ['#ff5a5a', '#ffd43a', '#4fc3ff', '#6dff8a'];
    for (let i = 0; i < 4; i++) {
      ctx.beginPath(); ctx.moveTo(-28 + i * 19, -36);
      ctx.bezierCurveTo(-46 + i * 30, -6, 40 - i * 26, 0, -28 + ((i + 2) % 4) * 19, 30);
      ctx.strokeStyle = cs[i]; ctx.lineWidth = 6; ctx.stroke();
      dot(ctx, -28 + i * 19, -36, 6, '#dfe6f2', 3); dot(ctx, -28 + i * 19, 30, 6, '#dfe6f2', 3);
    }
    if (active && blink) { line(ctx, [10, -14, -4, 2, 8, 2, -6, 20], '#fff799', 7); }
  }
}

const LOOK = {
  background(ctx, t) {
    const g = ctx.createLinearGradient(0, 0, 0, 1920);
    g.addColorStop(0, '#0a0c22'); g.addColorStop(1, '#1a0f2e');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
    for (let i = 0; i < 130; i++) {
      const x = Math.abs(Math.sin(i * 12.9898) * 43758.5) % 1080;
      const y = Math.abs(Math.sin(i * 78.233) * 24634.6) % 1920;
      dot(ctx, x, y, 1.2 + (i % 4) * 0.7, 'rgba(255,255,255,' + (0.3 + 0.3 * Math.abs(Math.sin((t || 0) + i))) + ')');
    }
  },
  corridor(ctx, r) {
    ctx.fillStyle = '#687086'; ctx.fillRect(r.x, r.y, r.w, r.h);
    const hor = r.w >= r.h;
    ctx.fillStyle = '#2a2f45';
    if (hor) { ctx.fillRect(r.x, r.y - 12, r.w, 12); ctx.fillRect(r.x, r.y + r.h, r.w, 12); }
    else { ctx.fillRect(r.x - 12, r.y, 12, r.h); ctx.fillRect(r.x + r.w, r.y, 12, r.h); }
    const len = hor ? r.w : r.h;
    for (let d = 14; d < len - 8; d += 34) {
      if (hor) line(ctx, [r.x + d, r.y + 8, r.x + d, r.y + r.h - 8], '#565d74', 6);
      else line(ctx, [r.x + 8, r.y + d, r.x + r.w - 8, r.y + d], '#565d74', 6);
    }
  },
  room(ctx, r, o) {
    const meeting = o && o.meeting;
    box(ctx, r.x - 14, r.y - 14, r.w + 28, r.h + 28, 34, '#9aa4bd', 8);
    box(ctx, r.x, r.y, r.w, r.h, 22, FLOORS[r.name] || '#46506a', 8);
    ctx.save();
    rr(ctx, r.x + 4, r.y + 4, r.w - 8, r.h - 8, 20); ctx.clip();
    for (let i = 0; i * 65 < r.w; i++) for (let j = 0; j * 65 < r.h; j++) {
      if ((i + j) % 2 === 0) { ctx.fillStyle = 'rgba(255,255,255,0.06)'; ctx.fillRect(r.x + i * 65, r.y + j * 65, 65, 65); }
    }
    ctx.fillStyle = 'rgba(0,0,0,0.28)'; ctx.fillRect(r.x, r.y, r.w, 46);
    for (let i = 0; i < 7; i++) line(ctx, [r.x + 40 + i * 70, r.y + 22, r.x + 70 + i * 70, r.y + 22], 'rgba(255,255,255,0.25)', 8);
    ctx.restore();
    if (meeting) {
      const cx = r.x + r.w / 2, cy = r.y + r.h / 2 + 10;
      oval(ctx, cx, cy, 150, 105, 'rgba(0,0,0,0.25)');
      oval(ctx, cx, cy - 8, 135, 92, '#8fa0c4');
      oval(ctx, cx, cy - 8, 105, 68, '#b6c4e0');
      dot(ctx, cx, cy - 8, 28, '#e5383b', 6);
      dot(ctx, cx - 7, cy - 17, 9, '#ff9a9a');
    }
    for (const p of [[18, 18], [r.w - 18, 18], [18, r.h - 18], [r.w - 18, r.h - 18]]) dot(ctx, r.x + p[0], r.y + p[1], 7, '#c9d2e8', 3);
    text(ctx, r.name, r.x + r.w / 2, r.y + r.h - 34, 48, '#ffffff', r.w - 60, 10);
  },
  prop(ctx, kind, x, y, t, active) { prop(ctx, kind, x, y, t, active); },
  crew(ctx, o) {
    worker(ctx, o.colour, o);
    const z = o.zoom || 1, size = Math.max(30, 22 / z);
    text(ctx, o.name, 0, 36 + size / 2, size, col(o.colour), 0, size * 0.24);
    if (o.state === 'task') {
      box(ctx, -46, -134, 92, 18, 8, '#1a1d30', 5);
      const f = clamp(o.progress);
      if (f > 0) box(ctx, -43, -131, 86 * f, 12, 5, '#54e06a', 0);
    }
  },
  body(ctx, o) {
    const c = col(o.colour);
    oval(ctx, 0, 6, 88, 36, '#5a0b33');
    oval(ctx, -14, 4, 62, 26, '#86103f');
    dot(ctx, 74, 24, 11, '#86103f'); dot(ctx, -82, -8, 8, '#86103f');
    box(ctx, -62, -8, 26, 18, 8, '#3b4058', 5);
    box(ctx, -56, 14, 26, 18, 8, '#3b4058', 5);
    box(ctx, -40, -22, 56, 44, 17, c, 6);
    line(ctx, [-14, 18, -2, 36], INK, 18); line(ctx, [-14, 18, -2, 36], c, 9);
    dot(ctx, 40, -6, 35, c, 6);
    box(ctx, 20, -23, 46, 34, 15, '#dbe7f2', 5);
    line(ctx, [29, -15, 39, -5], INK, 5); line(ctx, [39, -15, 29, -5], INK, 5);
    line(ctx, [47, -15, 57, -5], INK, 5); line(ctx, [57, -15, 47, -5], INK, 5);
    line(ctx, [36, -40, 43, -26, 35, -17, 45, -2, 40, 10], INK, 4);
    line(ctx, [43, -26, 57, -31], INK, 4);
    const z = o.zoom || 1, size = Math.max(30, 22 / z);
    text(ctx, o.name, 0, 48 + size / 2, size, c, 0, size * 0.24);
  },
  darkness(ctx, holes, strength, t) {
    const a = Math.max(0.02, 0.88 * clamp(strength));
    const step = 1 - Math.pow(1 - a, 0.25);
    const scales = [0.7, 0.85, 1, 1.15];
    for (const k of scales) {
      ctx.save();
      for (const h of holes || []) {
        ctx.beginPath();
        ctx.rect(-10, -10, 1100, 1940);
        ctx.arc(h.x, h.y, Math.max(1, h.r * k), 0, Math.PI * 2);
        ctx.clip('evenodd');
      }
      ctx.fillStyle = 'rgba(3,4,14,' + step + ')';
      ctx.fillRect(0, 0, 1080, 1920);
      ctx.restore();
    }
  },
  killFlash(ctx, x, y, p, zoom) {
    p = clamp(p);
    const k = Math.max(0.7, Math.min(1.6, zoom || 1));
    ctx.globalAlpha = Math.max(0.12, 1 - p);
    ctx.beginPath();
    for (let i = 0; i < 24; i++) {
      const r = (i % 2 ? 70 : 190 + 40 * Math.sin(i * 5)) * k * (0.5 + p);
      const an = i / 24 * Math.PI * 2;
      if (i) ctx.lineTo(x + Math.cos(an) * r, y + Math.sin(an) * r); else ctx.moveTo(x + r, y);
    }
    ctx.closePath(); ctx.fillStyle = 'rgba(230,20,40,0.55)'; ctx.fill();
    const s = 180 * k;
    for (let i = -1; i <= 1; i++) {
      line(ctx, [x - s + i * 60, y - s, x + s + i * 60, y + s], '#b0001c', 26);
      line(ctx, [x - s + i * 60, y - s, x + s + i * 60, y + s], '#ffffff', 8);
    }
    ctx.lineWidth = 60; ctx.strokeStyle = '#e0102a'; ctx.strokeRect(0, 0, 1080, 1920);
  },
  taskBar(ctx, fraction) {
    const f = clamp(fraction);
    box(ctx, 40, 90, 1000, 80, 24, '#20253d', 8);
    text(ctx, 'TASKS', 170, 132, 46, '#ffffff', 220);
    box(ctx, 300, 108, 716, 44, 12, '#0d1020', 4);
    if (f > 0) box(ctx, 306, 114, 704 * f, 32, 8, '#48d860', 0);
    for (let i = 1; i < 10; i++) line(ctx, [306 + i * 70.4, 112, 306 + i * 70.4, 148], '#20253d', 5);
  },
  alert(ctx, str, p) {
    p = clamp(p);
    const slide = Math.min(1, p * 4);
    ctx.translate((1 - slide) * -700, 0);
    ctx.fillStyle = '#c5122b'; ctx.fillRect(0, 820, 1080, 240);
    for (let i = 0; i < 16; i++) {
      line(ctx, [i * 75, 838, i * 75 + 34, 838], '#ffd43a', 16);
      line(ctx, [i * 75, 1042, i * 75 + 34, 1042], '#ffd43a', 16);
    }
    const s = 1 + 0.05 * Math.sin(p * 30);
    text(ctx, str, 540, 942, 90 * s, '#ffffff', 990);
  },
  voteTable(ctx, o) {
    const p = clamp(o.p);
    ctx.translate(0, Math.pow(1 - p, 2) * 900);
    box(ctx, 40, 260, 1000, 1180, 40, '#dbe3f2', 10);
    box(ctx, 62, 282, 956, 104, 24, '#2b3355', 6);
    text(ctx, o.title || 'VOTE', 540, 336, 66, '#ffffff', 900);
    (o.rows || []).slice(0, 8).forEach((r, i) => {
      const y = 398 + i * 129;
      const fill = r.dead ? '#9298a6' : r.leading ? '#ffe45c' : '#ffffff';
      box(ctx, 62, y, 956, 119, 22, fill, r.leading ? 9 : 4);
      const c = r.dead ? '#666a75' : col(r.colour);
      dot(ctx, 128, y + 60, 40, c, 6);
      box(ctx, 118, y + 42, 42, 28, 13, '#173048', 4);
      line(ctx, [127, y + 51, 138, y + 50], '#9fe8ff', 5);
      ctx.textAlign = 'left';
      ctx.font = '900 52px "Arial Black", sans-serif';
      const w = ctx.measureText(String(r.name)).width, sz = w > 230 ? 52 * 230 / w : 52;
      ctx.font = '900 ' + sz + 'px "Arial Black", sans-serif';
      ctx.textBaseline = 'middle'; ctx.fillStyle = r.dead ? '#4d505a' : INK;
      ctx.fillText(String(r.name), 185, y + 61);
      if (r.dead) {
        line(ctx, [92, y + 24, 166, y + 96], '#d0142c', 14);
        line(ctx, [166, y + 24, 92, y + 96], '#d0142c', 14);
        text(ctx, 'DEAD', 650, y + 61, 40, '#d8dbe2', 300);
        return;
      }
      if (r.voted) line(ctx, [430, y + 60, 448, y + 80, 482, y + 38], '#1f9d46', 14);
      (r.voters || []).forEach((v, j) => {
        const x = 540 + j * 54;
        dot(ctx, x, y + 60, 24, col(v), 5);
        box(ctx, x - 5, y + 50, 25, 17, 8, '#173048', 3);
      });
      text(ctx, r.votes || 0, 960, y + 62, 72, r.votes ? '#d0142c' : '#8a90a0', 90, 0);
    });
  },
  eject(ctx, o) {
    const p = clamp(o.p), t = o.t || 0;
    ctx.fillStyle = '#05061a'; ctx.fillRect(0, 0, 1080, 1920);
    for (let i = 0; i < 100; i++) {
      const y = Math.abs(Math.sin(i * 78.233) * 24634.6) % 1920;
      const x = ((Math.abs(Math.sin(i * 12.9898) * 43758.5) - t * (30 + i % 5 * 25)) % 1080 + 1080) % 1080;
      line(ctx, [x, y, x + 3 + i % 5 * 4, y], 'rgba(255,255,255,0.8)', 3 + i % 3);
    }
    ctx.save();
    ctx.translate(80 + p * 920, 700 + Math.sin(p * 4) * 80);
    ctx.rotate(p * 8);
    ctx.scale(2.5, 2.5);
    ctx.translate(0, 34);
    worker(ctx, o.colour, { state: 'stand', phase: t, facing: 1 });
    ctx.restore();
    const s = String(o.line || '');
    const n = Math.floor(s.length * Math.min(1, p * 1.8));
    ctx.font = '900 64px "Arial Black", sans-serif';
    const w = ctx.measureText(s).width, size = w > 980 ? 64 * 980 / w : 64;
    ctx.font = '900 ' + size + 'px "Arial Black", sans-serif';
    const full = ctx.measureText(s).width;
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#ffffff';
    ctx.fillText(s.slice(0, n), 540 - full / 2, 1200);
  },
  caption(ctx, str, p, t) {
    const k = Math.min(1, clamp(p) * 3);
    ctx.translate(540, 1600);
    ctx.scale(0.7 + 0.3 * k, 0.7 + 0.3 * k);
    ctx.font = '900 80px "Arial Black", sans-serif';
    const w = ctx.measureText(String(str)).width, size = w > 960 ? 80 * 960 / w : 80;
    const bw = Math.min(1050, Math.min(w, 960) + 80);
    box(ctx, -bw / 2, -76, bw, 152, 40, 'rgba(12,14,30,0.88)', 6);
    text(ctx, str, 0, 4, size, '#ffffff', 0, 14);
  },
  ending(ctx, o) {
    const t = o.t || 0;
    ctx.globalAlpha = Math.max(0.12, Math.min(1, clamp(o.p) * 2.5));
    const g = ctx.createRadialGradient(540, 880, 80, 540, 880, 1100);
    g.addColorStop(0, '#7a0a18'); g.addColorStop(1, '#120205');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
    for (let i = 0; i < 18; i++) {
      const a = i / 18 * Math.PI * 2 + t * 0.15;
      line(ctx, [540 + Math.cos(a) * 320, 880 + Math.sin(a) * 320, 540 + Math.cos(a) * 520, 880 + Math.sin(a) * 520], 'rgba(255,60,70,0.25)', 30);
    }
    const words = String(o.title || '').split(' ');
    let lines = [words.join(' ')];
    if (lines[0].length > 11 && words.length > 1) {
      const m = Math.ceil(words.length / 2);
      lines = [words.slice(0, m).join(' '), words.slice(m).join(' ')];
    }
    lines.forEach((l, i) => text(ctx, l, 540, 260 + i * 145, 120, '#ffffff', 1000));
    ctx.save();
    ctx.translate(540, 1010 + Math.sin(t * 2.5) * 10);
    ctx.scale(3.6, 3.6);
    worker(ctx, o.colour || 'red', { state: 'kill', phase: t, facing: 1 });
    ctx.restore();
    text(ctx, o.name, 540, 1230, 100, col(o.colour || 'red'), 900);
    text(ctx, o.line, 540, 1360, 60, '#ffd9d9', 980);
  }
};
module.exports = LOOK;