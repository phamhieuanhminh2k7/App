KINDS["line"] = (function(){
  function clamp(v){ return Math.max(0, Math.min(1, v || 0)); }
  function ease(v){ v = clamp(v); return v * v * (3 - 2 * v); }
  function font(n){ return "bold " + n + "px sans-serif"; }
  function fmt(v, unit){
    var t = String(Number(Math.abs(v).toFixed(2))).split(".");
    return (v < 0 ? "-" : "") + (unit || "") + t[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",") + (t[1] ? "." + t[1] : "");
  }
  function layout(p){
    var pts = (p.points || []).map(function(q){ return [Number(q[0]), Number(q[1]) || 0, q[0]]; });
    pts.sort(function(a, b){ return a[0] - b[0]; });
    var left = p.x - p.w / 2, top = p.y - p.h / 2;
    var last = pts[pts.length - 1] || [0, 0, ""];
    var first = pts[0] || last;
    var text = fmt(last[1], p.unit);
    var labelW = Math.min(p.w * 0.38, Math.max(200, text.length * 48 + 40));
    var x0 = left + 24, x1 = left + p.w - labelW - 60;
    var y0 = top + 110, y1 = top + p.h - 130;
    var lo = 0, hi = 0;
    pts.forEach(function(q){ lo = Math.min(lo, q[1]); hi = Math.max(hi, q[1]); });
    var span = hi - lo || 1, years = last[0] - first[0] || 1;
    var xy = pts.map(function(q){
      return [x0 + (q[0] - first[0]) / years * (x1 - x0), y1 - (q[1] - lo) / span * (y1 - y0)];
    });
    return { left: left, top: top, x0: x0, x1: x1, y0: y0, y1: y1, xy: xy, first: first, last: last, text: text, labelW: labelW };
  }
  function reveal(s){
    return 0.5 * ease(s) + 0.5 * ease(s - 1);
  }
  function mark(L, m){
    var end = L.xy[L.xy.length - 1];
    var k = 0.6 + 0.4 * m;
    var bw = L.labelW * k, bh = 150 * k;
    var cy = Math.max(L.y0 - 40 + bh / 2, Math.min(L.y1 - bh / 2 - 16, end[1]));
    return { end: end, r: 44 * m, dotY: end[1] - (1 - m) * 90, bx: end[0] + 56, by: cy - bh / 2, bw: bw, bh: bh, k: k };
  }
  return {
    draw: function(c, p, kit){
      var L = layout(p), s = p.s || 0, f = reveal(s), m = ease(s - 2), i;
      var W = L.x1 - L.x0, H = L.y1 - L.y0;
      c.save();
      var base = c.globalAlpha;
      c.fillStyle = p.col.paper;
      c.globalAlpha = base * 0.1;
      c.fillRect(L.x0, L.y0 - 40, W, H + 40);
      c.globalAlpha = base * 0.28;
      for (i = 0; i < 3; i++) c.fillRect(L.x0, L.y0 + H * i / 3, W, 6);
      c.globalAlpha = base;
      c.fillRect(L.x0 - 14, L.y0 - 40, 14, H + 54);
      c.fillRect(L.x0 - 14, L.y1, W + 20, 14);
      c.textBaseline = "alphabetic";
      c.font = font(60);
      var room = W / 2 - 12;
      c.textAlign = "left";
      c.fillText(String(L.first[2]), L.x0, L.y1 + 104, room);
      c.textAlign = "right";
      c.fillText(String(L.last[2]), L.x1, L.y1 + 104, room);
      if (f > 0 && L.xy.length > 1) {
        var cut = L.x0 + f * W;
        var path = [L.xy[0]];
        for (i = 1; i < L.xy.length; i++) {
          var a = L.xy[i - 1], b = L.xy[i];
          if (b[0] <= cut) { path.push(b); continue; }
          if (a[0] < cut) {
            var t = (cut - a[0]) / (b[0] - a[0]);
            path.push([cut, a[1] + (b[1] - a[1]) * t]);
          }
          break;
        }
        if (m > 0) {
          c.globalAlpha = base * 0.45 * m;
          c.fillStyle = p.col.accent;
          c.beginPath();
          c.moveTo(path[0][0], L.y1);
          path.forEach(function(q){ c.lineTo(q[0], q[1]); });
          c.lineTo(path[path.length - 1][0], L.y1);
          c.closePath();
          c.fill();
          c.globalAlpha = base;
        }
        c.strokeStyle = p.col.accent;
        c.lineWidth = 16;
        c.lineJoin = "round";
        c.lineCap = "round";
        c.beginPath();
        c.moveTo(path[0][0], path[0][1]);
        for (i = 1; i < path.length; i++) c.lineTo(path[i][0], path[i][1]);
        c.stroke();
      }
      if (m > 0 && L.xy.length) {
        var M = mark(L, m);
        c.globalAlpha = base * m;
        c.fillStyle = p.col.paper;
        c.fillRect(M.bx, M.by, M.bw, M.bh);
        c.beginPath();
        c.arc(M.end[0], M.dotY, M.r, 0, Math.PI * 2);
        c.fill();
        c.fillStyle = p.col.accent;
        c.beginPath();
        c.arc(M.end[0], M.dotY, M.r * 0.65, 0, Math.PI * 2);
        c.fill();
        c.fillStyle = p.col.ink;
        c.textAlign = "center";
        c.textBaseline = "middle";
        c.font = font(Math.round(84 * M.k));
        c.fillText(L.text, M.bx + M.bw / 2, M.by + M.bh / 2, M.bw - 32);
      }
      c.restore();
    },
    box: function(p){
      var L = layout(p), m = ease((p.s || 0) - 2);
      var x0 = L.x0 - 14, y0 = L.y0 - 40, x1 = L.x1 + 6, y1 = L.y1 + 106;
      if (m > 0 && L.xy.length) {
        var M = mark(L, m);
        x1 = Math.max(x1, M.bx + M.bw, M.end[0] + M.r);
        y0 = Math.min(y0, M.dotY - M.r);
      }
      return [x0, y0, x1, y1];
    },
    report: function(p){
      var L = layout(p), names = ["axes", "half", "full", "marked"];
      var anchors = { start: [L.x0, L.y1] };
      if (L.xy.length) anchors.last = L.xy[L.xy.length - 1];
      return { state: names[Math.max(0, Math.min(3, Math.round(p.s || 0)))], anchors: anchors };
    }
  };
})();
