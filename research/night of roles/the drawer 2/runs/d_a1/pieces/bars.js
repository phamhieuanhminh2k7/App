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
  function est(t, size){
    var sum = 0;
    for (var i = 0; i < t.length; i++) {
      var ch = t.charAt(i);
      if ("ijlI.,'|!:; ".indexOf(ch) >= 0) sum += 0.32;
      else if ("ft()-".indexOf(ch) >= 0) sum += 0.36;
      else if (ch === "r") sum += 0.42;
      else if ("mwMW@%".indexOf(ch) >= 0) sum += 0.95;
      else if (ch !== ch.toLowerCase() || ch.charCodeAt(0) > 0x2e7f) sum += ch.charCodeAt(0) > 0x2e7f ? 1 : 0.74;
      else sum += 0.62;
    }
    return sum * size;
  }
  function wrap(name, size, w){
    var lines = [], line = "";
    name.split(" ").forEach(function(word){
      var next = line ? line + " " + word : word;
      if (line && est(next, size) > w) { lines.push(line); line = word; }
      else line = next;
    });
    lines.push(line);
    return lines;
  }
  function arrange(names, k, size, W, left, col, force){
    var maxW = Math.min(W - 16, k * col - 16), ok = true, most = 1, ends = [];
    var tags = names.map(function(name, i){
      var lines = wrap(name, size, maxW), tw = 0;
      lines.forEach(function(l){ tw = Math.max(tw, est(l, size)); });
      if (tw > maxW || lines.length > 2) ok = false;
      var w = Math.min(tw, maxW) + 12;
      var cx = left + 10 + col * (i + 0.5);
      var x = Math.max(left + 2, Math.min(left + W - 2 - w, cx - w / 2));
      var row = i % k;
      if (ends[row] !== undefined && x < ends[row] + 4) ok = false;
      ends[row] = x + w;
      most = Math.max(most, lines.length);
      return { lines: lines, x: x, w: w, row: row };
    });
    return ok || force ? { tags: tags, size: size, rows: k, lineH: size + 6, rowH: most * (size + 6) + 16 } : null;
  }
  function layout(p){
    var items = p.items || [], n = Math.max(1, items.length);
    var left = p.x - p.w / 2, top = p.y - p.h / 2;
    var col = (p.w - 20) / n;
    var names = items.map(function(it){ return String(it[0]); });
    var lab = null, k, size;
    for (k = 1; k <= Math.min(3, n) && !lab; k++)
      for (size = 48; size >= 40 && !lab; size -= 4)
        lab = arrange(names, k, size, p.w, left, col, false);
    if (!lab) lab = arrange(names, n, 40, p.w, left, col, true);
    var labelH = lab.rows * (lab.rowH + 8);
    var base = top + p.h - labelH - 36;
    var maxH = Math.max(20, base - top - 280);
    var max = 0, big = 0;
    items.forEach(function(it, i){
      var v = Number(it[1]) || 0;
      if (v > (Number(items[big][1]) || 0)) big = i;
      if (v > max) max = v;
    });
    var bars = items.map(function(it, i){
      var v = Number(it[1]) || 0;
      return { v: v, cx: left + 10 + col * (i + 0.5), h: max > 0 ? Math.max(0, v) / max * maxH : 0 };
    });
    return { left: left, top: top, base: base, col: col, maxH: maxH, big: big, bars: bars, lab: lab, labelH: labelH };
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
        var h = b.h * g;
        if (h > 0) {
          c.globalAlpha = isBig ? 1 : lerp(1, 0.25, fade);
          c.fillStyle = p.col.second;
          c.fillRect(b.cx - bw / 2, L.base - h, bw, h);
          if (isBig && hi > 0) {
            c.globalAlpha = hi;
            c.fillStyle = p.col.accent;
            c.fillRect(b.cx - bw / 2, L.base - h, bw, h);
          }
        }
        if (g > 0 && !isBig) {
          c.globalAlpha = g * lerp(1, 0.6, fade);
          c.fillStyle = p.col.paper;
          c.font = font(size);
          c.fillText(fmt(b.v * g, decs(b.v), p.unit, compact), b.cx, L.base - h - 16, room);
        }
      });
      c.globalAlpha = 1;
      c.fillStyle = p.col.paper;
      c.fillRect(L.left + 10, L.base, p.w - 20, 12);
      var lab = L.lab;
      function tagY(t){ return L.base + 24 + t.row * (lab.rowH + 8); }
      lab.tags.forEach(function(t, i){
        if (t.row > 0) c.fillRect(L.bars[i].cx - 2, L.base + 12, 4, tagY(t) - L.base - 12);
      });
      c.font = font(lab.size);
      lab.tags.forEach(function(t){
        var y = tagY(t);
        c.fillStyle = p.col.paper;
        c.fillRect(t.x, y, t.w, t.lines.length * lab.lineH + 16);
        c.fillStyle = p.col.ink;
        t.lines.forEach(function(line, j){
          c.fillText(line, t.x + t.w / 2, y + 8 + lab.size * 0.9 + j * lab.lineH, t.w - 10);
        });
      });
      var B = L.bars[L.big];
      if (B && g > 0) {
        var grow = ease((fade - 0.4) / 0.6), lift = ease(fade * 2);
        var text = fmt(B.v * g, decs(B.v), p.unit, compact && fade < 0.5);
        var full = fmt(B.v, decs(B.v), p.unit);
        var large = 150;
        c.font = font(large);
        var fw = c.measureText(full).width;
        if (fw > p.w - 40) large = Math.max(40, Math.floor(large * (p.w - 40) / fw));
        c.font = font(lerp(size, large, grow));
        var limit = lerp(room, p.w - 40, grow);
        var tw = Math.min(limit, c.measureText(text).width);
        var x = Math.max(L.left + tw / 2 + 4, Math.min(L.left + p.w - tw / 2 - 4, B.cx));
        c.globalAlpha = g;
        c.fillStyle = p.col.paper;
        c.fillText(text, x, L.base - B.h * g - 16 - 90 * lift, limit);
      }
      c.restore();
    },
    box: function(p){
      var L = layout(p), s = p.s || 0, g = ease(s), fade = ease(s - 2);
      var x0 = L.left + 10, x1 = L.left + p.w - 10, y1 = L.base + 12;
      L.lab.tags.forEach(function(t){
        x0 = Math.min(x0, t.x);
        x1 = Math.max(x1, t.x + t.w);
        y1 = Math.max(y1, L.base + 24 + t.row * (L.lab.rowH + 8) + t.lines.length * L.lab.lineH + 16);
      });
      var y0 = L.base;
      if (g > 0) y0 = L.base - L.maxH * g - 60 - fade * 180;
      return [x0, Math.max(L.top, y0), x1, Math.min(L.top + p.h, y1)];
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
