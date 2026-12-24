KINDS["carfix"] = (function(){
  const names = ["fine", "broken", "billed", "covered"];
  const EDGE = 16;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const font = z => "bold " + z + "px Arial";
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.95 : /[ilIj.,:;'!| ]/.test(ch) ? 0.34 : /[A-Z]/.test(ch) ? 0.76 : 0.63), 0);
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
      z = Math.max(40, z - 2);
    }
    return { lines, z, wide: Math.max(0, ...lines.map(t => em(t) * z)), high: lines.length * z * 1.1 };
  };
  const write = (c, f, x, y) => {
    c.font = font(f.z); c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };
  const geo = p => {
    const w = p.w, h = p.h, T = p.y - h / 2, s = clamp(p.s, 0, 3), t = p.t || 0;
    const open = ease(ramp(s, 0.1, 0.8)) * (1 - ease(ramp(s, 2.05, 2.5)));
    const tilt = ease(ramp(s, 0.25, 0.9)) * (1 - ease(ramp(s, 2.1, 2.55)));
    const roll = ease(ramp(s, 2.6, 3));
    const u = Math.min(w * 0.84, h * 0.85) / 100;
    const gy = T + h - EDGE - 12;
    const dx = roll * Math.sin(t * 1.4) * 3 * u;
    const cx = p.x + dx;
    const ang = 0.075 * tilt;
    const world = ([x, y]) => {
      const a = x + 29, b = y + 10;
      return [cx + (-29 + a * Math.cos(ang) - b * Math.sin(ang)) * u, gy + (-10 + a * Math.sin(ang) + b * Math.cos(ang)) * u];
    };
    const lift = -0.72 * open;
    const hinge = ([x, y]) => {
      const a = x - 19, b = y + 28;
      return [19 + a * Math.cos(lift) - b * Math.sin(lift), -28 + a * Math.sin(lift) + b * Math.cos(lift)];
    };
    const body = [[-50,-11],[-50,-26],[-45,-28],[-35,-29],[-26,-43],[-22,-45],[5,-45],[9,-43],[19,-28],[22,-22],[48,-22],[50,-20],[50,-11],[46,-8],[-46,-8]].map(world);
    const hood = [[19,-28],[44,-27],[50,-23],[50,-20],[46,-22],[22,-22]].map(q => world(hinge(q)));
    const engine = [[26,-21],[26,-26],[32,-26],[32,-27],[38,-27],[38,-26],[42,-26],[42,-21]].map(world);
    const R = 10 * u;
    const spin = roll * (ramp(s, 2.6, 3) * 4 + dx / R);
    const wheels = [
      { x: cx - 29 * u, y: gy - R, rx: R, ry: R, lean: 0 },
      { x: cx + (31 + 2 * tilt) * u, y: gy - R * (1 - 0.24 * tilt), rx: R * (1 + 0.08 * tilt), ry: R * (1 - 0.24 * tilt), lean: 0 }
    ];
    const smoke = ramp(s, 0.45, 1) * (1 - ramp(s, 2.05, 2.55));
    const puffs = [];
    if (smoke > 0) {
      const src = world([35, -31]);
      for (let i = 0; i < 3; i++) {
        const v = (((t * 0.22 + i / 3) % 1) + 1) % 1;
        const r = (3 + 3.5 * v) * u * (0.5 + 0.5 * smoke);
        puffs.push({ x: src[0] + (Math.sin(v * 5 + i) * 3 + v * 3) * u, y: src[1] - v * 30 * u * smoke, r, a: smoke * Math.min(1, v * 6, (1 - v) * 2.5) });
      }
    }
    const tagF = wrap(p.day, Math.min(76, h * 0.068), w * 0.8, h * 0.1);
    const tagW = Math.min(w - 2 * EDGE - 8, Math.max(w * 0.36, tagF.wide + 90));
    const tagH = Math.max(h * 0.11, tagF.high + 34);
    const tag = { f: tagF, w: tagW, h: tagH, x: p.x, y: T + EDGE + 6 + tagH / 2 };
    const bw = w * 0.72, bh = h * 0.38;
    const top = Math.max(T + h * 0.19, tag.y + tagH / 2 + 2 * EDGE + 4);
    const come = ramp(s, 1.2, 1.95);
    const bill = {
      x: p.x, y: top + bh / 2 - (1 - ease(come)) * (bh * 0.075 + 10),
      w: bw, h: bh, k: 0.85 + 0.15 * ease(come), a: ramp(come, 0, 0.5),
      price: wrap(p.price, Math.min(128, h * 0.11), bw - 80, bh * 0.32)
    };
    const v = ramp(s, 2.45, 2.9);
    const sf = wrap(p.stamp, Math.min(100, h * 0.088), bw * 0.64, bh * 0.24);
    const stamp = { f: sf, w: Math.min(bw * 0.76, sf.wide + 64), h: sf.high + 26, k: 1 + 0.22 * (1 - ease(v)), a: ramp(v, 0, 0.5) };
    return { s, u, gy, cx, world, body, hood, engine, wheels, spin, puffs, tag, bill, stamp, open, T };
  };
  const poly = (c, pts) => {
    c.beginPath();
    pts.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]));
    c.closePath();
  };
  const oval = (c, q, k) => { c.beginPath(); c.ellipse(q.x, q.y, q.rx * k, q.ry * k, 0, 0, Math.PI * 2); };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, u = g.u;
      c.save();
      c.setLineDash([]); c.lineJoin = "round"; c.lineCap = "round";

      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE;
      for (const pts of [g.body, g.hood, g.engine]) { poly(c, pts); c.stroke(); }
      for (const q of g.wheels) { oval(c, q, 1); c.stroke(); }

      c.fillStyle = col.accent; poly(c, g.body); c.fill();
      c.fillStyle = col.ink; poly(c, g.engine); c.fill();
      c.fillStyle = col.accent; poly(c, g.hood); c.fill();
      c.strokeStyle = col.ink; c.lineWidth = 5; poly(c, g.hood); c.stroke();

      c.fillStyle = col.third;
      for (const win of [[[-31,-30],[-23,-41],[-11,-41],[-11,-30]], [[-6,-41],[6,-41],[13,-30],[-6,-30]]]) {
        poly(c, win.map(g.world)); c.fill();
      }
      c.fillStyle = col.paper;
      poly(c, [[-8,-25],[0,-25],[0,-23],[-8,-23]].map(g.world)); c.fill();
      poly(c, [[45,-19],[49,-19],[49,-15],[45,-15]].map(g.world)); c.fill();

      for (const q of g.wheels) {
        c.fillStyle = col.ink; oval(c, q, 1); c.fill();
        c.strokeStyle = col.paper; c.lineWidth = 6; oval(c, q, 0.92); c.stroke();
        c.fillStyle = col.paper; oval(c, q, 0.48); c.fill();
        c.strokeStyle = col.ink; c.lineWidth = 7;
        for (let i = 0; i < 3; i++) {
          const a = g.spin + i * Math.PI / 3;
          const ex = Math.cos(a) * q.rx * 0.38, ey = Math.sin(a) * q.ry * 0.38;
          c.beginPath(); c.moveTo(q.x - ex, q.y - ey); c.lineTo(q.x + ex, q.y + ey); c.stroke();
        }
      }

      for (const q of g.puffs) {
        if (q.a <= 0) continue;
        c.save(); c.globalAlpha *= q.a;
        c.fillStyle = col.paper;
        c.beginPath(); c.arc(q.x, q.y, q.r, 0, Math.PI * 2); c.fill();
        c.restore();
      }

      const tg = g.tag;
      c.fillStyle = col.paper;
      c.beginPath(); c.roundRect(tg.x - tg.w / 2 - EDGE, tg.y - tg.h / 2 - 6, tg.w + 2 * EDGE, tg.h + 12, 30); c.fill();
      c.strokeStyle = col.ink; c.lineWidth = 5;
      c.beginPath(); c.roundRect(tg.x - tg.w / 2, tg.y - tg.h / 2 + 8, tg.w, tg.h - 16, 20); c.stroke();
      c.fillStyle = col.ink; write(c, tg.f, tg.x, tg.y);

      const b = g.bill;
      if (b.a > 0) {
        c.save(); c.globalAlpha *= b.a;
        c.translate(b.x, b.y); c.scale(b.k, b.k);
        const hw = b.w / 2, hh = b.h / 2;
        const path = () => {
          c.beginPath(); c.moveTo(-hw, -hh); c.lineTo(hw, -hh); c.lineTo(hw, hh - 20);
          for (let i = 1; i <= 16; i++) c.lineTo(hw - i * b.w / 16, i % 2 ? hh : hh - 20);
          c.closePath();
        };
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; path(); c.stroke();
        c.fillStyle = col.paper; path(); c.fill();
        c.fillStyle = col.accent; c.fillRect(-hw + 30, -hh + 24, b.w - 60, 26);
        c.fillStyle = col.ink;
        c.fillRect(-hw + 50, -hh + 74, b.w * 0.56, 12);
        c.fillRect(hw - 50 - b.w * 0.18, -hh + 74, b.w * 0.18, 12);
        write(c, b.price, 0, -b.h * 0.1);
        c.fillRect(-hw + 50, b.h * 0.14, b.w * 0.42, 12);
        c.fillRect(-hw + 50, b.h * 0.25, b.w * 0.6, 12);

        const st = g.stamp;
        if (st.a > 0) {
          c.save(); c.globalAlpha *= st.a;
          c.translate(0, b.h * 0.27); c.rotate(-0.07); c.scale(st.k, st.k);
          const box = () => { c.beginPath(); c.roundRect(-st.w / 2, -st.h / 2, st.w, st.h, 18); };
          c.fillStyle = col.paper; box(); c.fill();
          c.strokeStyle = col.accent; c.lineWidth = 14; box(); c.stroke();
          c.fillStyle = col.ink; write(c, st.f, 0, 0);
          c.restore();
        }
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      const add = (a, b, d, e) => { x0 = Math.min(x0, a); y0 = Math.min(y0, b); x1 = Math.max(x1, d); y1 = Math.max(y1, e); };
      for (const q of g.body.concat(g.hood, g.engine)) add(q[0] - EDGE, q[1] - EDGE, q[0] + EDGE, q[1] + EDGE);
      for (const q of g.wheels) add(q.x - q.rx - EDGE, q.y - q.ry - EDGE, q.x + q.rx + EDGE, q.y + q.ry + EDGE);
      for (const q of g.puffs) if (q.a > 0) add(q.x - q.r, q.y - q.r, q.x + q.r, q.y + q.r);
      const tg = g.tag, b = g.bill;
      add(tg.x - tg.w / 2 - EDGE, tg.y - tg.h / 2 - 6, tg.x + tg.w / 2 + EDGE, tg.y + tg.h / 2 + 6);
      if (b.a > 0) add(b.x - (b.w / 2 + EDGE) * b.k, b.y - (b.h / 2 + EDGE) * b.k, b.x + (b.w / 2 + EDGE) * b.k, b.y + (b.h / 2 + EDGE) * b.k);
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { car: [g.cx, g.gy - 26 * g.u], tag: [g.tag.x, g.tag.y], bill: [g.bill.x, g.bill.y] } };
    }
  };
})();
