KINDS["row"] = (function(){
  const names = ["shown", "named", "crossed", "many", "total"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const font = z => "bold " + z + "px Arial";
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const on = (col, fill) => { const v = rgb(fill); return v[0] * 0.299 + v[1] * 0.587 + v[2] * 0.114 > 140 ? col.ink : col.paper; };
  const width = (t, z) => Array.from(t).reduce((a, ch) => a + (/[ijlI.,'!:;|]/.test(ch) ? 0.3 : /[ ftr()\-1]/.test(ch) ? 0.45 : /[mwMW%@]/.test(ch) ? 0.92 : /[A-Z]/.test(ch) ? 0.73 : 0.62), 0) * z;
  const words = t => String(t == null ? "" : t).split(/\s+/).filter(Boolean);
  const breakInto = (parts, z, room) => {
    const lines = [];
    for (const part of parts) {
      let line = "";
      for (const word of words(part)) {
        const joined = line ? line + " " + word : word;
        if (line && width(joined, z) > room) { lines.push(line); line = word; } else line = joined;
      }
      if (line) lines.push(line);
    }
    return { lines, z, wide: Math.max(0, ...lines.map(t => width(t, z))), tall: lines.length * z * 1.1 };
  };
  const wrap = (parts, max, room, high) => {
    let z = Math.max(40, Math.round(max));
    for (;;) {
      const f = breakInto(parts, z, room);
      if (z <= 40 || (f.wide <= room && f.tall <= high)) return f;
      z = Math.max(40, z - 4);
    }
  };
  const split = text => {
    const w = words(text), i = w.findIndex(v => /\d/.test(v));
    return i > 0 ? [w.slice(0, i).join(" "), w.slice(i).join(" ")] : [w.join(" ")];
  };
  const extent = { cup: [0.42, -0.5, 0.5], tile: [0.45, -0.45, 0.45], box: [0.48, -0.43, 0.45], calendarday: [0.45, -0.5, 0.48] };

  const geo = p => {
    const s = clamp(p.s, 0, 4), t = p.t || 0, w = p.w, h = p.h, L = p.x - w / 2, T = p.y - h / 2;
    const n = clamp(Math.round(+p.count || 1), 1, 7), k = clamp(Math.round(+p.crossed || 0), 0, n);
    const kind = extent[p.kind] ? p.kind : "tile";
    const two = n >= 4;
    const slot = (w - 40) / (two ? n + 1 : n);
    const size = Math.min(slot * (two ? 0.92 : 0.7), 180, h * 0.16);
    const edge = Math.min(14, size * 0.1);
    const tagW = two ? 2 * slot - 28 : Math.min(slot - 24, 440);
    const raw = String(p.rows == null ? "" : p.rows).match(/\d+/);
    const R = clamp(raw ? +raw[0] : 5, 1, 7);
    const pitch = Math.min(size * 1.3, h * 0.55 / Math.max(1, R - 1));
    const small = Math.min(1, pitch / (size * 1.22));
    const move = ease(ramp(s, 2, 2.45));
    const namedY = T + h * 0.31;
    const rowY = s < 2 ? lerp(T + h * 0.45, namedY, ease(ramp(s, 0, 0.35))) : lerp(namedY, T + h * 0.23, move);
    const scale = lerp(1, small, move);
    const xs = Array.from({ length: n }, (_, i) => p.x + (i - (n - 1) / 2) * slot);

    const items = xs.map((x, i) => {
      const start = 0.12 + i * 0.5 / n, f = ramp(s, start, start + 0.38);
      return { x, f, sx: Math.max(0.05, Math.abs(Math.cos(Math.PI * ease(f)))), turned: f > 0.5, crossed: i >= n - k, bob: Math.sin(t * 2 + i * 0.9) * 3 };
    });

    const list = (p.items || []).slice(0, n).map((text, i) => ({ text, i })).filter(q => words(q.text).length);
    const top = namedY + size / 2 + 48;
    const room = T + h - 20 - top;
    let z = 52, tags, high;
    for (;;) {
      tags = list.map(q => ({ i: q.i, level: two ? q.i % 2 : 0, f: breakInto(split(q.text), z, tagW - 20) }));
      high = [0, 1].map(v => Math.max(0, ...tags.filter(q => q.level === v).map(q => q.f.tall + 28)));
      if (z <= 40 || (tags.every(q => q.f.wide <= tagW - 20) && high[0] + high[1] + 28 <= room)) break;
      z -= 4;
    }
    for (const q of tags) {
      q.x = xs[q.i];
      q.w = Math.max(tagW, q.f.wide + 20);
      q.h = q.f.tall + 28;
      q.a = ramp(items[q.i].f, 0.55, 1) * (1 - ramp(s, 2, 2.2));
      q.y = top + (q.level ? high[0] + 28 : 0) - 20 * (1 - ramp(items[q.i].f, 0.55, 1));
    }

    const rows = [{ y: rowY, a: 1 }];
    for (let r = 1; r < R; r++) {
      const start = 2.25 + (r - 1) * 0.4 / R, f = ease(ramp(s, start, start + 0.35));
      if (f > 0) rows.push({ y: rowY + pitch * (r - 1 + f), a: ramp(f, 0, 0.6) });
    }

    const label = wrap([p.label], Math.min(70, h * 0.064), w * 0.94, h * 0.12);
    const labelY = T + h * 0.066;

    const tallyText = wrap([String(n)], 56, w * 0.9, 80);
    const tally = { f: tallyText, y: rowY + size / 2 + edge + 30 + tallyText.tall / 2, a: 1 - ramp(s, 0, 0.25) };

    let flag = null;
    if (k > 0 && words(p.flag).length && s > 1.3 && s < 2.2) {
      const f = wrap([p.flag], 56, w * 0.6, 70);
      const fw = f.wide + 48, fh = f.tall + 20;
      const mid = (xs[n - k] + xs[n - 1]) / 2;
      flag = { f, w: fw, h: fh, x: clamp(mid, L + fw / 2 + 10, L + w - fw / 2 - 10), y: rowY - size / 2 - edge - 14 - fh / 2, a: ramp(s, 1.55, 1.9) * (1 - ramp(s, 2, 2.2)) };
    }

    const caption = wrap([p.rows], Math.min(66, h * 0.06), w * 0.92, h * 0.13);
    const captionY = T + h * 0.92, captionA = ramp(s, 2.5, 2.9);

    const sum = wrap([p.total], Math.min(180, h * 0.16), w * 0.78, h * 0.36);
    const pop = ramp(s, 3.25, 3.9);
    const total = { f: sum, w: sum.wide + 90, h: sum.tall + 60, x: p.x, y: T + h * 0.23 + pitch * (R - 1) / 2, k: 0.7 + 0.3 * ease(pop), a: ramp(pop, 0, 0.6) };
    total.y = clamp(total.y, T + h * 0.15 + total.h / 2, T + h * 0.84 - total.h / 2);

    return { s, kind, n, k, size, edge, items, tags, rows, scale, rowY, label, labelY, tally, flag, caption, captionY, captionA, total };
  };

  const shapes = (c, kind, z) => {
    const rr = (x, y, w, h, r) => () => { c.beginPath(); c.roundRect(x * z, y * z, w * z, h * z, r * z); };
    if (kind === "cup") return [
      () => { c.beginPath(); c.moveTo(-0.36 * z, -0.33 * z); c.lineTo(0.36 * z, -0.33 * z); c.lineTo(0.27 * z, 0.5 * z); c.lineTo(-0.27 * z, 0.5 * z); c.closePath(); },
      rr(-0.42, -0.43, 0.84, 0.12, 0.04),
      rr(-0.3, -0.5, 0.6, 0.1, 0.03)
    ];
    if (kind === "box") return [rr(-0.41, -0.23, 0.82, 0.68, 0.05), rr(-0.48, -0.43, 0.96, 0.22, 0.05)];
    if (kind === "calendarday") return [rr(-0.45, -0.4, 0.9, 0.88, 0.1), rr(-0.27, -0.5, 0.11, 0.2, 0.05), rr(0.16, -0.5, 0.11, 0.2, 0.05)];
    return [rr(-0.45, -0.45, 0.9, 0.9, 0.16)];
  };

  const item = (c, col, g, q) => {
    const z = g.size, parts = shapes(c, g.kind, z), fill = q.turned ? col.third : col.second;
    c.lineJoin = "round"; c.strokeStyle = col.paper; c.lineWidth = g.edge * 2;
    for (const part of parts) { part(); c.stroke(); }
    c.fillStyle = fill;
    for (const part of parts) { part(); c.fill(); }
    c.fillStyle = col.paper;
    if (g.kind === "cup") {
      c.beginPath(); c.moveTo(-0.325 * z, -0.04 * z); c.lineTo(0.325 * z, -0.04 * z); c.lineTo(0.295 * z, 0.24 * z); c.lineTo(-0.295 * z, 0.24 * z); c.closePath(); c.fill();
    } else if (g.kind === "box") {
      c.fillRect(-0.07 * z, -0.43 * z, 0.14 * z, 0.88 * z);
    } else if (g.kind === "calendarday") {
      c.fillRect(-0.45 * z, -0.19 * z, 0.9 * z, 0.07 * z);
      parts[1](); c.fill(); parts[2](); c.fill();
    }
  };

  const cross = (c, col, z, f) => {
    const a = z * 0.34;
    c.lineCap = "round";
    [[col.paper, 0.22], [col.accent, 0.13]].forEach(([colour, thick]) => {
      c.strokeStyle = colour; c.lineWidth = z * thick;
      [[-1, ramp(f, 0, 0.5)], [1, ramp(f, 0.5, 1)]].forEach(([d, v]) => {
        if (v <= 0) return;
        c.beginPath(); c.moveTo(d * a, -a); c.lineTo(d * a * (1 - 2 * v), -a + 2 * a * v); c.stroke();
      });
    });
  };

  const write = (c, f, x, y) => {
    c.font = font(f.z); c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };

  const sticker = (c, col, fill, x, y, w, h, edge) => {
    c.lineJoin = "round"; c.strokeStyle = col.paper; c.lineWidth = edge * 2;
    c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, 22); c.stroke();
    c.fillStyle = fill; c.fill();
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = g.s;
      c.save();
      c.setLineDash([]);
      c.fillStyle = col.paper;
      write(c, g.label, p.x, g.labelY);

      if (g.tally.a > 0) {
        c.save(); c.globalAlpha *= g.tally.a;
        c.fillStyle = col.paper;
        write(c, g.tally.f, p.x, g.tally.y);
        c.restore();
      }

      c.save();
      c.globalAlpha *= 1 - 0.75 * ramp(s, 3.1, 3.6);
      for (let r = g.rows.length - 1; r >= 0; r--) {
        const row = g.rows[r];
        g.items.forEach((q, i) => {
          c.save();
          c.globalAlpha *= row.a;
          c.translate(q.x, row.y + q.bob); c.scale(g.scale, g.scale);
          c.save(); c.scale(q.sx, 1); item(c, col, g, q); c.restore();
          if (q.crossed) {
            const d = (g.n - 1 - i) / Math.max(1, g.k);
            const f = ramp(s, 1.05 + d * 0.25, 1.65 + d * 0.25);
            if (f > 0) cross(c, col, g.size, f);
          }
          c.restore();
        });
      }
      c.restore();

      for (const q of g.tags) {
        if (q.a <= 0) continue;
        c.save(); c.globalAlpha *= q.a;
        c.strokeStyle = col.paper; c.lineWidth = 8; c.lineCap = "butt";
        c.beginPath(); c.moveTo(q.x, g.rowY + g.size / 2 + g.edge); c.lineTo(q.x, q.y); c.stroke();
        c.restore();
      }
      for (const q of g.tags) {
        if (q.a <= 0) continue;
        c.save(); c.globalAlpha *= q.a;
        sticker(c, col, col.third, q.x, q.y + q.h / 2, q.w, q.h, 8);
        c.fillStyle = on(col, col.third);
        write(c, q.f, q.x, q.y + q.h / 2);
        c.restore();
      }

      if (g.flag && g.flag.a > 0) {
        const q = g.flag;
        c.save(); c.globalAlpha *= q.a;
        sticker(c, col, col.accent, q.x, q.y, q.w, q.h, 8);
        c.fillStyle = on(col, col.accent);
        write(c, q.f, q.x, q.y);
        c.restore();
      }

      if (g.captionA > 0) {
        c.save(); c.globalAlpha *= g.captionA;
        c.fillStyle = col.paper;
        write(c, g.caption, p.x, g.captionY);
        c.restore();
      }

      const q = g.total;
      if (q.a > 0) {
        c.save(); c.globalAlpha *= q.a;
        c.translate(q.x, q.y); c.scale(q.k, q.k);
        sticker(c, col, col.accent, 0, 0, q.w, q.h, 14);
        c.fillStyle = on(col, col.accent);
        write(c, q.f, 0, 0);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      const add = (x, y, w, h) => { x0 = Math.min(x0, x - w / 2); x1 = Math.max(x1, x + w / 2); y0 = Math.min(y0, y - h / 2); y1 = Math.max(y1, y + h / 2); };
      const e = extent[g.kind], z = g.size * g.scale, edge = g.edge * g.scale;
      if (g.label.lines.length) add(p.x, g.labelY, g.label.wide, g.label.tall);
      if (g.tally.a > 0) add(p.x, g.tally.y, g.tally.f.wide, g.tally.f.tall);
      for (const row of g.rows) for (const q of g.items) {
        const half = Math.max(e[0] * z * q.sx + edge, q.crossed && g.s > 1.05 ? 0.45 * z : 0);
        const a = row.y + q.bob + e[1] * z - edge, b = row.y + q.bob + e[2] * z + edge;
        add(q.x, (a + b) / 2, half * 2, b - a);
      }
      for (const q of g.tags) if (q.a > 0) add(q.x, q.y + q.h / 2, q.w + 16, q.h + 16);
      if (g.flag && g.flag.a > 0) add(g.flag.x, g.flag.y, g.flag.w + 16, g.flag.h + 16);
      if (g.captionA > 0 && g.caption.lines.length) add(p.x, g.captionY, g.caption.wide, g.caption.tall);
      const q = g.total;
      if (q.a > 0) add(q.x, q.y, (q.w + 28) * q.k, (q.h + 28) * q.k);
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { label: [p.x, g.labelY], first: [g.items[0].x, g.rowY], last: [g.items[g.n - 1].x, g.rowY], total: [g.total.x, g.total.y] } };
    }
  };
})();
