KINDS["tally"] = (function(){
  const names = ["one", "group", "many", "total"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const back = t => { t = clamp(t, 0, 1) - 1; return 1 + t * t * (2.7 * t + 1.7); };
  const count = (v, max) => clamp(Math.round(parseFloat(String(v).replace(/,/g, ""))) || 1, 1, max);
  const small = v => String(v == null ? "" : v).toLowerCase();
  const rim = z => Math.min(z * 0.18, 24);
  const mix = (from, to, t) => {
    const rgb = h => {
      let x = String(h).replace("#", "");
      if (x.length === 3) x = x.replace(/./g, "$&$&");
      return [0, 2, 4].map(i => parseInt(x.slice(i, i + 2), 16));
    };
    const a = rgb(from), b = rgb(to);
    return "rgb(" + a.map((n, i) => Math.round(lerp(n, b[i], t))).join(",") + ")";
  };
  const charW = ch => {
    if (" .,;:/".includes(ch)) return 0.29;
    if ("ijlI'|!".includes(ch)) return 0.29;
    if ("ft-()r".includes(ch)) return 0.37;
    if ("mM".includes(ch)) return 0.89;
    if (ch === "W") return 0.95;
    if (ch === "w") return 0.79;
    if ("0123456789acekesvxyz".includes(ch)) return 0.56;
    if (ch >= "a" && ch <= "z") return 0.61;
    return 0.73;
  };
  const em = s => Array.from(s).reduce((n, ch) => n + charW(ch), 0);
  function fit(text, maxW, maxH, maxSize) {
    const words = String(text).split(/\s+/).filter(Boolean);
    let size = Math.max(40, Math.floor(maxSize)), lines;
    for (;;) {
      lines = [];
      for (const word of words) {
        const last = lines.length - 1;
        if (last >= 0 && em(lines[last] + " " + word) * size <= maxW) lines[last] += " " + word;
        else lines.push(word);
      }
      const wide = Math.max(0, ...lines.map(em));
      if ((wide * size <= maxW && lines.length * size * 1.15 <= maxH) || size <= 40) return { size, lines, wide };
      size = Math.max(40, size - 2);
    }
  }
  function layout(p) {
    const s = clamp(p.s || 0, 0, 3), a = clamp(s, 0, 1), u = clamp(s - 1, 0, 1), v = clamp(s - 2, 0, 1);
    const cols = count(p.per_group, 40), rows = count(p.groups, 400);
    const labelH = p.h * 0.16, aw = p.w * 0.94, ah = p.h - 2 * labelH - 20;
    let best = null;
    for (let k = 1; k <= Math.min(rows, 40); k++) {
      const per = Math.ceil(rows / k), cell = Math.min(aw / (k * cols + (k - 1) * 0.7), ah / per, 180);
      if (!best || cell > best.cell) best = { k, per, cell };
    }
    const { k, per, cell } = best, stackW = cols * cell, gap = 0.7 * cell;
    const bw = k * stackW + (k - 1) * gap, bh = per * cell, left = p.x - bw / 2, top = p.y - bh / 2;
    const rowCell = Math.min(aw / cols, p.h * 0.2, 190), oneCell = Math.min(p.w, p.h) * 0.9;
    const cups = [];
    const move = ease(u / 0.25);
    for (let i = 0; i < cols; i++) {
      let x = p.x + (i - (cols - 1) / 2) * rowCell, y = p.y, size = rowCell;
      if (i === 0) {
        const m = ease(a / 0.4);
        x = lerp(p.x, x, m); size = lerp(oneCell, rowCell, m);
      } else {
        const start = 0.38 + 0.47 * (i - 1) / Math.max(1, cols - 1);
        size *= a >= 1 ? 1 : a <= start ? 0 : back((a - start) / 0.15);
      }
      if (u > 0) {
        x = lerp(x, left + (i + 0.5) * cell, move);
        y = lerp(y, top + cell / 2, move);
        size = lerp(size, cell, move);
      }
      if (size > 0.5) cups.push({ x, y, size });
    }
    for (let r = 1; r < rows; r++) {
      const start = 0.26 + 0.62 * (r - 1) / Math.max(1, rows - 1), t = ease((u - start) / 0.12);
      if (t <= 0) continue;
      const st = Math.floor(r / per), j = r % per, y = top + (j + 0.5 - (j ? 1 - t : 0)) * cell;
      for (let i = 0; i < cols; i++)
        cups.push({ x: left + st * (stackW + gap) + (i + 0.5) * cell, y, size: j ? cell : cell * t });
    }
    const texts = [];
    const addLabel = (str, y, alpha) => {
      if (alpha <= 0) return;
      const f = fit(small(str), aw, labelH * 0.92, p.h * 0.065);
      texts.push({ f, y, alpha });
    };
    const rowLabelY = lerp(p.y - rowCell / 2 - labelH / 2 - 8, top - labelH / 2 - 6, move);
    addLabel(String(p.per_group) + " " + String(p.group_label || ""), rowLabelY, ease((a - 0.6) / 0.4) * (1 - 0.55 * v));
    addLabel(String(p.groups) + " " + String(p.groups_label || ""), top + bh + labelH / 2 + 6, ease((u - 0.6) / 0.4) * (1 - 0.55 * v));
    let card = null;
    if (v > 0) {
      const f = fit(small(p.total), p.w * 0.8, p.h * 0.4, p.h * 0.18);
      const size = Math.max(40, f.size * lerp(0.25, 1, back(v)));
      const w = Math.min(p.w, f.wide * size + size * 0.7), h = Math.min(p.h, f.lines.length * size * 1.15 + size * 0.5);
      card = { f, size, w, h, alpha: ease(v / 0.35) };
    }
    return { s, v, cups, texts, card };
  }
  function body(c, q) {
    const z = q.size, x = q.x, y = q.y;
    c.beginPath();
    c.moveTo(x - z * 0.37, y - z * 0.33); c.lineTo(x + z * 0.21, y - z * 0.33);
    c.lineTo(x + z * 0.12, y + z * 0.33); c.lineTo(x - z * 0.28, y + z * 0.33);
    c.closePath();
  }
  function handle(c, q) {
    const z = q.size;
    c.beginPath(); c.arc(q.x + z * 0.21, q.y - z * 0.05, z * 0.16, -Math.PI / 2, Math.PI / 2);
  }
  function outline(c, q, colour) {
    const z = q.size, b = rim(z);
    c.strokeStyle = colour; c.fillStyle = colour; c.lineJoin = "round"; c.lineCap = "round";
    c.lineWidth = z * 0.08 + 2 * b; handle(c, q); c.stroke();
    c.lineWidth = 2 * b; body(c, q); c.stroke(); c.fill();
  }
  function cup(c, q, main, band) {
    const z = q.size, x = q.x, y = q.y;
    c.strokeStyle = main; c.lineWidth = z * 0.08; c.lineCap = "butt";
    handle(c, q); c.stroke();
    c.fillStyle = main; body(c, q); c.fill();
    c.fillStyle = band; c.beginPath();
    c.moveTo(x - z * 0.34, y - z * 0.12); c.lineTo(x + z * 0.18, y - z * 0.12);
    c.lineTo(x + z * 0.145, y + z * 0.13); c.lineTo(x - z * 0.305, y + z * 0.13);
    c.closePath(); c.fill();
  }
  function lines(c, f, size, x, y) {
    c.font = "bold " + size + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * size * 1.15));
  }
  return {
    draw(c, p, kit) {
      const L = layout(p), col = p.col, dim = 0.78 * L.v;
      const edge = mix(col.paper, col.ground, dim), main = mix(col.second, col.ground, dim), band = mix(col.accent, col.ground, dim);
      c.save();
      for (const q of L.cups) outline(c, q, edge);
      for (const q of L.cups) cup(c, q, main, band);
      for (const t of L.texts) {
        c.save(); c.globalAlpha *= t.alpha; c.fillStyle = col.paper; lines(c, t.f, t.f.size, p.x, t.y); c.restore();
      }
      if (L.card) {
        const k = L.card;
        c.save(); c.globalAlpha *= k.alpha;
        c.fillStyle = col.paper; c.beginPath(); c.roundRect(p.x - k.w / 2, p.y - k.h / 2, k.w, k.h, k.size * 0.25); c.fill();
        c.fillStyle = col.ink; lines(c, k.f, k.size, p.x, p.y);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const L = layout(p), b = [Infinity, Infinity, -Infinity, -Infinity];
      const add = (x0, y0, x1, y1) => {
        b[0] = Math.min(b[0], x0); b[1] = Math.min(b[1], y0);
        b[2] = Math.max(b[2], x1); b[3] = Math.max(b[3], y1);
      };
      for (const q of L.cups) {
        const z = q.size, r = rim(z);
        add(q.x - z * 0.37 - r, q.y - z * 0.33 - r, q.x + z * 0.41 + r, q.y + z * 0.33 + r);
      }
      for (const t of L.texts) {
        const hw = t.f.wide * t.f.size / 2, hh = ((t.f.lines.length - 1) * 1.15 + 0.85) * t.f.size / 2;
        add(p.x - hw, t.y - hh, p.x + hw, t.y + hh);
      }
      if (L.card) add(p.x - L.card.w / 2, p.y - L.card.h / 2, p.x + L.card.w / 2, p.y + L.card.h / 2);
      return [Math.max(b[0], p.x - p.w / 2), Math.max(b[1], p.y - p.h / 2), Math.min(b[2], p.x + p.w / 2), Math.min(b[3], p.y + p.h / 2)];
    },
    report(p) {
      const b = this.box(p);
      return { state: names[Math.round(clamp(p.s || 0, 0, 3))], anchors: { center: [p.x, p.y], top: [p.x, b[1]], bottom: [p.x, b[3]] } };
    }
  };
})();
