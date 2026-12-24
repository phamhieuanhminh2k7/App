const PAL = {red:['#e8323c','#9c1622'],blue:['#2f6bff','#1a3da8'],green:['#27b04a','#14702d'],yellow:['#ffd52e','#bd8f00'],purple:['#9b4dff','#5e24ad'],orange:['#ff8a1f','#b35400'],pink:['#ff6fc1','#b83b85'],cyan:['#2fe0e6','#11959c'],white:['#eef2f7','#9fabbd'],lime:['#a6ee2e','#679d10'],brown:['#9a6437','#5e3a1c']};
const INK = '#10121c';
const col = c => PAL[c] || [c || '#888888', '#444444'];
const TAU = Math.PI * 2;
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
function box(ctx, x, y, w, h, r, fill, lw, stroke) {
  rr(ctx, x, y, w, h, r);
  ctx.fillStyle = fill; ctx.fill();
  if (lw) { ctx.lineWidth = lw; ctx.strokeStyle = stroke || INK; ctx.stroke(); }
}
function disc(ctx, x, y, rx, ry, fill, lw, stroke) {
  ctx.beginPath();
  ctx.ellipse(x, y, Math.max(0.1, rx), Math.max(0.1, ry), 0, 0, TAU);
  ctx.fillStyle = fill; ctx.fill();
  if (lw) { ctx.lineWidth = lw; ctx.strokeStyle = stroke || INK; ctx.stroke(); }
}
function line(ctx, pts, lw, colour) {
  ctx.beginPath();
  ctx.moveTo(pts[0], pts[1]);
  for (let i = 2; i < pts.length; i += 2) ctx.lineTo(pts[i], pts[i + 1]);
  ctx.lineWidth = lw; ctx.strokeStyle = colour; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.stroke();
}
function poly(ctx, pts, fill, lw, stroke) {
  ctx.beginPath();
  ctx.moveTo(pts[0], pts[1]);
  for (let i = 2; i < pts.length; i += 2) ctx.lineTo(pts[i], pts[i + 1]);
  ctx.closePath();
  ctx.fillStyle = fill; ctx.fill();
  if (lw) { ctx.lineWidth = lw; ctx.strokeStyle = stroke || INK; ctx.lineJoin = 'round'; ctx.stroke(); }
}
function fit(ctx, text, size, max) {
  ctx.font = '900 ' + size + 'px "Arial Black", sans-serif';
  const w = ctx.measureText(text).width;
  if (w > max) { size = Math.floor(size * max / w); ctx.font = '900 ' + size + 'px "Arial Black", sans-serif'; }
  return size;
}
function words(ctx, text, x, y, size, max, fill, lw) {
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  const s = fit(ctx, text, size, max);
  if (lw) { ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.lineJoin = 'round'; ctx.strokeText(text, x, y); }
  ctx.fillStyle = fill; ctx.fillText(text, x, y);
  return s;
}
function figure(ctx, colour, o) {
  const c = col(colour), main = c[0], dark = c[1];
  const walk = o.walk, ph = o.phase || 0;
  const step = walk ? Math.sin(ph * 11) : 0;
  const bob = walk ? -Math.abs(Math.cos(ph * 11)) * 6 : Math.sin(ph * 2.5) * 1.8;
  box(ctx, -29 + step * 9, 14 - Math.max(0, step) * 9, 26, 18, 8, dark, 5);
  box(ctx, 3 - step * 9, 14 - Math.max(0, -step) * 9, 26, 18, 8, dark, 5);
  ctx.save();
  ctx.translate(0, bob);
  box(ctx, -38, -24, 18, 30, 7, '#8b93a8', 5);
  box(ctx, -28, -30, 56, 52, 22, main, 6);
  box(ctx, -26, 6, 52, 9, 4, dark, 0);
  box(ctx, -5, -13, 22, 14, 4, '#dfe6f2', 3);
  disc(ctx, 1, -6, 3, 3, '#ff5a5a'); disc(ctx, 10, -6, 3, 3, '#4be07a');
  line(ctx, [-12, -80, -18, -96], 5, INK);
  disc(ctx, -19, -98, 6, 6, main, 4);
  disc(ctx, 0, -55, 36, 32, main, 6);
  disc(ctx, -14, -72, 11, 6, 'rgba(255,255,255,0.45)');
  box(ctx, -12, -68, 45, 29, 14, o.evil ? '#2a0508' : '#19304f', 5);
  if (o.evil) {
    poly(ctx, [-5, -60, 9, -54, -2, -48], '#ff2b2b', 0);
    poly(ctx, [30, -60, 16, -54, 27, -48], '#ff2b2b', 0);
    line(ctx, [-4, -44, 3, -41, 9, -45, 15, -41, 21, -45, 27, -42], 2.5, '#ffd0d0');
  } else {
    box(ctx, -5, -63, 17, 7, 3, '#9fe6ff', 0);
    disc(ctx, 23, -49, 4, 3, '#5fb8e8');
  }
  if (o.arms === 'task') {
    const w = Math.sin(ph * 14) * 5;
    line(ctx, [14, -18, 46, -12 + w], 17, INK); line(ctx, [14, -18, 46, -12 + w], 9, main);
    line(ctx, [-6, -10, 40, 3 - w], 17, INK); line(ctx, [-6, -10, 40, 3 - w], 9, main);
    disc(ctx, 48, -12 + w, 8, 8, '#e8ecf4', 4); disc(ctx, 42, 3 - w, 8, 8, '#e8ecf4', 4);
  } else if (o.arms === 'kill') {
    line(ctx, [10, -14, 42, -18], 18, INK); line(ctx, [10, -14, 42, -18], 10, main);
    poly(ctx, [46, -28, 92, -20, 48, -10], '#e9f3ff', 4);
    line(ctx, [52, -20, 80, -20], 3, '#8aa0bd');
    box(ctx, 39, -30, 10, 24, 4, '#333849', 3);
    disc(ctx, 40, -18, 8, 8, '#e8ecf4', 4);
  } else {
    const s = step * 10;
    line(ctx, [24, -16, 32 - s, 6], 17, INK); line(ctx, [24, -16, 32 - s, 6], 9, main);
    disc(ctx, 32 - s, 7, 7, 7, '#e8ecf4', 4);
    line(ctx, [-24, -16, -31 + s, 6], 17, INK); line(ctx, [-24, -16, -31 + s, 6], 9, main);
    disc(ctx, -31 + s, 7, 7, 7, '#e8ecf4', 4);
  }
  ctx.restore();
}
function nameTag(ctx, name, colour, zoom, y) {
  const s = Math.max(30, 22 / (zoom || 1));
  ctx.font = '900 ' + s + 'px "Arial Black", sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'top';
  ctx.lineWidth = s * 0.24; ctx.strokeStyle = INK; ctx.lineJoin = 'round';
  ctx.strokeText(name || '', 0, y);
  ctx.fillStyle = col(colour)[0]; ctx.fillText(name || '', 0, y);
}
function head(ctx, x, y, r, colour, grey) {
  const c = grey ? ['#6b6f7a', '#44474f'] : col(colour);
  disc(ctx, x, y, r, r * 0.92, c[0], Math.max(3, r * 0.14));
  box(ctx, x - r * 0.35, y - r * 0.42, r * 1.22, r * 0.76, r * 0.36, grey ? '#2b2d33' : '#19304f', Math.max(2, r * 0.1));
  box(ctx, x - r * 0.15, y - r * 0.28, r * 0.45, r * 0.18, r * 0.08, '#bfeeff', 0);
}
function stars(ctx, t, n, speed) {
  for (let i = 0; i < n; i++) {
    const x = (((Math.sin(i * 127.1) * 43758.5) % 1 + 1) % 1 * 1080 + (t || 0) * speed * (1 + i % 3)) % 1080;
    const y = ((Math.sin(i * 311.7) * 24634.6) % 1 + 1) % 1 * 1920;
    const r = 1.2 + (i % 4) * 0.8;
    const a = 0.35 + 0.35 * Math.sin((t || 0) * 2 + i);
    disc(ctx, x, y, r, r, 'rgba(210,228,255,' + Math.max(0.1, a).toFixed(2) + ')');
  }
}
const LOOK = {
  background(ctx, t) {
    const g = ctx.createLinearGradient(0, 0, 0, 1920);
    g.addColorStop(0, '#070a1c'); g.addColorStop(0.55, '#111338'); g.addColorStop(1, '#090815');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
    stars(ctx, t, 150, 2);
    disc(ctx, 930, 260, 110, 110, '#2b3a74');
    disc(ctx, 900, 235, 70, 70, '#36478a');
    line(ctx, [780, 300, 1070, 215], 9, 'rgba(160,180,255,0.35)');
  },
  corridor(ctx, r) {
    ctx.fillStyle = '#4a5069'; ctx.fillRect(r.x, r.y, r.w, r.h);
    if (r.w >= r.h) {
      for (let x = r.x + 16; x < r.x + r.w - 8; x += 32) line(ctx, [x, r.y + 14, x, r.y + r.h - 14], 6, '#5c637f');
      ctx.fillStyle = '#9aa3bd'; ctx.fillRect(r.x, r.y - 6, r.w, 14); ctx.fillRect(r.x, r.y + r.h - 8, r.w, 14);
      line(ctx, [r.x, r.y - 7, r.x + r.w, r.y - 7], 5, INK);
      line(ctx, [r.x, r.y + r.h + 7, r.x + r.w, r.y + r.h + 7], 5, INK);
    } else {
      for (let y = r.y + 16; y < r.y + r.h - 8; y += 32) line(ctx, [r.x + 14, y, r.x + r.w - 14, y], 6, '#5c637f');
      ctx.fillStyle = '#9aa3bd'; ctx.fillRect(r.x - 6, r.y, 14, r.h); ctx.fillRect(r.x + r.w - 8, r.y, 14, r.h);
      line(ctx, [r.x - 7, r.y, r.x - 7, r.y + r.h], 5, INK);
      line(ctx, [r.x + r.w + 7, r.y, r.x + r.w + 7, r.y + r.h], 5, INK);
    }
  },
  room(ctx, r, o) {
    const themes = [['#56607e', '#616c8c'], ['#4f6d6a', '#597a76'], ['#6d5a72', '#79657f'], ['#6f6550', '#7c715a'], ['#506584', '#5a7193'], ['#73575a', '#806265']];
    let h = 0; const n = r.name || '';
    for (let i = 0; i < n.length; i++) h += n.charCodeAt(i) * (i + 1);
    const th = themes[h % themes.length];
    box(ctx, r.x, r.y, r.w, r.h, 28, th[0], 0);
    ctx.save();
    rr(ctx, r.x, r.y, r.w, r.h, 28); ctx.clip();
    for (let i = 0; i * 65 < r.w; i++)
      for (let j = 0; j * 65 < r.h; j++) {
        if ((i + j) % 2 === 0) { ctx.fillStyle = th[1]; ctx.fillRect(r.x + i * 65, r.y + j * 65, 65, 65); }
        disc(ctx, r.x + i * 65 + 8, r.y + j * 65 + 8, 3, 3, 'rgba(0,0,0,0.22)');
      }
    ctx.fillStyle = 'rgba(10,12,28,0.35)'; ctx.fillRect(r.x, r.y, r.w, 46);
    ctx.restore();
    if (o && o.meeting) {
      const cx = r.x + r.w / 2, cy = r.y + r.h * 0.5;
      disc(ctx, cx, cy + 10, 150, 98, 'rgba(0,0,0,0.25)');
      disc(ctx, cx, cy, 145, 94, '#b9c3d8', 7);
      disc(ctx, cx, cy, 118, 74, '#8793b0', 4);
      disc(ctx, cx, cy, 30, 20, '#e8323c', 5);
      disc(ctx, cx - 7, cy - 6, 10, 6, '#ff9a9f');
    }
    rr(ctx, r.x, r.y, r.w, r.h, 28); ctx.lineWidth = 22; ctx.strokeStyle = INK; ctx.stroke();
    rr(ctx, r.x, r.y, r.w, r.h, 28); ctx.lineWidth = 11; ctx.strokeStyle = '#b4bdd6'; ctx.stroke();
    const size = Math.max(46, 26 / ((o && o.zoom) || 1));
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    fit(ctx, n, size, r.w - 80);
    const w = ctx.measureText(n).width + 36;
    box(ctx, r.x + r.w / 2 - w / 2, r.y + r.h - 70, w, 56, 16, 'rgba(14,16,30,0.82)', 0);
    ctx.fillStyle = '#ffffff'; ctx.fillText(n, r.x + r.w / 2, r.y + r.h - 41);
  },
  prop(ctx, kind, x, y, t, active) {
    ctx.translate(x, y);
    t = t || 0;
    const on = Math.sin(t * 9) > 0;
    disc(ctx, 0, 45, 60, 12, 'rgba(0,0,0,0.3)');
    if (active) disc(ctx, 0, 0, 74, 66, 'rgba(255,240,120,' + (0.25 + 0.12 * Math.sin(t * 8)).toFixed(2) + ')');
    if (kind === 'table') {
      box(ctx, -48, 0, 12, 46, 3, '#6b4a2c', 4); box(ctx, 36, 0, 12, 46, 3, '#6b4a2c', 4);
      box(ctx, -56, -12, 112, 24, 8, '#b98552', 5);
      box(ctx, -40, -34, 20, 22, 4, '#e8ecf4', 4); disc(ctx, 14, -16, 24, 7, '#dfe6f2', 3);
      disc(ctx, 12, -21, 10, 7, active && on ? '#ffe45a' : '#e8793a', 3);
    } else if (kind === 'console') {
      box(ctx, -52, -4, 104, 50, 8, '#8e98b3', 5);
      box(ctx, -44, -48, 88, 48, 8, '#3b4260', 5);
      box(ctx, -36, -41, 72, 34, 4, active ? '#7dffb0' : '#2aa6c9', 0);
      line(ctx, [-30, -18, -16, -30, -4, -22, 12, -34, 30, -24], 4, '#0b2b3a');
      for (let i = 0; i < 5; i++) disc(ctx, -34 + i * 17, 14, 6, 6, (i + Math.floor(t * (active ? 8 : 1))) % 2 ? '#ff5a5a' : '#ffd52e', 3);
      box(ctx, -30, 27, 60, 9, 3, '#4b5270', 0);
    } else if (kind === 'engine') {
      box(ctx, -55, -32, 92, 72, 18, '#a9593a', 5);
      for (let i = 0; i < 4; i++) box(ctx, -44 + i * 20, -38, 10, 84, 4, '#c97a52', 4);
      box(ctx, 34, -18, 22, 44, 6, '#7c8397', 5);
      disc(ctx, -10, 4, 22, 22, '#3b4058', 5);
      const a = t * (active ? 9 : 2);
      for (let i = 0; i < 3; i++) line(ctx, [-10, 4, -10 + Math.cos(a + i * 2.09) * 17, 4 + Math.sin(a + i * 2.09) * 17], 7, active ? '#ffe45a' : '#cfd6e8');
      disc(ctx, 46, -34 - Math.sin(t * 3) * 4, 10, 8, 'rgba(230,235,245,0.7)');
    } else if (kind === 'crate') {
      const b = (px, py, s, c) => {
        box(ctx, px, py, s, s, 5, c, 5);
        line(ctx, [px + 7, py + 7, px + s - 7, py + s - 7], 6, '#7a5425');
        line(ctx, [px + s - 7, py + 7, px + 7, py + s - 7], 6, '#7a5425');
      };
      b(-55, -12, 58, '#c99145'); b(4, -2, 48, '#b57f38'); b(-28, -52, 40, '#d9a558');
      if (active) disc(ctx, -8, -32, 8, 8, on ? '#7dff7d' : '#2b6b2b', 3);
    } else if (kind === 'bed') {
      box(ctx, -56, -28, 14, 72, 5, '#7c849c', 5); box(ctx, 44, -6, 12, 50, 5, '#7c849c', 5);
      box(ctx, -46, -2, 94, 30, 8, '#eef2f7', 5);
      box(ctx, -40, -18, 30, 20, 8, '#ffffff', 4);
      box(ctx, -6, -6, 52, 34, 8, '#55b8c9', 4);
      box(ctx, 8, -48, 46, 30, 6, '#22304a', 4);
      line(ctx, [12, -32, 22, -32, 27, -42, 33, -24, 38, -32, 50, -32], 3, active && on ? '#ffffff' : '#5dff8a');
    } else if (kind === 'reactor') {
      box(ctx, -50, 22, 100, 24, 8, '#6a7188', 5);
      disc(ctx, 0, -8, 40, 42, '#3b4260', 6);
      const p = 22 + Math.sin(t * (active ? 9 : 3)) * 4;
      disc(ctx, 0, -8, p + 7, p + 7, 'rgba(90,255,200,0.35)');
      disc(ctx, 0, -8, p, p, active ? '#d8ffef' : '#4fe8c0', 3);
      disc(ctx, -7, -15, 7, 7, '#ffffff');
      line(ctx, [-48, 22, -34, -30], 9, '#9aa3bd'); line(ctx, [48, 22, 34, -30], 9, '#9aa3bd');
    } else if (kind === 'screen') {
      box(ctx, -7, 14, 14, 28, 3, '#6a7188', 4); box(ctx, -30, 36, 60, 11, 4, '#6a7188', 4);
      box(ctx, -58, -48, 116, 68, 8, '#2b3048', 5);
      box(ctx, -50, -40, 100, 52, 4, active ? '#3fd0ff' : '#1d5d86', 0);
      disc(ctx, 0, -14, 20, 20, 'rgba(0,0,0,0)', 3, '#aef0ff');
      line(ctx, [0, -14, Math.cos(t * 3) * 20, -14 + Math.sin(t * 3) * 20], 3, '#aef0ff');
      disc(ctx, 30, -24, 4, 4, on ? '#ff5a5a' : '#ffd52e');
      line(ctx, [-44, -28, -30, -28], 4, '#aef0ff'); line(ctx, [-44, -16, -34, -16], 4, '#aef0ff');
    } else if (kind === 'tank') {
      for (let i = 0; i < 2; i++) {
        const px = -48 + i * 52;
        box(ctx, px, -44, 44, 88, 20, '#cfd8ea', 5);
        const h = 34 + Math.sin(t * (active ? 6 : 1.5) + i * 2) * (active ? 14 : 5);
        box(ctx, px + 8, 32 - h, 28, h, 10, i ? '#ff9b3d' : '#3db8ff', 0);
        box(ctx, px + 10, -36, 7, 56, 3, 'rgba(255,255,255,0.6)', 0);
        box(ctx, px + 12, -52, 20, 10, 3, '#7c849c', 4);
      }
      line(ctx, [-26, -52, -26, -58, 26, -58, 26, -52], 6, '#7c849c');
    } else if (kind === 'plant') {
      for (let i = 0; i < 7; i++) {
        const a = -Math.PI + 0.25 + i * 0.44;
        const lx = Math.cos(a) * 40 + Math.sin(t * 1.5 + i) * 3, ly = Math.sin(a) * 40;
        line(ctx, [0, 12, lx, ly], 6, '#1f7a3a');
        disc(ctx, lx, ly, 17, 12, i % 2 ? '#45c95c' : '#2fa84a', 4);
      }
      poly(ctx, [-34, 10, 34, 10, 24, 48, -24, 48], '#d2693c', 5);
      box(ctx, -39, 4, 78, 13, 5, '#e88455', 4);
      if (active) { disc(ctx, -20, -30, 6, 6, on ? '#fff27a' : '#ff7ac8', 2); disc(ctx, 22, -18, 6, 6, on ? '#ff7ac8' : '#fff27a', 2); }
    } else {
      box(ctx, -52, -46, 104, 90, 10, '#6b7390', 5);
      box(ctx, -43, -37, 86, 72, 5, '#232840', 3);
      const cs = ['#ff4d4d', '#ffd52e', '#3db8ff', '#4be07a'];
      for (let i = 0; i < 4; i++) {
        const sy = -26 + i * 17, ey = -26 + ((i + 2) % 4) * 17;
        ctx.beginPath(); ctx.moveTo(-36, sy); ctx.bezierCurveTo(-4, sy, 4, ey, 36, ey);
        ctx.lineWidth = 6; ctx.strokeStyle = cs[i]; ctx.stroke();
        disc(ctx, -36, sy, 6, 6, cs[i], 3); disc(ctx, 36, ey, 6, 6, cs[i], 3);
      }
      if (active) disc(ctx, Math.sin(t * 17) * 16, Math.cos(t * 13) * 14, 8, 8, on ? '#ffffff' : '#ffe45a');
    }
  },
  crew(ctx, o) {
    const f = o.facing === -1 ? -1 : 1, ph = o.phase || 0;
    disc(ctx, 0, 31, 42, 11, 'rgba(0,0,0,0.38)');
    ctx.save();
    ctx.scale(f, 1);
    if (o.state === 'kill') { ctx.translate(16, 0); ctx.rotate(0.2); }
    figure(ctx, o.colour, { walk: o.state === 'walk', phase: ph, evil: o.state === 'kill', arms: o.state === 'task' ? 'task' : o.state === 'kill' ? 'kill' : '' });
    if (o.state === 'task') {
      for (let i = 0; i < 6; i++) {
        const a = i * 1.05 + ph * 7, r = 10 + ((ph * 40 + i * 7) % 18);
        line(ctx, [56 + Math.cos(a) * r * 0.5, -5 + Math.sin(a) * r * 0.5, 56 + Math.cos(a) * r, -5 + Math.sin(a) * r], 4, i % 2 ? '#fff27a' : '#ffffff');
      }
    }
    ctx.restore();
    if (o.state === 'task') {
      const p = Math.max(0, Math.min(1, o.progress || 0));
      box(ctx, -48, -130, 96, 20, 9, '#1b1e30', 5);
      if (p > 0) box(ctx, -44, -126, 88 * p, 12, 6, '#4be07a', 0);
    }
    nameTag(ctx, o.name, o.colour, o.zoom, 38);
  },
  body(ctx, o) {
    const c = col(o.colour);
    disc(ctx, 0, 10, 82, 34, '#5a0f36');
    disc(ctx, -44, 28, 30, 15, '#5a0f36'); disc(ctx, 56, -4, 24, 14, '#5a0f36');
    disc(ctx, 8, 12, 55, 20, '#7d1745');
    disc(ctx, 92, 26, 8, 5, '#5a0f36'); disc(ctx, -90, -6, 6, 4, '#5a0f36');
    box(ctx, -12, -28, 58, 44, 18, c[0], 6);
    box(ctx, 40, -26, 32, 17, 7, c[1], 5); box(ctx, 42, 0, 34, 17, 7, c[1], 5);
    line(ctx, [8, 8, 22, 34], 16, INK); line(ctx, [8, 8, 22, 34], 8, c[0]);
    disc(ctx, 23, 35, 8, 8, '#e8ecf4', 4);
    disc(ctx, -42, -10, 35, 33, c[0], 6);
    box(ctx, -65, -26, 48, 33, 15, '#cfe4f2', 5);
    line(ctx, [-59, -18, -49, -8], 5, INK); line(ctx, [-49, -18, -59, -8], 5, INK);
    line(ctx, [-35, -18, -25, -8], 5, INK); line(ctx, [-25, -18, -35, -8], 5, INK);
    line(ctx, [-44, -42, -36, -28, -46, -20, -38, -6, -45, 6], 4, INK);
    line(ctx, [-36, -28, -22, -32], 3, INK);
    poly(ctx, [-86, 14, -72, 10, -76, 24], '#cfe4f2', 3);
    nameTag(ctx, o.name, o.colour, o.zoom, 46);
  },
  darkness(ctx, holes, strength, t) {
    const max = 0.88 * Math.max(0, Math.min(1, strength));
    if (max <= 0) return;
    const hs = holes || [], S = 12;
    for (let y = 0; y < 1920; y += S) {
      let start = 0, last = -1;
      for (let x = 0; x <= 1080; x += S) {
        let q = -2;
        if (x < 1080) {
          let k = 1;
          for (let i = 0; i < hs.length; i++) {
            const h = hs[i], dx = x + 6 - h.x, dy = y + 6 - h.y, d2 = dx * dx + dy * dy;
            if (d2 < h.r * h.r) {
              let u = (Math.sqrt(d2) / h.r - 0.45) / 0.55;
              u = Math.max(0, Math.min(1, u));
              k = Math.min(k, u * u * (3 - 2 * u));
            }
          }
          q = Math.round(k * 40);
        }
        if (q !== last) {
          if (last > 0) { ctx.fillStyle = 'rgba(2,3,12,' + (max * last / 40).toFixed(3) + ')'; ctx.fillRect(start, y, x - start, S); }
          start = x; last = q;
        }
      }
    }
  },
  killFlash(ctx, x, y, p, zoom) {
    p = Math.max(0, Math.min(1, p));
    const a = 1 - p, s = (0.7 + (zoom || 1) * 0.6) * (0.6 + p * 0.8);
    const g = ctx.createRadialGradient(540, 960, 500, 540, 960, 1150);
    g.addColorStop(0, 'rgba(255,0,30,0)'); g.addColorStop(1, 'rgba(255,0,30,' + (0.75 * a).toFixed(3) + ')');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
    ctx.globalAlpha *= a;
    ctx.translate(x, y); ctx.scale(s, s);
    const pts = [];
    for (let i = 0; i < 24; i++) {
      const an = i / 24 * TAU, r = i % 2 ? 60 : 130 + 45 * Math.sin(i * 5);
      pts.push(Math.cos(an) * r, Math.sin(an) * r);
    }
    poly(ctx, pts, 'rgba(235,20,40,0.55)', 0);
    line(ctx, [-140, -110, 140, 110], 28, '#ff1f35'); line(ctx, [-140, -110, 140, 110], 9, '#ffffff');
    line(ctx, [130, -120, -130, 120], 22, '#ff1f35'); line(ctx, [130, -120, -130, 120], 7, '#ffffff');
  },
  taskBar(ctx, fraction) {
    const f = Math.max(0, Math.min(1, fraction || 0));
    box(ctx, 40, 90, 1000, 80, 22, '#1b1e30', 7, '#c3cbe0');
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.font = '900 40px "Arial Black", sans-serif';
    ctx.fillStyle = '#ffffff'; ctx.fillText('TASKS', 68, 132);
    box(ctx, 250, 108, 766, 44, 10, '#353a55', 0);
    if (f > 0) {
      box(ctx, 250, 108, 766 * f, 44, 10, '#3fd468', 0);
      box(ctx, 254, 112, Math.max(0, 766 * f - 8), 11, 5, 'rgba(255,255,255,0.35)', 0);
    }
    for (let i = 1; i < 8; i++) line(ctx, [250 + i * 95.75, 110, 250 + i * 95.75, 150], 5, '#1b1e30');
  },
  alert(ctx, text, p) {
    p = Math.max(0, Math.min(1, p));
    const k = Math.min(1, p * 4);
    ctx.translate((1 - k) * -1080, 0);
    const pulse = 0.5 + 0.5 * Math.sin(p * 30);
    ctx.fillStyle = 'rgb(' + Math.round(180 + 60 * pulse) + ',20,35)';
    ctx.fillRect(0, 610, 1080, 210);
    for (let x = -40; x < 1100; x += 80) {
      poly(ctx, [x, 610, x + 40, 610, x + 20, 640, x - 20, 640], '#ffd52e', 0);
      poly(ctx, [x, 790, x + 40, 790, x + 20, 820, x - 20, 820], '#ffd52e', 0);
    }
    words(ctx, String(text || ''), 540, 716, 96, 980, '#ffffff', 16);
  },
  voteTable(ctx, o) {
    const p = Math.max(0, Math.min(1, o.p === undefined ? 1 : o.p)), t = o.t || 0;
    ctx.translate(0, Math.pow(1 - p, 3) * 1700);
    box(ctx, 40, 260, 1000, 1180, 40, '#d5dcec', 12);
    box(ctx, 58, 278, 964, 122, 26, '#2a3150', 0);
    words(ctx, String(o.title || 'WHO IS IT?'), 540, 340, 68, 900, '#ffffff', 8);
    const rows = o.rows || [];
    for (let i = 0; i < rows.length; i++) {
      const r = rows[i], y = 416 + i * 126;
      const lead = r.leading && !r.dead;
      box(ctx, 62, y, 956, 114, 22, r.dead ? '#9298a8' : lead ? '#ffe45a' : '#ffffff', lead ? 9 : 5, lead ? '#e8323c' : INK);
      head(ctx, 122, y + 58, 40, r.colour, r.dead);
      ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
      fit(ctx, r.name || '', 50, 310);
      ctx.fillStyle = r.dead ? '#4a4e5a' : INK; ctx.fillText(r.name || '', 182, y + 59);
      if (r.dead) {
        line(ctx, [92, y + 28, 152, y + 88], 14, '#d8202e'); line(ctx, [152, y + 28, 92, y + 88], 14, '#d8202e');
        continue;
      }
      if (r.voted) {
        disc(ctx, 522, y + 57, 26, 26, '#2fb656', 5);
        line(ctx, [509, y + 57, 519, y + 68, 537, y + 46], 8, '#ffffff');
      }
      const v = r.voters || [];
      for (let j = 0; j < v.length; j++) head(ctx, 582 + j * 52, y + 58, 23, v[j]);
      const s = lead ? 1 + 0.06 * Math.sin(t * 8) : 1;
      words(ctx, String(r.votes || 0), 970, y + 60, 68 * s, 80, lead ? '#d8202e' : '#2a3150', 0);
    }
  },
  eject(ctx, o) {
    const p = Math.max(0, Math.min(1, o.p || 0)), t = o.t || 0;
    ctx.fillStyle = '#04050f'; ctx.fillRect(0, 0, 1080, 1920);
    stars(ctx, t, 170, 60);
    ctx.save();
    ctx.translate(130 + p * 820, 700 + Math.sin(p * 5) * 60);
    ctx.rotate(p * 7);
    ctx.scale(2.6, 2.6);
    ctx.translate(0, 30);
    figure(ctx, o.colour, { phase: t });
    ctx.restore();
    const text = String(o.line || ((o.name || '') + ' was not the impostor'));
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    fit(ctx, text, 66, 980);
    const w = ctx.measureText(text).width;
    ctx.fillStyle = '#ffffff';
    ctx.fillText(text.slice(0, Math.floor(text.length * Math.min(1, p * 1.8))), 540 - w / 2, 1200);
  },
  caption(ctx, text, p, t) {
    text = String(text || '');
    p = Math.max(0, Math.min(1, p));
    const s = 0.7 + 0.3 * p + Math.sin(p * Math.PI) * 0.08;
    ctx.translate(540, 1600); ctx.scale(s, s);
    ctx.globalAlpha *= Math.min(1, p * 2);
    fit(ctx, text, 80, 960);
    const w = Math.min(1040, ctx.measureText(text).width + 70);
    box(ctx, -w / 2, -68, w, 136, 34, 'rgba(12,13,26,0.88)', 5, 'rgba(255,255,255,0.35)');
    words(ctx, text, 0, 3, 80, 960, '#ffffff', 14);
  },
  ending(ctx, o) {
    const p = Math.max(0, Math.min(1, o.p === undefined ? 1 : o.p)), t = o.t || 0;
    ctx.globalAlpha *= p;
    const g = ctx.createRadialGradient(540, 850, 80, 540, 900, 1200);
    g.addColorStop(0, '#6d0d1a'); g.addColorStop(0.55, '#2a050c'); g.addColorStop(1, '#090103');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
    for (let i = 0; i < 16; i++) {
      const a = i / 16 * TAU + t * 0.12;
      poly(ctx, [540, 870, 540 + Math.cos(a) * 1300, 870 + Math.sin(a) * 1300, 540 + Math.cos(a + 0.14) * 1300, 870 + Math.sin(a + 0.14) * 1300], 'rgba(255,50,60,0.07)', 0);
    }
    const title = String(o.title || 'IMPOSTOR WINS');
    const parts = title.split(' ');
    if (title.length > 10 && parts.length > 1) {
      const m = Math.ceil(parts.length / 2);
      words(ctx, parts.slice(0, m).join(' '), 540, 250, 130, 1000, '#ff3b47', 18);
      words(ctx, parts.slice(m).join(' '), 540, 400, 130, 1000, '#ff3b47', 18);
    } else words(ctx, title, 540, 320, 130, 1000, '#ff3b47', 18);
    disc(ctx, 540, 1125, 240, 46, 'rgba(0,0,0,0.55)');
    ctx.save();
    ctx.translate(540, 1010);
    ctx.scale(3.7, 3.7);
    figure(ctx, o.colour || 'red', { phase: t, evil: true, arms: 'kill' });
    ctx.restore();
    words(ctx, String(o.name || ''), 540, 1235, 90, 900, col(o.colour || 'red')[0], 14);
    words(ctx, String(o.line || ''), 540, 1370, 58, 980, '#ffffff', 10);
  }
};
module.exports = LOOK;