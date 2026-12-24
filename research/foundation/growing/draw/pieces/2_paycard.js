KINDS["paycard"] = (function(){
  const names = ["alone", "loaded", "silent"];
  const EDGE = 14, TAGEDGE = 8, GAP = 34;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const font = z => "bold " + z + "px Arial";
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.93 : /[ilIj.,:;'!| ]/.test(ch) ? 0.32 : /[A-Z]/.test(ch) ? 0.74 : 0.62), 0);
  const split = text => String(text == null ? "" : text).split(/\s+/).filter(Boolean);
  const wrap = (text, max, room, high) => {
    const words = split(text);
    let z = Math.max(40, Math.round(max)), lines;
    for (;;) {
      lines = [];
      for (const word of words) {
        const last = lines.length - 1, joined = last >= 0 ? lines[last] + " " + word : word;
        if (last >= 0 && em(joined) * z <= room) lines[last] = joined; else lines.push(word);
      }
      if (z <= 40 || (lines.every(t => em(t) * z <= room) && lines.length * z * 1.1 <= high)) break;
      z = Math.max(40, z - 2);
    }
    return { lines, z, wide: Math.max(0, ...lines.map(t => em(t) * z)), high: lines.length * z * 1.1 };
  };
  const write = (c, f, x, y) => {
    c.font = font(f.z); c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };
  const geo = p => {
    const w = p.w, h = p.h, T = p.y - h / 2, s = clamp(p.s, 0, 2);
    const labels = (Array.isArray(p.tags) ? p.tags : []).map(String);
    const n = labels.length;
    const cw = Math.min(w - 2 * EDGE - 16, h * 0.9);
    const longest = Math.max(0, ...labels.map(t => Math.max(0, ...split(t).map(em)))) * 40;
    let cols = Math.max(1, Math.min(3, n));
    while (cols > 1 && longest > cw / cols - 22 - 28) cols--;
    const rows = Math.ceil(n / cols);
    const pitch = cw / cols;
    const tw = Math.min(pitch - 22, cw * 0.6);
    const note = wrap(p.note, Math.min(58, h * 0.055), w * 0.84, h * 0.13);
    const noteH = note.lines.length ? note.high + 30 : 0;
    const cardTop = T + h * 0.05;
    const sagMax = h * 0.028;
    const limit = T + h - noteH - 50;
    const base = Math.min(cw * 0.62, h * 0.42);
    const share = (limit - cardTop - base * 0.8 - sagMax - 20) / Math.max(1, rows) - GAP;
    const fits = labels.map(t => wrap(t, Math.min(58, h * 0.053), tw - 28, share - 42));
    const z = Math.min(58, ...fits.map(f => f.z));
    const texts = labels.map(t => wrap(t, z, tw - 28, Infinity));
    const th = Math.max(Math.min(130, h * 0.12, Math.max(0, share)), ...texts.map(f => f.high + 42));
    const ch = clamp(limit - cardTop - sagMax - 20 - rows * (th + GAP), h * 0.2, base);
    const each = texts.map((f, i) => {
      const a = 0.14 + (n > 1 ? i / (n - 1) : 0) * 0.6;
      return ramp(s, a, a + 0.26);
    });
    const load = n ? each.reduce((m, f) => m + ramp(f, 0.7, 1), 0) / n : 0;
    const sag = sagMax * load;
    const top = lerp(p.y - ch / 2, cardTop, ease(ramp(s, 0, 0.16))) + h * 0.012 * load;
    const bot = top + ch;
    const r = Math.min(56, ch * 0.14);
    const tags = texts.map((f, i) => {
      const row = Math.floor(i / cols), inRow = Math.min(cols, n - row * cols);
      const x = p.x + (i - row * cols - (inRow - 1) / 2) * pitch;
      const u = clamp((x - p.x) / (cw / 2 - r), -1, 1);
      const target = bot + sag * (1 - u * u) + 20 + row * (th + GAP);
      const drop = row === 0 ? h * 0.24 : GAP * 0.6;
      const v = each[i];
      return { x, y: target - drop * (1 - v * v), f, a: ramp(v, 0, 0.35) };
    });
    const lowest = rows ? bot + sag + 20 + rows * (th + GAP) - GAP : bot + sag;
    const noteY = Math.min(T + h - noteH / 2 - EDGE, lowest + 28 + noteH / 2);
    return { w, h, T, s, cw, ch, top, bot, sag, r, tw, th, tags, note, noteH, noteY, noteW: Math.min(w - 2 * EDGE, note.wide + 64), show: ramp(s, 1.55, 1.95) };
  };
  const cardPath = (c, x, g) => {
    const L = x - g.cw / 2, R = x + g.cw / 2, r = g.r;
    c.beginPath();
    c.moveTo(L + r, g.top); c.lineTo(R - r, g.top); c.quadraticCurveTo(R, g.top, R, g.top + r);
    c.lineTo(R, g.bot - r); c.quadraticCurveTo(R, g.bot, R - r, g.bot);
    c.quadraticCurveTo(x, g.bot + 2 * g.sag, L + r, g.bot);
    c.quadraticCurveTo(L, g.bot, L, g.bot - r);
    c.lineTo(L, g.top + r); c.quadraticCurveTo(L, g.top, L + r, g.top);
    c.closePath();
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, x = p.x, cw = g.cw, ch = g.ch;
      c.save();
      c.setLineDash([]); c.lineJoin = "round"; c.lineCap = "round";

      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; cardPath(c, x, g); c.stroke();
      c.fillStyle = col.second; cardPath(c, x, g); c.fill();
      c.fillStyle = col.accent; c.beginPath(); c.roundRect(x - cw * 0.41, g.top + ch * 0.12, cw * 0.14, ch * 0.18, 14); c.fill();
      c.fillStyle = col.paper;
      for (let i = 0; i < 4; i++) {
        c.beginPath(); c.roundRect(x - cw * 0.41 + i * cw * 0.15, g.top + ch * 0.8, cw * 0.11, ch * 0.055, ch * 0.025); c.fill();
      }

      for (const q of g.tags) {
        if (q.a <= 0) continue;
        c.save(); c.globalAlpha *= q.a;
        const path = () => { c.beginPath(); c.roundRect(q.x - g.tw / 2, q.y, g.tw, g.th, 24); };
        c.strokeStyle = col.paper; c.lineWidth = 2 * TAGEDGE; path(); c.stroke();
        c.fillStyle = col.paper; path(); c.fill();
        c.fillStyle = col.ink; write(c, q.f, q.x, q.y + 28 + (g.th - 36) / 2);
        c.fillStyle = col.accent; c.beginPath(); c.roundRect(q.x - 22, q.y - 36, 44, 60, 14); c.fill();
        c.fillStyle = col.ink; c.beginPath(); c.roundRect(q.x - 7, q.y - 22, 14, 32, 7); c.fill();
        c.restore();
      }

      if (g.show > 0 && g.noteH > 0) {
        c.save(); c.globalAlpha *= g.show;
        const y = g.noteY;
        const path = () => { c.beginPath(); c.roundRect(x - g.noteW / 2, y - g.noteH / 2, g.noteW, g.noteH, 22); };
        c.strokeStyle = col.paper; c.lineWidth = 2 * TAGEDGE; path(); c.stroke();
        c.fillStyle = col.paper; path(); c.fill();
        c.fillStyle = col.ink; write(c, g.note, x, y);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = p.x - g.cw / 2 - EDGE, x1 = p.x + g.cw / 2 + EDGE, y0 = g.top - EDGE, y1 = g.bot + g.sag + EDGE;
      const add = (a, b, d, e) => { x0 = Math.min(x0, a); y0 = Math.min(y0, b); x1 = Math.max(x1, d); y1 = Math.max(y1, e); };
      for (const q of g.tags) {
        if (q.a > 0) add(q.x - g.tw / 2 - TAGEDGE, q.y - 36, q.x + g.tw / 2 + TAGEDGE, q.y + g.th + TAGEDGE);
      }
      if (g.show > 0 && g.noteH > 0) add(p.x - g.noteW / 2 - TAGEDGE, g.noteY - g.noteH / 2 - TAGEDGE, p.x + g.noteW / 2 + TAGEDGE, g.noteY + g.noteH / 2 + TAGEDGE);
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { card: [p.x, g.top + g.ch / 2], bottom: [p.x, g.bot + g.sag], note: [p.x, g.noteY] } };
    }
  };
})();
