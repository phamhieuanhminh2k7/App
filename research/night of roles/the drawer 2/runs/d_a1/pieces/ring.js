KINDS["ring"] = (function(){
  function clamp(v){ return Math.max(0, Math.min(1, v || 0)); }
  function ease(v){ v = clamp(v); return v * v * (3 - 2 * v); }
  function lerp(a, b, k){ return a + (b - a) * k; }
  function font(n){ return "bold " + n + "px sans-serif"; }
  function layout(p){
    var s = p.s || 0, k = ease(s - 2), pull = ease(s - 1);
    var left = p.x - p.w / 2, top = p.y - p.h / 2;
    var share = clamp((Number(p.percent) || 0) / 100);
    var R0 = Math.max(40, Math.min(p.w * 0.36, (p.h - 270) / 2.24));
    var R1 = Math.min(p.w * 0.165, p.h * 0.3);
    var cy0 = top + 20 + R0 * 1.12;
    var R = lerp(R0, R1, k);
    var cx = lerp(p.x, left + p.w * 0.2, k), cy = lerp(cy0, p.y, k);
    var d = share < 0.999 && share > 0 ? R * 0.11 * pull : 0;
    var a0 = -Math.PI / 2;
    var mid = a0 + share * Math.PI;
    return {
      left: left, top: top, k: k, share: share, fill: ease(s), R: R, R0: R0, cx: cx, cy: cy, a0: a0,
      dx: Math.cos(mid) * d, dy: Math.sin(mid) * d,
      tx: lerp(p.x, left + p.w * 0.7, k), ty: lerp(cy0, p.y - 40, k),
      lx: lerp(p.x, left + p.w * 0.7, k), ly: lerp(cy0 + R0 * 1.12 + 70, p.y + 140, k),
      colW: p.w * 0.56
    };
  }
  function wrap(c, t, w){
    var words = String(t).split(/\s+/), lines = [], cur = "";
    words.forEach(function(word){
      var next = cur ? cur + " " + word : word;
      if (c.measureText(next).width <= w) { cur = next; return; }
      if (cur) lines.push(cur);
      cur = word;
      while (cur.length > 1 && c.measureText(cur).width > w) {
        var n = cur.length - 1;
        while (n > 1 && c.measureText(cur.slice(0, n)).width > w) n--;
        lines.push(cur.slice(0, n));
        cur = cur.slice(n);
      }
    });
    if (cur) lines.push(cur);
    if (lines.length > 3) {
      lines = lines.slice(0, 3);
      var last = lines[2];
      while (last.length > 1 && c.measureText(last + "…").width > w) last = last.slice(0, -1);
      lines[2] = last + "…";
    }
    return lines;
  }
  function sector(c, x, y, R, a, b){
    c.beginPath();
    c.arc(x, y, R, a, b, false);
    c.arc(x, y, R * 0.68, b, a, true);
    c.closePath();
    c.fill();
  }
  return {
    draw: function(c, p, kit){
      var L = layout(p);
      var sweep = L.share * L.fill * Math.PI * 2;
      var end = L.a0 + sweep;
      c.save();
      if (Math.PI * 2 - sweep > 0.0001) {
        c.globalAlpha = 0.42;
        c.fillStyle = p.col.paper;
        sector(c, L.cx, L.cy, L.R, end, L.a0 + Math.PI * 2);
      }
      c.globalAlpha = 1;
      if (sweep > 0.0001) {
        c.fillStyle = p.col.accent;
        sector(c, L.cx + L.dx, L.cy + L.dy, L.R, L.a0, end);
      }
      c.textAlign = "center";
      c.textBaseline = "middle";
      c.fillStyle = p.col.paper;
      if (L.fill > 0) {
        var v = Number(p.percent) || 0;
        var dec = v % 1 ? 1 : 0;
        var full = v.toFixed(dec) + "%";
        c.font = font(100);
        var w100 = c.measureText(full).width;
        var small = Math.max(40, Math.min(L.R0 * 0.45, L.R0 * 1.2 / w100 * 100));
        var large = Math.max(40, Math.min(280, p.h * 0.24, (L.colW - 10) / w100 * 100));
        c.font = font(lerp(small, large, L.k));
        c.globalAlpha = L.fill;
        c.fillText((v * L.fill).toFixed(dec) + "%", L.tx, L.ty);
      }
      c.globalAlpha = 1;
      c.font = font(48);
      wrap(c, p.label || "", L.colW - 10).forEach(function(line, i){
        c.fillText(line, L.lx, L.ly + i * 58, L.colW);
      });
      c.restore();
    },
    box: function(p){
      var L = layout(p);
      var x0 = Math.min(L.cx - L.R + Math.min(0, L.dx), L.lx - L.colW / 2);
      var x1 = Math.max(L.cx + L.R + Math.max(0, L.dx), L.lx + L.colW / 2);
      var y0 = Math.min(L.cy - L.R + Math.min(0, L.dy), L.ty - 140 * L.k);
      var y1 = Math.max(L.cy + L.R + Math.max(0, L.dy), L.ly + 145);
      return [Math.max(L.left, x0), Math.max(L.top, y0), Math.min(L.left + p.w, x1), Math.min(L.top + p.h, y1)];
    },
    report: function(p){
      var L = layout(p), names = ["empty", "filled", "apart", "beside"];
      return {
        state: names[Math.max(0, Math.min(3, Math.round(p.s || 0)))],
        anchors: { ring: [L.cx, L.cy], percent: [L.tx, L.ty], label: [L.lx, L.ly] }
      };
    }
  };
})();
