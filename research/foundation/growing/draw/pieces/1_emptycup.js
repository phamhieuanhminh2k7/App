KINDS["emptycup"] = (function(){
  const names = ["full", "draining", "empty"];
  const EDGE = 14, GAP = 10, LINE = 24;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const font = z => "bold " + z + "px Arial";
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const mix = (a, b, v) => { const x = rgb(a), y = rgb(b); return "rgb(" + x.map((n, i) => Math.round(lerp(n, y[i], v))).join(",") + ")"; };
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.92 : /[ilIj.,:;'!| ]/.test(ch) ? 0.31 : /[A-Z]/.test(ch) ? 0.73 : 0.6), 0);
  const wrap = (text, max, room, high) => {
    const words = String(text == null ? "" : text).split(/\s+/).filter(Boolean);
    let z = Math.max(40, Math.round(max)), lines;
    for (;;) {
      lines = [];
      for (const word of words) {
        const last = lines.length - 1, joined = last >= 0 ? lines[last] + " " + word : word;
        if (last >= 0 && em(joined) * z <= room) lines[last] = joined; else lines.push(word);
      }
      if (z <= 40 || (lines.every(t => em(t) * z <= room) && lines.length * z * 1.1 <= high)) break;
      z = Math.max(40, z - 4);
    }
    return { lines, z, wide: Math.max(0, ...lines.map(t => em(t) * z)) };
  };
  const write = (c, f, x, y) => {
    c.font = font(f.z); c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };
  const geo = p => {
    const w = p.w, h = p.h, T = p.y - h / 2, s = clamp(p.s, 0, 2);
    const H = Math.min(h * 0.6, w * 0.68), cw = Math.min(w * 0.5, H * 0.76);
    const cx = p.x - w * 0.09, by = T + h * 0.94;
    const a = -0.13 * ease(ramp(s, 1.45, 1.85));
    const at = (x, y) => [cx + x * Math.cos(a) - y * Math.sin(a), by + x * Math.sin(a) + y * Math.cos(a)];
    const half = y => cw / 2 * (0.72 + 0.28 * (-y / H));
    const level = s <= 1 ? lerp(0.96, 0.5, ramp(s, 0.35, 1)) : lerp(0.5, 0, ramp(s, 1, 1.5));
    const u = ease(ramp(s, 0.05, 0.7));
    const lid = { u, a: 1 - ramp(s, 0.6, 0.92), x: u * w * 0.14, y: -H - 32 - u * h * 0.16, turn: u * 0.3 };
    const tw = w * 0.25, price = wrap(p.price, Math.min(88, h * 0.08), tw - 36, H * 0.4);
    const tag = { x: p.x + w * 0.335, y: T + h * 0.94 - H * 0.62, w: tw, h: Math.max(H * 0.25, price.lines.length * price.z * 1.1 + 90), f: price };
    const bw = Math.min(w * 0.6, cw * 1.15);
    const verdict = wrap(p.verdict, Math.min(104, h * 0.095), bw - 52, H * 0.36);
    const mid = at(0, -H * 0.5);
    const banner = { x: mid[0], y: mid[1], w: bw, h: verdict.lines.length * verdict.z * 1.1 + 48, f: verdict, v: ramp(s, 1.65, 2) };
    return { w, h, T, s, H, cw, cx, by, a, at, half, level, lid, tag, banner };
  };
  const sticker = (c, col, path) => {
    c.lineJoin = "round";
    c.strokeStyle = col.paper; c.lineWidth = 2 * LINE; path(); c.stroke();
    c.strokeStyle = col.ground; c.lineWidth = 2 * GAP; path(); c.stroke();
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, H = g.H, cw = g.cw, s = g.s, t = p.t || 0, half = g.half;
      const coffee = mix(col.accent, col.ink, 0.6);
      const trap = (top, bottom, inset) => {
        c.moveTo(-half(top) + inset, top); c.lineTo(half(top) - inset, top);
        c.lineTo(half(bottom) - inset, bottom); c.lineTo(-half(bottom) + inset, bottom); c.closePath();
      };
      const body = () => { c.beginPath(); trap(-H, 0, 0); };
      const rim = () => { c.beginPath(); c.roundRect(-cw / 2 - 14, -H - 16, cw + 28, 32, 15); };
      c.save();
      c.setLineDash([]); c.lineCap = "round";

      c.save();
      c.translate(g.cx, g.by); c.rotate(g.a);
      c.lineJoin = "round"; c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE;
      body(); c.stroke(); rim(); c.stroke();
      c.fillStyle = col.second; body(); c.fill();
      c.fillStyle = col.third; c.beginPath(); trap(-H * 0.68, -H * 0.28, 0); c.fill();
      c.fillStyle = col.paper; rim(); c.fill();
      const cut = ramp(s, 0.1, 0.5);
      if (cut > 0) {
        c.save(); c.globalAlpha *= cut;
        const inside = () => { c.beginPath(); trap(-H + 30, -28, 26); };
        c.fillStyle = mix(col.paper, col.second, 0.12); inside(); c.fill();
        c.save(); inside(); c.clip();
        if (g.level > 0.002) {
          const y = -28 - (H - 58) * g.level;
          c.fillStyle = coffee; c.fillRect(-cw / 2, y, cw, -y);
          c.fillStyle = col.accent; c.fillRect(-cw / 2, y, cw, Math.min(14, -28 - y));
        }
        const dry = ramp(s, 1.3, 1.6);
        if (dry > 0) {
          c.globalAlpha *= dry;
          c.strokeStyle = coffee; c.lineWidth = 16;
          c.beginPath(); c.ellipse(0, -H * 0.13, half(-H * 0.13) * 0.6, H * 0.055, 0, 0, 7); c.stroke();
          c.lineWidth = 7;
          c.beginPath(); c.ellipse(8, -H * 0.13, half(-H * 0.13) * 0.45, H * 0.032, 0, 0.4, 5.2); c.stroke();
          c.fillStyle = coffee;
          for (const d of [[-0.45, 0.24, 11], [0.5, 0.21, 8], [0.28, 0.27, 5]]) {
            c.beginPath(); c.arc(d[0] * half(-H * d[1]), -H * d[1], d[2], 0, 7); c.fill();
          }
        }
        c.restore();
        c.strokeStyle = col.ink; c.lineWidth = 7; inside(); c.stroke();
        c.restore();
      }
      c.restore();

      const start = g.at(half(-H) - 4, -H + 8), tg = g.tag, hole = [tg.x, tg.y + 28];
      const tagPath = () => {
        const x0 = tg.x - tg.w / 2, x1 = tg.x + tg.w / 2;
        c.beginPath(); c.moveTo(x0 + 40, tg.y); c.lineTo(x1 - 40, tg.y); c.lineTo(x1, tg.y + 45);
        c.lineTo(x1, tg.y + tg.h); c.lineTo(x0, tg.y + tg.h); c.lineTo(x0, tg.y + 45); c.closePath();
      };
      sticker(c, col, tagPath);
      c.fillStyle = col.paper; tagPath(); c.fill();
      c.fillStyle = col.ink; c.beginPath(); c.arc(hole[0], hole[1], 11, 0, 7); c.fill();
      c.strokeStyle = col.accent; c.lineWidth = 7;
      c.beginPath(); c.moveTo(start[0], start[1]); c.quadraticCurveTo(tg.x - 20, start[1] - 20, hole[0], hole[1]); c.stroke();
      c.fillStyle = col.ink; write(c, tg.f, tg.x, tg.y + 45 + (tg.h - 45) / 2);

      if (g.lid.a > 0) {
        const l = g.lid;
        const lidPath = () => {
          c.beginPath();
          c.roundRect(-cw * 0.55, -8, cw * 1.1, 38, 14);
          c.roundRect(-cw * 0.43, -44, cw * 0.86, 44, [22, 22, 4, 4]);
        };
        c.save(); c.globalAlpha *= l.a;
        c.translate(g.cx + l.x, g.by + l.y); c.rotate(l.turn);
        c.lineJoin = "round"; c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; lidPath(); c.stroke();
        c.fillStyle = col.accent; lidPath(); c.fill();
        c.fillStyle = col.ink; c.beginPath(); c.roundRect(cw * 0.12, -30, cw * 0.18, 14, 7); c.fill();
        c.restore();
      }

      const steam = 1 - ramp(s, 0, 0.45);
      if (steam > 0) {
        c.save(); c.globalAlpha *= steam;
        c.strokeStyle = col.paper; c.lineWidth = 14;
        const base = g.by - H - 105, rise = g.h * 0.13;
        for (let i = -1; i <= 1; i++) {
          c.beginPath();
          for (let j = 0; j <= 20; j++) {
            const f = j / 20;
            const x = g.cx + i * cw * 0.22 + Math.sin(f * 7 - t * 2.5 + i * 2) * 20;
            const y = base - f * rise * (i === 0 ? 1 : 0.75);
            if (j) c.lineTo(x, y); else c.moveTo(x, y);
          }
          c.stroke();
        }
        c.restore();
      }

      const b = g.banner;
      if (b.v > 0) {
        const k = 1 + 0.25 * (1 - ease(b.v));
        const path = () => { c.beginPath(); c.roundRect(-b.w / 2, -b.h / 2, b.w, b.h, 22); };
        c.save(); c.globalAlpha *= ramp(b.v, 0, 0.5);
        c.translate(b.x, b.y - 50 * (1 - ease(b.v))); c.rotate(-0.09); c.scale(k, k);
        sticker(c, col, path);
        c.fillStyle = col.paper; path(); c.fill();
        c.fillStyle = col.ink; write(c, b.f, 0, 0);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), H = g.H, cw = g.cw, pts = [];
      const add = (x, y, m) => pts.push([x - m, y - m], [x + m, y + m]);
      for (const q of [[-cw / 2 - 14, -H - 16], [cw / 2 + 14, -H - 16], [-g.half(0), 0], [g.half(0), 0]]) {
        const r = g.at(q[0], q[1]); add(r[0], r[1], EDGE);
      }
      const tg = g.tag;
      add(tg.x - tg.w / 2, tg.y, LINE); add(tg.x + tg.w / 2, tg.y + tg.h, LINE);
      const spin = (ox, oy, x, y, a) => [ox + x * Math.cos(a) - y * Math.sin(a), oy + x * Math.sin(a) + y * Math.cos(a)];
      if (g.lid.a > 0) {
        const l = g.lid;
        for (const q of [[-cw * 0.55, -8], [cw * 0.55, -8], [-cw * 0.55, 30], [cw * 0.55, 30], [-cw * 0.43, -44], [cw * 0.43, -44]]) {
          const r = spin(g.cx + l.x, g.by + l.y, q[0], q[1], l.turn); add(r[0], r[1], EDGE);
        }
      }
      if (g.s < 0.45) {
        add(g.cx - cw * 0.22 - 20, g.by - H - 105 - g.h * 0.13, 7);
        add(g.cx + cw * 0.22 + 20, g.by - H - 105, 7);
      }
      const b = g.banner;
      if (b.v > 0) {
        const k = 1 + 0.25 * (1 - ease(b.v)), dy = -50 * (1 - ease(b.v));
        for (const dx of [-1, 1]) for (const d of [-1, 1]) {
          const r = spin(b.x, b.y + dy, dx * (b.w / 2 + LINE) * k, d * (b.h / 2 + LINE) * k, -0.09); add(r[0], r[1], 0);
        }
      }
      const xs = pts.map(q => q[0]), ys = pts.map(q => q[1]);
      return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { cup: g.at(0, -g.H / 2), mouth: g.at(0, -g.H), tag: [g.tag.x, g.tag.y + g.tag.h / 2] } };
    }
  };
})();
