KINDS["new_map18_plain10"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const names = ["first", "second"];
  const land = [[-440,300],[-300,220],[-170,190],[-20,130],[170,150],[330,200],[440,280],[370,370],[230,400],[120,460],[-80,470],[-190,420],[-330,390]];
  const peaks = [[-150,-60,200,290],[170,-20,200,300],[20,-130,230,350],[-260,80,135,355],[275,90,130,350]];
  const puffs = [[-230,-350,80],[-110,-385,90],[20,-380,100],[150,-375,90],[255,-345,75]];
  const geo = p => ({ k: Math.min(p.w / 960, p.h / 1100), s: clamp(p.s || 0, 0, 1) });
  const ridge = x => {
    let y = 300;
    for (const [px, py, hw, by] of peaks) {
      const d = Math.abs(x - px);
      if (d < hw) y = Math.min(y, py + (by - py) * d / hw);
    }
    return y;
  };
  const path = (c, pts) => {
    c.beginPath();
    pts.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]));
    c.closePath();
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = g.s, t = p.t || 0;
      c.save();
      c.translate(p.x, p.y);
      c.scale(g.k, g.k);
      c.lineJoin = "round";
      c.lineCap = "round";

      path(c, land.map(q => [q[0], q[1] + 30]));
      c.fillStyle = col.second; c.fill();
      c.save(); c.globalAlpha *= 0.45; c.fillStyle = col.ink; c.fill(); c.restore();
      path(c, land);
      c.fillStyle = col.second; c.fill();
      c.strokeStyle = col.paper; c.lineWidth = 7; c.stroke();

      for (const [px, py, hw, by] of peaks) {
        const H = by - py;
        path(c, [[px - hw, by], [px, py], [px + hw, by]]);
        c.fillStyle = col.third; c.fill();
        path(c, [[px, py], [px + hw, by], [px + hw * 0.15, by]]);
        c.save(); c.globalAlpha *= 0.3; c.fillStyle = col.ink; c.fill(); c.restore();
        path(c, [[px - hw, by], [px, py], [px + hw, by]]);
        c.strokeStyle = col.paper; c.lineWidth = 7; c.stroke();
        path(c, [[px, py], [px + hw * 0.3, py + H * 0.3], [px + hw * 0.13, py + H * 0.25], [px, py + H * 0.34], [px - hw * 0.13, py + H * 0.24], [px - hw * 0.3, py + H * 0.3]]);
        c.fillStyle = col.paper; c.fill();
      }

      const flow = clamp((s - 0.4) / 0.6, 0, 1);
      if (flow > 0) {
        const streams = [
          [[10,-10],[-25,70],[15,160],[-35,250],[-20,350],[-60,430]],
          [[-165,45],[-190,130],[-160,200],[-200,290],[-215,370]],
          [[180,85],[150,160],[190,240],[160,310],[175,385]]
        ];
        for (const line of streams) {
          const at = flow * (line.length - 1);
          c.beginPath();
          c.moveTo(line[0][0], line[0][1]);
          for (let i = 1; i < line.length; i++) {
            const f = clamp(at - (i - 1), 0, 1);
            if (f <= 0) break;
            const a = line[i - 1], b = line[i];
            c.lineTo(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f);
          }
          c.strokeStyle = col.ink; c.lineWidth = 24; c.stroke();
          c.strokeStyle = col.accent; c.lineWidth = 15; c.stroke();
        }
      }

      const fall = clamp(s / 0.75, 0, 1);
      if (fall > 0) {
        for (let i = 0; i < 13; i++) {
          const x = -270 + i * 45;
          const top = -300, end = ridge(x) - 8;
          const front = top + (end - top) * fall;
          const shift = (i * 37 + t * 90) % 80;
          for (let y = top - 80 + shift; y < front; y += 80) {
            const a = Math.max(y, top), b = Math.min(y + 42, front);
            if (b <= a) continue;
            c.beginPath();
            c.moveTo(x, a);
            c.lineTo(x, b);
            c.strokeStyle = col.ink; c.lineWidth = 18; c.stroke();
            c.strokeStyle = col.accent; c.lineWidth = 10; c.stroke();
          }
        }
      }

      c.translate(Math.sin(t * 0.8) * 8, 0);
      c.fillStyle = col.paper;
      c.beginPath();
      for (const [x, y, r] of puffs) {
        c.moveTo(x + r, y);
        c.arc(x, y, r, 0, Math.PI * 2);
      }
      c.rect(-230, -350, 485, 75);
      c.fill();
      c.restore();
    },
    box(p) {
      const k = geo(p).k;
      return [p.x - 444 * k, p.y - 480 * k, p.x + 444 * k, p.y + 504 * k];
    },
    report(p) {
      const g = geo(p);
      return {
        state: names[Math.round(g.s)],
        anchors: { peak: [p.x + 20 * g.k, p.y - 130 * g.k], cloud: [p.x, p.y - 380 * g.k] }
      };
    }
  };
})();