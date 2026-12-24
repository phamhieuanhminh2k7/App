KINDS["new_map09_plain2"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ridge = [[-470, 500], [-300, 190], [-200, 300], [-40, 130], [130, 330], [270, 210], [470, 500]];
  const houses = [[20, 70, 130], [100, 90, 250], [200, 70, 180], [280, 80, 110]];
  const path = [[40, 390], [360, 200], [-20, -40], [180, -252]];
  const geo = p => ({ k: Math.min(p.w / 960, p.h / 1100) });
  const at = t => {
    const u = 1 - t;
    return [0, 1].map(i => u * u * u * path[0][i] + 3 * u * u * t * path[1][i] + 3 * u * t * t * path[2][i] + t * t * t * path[3][i]);
  };
  const ridgeY = x => {
    for (let i = 1; i < ridge.length; i++) {
      const a = ridge[i - 1], b = ridge[i];
      if (x <= b[0]) return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]);
    }
    return 500;
  };
  const trace = (c, to) => {
    c.beginPath();
    for (let i = 0; i <= 60; i++) {
      const q = at(to * i / 60);
      if (i) c.lineTo(q[0], q[1]); else c.moveTo(q[0], q[1]);
    }
  };
  return {
    draw(c, p) {
      const col = p.col, k = geo(p).k, s = clamp(p.s, 0, 1), t = p.t || 0;
      const flow = 0.08 + 0.92 * s, arrived = clamp((s - 0.8) / 0.2, 0, 1);
      c.save();
      c.translate(p.x, p.y);
      c.scale(k, k);
      c.lineJoin = "round";
      c.lineCap = "round";

      // mountains
      c.beginPath();
      ridge.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]));
      c.closePath();
      c.fillStyle = col.third;
      c.fill();
      c.strokeStyle = col.paper;
      c.lineWidth = 8;
      c.stroke();

      // rain
      c.strokeStyle = col.accent;
      c.lineWidth = 10;
      for (let i = 0; i < 7; i++) {
        const x = -360 + i * 40, end = ridgeY(x - 8) - 18;
        for (let j = 0; j < 2; j++) {
          const f = (((t * 0.9 + i * 0.37 + j * 0.5) % 1) + 1) % 1;
          const y = 50 + f * (end - 80);
          c.beginPath();
          c.moveTo(x, y);
          c.lineTo(x - 8, Math.min(y + 30, end));
          c.stroke();
        }
      }

      // cloud
      c.fillStyle = col.paper;
      c.beginPath();
      [[-320, -5, 55], [-240, -40, 80], [-160, -10, 60]].forEach(q => {
        c.moveTo(q[0] + q[2], q[1]);
        c.arc(q[0], q[1], q[2], 0, Math.PI * 2);
      });
      c.roundRect(-385, -15, 295, 65, 32);
      c.fill();

      // tunnel and water
      c.strokeStyle = col.paper;
      c.lineWidth = 54;
      trace(c, 1);
      c.stroke();
      c.strokeStyle = col.ink;
      c.lineWidth = 36;
      c.stroke();
      c.strokeStyle = col.accent;
      c.lineWidth = 28;
      trace(c, flow);
      c.stroke();
      const head = at(flow);
      c.fillStyle = col.accent;
      c.beginPath();
      c.arc(head[0], head[1], 25, 0, Math.PI * 2);
      c.fill();

      // city
      houses.forEach(h => {
        c.fillStyle = col.paper;
        c.fillRect(h[0], -250 - h[2], h[1], h[2]);
        for (let y = -250 - h[2] + 22; y < -290; y += 48) {
          for (let x = h[0] + 14; x + 16 <= h[0] + h[1] - 10; x += 32) {
            c.fillStyle = col.ink;
            c.fillRect(x, y, 16, 24);
            c.save();
            c.globalAlpha *= arrived;
            c.fillStyle = col.accent;
            c.fillRect(x, y, 16, 24);
            c.restore();
          }
        }
      });
      c.restore();
    },
    box(p) {
      const k = geo(p).k;
      return [p.x - 474 * k, p.y - 500 * k, p.x + 474 * k, p.y + 504 * k];
    },
    report(p) {
      const k = geo(p).k;
      return {
        state: p.s < 0.5 ? "first" : "second",
        anchors: { city: [p.x + 180 * k, p.y - 375 * k], mountains: [p.x - 40 * k, p.y + 130 * k] }
      };
    }
  };
})();