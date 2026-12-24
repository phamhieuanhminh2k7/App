// manager's code: turns the three role files into what is on screen at second t. No drawing is done by a role in code.
(function (root) {
  const C = { paper: '#f3ead8', ink: '#2b2a27', skin: '#e8b894', dress: '#35506b', hair_young: '#6b4226', hair_mid: '#80685a', hair_old: '#c9c6c0', gold: '#d9a520' };
  const YEARS = [1867, 1891, 1903, 1911, 1934], PX = 90, LINE = 1450, SCALE = 1.6, DUR = 20;
  const ease = u => u * u * (3 - 2 * u);
  function camera(stops, t) {
    let i = 0;
    for (let k = 0; k < stops.length; k++) if (t >= stops[k].arrive) i = k;
    const s = stops[i], n = stops[i + 1];
    if (n && t > s.leave) { const u = (t - s.leave) / (n.arrive - s.leave); return { year: s.year + (n.year - s.year) * ease(u), stage: u < 0.5 ? i : i + 1, moving: true, at: -1 }; }
    return { year: s.year, stage: i, moving: false, at: i };
  }
  function frame(F, t) {
    const cam = camera(F.travel.stops, t), ops = [{ kind: 'rect', tag: 'bg', x: 0, y: 0, w: 1080, h: 1920, colour: 'paper' }];
    const X = y => 540 + (y - cam.year) * PX;
    ops.push({ kind: 'rect', tag: 'line', x: 0, y: LINE - 4, w: 1080, h: 8, colour: 'ink' });
    for (let y = 1867; y <= 1934; y++) {
      const big = YEARS.includes(y), x = X(y), r = big ? 22 : 0;
      if (x < 22 || x > 1058) continue;
      ops.push(big ? { kind: 'circle', tag: 'dot' + y, x, y: LINE, r, colour: 'gold' } : { kind: 'rect', tag: 'tick', x: x - 2, y: LINE + 6, w: 4, h: 22, colour: 'ink' });
    }
    const st = F.figure.stages[cam.stage], bob = cam.moving ? -Math.abs(Math.sin(t * 9)) * 14 : 0;
    const P = (x, y) => [540 + x * SCALE, LINE - 10 + y * SCALE + bob];
    for (const s of st.shapes) {
      if (s.part === 'prop' && (cam.moving || t < st.prop_at)) continue;
      const o = { kind: s.kind, tag: 'fig', stage: cam.stage, part: s.part, id: s.id, colour: s.colour };
      if (s.kind === 'circle') { [o.x, o.y] = P(s.x, s.y); o.r = s.r * SCALE; }
      else if (s.kind === 'rect') { [o.x, o.y] = P(s.x, s.y); o.w = s.w * SCALE; o.h = s.h * SCALE; }
      else if (s.kind === 'line') { [o.x, o.y] = P(s.x, s.y); [o.x2, o.y2] = P(s.x2, s.y2); o.width = (s.width || 10) * SCALE; }
      else if (s.kind === 'poly') { o.pts = (s.pts || []).map(p => P(p[0], p[1])); }
      ops.push(o);
    }
    if (cam.at >= 0) {
      const s = F.travel.stops[cam.at], a = Math.max(0, Math.min(1, Math.min((t - s.arrive) / 0.2 + 0.2, (s.leave - t) / 0.2 + 0.2)));
      const line = (F.words.labels.find(l => l.year === s.year) || {}).line || '';
      ops.push({ kind: 'text', tag: 'label', year: s.year, text: String(s.year), x: 540, y: 520, size: 150, colour: 'ink', alpha: a });
      ops.push({ kind: 'text', tag: 'label', year: s.year, text: line, x: 540, y: 660, size: 72, colour: 'ink', alpha: a });
    }
    return ops;
  }
  function paint(ctx, ops) {
    for (const o of ops) {
      ctx.globalAlpha = o.alpha === undefined ? 1 : o.alpha; ctx.fillStyle = ctx.strokeStyle = C[o.colour];
      ctx.beginPath();
      if (o.kind === 'rect') ctx.fillRect(o.x, o.y, o.w, o.h);
      else if (o.kind === 'circle') { ctx.arc(o.x, o.y, o.r, 0, 7); ctx.fill(); }
      else if (o.kind === 'line') { ctx.lineWidth = o.width; ctx.lineCap = 'round'; ctx.moveTo(o.x, o.y); ctx.lineTo(o.x2, o.y2); ctx.stroke(); }
      else if (o.kind === 'poly') { o.pts.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); ctx.closePath(); ctx.fill(); }
      else { ctx.font = `bold ${o.size}px Georgia`; ctx.textAlign = 'center'; ctx.fillText(o.text, o.x, o.y); }
    }
    ctx.globalAlpha = 1;
  }
  const api = { frame, paint, C, YEARS, DUR };
  if (typeof module !== 'undefined') module.exports = api; else root.STAGE = api;
})(this);
