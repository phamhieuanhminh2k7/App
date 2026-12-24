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
    var labelW = Math.min(p.w * 0.36, Math.max(90, text.length * 38));
    var x0 = left + 30, x1 = left + p.w - labelW - 50;
    var y0 = top + 150, y1 = top + p.h - 100;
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
  return {
    draw: function(c, p, kit){
      var L = layout(p), s = p.s || 0, f = reveal(s), m = ease(s - 2);
      c.save();
      c.fillStyle = p.col.ink;
      c.fillRect(L.x0 - 6, L.y0 - 40, 6, L.y1 - L.y0 + 46);
      c.fillRect(L.x0 - 6, L.y1, L.x1 - L.x0 + 12, 6);
      c.textBaseline = "top";
      c.font = font(46);
      var room = (L.x1 - L.x0) / 2 - 10;
      c.textAlign = "left";
      c.fillText(String(L.first[2]), L.x0, L.y1 + 28, room);
      c.textAlign = "right";
      c.fillText(String(L.last[2]), L.x1, L.y1 + 28, room);
      if (f > 0 && L.xy.length > 1) {
        var cut = L.x0 + f * (L.x1 - L.x0);
        c.strokeStyle = p.col.accent;
        c.lineWidth = 12;
        c.lineJoin = "round";
        c.lineCap = "round";
        c.beginPath();
        c.moveTo(L.xy[0][0], L.xy[0][1]);
        for (var i = 1; i < L.xy.length; i++) {
          var a = L.xy[i - 1], b = L.xy[i];
          if (b[0] <= cut) { c.lineTo(b[0], b[1]); continue; }
          if (a[0] < cut) {
            var t = (cut - a[0]) / (b[0] - a[0]);
            c.lineTo(cut, a[1] + (b[1] - a[1]) * t);
          }
          break;
        }
        c.stroke();
      }
      if (m > 0 && L.xy.length) {
        var end = L.xy[L.xy.length - 1];
        c.globalAlpha = m;
        c.fillStyle = p.col.accent;
        c.beginPath();
        c.arc(end[0], end[1] - (1 - m) * 90, 24 * m, 0, Math.PI * 2);
        c.fill();
        c.fillStyle = p.col.ink;
        c.textAlign = "left";
        c.textBaseline = "middle";
        c.font = font(62);
        c.fillText(L.text, end[0] + 38, end[1], L.labelW);
      }
      c.restore();
    },
    box: function(p){
      var L = layout(p), m = ease((p.s || 0) - 2);
      var x1 = L.x1 + 6;
      if (m > 0) x1 = L.x1 + 38 + L.labelW;
      return [L.x0 - 6, L.y0 - (m > 0 ? 114 : 40), x1, L.y1 + 80];
    },
    report: function(p){
      var L = layout(p), names = ["axes", "half", "full", "marked"];
      var anchors = { start: [L.x0, L.y1] };
      if (L.xy.length) anchors.last = L.xy[L.xy.length - 1];
      return { state: names[Math.max(0, Math.min(3, Math.round(p.s || 0)))], anchors: anchors };
    }
  };
})();
