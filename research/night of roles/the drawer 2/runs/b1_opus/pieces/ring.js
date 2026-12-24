KINDS["ring"] = (function(){
  const names = ["empty", "filled", "apart", "beside"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const mixN = (a, b, u) => a + (b - a) * u;
  const ease = u => u * u * (3 - 2 * u);
  const seg = (s, a, b) => ease(clamp((s - a) / (b - a), 0, 1));
  const rgb = h => { h = String(h).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16) || 0); };
  const mix = (a, b, u) => { const A = rgb(a), B = rgb(b); return "rgb(" + A.map((v, i) => Math.round(mixN(v, B[i], u))).join(",") + ")"; };
  const lum = h => { const v = rgb(h); return v[0] * 0.3 + v[1] * 0.59 + v[2] * 0.11; };
  const front = col => Math.abs(lum(col.paper) - lum(col.ground)) >= Math.abs(lum(col.ink) - lum(col.ground)) ? col.paper : col.ink;
  let mc;
  const wide = (t, size) => {
    if (mc === undefined) { try { mc = document.createElement("canvas").getContext("2d"); } catch (e) { mc = null; } }
    if (!mc) return t.length * size * 0.6;
    mc.font = "bold 100px Arial"; return mc.measureText(t).width * size / 100;
  };
  const cut = (t, w, size) => { if (wide(t, size) <= w) return t; while (t.length > 1 && wide(t + "…", size) > w) t = t.slice(0, -1); return t.trim() + "…"; };
  const wrap = (text, w, size) => {
    const out = []; let line = "";
    text.split(/\s+/).filter(Boolean).forEach(word => {
      const next = line ? line + " " + word : word;
      if (line && wide(next, size) > w) { out.push(line); line = word; } else line = next;
    });
    if (line) out.push(line);
    return out;
  };
  const setLabel = (text, w) => {
    for (let m = 1; m <= 3; m++) for (let size = 64; size >= (m < 3 ? 48 : 42); size -= 2) {
      const lines = wrap(text, w, size);
      if (lines.length <= m && lines.every(l => wide(l, size) <= w)) return { lines, size };
    }
    const all = wrap(text, w, 42), lines = all.slice(0, 3);
    if (all.length > 3) lines[2] = all.slice(2).join(" ");
    return { lines: lines.map(l => cut(l, w, 42)), size: 42 };
  };
  const geo = p => {
    const s = clamp(p.s, 0, 3), P = clamp(Number(p.percent) || 0, 0, 100), dec = P % 1 ? 1 : 0;
    const x0 = p.x - p.w * 0.49, x1 = p.x + p.w * 0.49, h = p.h * 0.97;
    const em = wide(P.toFixed(dec) + "%", 100) / 100;
    // last state: ring left, words right
    const R3 = Math.min(p.w * 0.19, h * 0.3), rx3 = x0 + R3 * 1.12, colL = rx3 + R3 * 1.12 + p.w * 0.03, CW = x1 - colL, tx3 = (colL + x1) / 2;
    const lab = setLabel(String(p.label || ""), CW), n = lab.lines.length, L3 = lab.size;
    const P3 = Math.min(CW / em, h * 0.4), gap3 = P3 * 0.16, tot3 = P3 * 0.74 + gap3 + n * L3 * 1.2, top3 = p.y - tot3 / 2;
    const pb3 = top3 + P3 * 0.74, lt3 = pb3 + gap3;
    // first states: ring in the middle, label under it; same line breaks in both places
    const longest = Math.max(1, ...lab.lines.map(l => wide(l, 100))) / 100;
    const L1 = Math.max(L3, Math.min(84, L3 * 1.35, p.w * 0.94 / longest)), gap1 = h * 0.025, block = n * L1 * 1.2;
    const R1 = Math.max(40, Math.min(p.w * 0.42, (h - block - gap1) / 2.24)), tot1 = R1 * 2.24 + gap1 + block, top1 = p.y - tot1 / 2;
    const ry1 = top1 + R1 * 1.12, ri = R1 * 0.7, P1 = Math.max(42, Math.min(ri * 0.78, ri * 1.35 / em)), pb1 = ry1 + P1 * 0.36, lt1 = top1 + R1 * 2.24 + gap1;
    const u = seg(s, 2, 2.75), v = seg(s, 2.2, 3), g = seg(s, 0, 1), pull = seg(s, 1, 2);
    const R = mixN(R1, R3, u), rx = mixN(p.x, rx3, u), ry = mixN(ry1, p.y, u), f = P / 100 * g, mid = -Math.PI / 2 + Math.PI * f;
    const d = R * 0.09 * pull * (1 + 0.08 * Math.sin((p.t || 0) * 2));
    return { s, R, rx, ry, f, mid, d, pull, th: R * 0.3, sx: rx + Math.cos(mid) * d, sy: ry + Math.sin(mid) * d,
      text: (P * g).toFixed(dec) + "%", on: clamp(s / 0.25, 0, 1), ps: mixN(P1, P3, v), tx: mixN(p.x, tx3, v), pb: mixN(pb1, pb3, v),
      lines: lab.lines, ls: mixN(L1, L3, v), lt: mixN(lt1, lt3, v), room: mixN(p.w * 0.96, CW, v), longest };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, fg = front(col), A = -Math.PI / 2, T = Math.PI * 2, rad = g.R - g.th / 2;
      const arc = (x, y, a, b) => { c.beginPath(); c.arc(x, y, rad, A + T * a, A + T * b); c.stroke(); };
      c.save();
      c.lineCap = "butt"; c.lineWidth = g.th; c.strokeStyle = mix(col.ground, fg, 0.3);
      if (g.f < 1) arc(g.rx, g.ry, g.f, 1);
      if (g.f > 0) {
        c.globalAlpha = 0.3; arc(g.rx, g.ry, 0, g.f); c.globalAlpha = 1;       // the place the slice came from
        c.strokeStyle = col.accent; arc(g.sx, g.sy, 0, g.f);
        c.lineWidth = g.th * 0.1; c.strokeStyle = "rgba(255,255,255,0.22)";    // light along the outer side
        c.beginPath(); c.arc(g.sx, g.sy, g.R - g.th * 0.14, A, A + T * g.f); c.stroke();
        c.strokeStyle = "rgba(0,0,0,0.14)";                                    // shade along the inner side
        c.beginPath(); c.arc(g.sx, g.sy, g.R - g.th * 0.95, A, A + T * g.f); c.stroke();
      }
      c.fillStyle = fg; c.textAlign = "center"; c.textBaseline = "alphabetic";
      if (g.on > 0) {
        c.globalAlpha = g.on; c.font = "bold " + g.ps + "px Arial";
        c.fillText(g.text, g.tx, g.pb, g.room); c.globalAlpha = 1;
      }
      c.font = "bold " + g.ls + "px Arial";
      g.lines.forEach((l, i) => c.fillText(l, g.tx, g.lt + g.ls * (0.92 + 1.2 * i), g.room));
      c.restore();
    },
    box(p) {
      const g = geo(p), b = [g.rx - g.R, g.ry - g.R, g.rx + g.R, g.ry + g.R];
      const add = (x0, y0, x1, y1) => { b[0] = Math.min(b[0], x0); b[1] = Math.min(b[1], y0); b[2] = Math.max(b[2], x1); b[3] = Math.max(b[3], y1); };
      if (g.f > 0) add(g.sx - g.R, g.sy - g.R, g.sx + g.R, g.sy + g.R);
      if (g.on > 0) { const w = Math.min(g.room, wide(g.text, g.ps)) / 2; add(g.tx - w, g.pb - g.ps * 0.74, g.tx + w, g.pb + g.ps * 0.03); }
      if (g.lines.length) { const w = Math.min(g.room, g.longest * g.ls) / 2; add(g.tx - w, g.lt, g.tx + w, g.lt + g.lines.length * g.ls * 1.2); }
      return b;
    },
    report(p) {
      const g = geo(p), r = g.R - g.th / 2;
      return { state: names[Math.round(g.s)], anchors: {
        ring: [g.rx, g.ry], slice: [g.sx + Math.cos(g.mid) * r, g.sy + Math.sin(g.mid) * r],
        percent: [g.tx, g.pb - g.ps * 0.36], label: [g.tx, g.lt + g.lines.length * g.ls * 0.6] } };
    }
  };
})();
