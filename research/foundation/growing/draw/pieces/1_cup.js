KINDS["cup"] = (function(){
  const names = ["plain", "priced", "shrugged", "giant"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const mix = (a, b, t) => a + (b - a) * t;
  const small = v => String(v == null ? "" : v).toLowerCase();

  // Generous bold Arial widths, so that draw and box share one layout.
  const measure = (str, size) => {
    let n = 0;
    for (const ch of str) {
      if (" iljI.,:;'|".includes(ch)) n += 0.29;
      else if ("ftr()-!/[]".includes(ch)) n += 0.4;
      else if ("mMW@%—".includes(ch)) n += 0.95;
      else if (ch === "w") n += 0.8;
      else if (ch >= "0" && ch <= "9" || ch === "$") n += 0.57;
      else if (ch.charCodeAt(0) > 0x2E7F) n += 1.02;
      else if (ch !== ch.toLowerCase()) n += 0.74;
      else n += 0.63;
    }
    return n * size;
  };
  const fit = (text, maxW, maxSize, maxLines) => {
    const words = small(text).split(/\s+/).filter(Boolean);
    let size = Math.max(40, Math.round(maxSize));
    for (;;) {
      const lines = [];
      for (const word of words) {
        const last = lines.length - 1;
        if (last >= 0 && measure(lines[last] + " " + word, size) <= maxW) lines[last] += " " + word;
        else lines.push(word);
      }
      const width = lines.reduce((m, l) => Math.max(m, measure(l, size)), 0);
      if (size <= 40 || (lines.length <= maxLines && width <= maxW)) return { lines, size, width, height: lines.length * size * 1.15 };
      size = Math.max(40, size - 2);
    }
  };
  const corners = (cx, cy, angle, x0, y0, x1, y1) =>
    [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(q => [
      cx + q[0] * Math.cos(angle) - q[1] * Math.sin(angle),
      cy + q[0] * Math.sin(angle) + q[1] * Math.cos(angle)
    ]);

  const geo = p => {
    const s = clamp(p.s, 0, 3);
    const u = Math.min(p.w / 960, p.h / 1100);
    const O = 16 * u; // visible width of the sticker outline
    const grow = ease((s - 2.25) / 0.5);

    // the note goes under the low cup, so it is kept short enough for that space
    const noteTop = 390 * u;
    const noteRoom = p.h / 2 - noteTop - 20 * u;
    let note = fit(p.note, p.w * 0.84, 72 * u, 3);
    while (note.height > noteRoom && note.size > 40) note = fit(p.note, p.w * 0.84, note.size - 2, 3);
    // a very long note lifts the cup just enough
    const lift = Math.max(0, note.height - noteRoom);

    const H = mix(600, 790, grow) * u;
    const cy = p.y + mix(60, 100, grow) * u - lift * ease((s - 1) / 0.6) * (1 - grow);
    const top = cy - H / 2, bottom = cy + H / 2;

    // price tag
    const tagK = clamp((s - 0.05) / 0.9, 0, 1);
    const tagAlpha = clamp(tagK * 4, 0, 1) * (1 - clamp((s - 1) / 0.4, 0, 1));
    const longest = small(p.price).split(/\s+/).reduce((m, v) => Math.max(m, measure(v, 40)), 0);
    const price = fit(p.price, Math.max(230 * u, longest), 96 * u, 2);
    const tw = Math.min(p.w * 0.6, Math.max(270 * u, price.width + 60 * u));
    const th = Math.max(160 * u, price.height + 80 * u);
    const L = 55 * u;
    const pivot = [p.x + H * 0.35, top + H * 0.11];
    const angle = mix(-1.25, 0.2, ease(tagK)) + Math.sin(tagK * Math.PI * 3) * 0.18 * (1 - tagK) + Math.sin(p.t * 1.7) * 0.025;
    // keep the tag inside the slot
    let pts = corners(pivot[0], pivot[1], angle, -tw / 2 - O, L - O, tw / 2 + O, L + th + O)
      .concat(corners(pivot[0], pivot[1], angle, -4 * u, -4 * u, 4 * u, L));
    const over = Math.max(0, Math.max.apply(null, pts.map(q => q[0])) - (p.x + p.w / 2));
    pivot[0] -= over;
    pts = pts.map(q => [q[0] - over, q[1]]);

    // note
    const noteAlpha = clamp((s - 1.6) / 0.4, 0, 1) * (1 - clamp((s - 2) / 0.25, 0, 1));
    const slide = clamp(noteRoom - note.height, 0, 30 * u);
    const noteY = p.y + noteTop - lift + (1 - clamp((s - 1.6) / 0.4, 0, 1)) * slide;

    // verdict stamp
    const stampK = clamp((s - 2.65) / 0.35, 0, 1);
    const verdict = fit(p.verdict, p.w * 0.72, 140 * u, 2);
    const stampAngle = -0.06;
    // tilted lines need extra spacing, or their outlines run into each other
    const lh = verdict.size * 1.25 + verdict.width * Math.tan(Math.abs(stampAngle));
    const sw = Math.min(p.w * 0.9, Math.max(520 * u, verdict.width + 70 * u));
    const sh = verdict.lines.length * lh + 70 * u;
    const sy = p.y + 130 * u;
    const ex = (Math.abs(sw * Math.cos(stampAngle)) + Math.abs(sh * Math.sin(stampAngle))) / 2 + O;
    const ey = (Math.abs(sw * Math.sin(stampAngle)) + Math.abs(sh * Math.cos(stampAngle))) / 2 + O;
    const room = Math.max(1, Math.min(p.w / 2 / ex, (p.h / 2 - Math.abs(sy - p.y)) / ey));
    const stampScale = 1 + Math.min(0.6, room - 1) * (1 - stampK * stampK);
    const stampAlpha = clamp(stampK * 2.5, 0, 1);

    return { s, u, O, H, cy, top, bottom, tagAlpha, price, tw, th, L, pivot, angle, pts,
      noteAlpha, note, noteY, verdict, lh, sw, sh, stampAngle, sy, ex, ey, stampScale, stampAlpha };
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col, u = g.u, H = g.H, x = p.x, top = g.top;
      c.save();
      c.lineCap = "round";
      c.lineJoin = "round";

      // steam
      c.save();
      c.globalAlpha *= 0.75;
      c.strokeStyle = col.paper;
      c.lineWidth = Math.max(4, H * 0.022);
      c.setLineDash([H * 0.13, H * 0.06]);
      c.lineDashOffset = -p.t * H * 0.11;
      for (let i = -1; i <= 1; i++) {
        const len = H * (i === 0 ? 0.27 : 0.2);
        c.beginPath();
        for (let j = 0; j <= 20; j++) {
          const f = j / 20;
          const px = x + i * H * 0.15 + Math.sin(f * 6.5 - p.t * 2.2 + i * 2) * H * 0.035 * (0.3 + f);
          const py = top - H * 0.03 - f * len;
          if (j) c.lineTo(px, py); else c.moveTo(px, py);
        }
        c.stroke();
      }
      c.restore();

      // cup
      const bodyTop = top + H * 0.12;
      const body = () => {
        c.beginPath();
        c.moveTo(x - H * 0.33, bodyTop);
        c.lineTo(x + H * 0.33, bodyTop);
        c.lineTo(x + H * 0.25, g.bottom);
        c.lineTo(x - H * 0.25, g.bottom);
        c.closePath();
      };
      const lidTop = () => { c.beginPath(); c.roundRect(x - H * 0.29, top, H * 0.58, H * 0.08, H * 0.025); };
      const lidRim = () => { c.beginPath(); c.roundRect(x - H * 0.36, top + H * 0.06, H * 0.72, H * 0.075, H * 0.025); };
      // one outline around the whole cup: stroke every part first, then fill over the inner halves
      c.strokeStyle = col.paper;
      c.lineWidth = 2 * g.O;
      [body, lidTop, lidRim].forEach(shape => { shape(); c.stroke(); });
      c.fillStyle = col.second;
      body();
      c.fill();
      c.save();
      body();
      c.clip();
      c.fillStyle = col.third;
      c.fillRect(x - H * 0.36, top + H * 0.4, H * 0.72, H * 0.33);
      c.restore();
      c.fillStyle = col.accent;
      lidTop();
      c.fill();
      lidRim();
      c.fill();

      // tag
      if (g.tagAlpha > 0) {
        c.save();
        c.globalAlpha *= g.tagAlpha;
        c.translate(g.pivot[0], g.pivot[1]);
        c.rotate(g.angle);
        c.strokeStyle = col.paper;
        c.lineWidth = 8 * u;
        c.beginPath();
        c.moveTo(0, 0);
        c.lineTo(0, g.L);
        c.stroke();
        c.lineWidth = 2 * g.O;
        c.beginPath();
        c.roundRect(-g.tw / 2, g.L, g.tw, g.th, 22 * u);
        c.stroke();
        c.fillStyle = col.accent;
        c.fill();
        c.fillStyle = col.ink;
        c.beginPath();
        c.arc(0, g.L + 25 * u, 10 * u, 0, 7);
        c.fill();
        c.font = "bold " + g.price.size + "px Arial";
        c.textAlign = "center";
        c.textBaseline = "middle";
        const lh = g.price.size * 1.15;
        g.price.lines.forEach((line, i) => c.fillText(line, 0, g.L + g.th / 2 + 14 * u + (i - (g.price.lines.length - 1) / 2) * lh));
        c.restore();
      }

      // note
      if (g.noteAlpha > 0 && g.note.lines.length) {
        c.save();
        c.globalAlpha *= g.noteAlpha;
        c.fillStyle = col.paper;
        c.font = "italic bold " + g.note.size + "px Arial";
        c.textAlign = "center";
        c.textBaseline = "middle";
        g.note.lines.forEach((line, i) => c.fillText(line, x, g.noteY + (i + 0.5) * g.note.size * 1.15));
        c.fillStyle = col.accent;
        c.fillRect(x - g.note.width / 2, g.noteY + g.note.height + 12 * u, g.note.width, 8 * u);
        c.restore();
      }

      // verdict stamp
      if (g.stampAlpha > 0 && g.verdict.lines.length) {
        c.save();
        c.globalAlpha *= g.stampAlpha;
        c.translate(x, g.sy);
        c.rotate(g.stampAngle);
        c.scale(g.stampScale, g.stampScale);
        c.strokeStyle = col.paper;
        c.lineWidth = 2 * g.O;
        c.beginPath();
        c.roundRect(-g.sw / 2, -g.sh / 2, g.sw, g.sh, 26 * u);
        c.stroke();
        c.fillStyle = col.accent;
        c.fill();
        c.fillStyle = col.ink;
        c.font = "bold " + g.verdict.size + "px Arial";
        c.textAlign = "center";
        c.textBaseline = "middle";
        g.verdict.lines.forEach((line, i) => c.fillText(line, 0, (i - (g.verdict.lines.length - 1) / 2) * g.lh));
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = p.x - g.H * 0.36 - g.O, x1 = p.x + g.H * 0.36 + g.O, y0 = g.top - Math.max(g.H * 0.31, g.O), y1 = g.bottom + g.O;
      const add = (x, y) => { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); };
      if (g.tagAlpha > 0) g.pts.forEach(q => add(q[0], q[1]));
      if (g.noteAlpha > 0 && g.note.lines.length) {
        add(p.x - g.note.width / 2, g.noteY);
        add(p.x + g.note.width / 2, g.noteY + g.note.height + 20 * g.u);
      }
      if (g.stampAlpha > 0 && g.verdict.lines.length) {
        add(p.x - g.ex * g.stampScale, g.sy - g.ey * g.stampScale);
        add(p.x + g.ex * g.stampScale, g.sy + g.ey * g.stampScale);
      }
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { top: [p.x, g.top], cup: [p.x, g.cy], bottom: [p.x, g.bottom] } };
    }
  };
})();
