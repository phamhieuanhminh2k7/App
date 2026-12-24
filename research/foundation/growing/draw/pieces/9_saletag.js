KINDS["saletag"] = (function(){
  const names = ["full", "off", "reduced", "feeling", "check"];
  const EDGE = 14;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const lum = hex => { const v = rgb(hex); return 0.299 * v[0] + 0.587 * v[1] + 0.114 * v[2]; };
  const on = (fill, col) => lum(fill) > 130 ? col.ink : col.paper;
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.95 : /[ilIj.,:;'!| ]/.test(ch) ? 0.34 : /[A-Z]/.test(ch) ? 0.76 : 0.63), 0);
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
    return { lines, z };
  };
  const block = parts => {
    const lines = [];
    parts.forEach(f => f.lines.forEach(t => lines.push({ t, z: f.z })));
    return { lines, wide: Math.max(0, ...lines.map(l => em(l.t) * l.z)), high: lines.reduce((n, l) => n + l.z * 1.1, 0) };
  };
  const money = (text, max, room, high) => {
    const words = split(text);
    if (words.length > 1 && /\d/.test(words[0])) {
      const head = wrap(words[0], max, room, high * 0.62);
      return block([head, wrap(words.slice(1).join(" "), head.z * 0.6, room, high - head.z * 1.1)]);
    }
    return block([wrap(text, max * 0.85, room, high)]);
  };
  const write = (c, b, x, y, colour) => {
    c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = colour;
    let at = y - b.high / 2;
    for (const l of b.lines) {
      c.font = "bold " + l.z + "px Arial";
      c.fillText(l.t, x, at + l.z * 0.55);
      at += l.z * 1.1;
    }
  };

  // Design units: x from -50 to 50, y from 0 (top) to 150 (floor).
  const P = pts => ({ t: "p", pts });
  const R = (x, y, w, h, r) => ({ t: "r", x, y, w, h, r });
  const C = (x, y, r) => ({ t: "c", x, y, r });
  const item = name => {
    const n = String(name == null ? "" : name).toLowerCase();
    const stand = from => [R(-5, from, 10, 144 - from, 2), R(-30, 138, 60, 12, 5)];
    if (/pant|jean|trouser|shorts|legging/.test(n)) {
      const end = /shorts/.test(n) ? 92 : 146;
      return { hang: true, main: [P([[-30, 28], [30, 28], [37, end], [7, end], [0, 62], [-7, end], [-37, end]])], lines: [[[-30, 40], [30, 40]], [[0, 40], [0, 62]]] };
    }
    if (/dress|gown|skirt/.test(n)) {
      return { hang: true, main: [P([[-24, 24], [-9, 24], [0, 36], [9, 24], [24, 24], [19, 66], [46, 142], [-46, 142], [-19, 66]])], lines: [[[-19, 66], [19, 66]]] };
    }
    if (/headphone|headset|earbud|earphone/.test(n)) {
      return { main: [P([[-42, 100], [-42, 66], [-30, 46], [-12, 38], [12, 38], [30, 46], [42, 66], [42, 100], [31, 100], [31, 69], [22, 56], [8, 49], [-8, 49], [-22, 56], [-31, 69], [-31, 100]])], extra: [R(-48, 80, 24, 40, 10), R(24, 80, 24, 40, 10)], base: [R(-6, 40, 12, 104, 3), R(-30, 138, 60, 12, 5)], lines: [], top: 38 };
    }
    if (/phone|tablet|ipad/.test(n)) {
      return { main: [R(-28, 30, 56, 100, 10)], base: stand(126), lines: [[[-9, 39], [9, 39]], [[-9, 121], [9, 121]]], top: 30 };
    }
    if (/\btv\b|television|laptop|monitor|computer|console|screen/.test(n)) {
      return { main: [R(-49, 40, 98, 68, 6)], base: stand(105), lines: [[[-42, 47], [42, 47], [42, 101], [-42, 101], [-42, 47]]], top: 40 };
    }
    if (/watch/.test(n)) {
      return { main: [R(-13, 30, 26, 100, 8)], extra: [C(0, 80, 29)], base: stand(126), lines: [[[0, 62], [0, 80], [13, 88]]], top: 30 };
    }
    if (/shoe|sneaker|boot|trainer|heel/.test(n)) {
      const tall = /boot/.test(n) ? 40 : 66;
      return { main: [P([[-46, tall], [-18, tall], [-8, 82], [12, 90], [40, 96], [48, 108], [48, 116], [-46, 116]])], extra: [R(-48, 112, 98, 14, 6)], base: stand(122), lines: [[[-10, 88], [-19, 96]], [[2, 92], [-7, 100]]], top: tall };
    }
    if (/bag|purse|tote|backpack/.test(n)) {
      return { main: [P([[-22, 62], [-22, 42], [-12, 30], [12, 30], [22, 42], [22, 62], [13, 62], [13, 46], [7, 40], [-7, 40], [-13, 46], [-13, 62]])], extra: [P([[-37, 60], [37, 60], [47, 130], [-47, 130]])], base: [R(-42, 130, 84, 20, 4)], lines: [[[-39, 76], [39, 76]]], top: 30 };
    }
    if (/jacket|coat|hoodie|blazer|parka/.test(n)) {
      const end = /coat|parka/.test(n) && !/rain ?coat/.test(n) ? 144 : 124;
      const main = [P([[-13, 22], [13, 22], [33, 30], [49, 106], [35, 110], [27, 62], [29, end], [-29, end], [-27, 62], [-35, 110], [-49, 106], [-33, 30]])];
      const extra = /hoodie/.test(n) ? [C(0, 27, 15)] : [];
      return { hang: true, main, extra, lines: [[[-13, 23], [0, 42], [13, 23]], [[0, 42], [0, end - 3]], [[-21, 88], [-9, 88]], [[9, 88], [21, 88]]] };
    }
    if (/shirt|tee|sweater|jumper|jersey|\btop\b|blouse/.test(n)) {
      const long = /sweater|jumper/.test(n), a = long ? 106 : 62;
      return { hang: true, main: [P([[-12, 23], [-7, 30], [0, 33], [7, 30], [12, 23], [33, 30], [49, a], [35, a + 6], [28, 56], [28, 124], [-28, 124], [-28, 56], [-35, a + 6], [-49, a], [-33, 30]])], lines: [[[-28, 115], [28, 115]]] };
    }
    return { main: [R(-42, 58, 84, 68, 5)], extra: [R(-47, 46, 94, 18, 4)], base: stand(122), lines: [[[-8, 47], [-8, 125]], [[8, 47], [8, 125]]], top: 46 };
  };

  const geo = p => {
    const s = clamp(p.s, 0, 4), w = p.w, h = p.h, L = p.x - w / 2, T = p.y - h / 2, Rt = p.x + w / 2;
    const it = item(p.item);
    const ix = L + w * 0.275;
    const caption = block([wrap(p.item, h * 0.065, w * 0.5 - 10, h * 0.12)]);
    const captionY = T + h - 6 - caption.high / 2;
    const floor = captionY - caption.high / 2 - EDGE - 10;
    const k = Math.min(w * 0.5 / 100, (floor - (T + h * 0.3)) / 150);
    const iy = floor - 150 * k;
    const at = (x, y) => [ix + x * k, iy + y * k];
    const anchor = at(0, it.hang ? 12 : it.top);

    const tw = w * 0.4, th = h * 0.48, sl = h * 0.045, cut = h * 0.055;
    const px = Rt - w * 0.055 - tw / 2, py = T + h * 0.32;
    const kick = Math.sin(ramp(s, 0.65, 1) * Math.PI * 2) * 0.04;
    const t = Number(p.t) || 0;
    const ang = clamp(Math.sin(t * 1.7) * 0.018 + Math.sin(s * Math.PI * 2) * 0.03 + kick, -0.055, 0.055);
    const world = (lx, ly) => [px + lx * Math.cos(ang) - ly * Math.sin(ang), py + lx * Math.sin(ang) + ly * Math.cos(ang)];

    const top = sl + cut, area = th - cut, mid = top + area * 0.48;
    const room = tw - 44;
    const price = money(p.price, h * 0.14, room, area * 0.48);
    const priceY = lerp(mid, top + area * 0.27, ease(ramp(s, 0.05, 0.35)));
    const priceA = 1 - ramp(s, 1.1, 1.4);

    const slap = ease(ramp(s, 0.4, 0.75)), leave = ease(ramp(s, 1.05, 1.4));
    const sticker = {
      a: ramp(s, 0.38, 0.55) * (1 - leave),
      w: tw * 0.86, h: area * 0.42,
      x: 0, y: top + area * 0.74 + (1 - slap) * area * 0.05 + leave * area * 0.08,
      k: 1 + 0.14 * (1 - slap)
    };
    sticker.text = money(p.off, h * 0.1, sticker.w - 30, sticker.h - 20);

    const now = money(p.now, h * 0.17, room, area * 0.75);
    const nowA = ramp(s, 1.5, 1.9) * (1 - ramp(s, 3.05, 3.25));
    const check = block([wrap(p.check, h * 0.095, room, area * 0.8)]);
    const checkA = ramp(s, 3.25, 3.45);

    const thought = block([wrap(p.feel, h * 0.095, w * 0.9, h * 0.21)]);
    const thoughtA = ramp(s, 2.2, 2.7) * (1 - ramp(s, 3.05, 3.3));
    const thoughtY = T + h * 0.125 + (1 - ease(ramp(s, 2.2, 2.85))) * h * 0.06;

    const r = Math.min(tw * 0.2, h * 0.07);
    const q = ramp(s, 3.4, 3.9), park = ease(ramp(s, 3.88, 4));
    const centre = world(0, mid);
    const lens = {
      a: ramp(s, 3.3, 3.45), r,
      x: centre[0] - Math.cos(q * Math.PI * 2) * tw * 0.24,
      y: lerp(centre[1], T + h * 0.865, park)
    };

    const tag = [[-tw / 2, sl + cut], [-tw * 0.18, sl], [tw * 0.18, sl], [tw / 2, sl + cut], [tw / 2, sl + th], [-tw / 2, sl + th]];
    return { s, L, T, w, h, it, k, ix, iy, at, anchor, caption, captionY, tw, th, sl, cut, px, py, ang, world, tag, mid, price, priceY, priceA, sticker, now, nowA, check, checkA, thought, thoughtA, thoughtY, lens };
  };

  const trace = (c, g, q) => {
    c.beginPath();
    if (q.t === "p") {
      q.pts.forEach((v, i) => { const a = g.at(v[0], v[1]); if (i) c.lineTo(a[0], a[1]); else c.moveTo(a[0], a[1]); });
      c.closePath();
    } else if (q.t === "r") {
      const a = g.at(q.x, q.y);
      c.roundRect(a[0], a[1], q.w * g.k, q.h * g.k, q.r * g.k);
    } else {
      const a = g.at(q.x, q.y);
      c.arc(a[0], a[1], q.r * g.k, 0, Math.PI * 2);
    }
  };
  const poly = (c, pts) => {
    c.beginPath();
    pts.forEach((v, i) => { if (i) c.lineTo(v[0], v[1]); else c.moveTo(v[0], v[1]); });
    c.closePath();
  };
  const seg = (c, a, b, colour, wide) => {
    c.strokeStyle = colour; c.lineWidth = wide;
    c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke();
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col, it = g.it;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      const main = it.main.concat(it.extra || []), base = it.base || [];
      const paint = (list, fill) => {
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE;
        for (const q of list) { trace(c, g, q); c.stroke(); }
        c.fillStyle = fill;
        for (const q of list) { trace(c, g, q); c.fill(); }
      };
      if (base.length) paint(base, col.third);
      if (it.hang) {
        c.strokeStyle = col.paper; c.lineWidth = 9;
        c.beginPath();
        const hook = g.at(0, 8);
        c.arc(hook[0], hook[1], 6 * g.k, Math.PI, Math.PI * 2.5);
        const neck = g.at(0, 25);
        c.lineTo(neck[0], neck[1]); c.stroke();
        c.beginPath();
        [[-35, 33], [0, 19], [35, 33]].forEach((v, i) => { const a = g.at(v[0], v[1]); if (i) c.lineTo(a[0], a[1]); else c.moveTo(a[0], a[1]); });
        c.stroke();
      }
      paint(main, col.second);
      c.strokeStyle = on(col.second, col); c.lineWidth = 7;
      for (const line of it.lines) {
        c.beginPath();
        line.forEach((v, i) => { const a = g.at(v[0], v[1]); if (i) c.lineTo(a[0], a[1]); else c.moveTo(a[0], a[1]); });
        c.stroke();
      }
      write(c, g.caption, g.ix, g.captionY, col.paper);

      seg(c, g.anchor, [g.px, g.py], col.paper, 7);

      c.save();
      c.translate(g.px, g.py); c.rotate(g.ang);
      poly(c, g.tag);
      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; c.stroke();
      c.fillStyle = col.third; c.fill();
      const hole = g.sl + g.cut * 0.55;
      c.fillStyle = col.paper;
      c.beginPath(); c.arc(0, hole, 17, 0, Math.PI * 2); c.fill();
      c.fillStyle = col.ground;
      c.beginPath(); c.arc(0, hole, 8, 0, Math.PI * 2); c.fill();
      seg(c, [0, 0], [0, hole], col.paper, 7);
      const word = on(col.third, col);
      const show = (b, y, a) => {
        if (a <= 0) return;
        c.save(); c.globalAlpha *= a; write(c, b, 0, y, word); c.restore();
      };
      show(g.price, g.priceY, g.priceA);
      show(g.now, g.mid, g.nowA);
      show(g.check, g.mid, g.checkA);
      const m = g.sticker;
      if (m.a > 0) {
        c.save(); c.globalAlpha *= m.a;
        c.translate(m.x, m.y); c.scale(m.k, m.k);
        c.beginPath(); c.roundRect(-m.w / 2, -m.h / 2, m.w, m.h, 34);
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; c.stroke();
        c.fillStyle = col.accent; c.fill();
        write(c, m.text, 0, 0, on(col.accent, col));
        c.restore();
      }
      c.restore();

      if (g.thoughtA > 0) {
        c.save(); c.globalAlpha *= g.thoughtA;
        write(c, g.thought, p.x, g.thoughtY, col.paper);
        c.restore();
      }

      const l = g.lens;
      if (l.a > 0) {
        c.save(); c.globalAlpha *= l.a;
        const d = Math.SQRT1_2;
        const from = [l.x + l.r * d, l.y + l.r * d], to = [l.x + l.r * 1.75 * d, l.y + l.r * 1.75 * d];
        seg(c, from, to, col.paper, 46);
        c.strokeStyle = col.paper; c.lineWidth = 38;
        c.beginPath(); c.arc(l.x, l.y, l.r, 0, Math.PI * 2); c.stroke();
        seg(c, from, to, col.accent, 22);
        c.strokeStyle = col.accent; c.lineWidth = 16;
        c.beginPath(); c.arc(l.x, l.y, l.r, 0, Math.PI * 2); c.stroke();
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), it = g.it;
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      const add = (a, b, pad) => { x0 = Math.min(x0, a - pad); y0 = Math.min(y0, b - pad); x1 = Math.max(x1, a + pad); y1 = Math.max(y1, b + pad); };
      for (const q of it.main.concat(it.extra || [], it.base || [])) {
        const pts = q.t === "p" ? q.pts : q.t === "r" ? [[q.x, q.y], [q.x + q.w, q.y + q.h]] : [[q.x - q.r, q.y - q.r], [q.x + q.r, q.y + q.r]];
        for (const v of pts) { const a = g.at(v[0], v[1]); add(a[0], a[1], EDGE); }
      }
      if (it.hang) for (const v of [[-35, 33], [35, 33], [-6, 8], [6, 8], [0, 2]]) { const a = g.at(v[0], v[1]); add(a[0], a[1], 5); }
      if (g.caption.lines.length) {
        add(g.ix - g.caption.wide / 2, g.captionY - g.caption.high / 2, 0);
        add(g.ix + g.caption.wide / 2, g.captionY + g.caption.high / 2, 0);
      }
      add(g.anchor[0], g.anchor[1], 4);
      add(g.px, g.py, 4);
      for (const v of g.tag) { const a = g.world(v[0], v[1]); add(a[0], a[1], EDGE); }
      const m = g.sticker;
      if (m.a > 0) for (const i of [-1, 1]) for (const j of [-1, 1]) {
        const a = g.world(m.x + i * (m.w / 2 + EDGE) * m.k, m.y + j * (m.h / 2 + EDGE) * m.k);
        add(a[0], a[1], 0);
      }
      if (g.thoughtA > 0 && g.thought.lines.length) {
        add(p.x - g.thought.wide / 2, g.thoughtY - g.thought.high / 2, 0);
        add(p.x + g.thought.wide / 2, g.thoughtY + g.thought.high / 2, 0);
      }
      const l = g.lens;
      if (l.a > 0) {
        add(l.x - l.r, l.y - l.r, 19);
        add(l.x + l.r, l.y + l.r, 19);
        const e = l.r * 1.75 * Math.SQRT1_2;
        add(l.x + e, l.y + e, 23);
      }
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return {
        state: names[Math.round(g.s)],
        anchors: {
          item: g.at(0, 80),
          tag: g.world(0, g.sl + g.th / 2),
          sticker: g.world(g.sticker.x, g.sticker.y),
          thought: [p.x, g.thoughtY],
          magnifier: [g.lens.x, g.lens.y]
        }
      };
    }
  };
})();
