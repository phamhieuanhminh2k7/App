KINDS["bars"] = (function(){
  function clamp(v){ return Math.max(0, Math.min(1, v || 0)); }
  function ease(v){ v = clamp(v); return v * v * (3 - 2 * v); }
  function lerp(a, b, k){ return a + (b - a) * k; }
  function font(n){ return "bold " + n + "px sans-serif"; }
  function decs(v){ var t = String(v), i = t.indexOf("."); return i < 0 ? 0 : Math.min(2, t.length - i - 1); }
  function fmt(v, d, unit, compact){
    var a = Math.abs(v), suf = "", t;
    if (compact && a >= 1000) {
      var u = ["K", "M", "B", "T"], i = -1;
      while (a >= 1000 && i < 3) { a /= 1000; i++; }
      suf = u[i];
      t = String(Number(a.toFixed(a < 10 ? 2 : a < 100 ? 1 : 0)));
    } else {
      var q = a.toFixed(d).split(".");
      t = q[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",") + (q[1] ? "." + q[1] : "");
    }
    return (v < 0 && Number(a.toFixed(d)) !== 0 ? "-" : "") + (unit || "") + t + suf;
  }
  function layout(p){
    var items = p.items || [], n = Math.max(1, items.length);
    var left = p.x - p.w / 2, top = p.y - p.h / 2;
    var base = top + p.h - 130, col = (p.w - 20) / n;
    var maxH = Math.max(20, base - top - 280);
    var max = 0, big = 0;
    items.forEach(function(it, i){
      var v = Number(it[1]) || 0;
      if (v > (Number(items[big][1]) || 0)) big = i;
      if (v > max) max = v;
    });
    var bars = items.map(function(it, i){
      var v = Number(it[1]) || 0;
      return { name: String(it[0]), v: v, cx: left + 10 + col * (i + 0.5), h: max > 0 ? Math.max(0, v) / max * maxH : 0 };
    });
    return { left: left, top: top, base: base, col: col, maxH: maxH, big: big, bars: bars };
  }
  function cut(c, t, w){
    if (c.measureText(t).width <= w) return t;
    while (t.length > 1 && c.measureText(t + "…").width > w) t = t.slice(0, -1);
    return t + "…";
  }
  function wrap(c, t, w){
    if (c.measureText(t).width <= w) return [t];
    var words = t.split(" "), first = words[0], i = 1;
    while (i < words.length && c.measureText(first + " " + words[i]).width <= w) first += " " + words[i++];
    var rest = words.slice(i).join(" ");
    if (c.measureText(first).width > w) {
      var k = first.length;
      while (k > 1 && c.measureText(t.slice(0, k)).width > w) k--;
      first = t.slice(0, k);
      rest = t.slice(k).trim();
    }
    return rest ? [first, cut(c, rest, w)] : [first];
  }
  return {
    draw: function(c, p, kit){
      var L = layout(p), s = p.s || 0;
      var g = ease(s), hi = ease(s - 1), fade = ease(s - 2);
      c.save();
      c.textAlign = "center";
      c.textBaseline = "alphabetic";
      var room = L.col - 8;
      c.font = font(40);
      var compact = L.bars.some(function(b){ return c.measureText(fmt(b.v, decs(b.v), p.unit)).width > room; });
      var size = 52;
      c.font = font(size);
      while (size > 40 && L.bars.some(function(b){ return c.measureText(fmt(b.v, decs(b.v), p.unit, compact)).width > room; })) {
        size -= 2;
        c.font = font(size);
      }
      var bw = Math.min(L.col * 0.68, 210);
      L.bars.forEach(function(b, i){
        var isBig = i === L.big;
        var a = isBig ? 1 : lerp(1, 0.25, fade);
        var h = b.h * g;
        if (h > 0) {
          c.globalAlpha = a;
          c.fillStyle = p.col.second;
          c.fillRect(b.cx - bw / 2, L.base - h, bw, h);
          if (isBig && hi > 0) {
            c.globalAlpha = hi;
            c.fillStyle = p.col.accent;
            c.fillRect(b.cx - bw / 2, L.base - h, bw, h);
          }
        }
        c.globalAlpha = 1;
        c.fillStyle = p.col.ink;
        c.font = font(42);
        wrap(c, b.name, room).forEach(function(line, j){
          c.fillText(line, b.cx, L.base + 56 + j * 48, room);
        });
        if (g > 0 && !isBig) {
          c.globalAlpha = g * a;
          c.font = font(size);
          c.fillText(fmt(b.v * g, decs(b.v), p.unit, compact), b.cx, L.base - h - 16, room);
        }
      });
      c.globalAlpha = 1;
      c.fillStyle = p.col.ink;
      c.fillRect(L.left + 10, L.base, p.w - 20, 6);
      var B = L.bars[L.big];
      if (B && g > 0) {
        var text = fmt(B.v * g, decs(B.v), p.unit, compact && fade < 0.5);
        var full = fmt(B.v, decs(B.v), p.unit);
        var large = 150;
        c.font = font(large);
        var fw = c.measureText(full).width;
        if (fw > p.w - 40) large = Math.max(40, Math.floor(large * (p.w - 40) / fw));
        var fs = lerp(size, large, fade);
        c.font = font(fs);
        var limit = lerp(room, p.w - 40, fade);
        var tw = Math.min(limit, c.measureText(text).width);
        var x = Math.max(L.left + tw / 2 + 4, Math.min(L.left + p.w - tw / 2 - 4, B.cx));
        c.globalAlpha = g;
        c.fillStyle = p.col.ink;
        c.fillText(text, x, L.base - B.h * g - 16 - 90 * fade, limit);
      }
      c.restore();
    },
    box: function(p){
      var L = layout(p), s = p.s || 0, g = ease(s), fade = ease(s - 2);
      var y0 = L.base;
      if (g > 0) y0 = L.base - L.maxH * g - 60 - fade * 180;
      return [L.left + 10, Math.max(L.top, y0), L.left + p.w - 10, Math.min(L.top + p.h, L.base + 118)];
    },
    report: function(p){
      var L = layout(p), s = p.s || 0, g = ease(s), B = L.bars[L.big];
      var names = ["axis", "grown", "biggest", "alone"];
      var anchors = { floor: [p.x, L.base] };
      if (B) anchors.biggest = [B.cx, L.base - B.h * g];
      return { state: names[Math.max(0, Math.min(3, Math.round(s)))], anchors: anchors };
    }
  };
})();
