KINDS["shopping"] = (function(){
  const names = ["blank", "listed", "ticked", "ready"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = k => k * k * (3 - 2 * k);
  const font = z => "bold " + z + "px Arial";
  function wrap(c, text, width) {
    const out = []; let line = "";
    for (const word of String(text).split(/\s+/).filter(Boolean)) {
      const t = line ? line + " " + word : word;
      if (line && c.measureText(t).width > width) { out.push(line); line = word; } else line = t;
    }
    if (line) out.push(line);
    return out;
  }
  const fits = (c, lines, width) => lines.every(l => c.measureText(l).width <= width);
  function geo(p) {
    const s = clamp(p.s, 0, 3), k = ease(clamp(s - 2, 0, 1));
    const n = (p.items || []).length;
    const top = p.y - p.h / 2 + 10, big = p.h - 20, jarArea = p.h * 0.18, small = big - jarArea;
    const W = lerp(p.w * 0.96, p.w * 0.93, k), H = lerp(big, small, k);
    const jw = Math.min(100, p.w * 0.92 / Math.max(1, n) * 0.82), jh = Math.min(jarArea * 0.78, jw * 1.45);
    return { s, k, n, top, W, H, small, left: p.x - W / 2, minW: p.w * 0.93, jw, jh, jarTop: top + small + (jarArea - jh) / 2 };
  }
  function layout(c, p, g) {
    const items = p.items || [], inner = g.minW - 60;
    let tz = 72, title;
    for (;; tz -= 4) {
      c.font = font(tz); title = wrap(c, p.title || "", inner);
      if (tz <= 40 || (title.length <= 2 && fits(c, title, inner))) break;
    }
    const head = 40 + title.length * tz * 1.1 + 30;
    const room = g.small - head - 20;
    let best = null;
    for (const mode of [0, 1, 2]) {
      for (let z = 56; z >= 40; z -= 2) {
        c.font = font(z);
        const cols = mode === 1 ? 2 : 1, per = Math.ceil(items.length / cols), cw = inner / cols, tw = cw - 78;
        let ok = true;
        const rows = items.map((it, i) => {
          let a, b = [];
          if (mode === 0) {
            a = wrap(c, it[0], tw * 0.6); b = wrap(c, it[1], tw * 0.36);
            ok = ok && fits(c, a, tw * 0.6) && fits(c, b, tw * 0.36);
          } else {
            if (mode === 1) { a = wrap(c, it[0], tw); b = wrap(c, it[1], tw); }
            else a = wrap(c, it[0] + ", " + it[1], tw);
            ok = ok && fits(c, a, tw) && fits(c, b, tw);
          }
          return { a, b, col: Math.floor(i / per), row: i % per, lines: mode === 1 ? a.length + b.length : Math.max(a.length, b.length) };
        });
        const heights = [];
        rows.forEach(r => { heights[r.row] = Math.max(heights[r.row] || 0, r.lines * z * 1.08); });
        const total = heights.reduce((s, h) => s + h + 6, 0);
        best = { mode, z, cw, tw, rows, heights, total, title, tz, head };
        if (ok && total <= room) return best;
      }
    }
    return best;
  }
  const jarX = (p, g, i) => {
    const step = p.w * 0.92 / Math.max(1, g.n), end = p.x - p.w * 0.46 + step * (i + 0.5);
    const k = ease(clamp((g.s - 2) * 1.6 - 0.6 * i / Math.max(1, g.n - 1), 0, 1));
    return { x: lerp(p.x + p.w / 2 - g.jw / 2 - 4, end, k), a: clamp(k * 3, 0, 1) };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, L = layout(c, p, g);
      c.save();
      c.fillStyle = col.paper; c.beginPath(); c.roundRect(g.left, g.top, g.W, g.H, 28); c.fill();
      c.textBaseline = "top"; c.textAlign = "center"; c.fillStyle = col.ink; c.font = font(L.tz);
      L.title.forEach((t, i) => c.fillText(t, p.x, g.top + 40 + i * L.tz * 1.1));
      c.fillRect(g.left + 40, g.top + L.head - 18, g.W - 80, 5);
      const spare = Math.max(0, g.H - L.head - 20 - L.total);
      const gap = Math.min(70, spare / Math.max(1, L.heights.length));
      const ys = []; let y = g.top + L.head;
      L.heights.forEach((h, i) => { ys[i] = y + gap / 2; y += h + 6 + gap; });
      const x0 = p.x - (g.minW - 60) / 2, n = Math.max(1, L.rows.length);
      c.font = font(L.z);
      L.rows.forEach((r, i) => {
        const show = ease(clamp(g.s * n - i, 0, 1));
        if (show <= 0) return;
        const x = x0 + r.col * L.cw + (1 - show) * 20, ty = ys[r.row], lh = L.z * 1.08;
        c.save(); c.globalAlpha *= show;
        c.fillStyle = col.ink; c.strokeStyle = col.ink; c.lineWidth = 4;
        c.strokeRect(x + 4, ty + 4, 38, 38);
        c.textAlign = "left";
        r.a.forEach((t, j) => c.fillText(t, x + 62, ty + j * lh));
        if (L.mode === 0) {
          c.textAlign = "right";
          r.b.forEach((t, j) => c.fillText(t, x + L.cw - 4, ty + j * lh));
        } else r.b.forEach((t, j) => c.fillText(t, x + 62, ty + (r.a.length + j) * lh));
        const tick = clamp((g.s - 1) * n - i, 0, 1);
        if (tick > 0) {
          const a = clamp(tick * 2, 0, 1), b = clamp(tick * 2 - 1, 0, 1);
          c.strokeStyle = col.accent; c.lineWidth = 9; c.lineCap = "round"; c.lineJoin = "round";
          c.beginPath(); c.moveTo(x + 10, ty + 22); c.lineTo(x + 10 + 11 * a, ty + 22 + 14 * a);
          if (b > 0) c.lineTo(x + 21 + 27 * b, ty + 36 - 40 * b);
          c.stroke();
        }
        c.restore();
      });
      if (g.s > 2) {
        const fills = [col.accent, col.second, col.third];
        for (let i = 0; i < g.n; i++) {
          const j = jarX(p, g, i);
          if (j.a <= 0) continue;
          const x = j.x - g.jw / 2, t = g.jarTop + Math.sin(p.t * 2 + i) * 2;
          c.save(); c.globalAlpha *= j.a;
          c.fillStyle = col.paper; c.beginPath(); c.roundRect(x, t + g.jh * 0.18, g.jw, g.jh * 0.82, g.jw * 0.2); c.fill();
          c.fillStyle = fills[i % 3]; c.beginPath(); c.roundRect(x + g.jw * 0.1, t + g.jh * 0.45, g.jw * 0.8, g.jh * 0.48, g.jw * 0.14); c.fill();
          c.fillRect(x + g.jw * 0.12, t, g.jw * 0.76, g.jh * 0.15);
          c.restore();
        }
      }
      c.restore();
    },
    box(p) {
      const g = geo(p); let x0 = g.left, x1 = g.left + g.W, y1 = g.top + g.H;
      for (let i = 0; i < g.n && g.s > 2; i++) {
        const j = jarX(p, g, i);
        if (j.a > 0) { x0 = Math.min(x0, j.x - g.jw / 2); x1 = Math.max(x1, j.x + g.jw / 2); y1 = Math.max(y1, g.jarTop + g.jh); }
      }
      return [x0, g.top, x1, y1];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { top: [p.x, g.top], bottom: [p.x, g.top + g.H] } }; }
  };
})();

KINDS["bowl"] = (function(){
  const names = ["empty", "mashed", "wet", "batter", "pouring"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = k => k * k * (3 - 2 * k);
  const track = (s, v) => { const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return lerp(v[i], v[j], s - i); };
  const mix = (a, b, k) => "rgb(" + a.map((v, i) => Math.round(lerp(v, b[i], k))).join(",") + ")";
  function below(pts, y) {
    const out = [];
    pts.forEach((a, i) => {
      const b = pts[(i + 1) % pts.length];
      if (a[1] >= y) out.push(a);
      if ((a[1] >= y) !== (b[1] >= y)) out.push([a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y]);
    });
    return out;
  }
  const area = q => Math.abs(q.reduce((s, a, i) => { const b = q[(i + 1) % q.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0)) / 2;
  function label(p) {
    const words = String(p.label || "").split(/\s+/).filter(Boolean), width = p.w * 0.94;
    let z = 64, lines;
    for (;; z -= 4) {
      lines = []; let line = "";
      for (const w of words) {
        const t = line ? line + " " + w : w;
        if (line && t.length * z * 0.6 > width) { lines.push(line); line = w; } else line = t;
      }
      if (line) lines.push(line);
      if (z <= 40 || (lines.length * z * 1.1 <= p.h * 0.12 && lines.every(l => l.length * z * 0.6 <= width))) break;
    }
    return { z, lines, top: p.y + p.h * 0.5 - Math.max(p.h * 0.12, lines.length * z * 1.1) };
  }
  function geo(p) {
    const s = clamp(p.s, 0, 4), pour = ease(clamp(s - 3, 0, 1));
    const R = Math.min(p.w * 0.32, p.h * 0.27), D = R * 0.9, ang = pour * 1.0;
    const cx = p.x - R * 0.25 * pour, cy = p.y - p.h * 0.055 - R * 0.15 * pour;
    const rot = (x, y) => [cx + x * Math.cos(ang) - y * Math.sin(ang), cy + x * Math.sin(ang) + y * Math.cos(ang)];
    const pts = [];
    for (let i = 0; i <= 40; i++) { const a = Math.PI * i / 40; pts.push(rot(R * Math.cos(a), D * Math.pow(Math.max(0, Math.sin(a)), 0.8))); }
    const fill = track(s, [0, 0.22, 0.52, 0.84, 0.36]);
    const ys = pts.map(q => q[1]);
    let lo = Math.min(...ys), hi = Math.max(...ys);
    const full = area(pts);
    for (let i = 0; i < 24; i++) { const m = (lo + hi) / 2; if (area(below(pts, m)) > full * fill) lo = m; else hi = m; }
    const lip = pts[0];
    const level = lerp(lo, lip[1] - 4, pour);
    const floor = p.y + p.h * 0.33;
    const flow = ease(clamp((s - 3.4) / 0.6, 0, 1));
    const tools = [];
    const add = (kind, a) => {
      if (a <= 0) return;
      const stir = Math.sin(p.t * 3) * R * 0.07 * a, lift = (1 - a) * R * 0.25;
      tools.push({ kind, a, tip: [cx + R * 0.05 + stir, Math.min(level + R * 0.12, cy + D - R * 0.14) - lift], end: [cx + R * 0.66 + stir * 0.4, cy - R * 0.55 - lift] });
    };
    add("fork", s <= 1 ? clamp(s, 0, 1) : clamp(2 - s, 0, 1));
    add("spoon", s <= 3 ? clamp(s - 2, 0, 1) : clamp(1 - (s - 3) * 2, 0, 1));
    return { s, R, D, cx, cy, pts, level, fill, lip, floor, flow, tools, rot };
  }
  const path = (c, q) => { c.beginPath(); q.forEach((a, i) => i ? c.lineTo(a[0], a[1]) : c.moveTo(a[0], a[1])); };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, R = g.R, s = g.s;
      const yellow = [244, 200, 60], wet = [247, 178, 70], batter = [232, 190, 120];
      const food = s <= 1 ? mix(yellow, yellow, 0) : s <= 2 ? mix(yellow, wet, s - 1) : mix(wet, batter, clamp(s - 2, 0, 1));
      c.save();
      c.fillStyle = "rgba(255,255,255,0.12)"; path(c, g.pts); c.closePath(); c.fill();
      if (g.fill > 0.001) {
        c.save(); path(c, g.pts); c.closePath(); c.clip();
        c.fillStyle = food; c.fillRect(g.cx - R * 2, g.level, R * 4, R * 3);
        const lumps = s <= 1 ? clamp(s, 0, 1) : clamp(1 - (s - 1) * 0.6, 0, 1) * clamp(3 - s, 0, 1);
        if (lumps > 0) for (let i = 0; i < 11; i++) {
          c.beginPath(); c.arc(g.cx - R + i * R * 0.2, g.level + 6, R * (0.07 + 0.035 * ((i * 7) % 3)) * lumps, 0, 7); c.fill();
        }
        const eggs = clamp(1 - Math.abs(s - 2), 0, 1);
        if (eggs > 0) [-0.42, 0.34].forEach((dx, i) => {
          const x = g.cx + dx * R, y = g.level + R * 0.16 + Math.sin(p.t * 2 + i * 2) * 4 - (1 - eggs) * R * 0.2;
          c.save(); c.globalAlpha *= eggs;
          c.fillStyle = "#fff6dc"; c.beginPath(); c.ellipse(x, y, R * 0.2, R * 0.12, 0, 0, 7); c.fill();
          c.fillStyle = "#f59a1b"; c.beginPath(); c.arc(x, y, R * 0.08, 0, 7); c.fill();
          c.restore();
        });
        c.strokeStyle = "rgba(255,255,255,0.55)"; c.lineWidth = 8;
        c.beginPath(); c.moveTo(g.cx - R * 1.5, g.level + 18); c.lineTo(g.cx + R * 1.5, g.level + 18);
        c.save(); c.globalAlpha *= clamp(s - 1, 0, 1); c.stroke(); c.restore();
        c.restore();
      }
      g.tools.forEach(t => {
        const dx = t.end[0] - t.tip[0], dy = t.end[1] - t.tip[1];
        c.save(); c.globalAlpha *= t.a;
        c.translate(t.tip[0], t.tip[1]); c.rotate(Math.atan2(dy, dx));
        const len = Math.hypot(dx, dy);
        c.lineCap = "round"; c.lineJoin = "round";
        for (const [color, w] of [[col.ink, 30], [col.paper, 18]]) {
          c.strokeStyle = color; c.lineWidth = w;
          c.beginPath(); c.moveTo(R * 0.2, 0); c.lineTo(len, 0); c.stroke();
          if (t.kind === "fork") {
            c.lineWidth = w * 0.7;
            for (const y of [-R * 0.09, 0, R * 0.09]) { c.beginPath(); c.moveTo(R * 0.2, 0); c.lineTo(R * 0.12, y); c.lineTo(0, y); c.stroke(); }
          }
        }
        if (t.kind === "spoon") {
          c.fillStyle = col.paper; c.strokeStyle = col.ink; c.lineWidth = 6;
          c.beginPath(); c.ellipse(R * 0.11, 0, R * 0.15, R * 0.1, 0, 0, 7); c.fill(); c.stroke();
        }
        c.restore();
      });
      c.lineCap = "round"; c.lineJoin = "round";
      c.strokeStyle = col.accent; c.lineWidth = 26; path(c, g.pts); c.stroke();
      if (g.flow > 0) {
        const x = g.lip[0], y = g.lip[1], ex = x + R * 0.24, ey = lerp(y, g.floor, g.flow);
        const wob = Math.sin(p.t * 6) * 5;
        c.strokeStyle = food; c.lineWidth = 36 * clamp(g.flow * 4, 0, 1);
        c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(ex + wob, y + 10, ex, ey); c.stroke();
        const pool = clamp((g.flow - 0.7) / 0.3, 0, 1);
        if (pool > 0) { c.fillStyle = food; c.beginPath(); c.ellipse(ex, g.floor, R * 0.34 * pool, 26 * pool, 0, 0, 7); c.fill(); }
      }
      const L = label(p);
      c.fillStyle = col.paper; c.textAlign = "center"; c.textBaseline = "top";
      L.lines.forEach((t, i) => {
        let z = L.z; c.font = "bold " + z + "px Arial";
        const w = c.measureText(t).width;
        if (w > p.w * 0.96) c.font = "bold " + Math.max(40, Math.floor(z * p.w * 0.96 / w)) + "px Arial";
        c.fillText(t, p.x, L.top + i * L.z * 1.1);
      });
      c.restore();
    },
    box(p) {
      const g = geo(p), L = label(p);
      const q = [];
      g.pts.forEach(a => q.push([a[0] - 13, a[1] - 13], [a[0] + 13, a[1] + 13]));
      g.tools.forEach(t => q.push([t.end[0] + 15, t.end[1] - 15]));
      if (g.flow > 0) {
        const ex = g.lip[0] + g.R * 0.24, pool = clamp((g.flow - 0.7) / 0.3, 0, 1);
        const y = lerp(g.lip[1], g.floor, g.flow);
        q.push([ex + 18, y], [ex + g.R * 0.34 * pool, g.floor * pool + y * (1 - pool) + 26 * pool], [ex - g.R * 0.34 * pool, y]);
      }
      L.lines.forEach((t, i) => {
        const half = Math.min(p.w * 0.48, t.length * L.z * 0.28);
        q.push([p.x - half, L.top + i * L.z * 1.1], [p.x + half, L.top + i * L.z * 1.1 + L.z]);
      });
      const xs = q.map(a => a[0]), ys = q.map(a => a[1]);
      return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { rim: [g.cx, g.cy], lip: [g.lip[0], g.lip[1]], bottom: g.rot(0, g.D) } }; }
  };
})();

KINDS["oven"] = (function(){
  const names = ["open", "loaded", "baking", "done"];
  const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const ease = u => u * u * (3 - 2 * u);
  const geo = p => {
    const s = cl(p.s, 0, 3), k = Math.min(p.w / 960, p.h / 1100);
    const open = 1 - ease(cl((s - 0.45) / 0.55)), a = open * Math.acos(-0.5);
    const yh = 240, H = 450, ct = Math.cos(a), spread = 1 + 0.12 * Math.sin(a);
    return { s, k, yh, H, ct, spread, top: yh - H * ct, done: ease(cl(s - 2)) };
  };
  const rr = (c, x, y, w, h, r, fill) => { c.fillStyle = fill; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); };
  const fit = (c, text, x, y, size, maxW, min) => {
    c.font = "bold " + size + "px Arial";
    const w = c.measureText(text).width;
    if (w > maxW) c.font = "bold " + Math.max(min, Math.floor(size * maxW / w)) + "px Arial";
    c.fillText(text, x, y);
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = g.s, t = p.t || 0;
      c.save(); c.translate(p.x, p.y); c.scale(g.k, g.k);
      rr(c, -330, 290, 70, 30, 8, col.paper); rr(c, 260, 290, 70, 30, 8, col.paper);
      rr(c, -400, -420, 800, 720, 40, col.paper);
      rr(c, -355, -385, 330, 135, 18, col.ink); rr(c, 25, -385, 330, 135, 18, col.ink);
      const total = Math.max(0, Number(p.minutes) || 0);
      const left = s <= 1 ? total : s <= 2 ? total * (1 - 0.4 * (s - 1)) : total * 0.6 * (3 - s);
      const sec = Math.ceil(left * 60 - 1e-6);
      const clock = Math.floor(sec / 60) + ":" + String(sec % 60).padStart(2, "0");
      c.fillStyle = col.paper; c.textAlign = "center"; c.textBaseline = "middle";
      fit(c, String(p.degrees) + "°" + String(p.unit || ""), -190, -315, 80, 295, 40 / g.k);
      fit(c, clock, 190, -315, 80, 295, 40 / g.k);
      // cavity
      rr(c, -350, -215, 700, 450, 20, col.ink);
      const heat = ease(cl(s - 1)) * (1 - 0.75 * g.done);
      c.save(); c.globalAlpha *= heat * (0.82 + 0.18 * Math.sin(t * 4));
      const gr = c.createRadialGradient(0, 120, 30, 0, 80, 390);
      gr.addColorStop(0, "#ffd06a"); gr.addColorStop(0.5, "#ff7a1f"); gr.addColorStop(1, "rgba(200,50,0,0.25)");
      rr(c, -350, -215, 700, 450, 20, gr);
      c.strokeStyle = "#ffb347"; c.lineWidth = 12; c.beginPath(); c.moveTo(-300, 200); c.lineTo(300, 200); c.stroke();
      c.restore();
      c.strokeStyle = col.paper; c.lineWidth = 8; c.beginPath(); c.moveTo(-350, 150); c.lineTo(350, 150); c.stroke();
      // tin
      const u = ease(cl(s / 0.55));
      if (u > 0) {
        c.save(); c.globalAlpha *= cl(s * 5);
        c.translate(0, 148 + (1 - u) * 170); const z = 1 + (1 - u) * 0.25; c.scale(z, z);
        const rise = ease(cl(s - 1));
        c.fillStyle = rise > 0.5 ? "#d99a45" : "#f0dca6";
        c.beginPath(); c.ellipse(0, -100, 160, 14 + 66 * rise, 0, Math.PI, 2 * Math.PI); c.fill();
        c.fillStyle = "#9aa3ad"; c.beginPath(); c.moveTo(-180, -102); c.lineTo(180, -102); c.lineTo(155, 0); c.lineTo(-155, 0); c.closePath(); c.fill();
        rr(c, -192, -112, 384, 20, 8, "#c4ccd4");
        c.restore();
      }
      // door
      const P = (x, v) => [x * (1 + (g.spread - 1) * v), g.yh - v * g.H * g.ct];
      const quad = (x, v0, v1) => { [P(-x, v0), P(x, v0), P(x, v1), P(-x, v1)].forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.closePath(); };
      c.fillStyle = col.paper; c.beginPath(); quad(360, 0, 1); quad(270, 0.14, 0.78); c.fill("evenodd");
      c.strokeStyle = col.ink; c.lineWidth = 7; c.lineJoin = "round";
      c.beginPath(); quad(360, 0, 1); c.stroke(); c.beginPath(); quad(270, 0.14, 0.78); c.stroke();
      c.save(); c.globalAlpha *= 0.14; c.fillStyle = "#ffffff"; c.beginPath(); quad(270, 0.14, 0.78); c.fill(); c.restore();
      const hy = P(0, 0.9)[1];
      rr(c, -230, hy - 14, 460, 28, 14, col.accent);
      // steam and bell
      const d = g.done;
      if (d > 0) {
        c.save(); c.globalAlpha *= d; c.strokeStyle = col.paper; c.lineWidth = 10; c.lineCap = "round";
        [-220, -110, 0].forEach((x, i) => {
          c.beginPath();
          for (let j = 0; j <= 12; j++) { const f = j / 12, xx = x + Math.sin(f * 7 + t * 3 + i * 2) * 18 * f, yy = -425 - f * 90 * d; j ? c.lineTo(xx, yy) : c.moveTo(xx, yy); }
          c.stroke();
        });
        c.restore();
        c.save(); c.translate(250, -420 - 48 * d); c.scale(d, d); c.rotate(Math.sin(t * 16) * 0.22);
        c.fillStyle = col.accent; c.beginPath(); c.moveTo(-48, 28); c.quadraticCurveTo(-32, 18, -32, -8); c.bezierCurveTo(-32, -52, 32, -52, 32, -8); c.quadraticCurveTo(32, 18, 48, 28); c.closePath(); c.fill();
        c.beginPath(); c.arc(0, 36, 11, 0, 7); c.fill();
        c.strokeStyle = col.accent; c.lineWidth = 8; c.lineCap = "round";
        c.beginPath(); c.arc(0, -5, 66, -0.45, 0.45); c.stroke(); c.beginPath(); c.arc(0, -5, 66, Math.PI - 0.45, Math.PI + 0.45); c.stroke();
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), hy = g.yh - 0.9 * g.H * g.ct;
      const x = Math.max(400, 360 * g.spread + 4);
      const y0 = g.done > 0 ? Math.min(-420, -420 - 98 * g.done) : -420;
      const y1 = Math.max(320, g.top + 4, hy + 14);
      return [p.x - x * g.k, p.y + y0 * g.k, p.x + x * g.k, p.y + y1 * g.k];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { top: [p.x, p.y - 420 * g.k], window: [p.x, p.y + 30 * g.k], timer: [p.x + 190 * g.k, p.y - 315 * g.k] } }; }
  };
})();

KINDS["loaf"] = (function(){
  const names = ["raw", "risen", "cooling", "sliced"];
  const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const ease = u => u * u * (3 - 2 * u);
  const mix = (a, b, u) => a + (b - a) * u;
  const hex = (a, b, u) => "rgb(" + [0, 1, 2].map(i => Math.round(mix(parseInt(a.substr(1 + i * 2, 2), 16), parseInt(b.substr(1 + i * 2, 2), 16), u))).join(",") + ")";
  const geo = p => {
    const s = cl(p.s, 0, 3), k = Math.min(p.w / 960, p.h / 1100);
    const rise = ease(cl(s)), out = ease(cl(s - 1)), cut = ease(cl(s - 2));
    const bottom = mix(215, 228, out) - Math.sin(Math.PI * out) * 240;
    const dome = mix(16, 170, rise), cx = mix(0, -160, cut), half = mix(255, 220, cut);
    return { s, k, rise, out, cut, bottom, dome, cx, half, top: bottom - 195 - dome };
  };
  const label = (c, p, k) => {
    const words = String(p.label || "").split(/\s+/).filter(Boolean), min = 40 / k;
    let size = Math.max(72, min), lines, wide;
    for (;;) {
      c.font = "bold " + size + "px Arial"; lines = [];
      words.forEach(w => { const n = lines.length, t = n ? lines[n - 1] + " " + w : w; if (n && c.measureText(t).width <= 900) lines[n - 1] = t; else lines.push(w); });
      wide = Math.max(0, ...lines.map(l => c.measureText(l).width));
      if ((wide <= 900 && lines.length * size * 1.15 <= 230) || size <= min) break;
      size = Math.max(min, size - 2);
    }
    return { size, lines, wide };
  };
  const loafPath = (c, x, half, bottom, dome) => {
    const sh = bottom - 195;
    c.beginPath(); c.moveTo(x - half, bottom);
    c.lineTo(x - half - 15, sh);
    c.bezierCurveTo(x - half - 10, sh - dome * 1.33, x + half + 10, sh - dome * 1.33, x + half + 15, sh);
    c.lineTo(x + half, bottom); c.closePath();
  };
  const slice = (c, crust, crumb) => {
    const path = () => { c.beginPath(); c.moveTo(-72, 0); c.lineTo(-78, -225); c.bezierCurveTo(-110, -335, 110, -335, 78, -225); c.lineTo(72, 0); c.closePath(); };
    path(); c.fillStyle = crumb; c.fill(); c.lineWidth = 18; c.lineJoin = "round"; c.strokeStyle = crust; c.stroke();
    c.fillStyle = "#c99550";
    [[-30, -60], [25, -110], [-20, -180], [35, -220], [10, -40], [-40, -125]].forEach(q => { c.beginPath(); c.ellipse(q[0], q[1], 9, 6, 0.5, 0, 7); c.fill(); });
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0;
      const crust = hex("#f3e4b4", "#bd7a2c", g.rise), light = hex("#fff2cc", "#e3a94e", g.rise);
      c.save(); c.translate(p.x, p.y); c.scale(g.k, g.k);
      if (g.out > 0) {
        c.save(); c.globalAlpha *= g.out; c.strokeStyle = col.paper; c.lineWidth = 9; c.lineCap = "round";
        c.beginPath(); c.moveTo(-420, 236); c.lineTo(420, 236);
        for (let x = -390; x <= 390; x += 60) { c.moveTo(x, 236); c.lineTo(x, 256); }
        c.moveTo(-420, 256); c.lineTo(420, 256); c.moveTo(-360, 256); c.lineTo(-375, 285); c.moveTo(360, 256); c.lineTo(375, 285);
        c.stroke(); c.restore();
      }
      loafPath(c, g.cx, g.half, g.bottom, g.dome); c.fillStyle = crust; c.fill();
      c.save(); c.clip(); c.fillStyle = light; c.beginPath(); c.ellipse(g.cx - 30, g.bottom - 195 - g.dome * 0.45, g.half * 0.72, g.dome * 0.25 + 4, 0, 0, 7); c.fill(); c.restore();
      if (g.rise > 0) {
        c.save(); c.globalAlpha *= g.rise; c.strokeStyle = "#f2cf85"; c.lineWidth = 14; c.lineCap = "round";
        c.beginPath(); c.moveTo(g.cx - 130, g.bottom - 195 - g.dome * 0.7); c.quadraticCurveTo(g.cx, g.bottom - 195 - g.dome * 0.95, g.cx + 120, g.bottom - 195 - g.dome * 0.65); c.stroke(); c.restore();
      }
      if (g.cut > 0) {
        c.save(); c.globalAlpha *= cl(g.cut * 3);
        c.translate(g.cx + g.half - 30, g.bottom - 4); c.scale(0.55, 0.96); slice(c, crust, "#f7dfa0"); c.restore();
        [[120, -0.1], [300, -0.22]].forEach(q => {
          c.save(); c.globalAlpha *= cl(g.cut * 3);
          c.translate(mix(g.cx + g.half - 40, q[0], g.cut), 226); c.rotate(q[1] * g.cut); slice(c, crust, "#f7dfa0"); c.restore();
        });
      }
      if (g.out < 1) {
        c.save(); c.globalAlpha *= 1 - g.out; c.translate(0, g.out * 40);
        c.fillStyle = "#98a2ad"; c.beginPath(); c.moveTo(-290, 20); c.lineTo(290, 20); c.lineTo(260, 225); c.lineTo(-260, 225); c.closePath(); c.fill();
        c.fillStyle = "#c7cfd8"; c.beginPath(); c.roundRect(-310, 10, 620, 28, 12); c.fill();
        c.fillStyle = "rgba(255,255,255,0.4)"; c.fillRect(-230, 55, 30, 140);
        c.restore();
      }
      if (g.out > 0) {
        c.save(); c.globalAlpha *= g.out * (1 - 0.4 * g.cut); c.strokeStyle = col.paper; c.lineWidth = 11; c.lineCap = "round";
        [-140, 0, 140].forEach((dx, i) => {
          c.beginPath();
          for (let j = 0; j <= 14; j++) { const f = j / 14, x = g.cx + dx + Math.sin(f * 7 - t * 2.5 + i * 2) * 24, y = g.top - 25 - f * 120 * g.out; j ? c.lineTo(x, y) : c.moveTo(x, y); }
          c.stroke();
        });
        c.restore();
      }
      const kn = Math.sin(Math.PI * cl(g.s - 2));
      if (kn > 0.001) {
        c.save(); c.globalAlpha *= cl(kn * 2.5); c.translate(g.cx + g.half + 5, -250 + kn * 300);
        c.fillStyle = "#dfe5ea"; c.beginPath(); c.moveTo(-10, -170); c.lineTo(22, -170); c.lineTo(22, 120); c.lineTo(-10, 80); c.closePath(); c.fill();
        c.fillStyle = col.accent; c.beginPath(); c.roundRect(-18, -270, 48, 110, 16); c.fill();
        c.restore();
      }
      const l = label(c, p, g.k);
      c.fillStyle = col.paper; c.font = "bold " + l.size + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
      l.lines.forEach((line, i) => c.fillText(line, 0, 320 + l.size * (0.6 + 1.15 * i)));
      c.restore();
    },
    box(p) {
      const g = geo(p);
      p.ctx;
      const lines = String(p.label || "").trim();
      let x = g.out < 1 ? 310 : 270, y0 = g.top, y1 = 225 + g.out * 40;
      if (g.out > 0) { x = Math.max(x, 425); y0 = Math.min(y0, g.top - 25 - 120 * g.out - 6); y1 = Math.max(y1, 290); }
      const kn = Math.sin(Math.PI * cl(g.s - 2));
      if (kn > 0.001) y0 = Math.min(y0, -520 + kn * 300);
      if (lines) {
        const c = typeof OffscreenCanvas !== "undefined" ? new OffscreenCanvas(1, 1).getContext("2d") : document.createElement("canvas").getContext("2d");
        const l = label(c, p, g.k);
        x = Math.max(x, l.wide / 2); y1 = Math.max(y1, 320 + l.size * (1.1 + 1.15 * (l.lines.length - 1)));
      }
      return [p.x - x * g.k, p.y + y0 * g.k, p.x + x * g.k, p.y + y1 * g.k];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { top: [p.x + g.cx * g.k, p.y + g.top * g.k], loaf: [p.x + g.cx * g.k, p.y + (g.bottom - 140) * g.k] } }; }
  };
})();

KINDS["steps"] = (function(){
  const names = ["list", "first", "middle", "done"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  function geo(p) {
    const s = clamp(p.s, 0, 3), steps = p.steps || [], n = Math.max(1, steps.length);
    const row = Math.min(190, (p.h - 20) / n), top = p.y - row * n / 2;
    const r = Math.min(44, row * 0.44), left = p.x - p.w / 2 + 10, dotX = left + r + 16;
    const textX = dotX + r + 36, width = p.x + p.w / 2 - 30 - textX;
    let z = 64, wrapped;
    for (;; z -= 2) {
      wrapped = steps.map(name => {
        const out = []; let line = "";
        for (const w of String(name).split(/\s+/).filter(Boolean)) {
          const t = line ? line + " " + w : w;
          if (line && t.length * z * 0.58 > width) { out.push(line); line = w; } else line = t;
        }
        if (line) out.push(line);
        return out;
      });
      if (z <= 40 || wrapped.every(l => l.length * z * 1.08 <= row * 0.92 && l.every(t => t.length * z * 0.58 <= width))) break;
    }
    const mid = Math.floor((n - 1) / 2);
    const pos = s <= 1 ? 0 : s <= 2 ? (s - 1) * mid : mid + (s - 2) * (n - 1 - mid);
    const power = s <= 1 ? s : s <= 2 ? 1 : clamp((3 - s) / 0.3, 0, 1);
    const glow = i => { const v = power * clamp(1 - Math.abs(i - pos), 0, 1); return v < 0.02 ? 0 : v; };
    const tick = i => {
      if (s <= 1) return 0;
      const passed = clamp(pos - i, 0, 1);
      return s <= 2 || i < mid ? passed : Math.max(passed, clamp((s - 2) * (n - mid) - (i - mid), 0, 1));
    };
    const y = i => top + row * (i + 0.5);
    return { s, n, row, top, r, left, dotX, textX, width, z, wrapped, pos, power, glow, tick, y };
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.lineCap = "round"; c.lineJoin = "round";
      for (let i = 0; i < g.wrapped.length - 1; i++) {
        c.strokeStyle = col.paper; c.lineWidth = 8;
        c.beginPath(); c.moveTo(g.dotX, g.y(i) + g.r); c.lineTo(g.dotX, g.y(i + 1) - g.r); c.stroke();
        const k = g.tick(i);
        if (k > 0) {
          c.strokeStyle = col.accent; c.lineWidth = 12;
          c.beginPath(); c.moveTo(g.dotX, g.y(i) + g.r); c.lineTo(g.dotX, g.y(i) + g.r + (g.row - 2 * g.r) * k); c.stroke();
        }
      }
      g.wrapped.forEach((lines, i) => {
        const y = g.y(i), lit = g.glow(i), k = g.tick(i);
        const quiet = 1 - 0.45 * g.power * (1 - lit) * (1 - k);
        c.save(); c.globalAlpha *= quiet;
        if (lit > 0) {
          c.save(); c.globalAlpha *= lit; c.fillStyle = col.accent;
          c.beginPath(); c.roundRect(g.left, y - g.row * 0.47, p.w - 20, g.row * 0.94, Math.min(32, g.row * 0.3)); c.fill();
          c.restore();
        }
        const pulse = 1 + 0.04 * lit * Math.sin(p.t * 4);
        c.fillStyle = col.paper; c.beginPath(); c.arc(g.dotX, y, g.r * pulse, 0, 7); c.fill();
        if (k > 0) {
          c.save(); c.globalAlpha *= k; c.fillStyle = col.accent; c.beginPath(); c.arc(g.dotX, y, g.r * 0.9, 0, 7); c.fill(); c.restore();
        }
        c.textBaseline = "middle"; c.textAlign = "center";
        if (k < 1) {
          c.save(); c.globalAlpha *= clamp(1 - k * 2, 0, 1); c.fillStyle = col.ink; c.font = "bold 40px Arial";
          c.fillText(String(i + 1), g.dotX, y + 2); c.restore();
        }
        if (k > 0) {
          const a = clamp(k * 2, 0, 1), b = clamp(k * 2 - 1, 0, 1), u = g.r;
          c.strokeStyle = col.ink; c.lineWidth = u * 0.22;
          c.beginPath(); c.moveTo(g.dotX - u * 0.45, y); c.lineTo(g.dotX - u * (0.45 - 0.3 * a), y + u * 0.32 * a);
          if (b > 0) c.lineTo(g.dotX + u * (-0.15 + 0.65 * b), y + u * (0.32 - 0.65 * b));
          c.stroke();
        }
        c.textAlign = "left";
        lines.forEach((t, j) => {
          c.font = "bold " + g.z + "px Arial";
          const w = c.measureText(t).width;
          if (w > g.width) c.font = "bold " + Math.max(40, Math.floor(g.z * g.width / w)) + "px Arial";
          const ty = y + (j - (lines.length - 1) / 2) * g.z * 1.08;
          if (lit < 1) { c.save(); c.globalAlpha *= 1 - lit; c.fillStyle = col.paper; c.fillText(t, g.textX, ty); c.restore(); }
          if (lit > 0) { c.save(); c.globalAlpha *= lit; c.fillStyle = col.ink; c.fillText(t, g.textX, ty); c.restore(); }
        });
        c.restore();
      });
      c.restore();
    },
    box(p) {
      const g = geo(p);
      const longest = Math.max(0, ...g.wrapped.map(l => Math.max(0, ...l.map(t => t.length))));
      const lit = g.wrapped.some((l, i) => g.glow(i) > 0);
      const x1 = lit ? g.left + p.w - 20 : g.textX + Math.min(g.width, longest * g.z * 0.6);
      const half = i => Math.max(g.r, g.wrapped[i] ? g.wrapped[i].length * g.z * 0.54 : 0, g.glow(i) > 0 ? g.row * 0.47 : 0);
      return [lit ? g.left : g.dotX - g.r, g.y(0) - half(0), x1, g.y(g.n - 1) + half(g.n - 1)];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { first: [g.dotX, g.y(0)], last: [g.dotX, g.y(g.n - 1)], light: [g.dotX, g.y(g.pos)] } };
    }
  };
})();

KINDS["card"] = (function(){
  const names = ["blank", "named", "facts", "stamped"];
  const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const ease = u => u * u * (3 - 2 * u);
  const geo = p => {
    const s = cl(p.s, 0, 3), k = Math.min(p.w / 960, p.h / 1100), d = ease(cl(s / 0.6));
    return { s, k, dy: -60 * (1 - d), rot: -0.05 * (1 - d) };
  };
  const layout = (c, text, maxW, maxH, start, min) => {
    const words = String(text || "").split(/\s+/).filter(Boolean);
    let size = Math.max(start, min), lines;
    for (;;) {
      c.font = "bold " + size + "px Arial"; lines = [];
      words.forEach(w => {
        const n = lines.length;
        if (n && c.measureText(lines[n - 1].join(" ") + " " + w).width <= maxW) lines[n - 1].push(w); else lines.push([w]);
      });
      if ((lines.every(l => c.measureText(l.join(" ")).width <= maxW) && lines.length * size * 1.15 <= maxH) || size <= min) break;
      size = Math.max(min, size - 2);
    }
    return { size, lines, count: words.length };
  };
  const write = (c, l, cy, u) => {
    c.font = "bold " + l.size + "px Arial"; c.textAlign = "left"; c.textBaseline = "middle";
    let n = 0;
    l.lines.forEach((line, i) => {
      let x = -c.measureText(line.join(" ")).width / 2;
      const y = cy + (i - (l.lines.length - 1) / 2) * l.size * 1.15;
      line.forEach(w => {
        const a = cl(u * l.count - n); n++;
        c.save(); c.globalAlpha *= a; c.fillText(w, x, y + (1 - a) * 14); c.restore();
        x += c.measureText(w + " ").width;
      });
    });
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, min = 40 / g.k;
      c.save(); c.translate(p.x, p.y); c.scale(g.k, g.k);
      c.save(); c.translate(0, g.dy); c.rotate(g.rot);
      c.fillStyle = "rgba(0,0,0,0.25)"; c.beginPath(); c.roundRect(-388, -438, 800, 900, 32); c.fill();
      c.fillStyle = col.paper; c.beginPath(); c.roundRect(-400, -450, 800, 900, 32); c.fill();
      c.strokeStyle = col.accent; c.lineWidth = 8; c.beginPath(); c.roundRect(-372, -422, 744, 844, 20); c.stroke();
      c.font = "bold " + min + "px Arial";
      const word = Math.max(0, ...String(p.stamp || "").split(/\s+/).map(w => c.measureText(w).width));
      const R = cl(word / 2 + 28, 130, 190), sx = Math.min(245, 370 - R), sy = 420 - R;
      const bottom = sy - R - 15;
      c.fillStyle = col.ink;
      write(c, layout(c, p.title, 680, 300, 120, min), -240, cl((g.s - 0.15) / 0.85));
      const f = cl(g.s - 1);
      c.save(); c.globalAlpha *= f; c.fillStyle = col.accent; c.fillRect(-150, -72, 300, 8); c.restore();
      c.fillStyle = col.ink;
      const h = (bottom + 55) / 2;
      write(c, layout(c, p.serves, 680, h, 64, min), -55 + h / 2, cl(f * 2));
      write(c, layout(c, p.time, 680, h, 64, min), -55 + h * 1.5, cl(f * 2 - 1));
      const u = cl(g.s - 2);
      if (u > 0) {
        const hit = cl(u / 0.65), z = 1 + 0.4 * (1 - hit * hit * hit);
        c.save(); c.globalAlpha *= cl(u * 3); c.translate(sx, sy); c.scale(z, z); c.rotate(-0.2);
        c.fillStyle = col.paper; c.beginPath(); c.arc(0, 0, R, 0, 7); c.fill();
        c.strokeStyle = col.accent; c.lineWidth = 12; c.beginPath(); c.arc(0, 0, R - 8, 0, 7); c.stroke();
        c.lineWidth = 4; c.beginPath(); c.arc(0, 0, R - 24, 0, 7); c.stroke();
        c.fillStyle = col.ink;
        write(c, layout(c, p.stamp, R * 2 - 56, R * 1.2, 76, min), 0, 1);
        c.restore();
      }
      c.restore(); c.restore();
    },
    box(p) {
      const g = geo(p), co = Math.cos(g.rot), si = Math.sin(g.rot);
      const pts = [[-400, -450], [400, -450], [412, 462], [-388, 462], [412, -438], [-400, 450]].map(q => [q[0] * co - q[1] * si, q[0] * si + q[1] * co + g.dy]);
      const xs = pts.map(q => q[0]), ys = pts.map(q => q[1]);
      return [p.x + Math.min(...xs) * g.k, p.y + Math.min(...ys) * g.k, p.x + Math.max(...xs) * g.k, p.y + Math.max(...ys) * g.k];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { title: [p.x, p.y + (g.dy - 240) * g.k], stamp: [p.x + 240 * g.k, p.y + 290 * g.k] } }; }
  };
})();


(function(){
  const COL = {ground: "#1E37D8", ink: "#12131A", paper: "#F4F1E8", accent: "#FFD23F", second: "#FF6B4A", third: "#8FB4FF"};
  const INPUTS = {"shopping": {"title": "Banana bread", "items": [["bananas", "3 ripe"], ["eggs", "2"], ["sugar", "1 cup"], ["butter", "100 g"], ["flour", "2 cups"]]}, "bowl": {"label": "one bowl"}, "oven": {"degrees": 180, "minutes": 55, "unit": "C"}, "loaf": {"label": "cool it first"}, "steps": {"steps": ["Mash", "Mix", "Fold", "Pour", "Bake"]}, "card": {"title": "Banana bread", "serves": "serves 8", "time": "1 h 10 min", "stamp": "EASY"}};
  for (const name in INPUTS) PIECES[name] = function(call, kit) {
    const id = "thing_" + name, end = call.n === kit.calls.length ? kit.length : kit.t(call.last + 1);
    kit.add(id, name, Object.assign({x: 540, y: 850, w: 960, h: 1100, s: 0, t: 0, col: COL}, INPUTS[name]), call.n === 1 ? 0 : call.t0, {how: "fade", dur: 0.25});
    kit.to(id, {t: end - call.t0}, call.t0, end - call.t0, "linear");
    (call.settings.at || []).forEach((w, k) => { const next = call.settings.at[k + 1], room = (next == null ? end : kit.t(next)) - kit.t(w); kit.to(id, {s: k + 1}, kit.t(w), Math.max(0.25, Math.min(0.7, room * 0.8)), "inout"); });
    if (call.n < kit.calls.length) kit.remove(id, end - 0.2, 0.2);
  };
  PIECES.always.push(function(kit) {
    for (const call of kit.calls) {
      let line = [], from = call.first;
      for (let i = call.first; i <= call.last; i++) {
        line.push(kit.words[i].w);
        if (/[.!?]$/.test(kit.words[i].w) || line.length >= 7 || i === call.last) {
          const to = i + 1 < kit.words.length ? kit.t(i + 1) : kit.length;
          kit.add("cap" + from, "text", {x: 540, y: 1590, text: line.join(" "), size: 58, color: COL.paper, weight: "bold", maxw: 940}, from === 0 ? 0 : kit.t(from), {how: "none"});
          kit.remove("cap" + from, to - 0.02, 0.01);
          line = []; from = i + 1;
        }
      }
    }
  });
})();
