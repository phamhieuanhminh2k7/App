var KINDS_X = (typeof KINDS !== "undefined") ? KINDS : (window.KINDS = window.KINDS || {});
(function () {
  var INK = "#1e2c45", PAPER = "#fbf6e9", VOICE = "#ffd83d";
  var cache = {}, floorCache = {};
  function P(d) { return cache[d] || (cache[d] = new Path2D(d)); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function rgb(h) { return [1, 3, 5].map(function (i) { return parseInt(h.substr(i, 2), 16); }); }
  function mix(a, b, t) {
    if (!a || a.charAt(0) !== "#" || a.length !== 7) return a;
    var x = rgb(a), y = rgb(b);
    return "#" + x.map(function (v, i) { return ("0" + Math.round(v + (y[i] - v) * t).toString(16)).slice(-2); }).join("");
  }
  function greyed(c, g) {
    if (!g || !c || c.length !== 7) return c;
    var v = rgb(c), l = Math.round(v[0] * 0.3 + v[1] * 0.6 + v[2] * 0.1), h = ("0" + l.toString(16)).slice(-2);
    return mix(c, mix("#" + h + h + h, "#8a96a8", 0.4), g);
  }
  function rnd(i) { var x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); }
  function drawingOf(kit, id) { return kit.assets && kit.assets.drawings && kit.assets.drawings[id]; }
  function partsOf(d, form) {
    if (!d || !d.forms) return null;
    return d.forms[form] || d.forms[Object.keys(d.forms)[0]];
  }
  function mainColor(kit, art, fallback) {
    var parts = partsOf(drawingOf(kit, art));
    if (parts) for (var i = 0; i < parts.length; i++) if (parts[i].fill) return parts[i].fill;
    return fallback;
  }
  function dot(ctx, x, y, r, fill, lw) {
    ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), 0, Math.PI * 2);
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (lw) { ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke(); }
  }
  function stroke(ctx, pts, color, lw) {
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
    for (var i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    ctx.lineCap = "round"; ctx.lineJoin = "round"; ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.stroke();
  }
  function tiny(ctx, kit, art, form, cx, cy, h, lw) {
    var d = drawingOf(kit, art), parts = partsOf(d, form), size = d && d.size ? d.size : [400, 400];
    if (!parts) { dot(ctx, cx, cy, h * 0.45, PAPER, lw); return; }
    var k = Math.min(h / size[1], h * 1.3 / size[0]);
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k); ctx.translate(-size[0] / 2, -size[1] / 2);
    parts.forEach(function (part) {
      var path = P(part.d);
      if (part.fill) { ctx.fillStyle = part.fill; ctx.fill(path); }
      if (part.line) { ctx.strokeStyle = INK; ctx.lineWidth = lw / k; ctx.stroke(path); }
    });
    ctx.restore();
  }

  var FACES = {
    calm: [1, 0, "smile"], happy: [1, -0.15, "grin"], proud: [0.55, -0.2, "grin"], worried: [1, 0.35, "wavy"],
    tired: [0.45, 0.2, "flat"], asleep: [0, 0, "flat"], surprised: [1.2, -0.3, "o"], afraid: [1.2, 0.4, "o"],
    "in pain": [0, 0.45, "wavy"], sad: [0.8, 0.4, "frown"], sly: [0.55, -0.35, "smile"], angry: [0.8, -0.45, "frown"]
  };
  function face(ctx, x, y, w, p) {
    var f = FACES[p.mood] || FACES.calm, open = f[0];
    if (((p.clock + p.phase) % 3.1) < 0.13) open = 0;
    var lw = Math.max(3, w * 0.035), er = w * 0.14;
    [-1, 1].forEach(function (s) {
      var ex = x + s * w * 0.23;
      if (open < 0.1) stroke(ctx, [[ex - er, y], [ex, y + er * 0.45], [ex + er, y]], INK, lw);
      else {
        ctx.save(); ctx.translate(ex, y); ctx.scale(1, Math.min(1.15, open));
        dot(ctx, 0, 0, er, "#ffffff", lw * 0.8);
        dot(ctx, p.gx * er * 0.4, p.gy * er * 0.4, er * 0.52, INK);
        ctx.restore();
      }
      stroke(ctx, [[ex - s * er, y - er * 1.55 - f[1] * er], [ex + s * er, y - er * 1.55 + f[1] * er * 0.5]], INK, lw);
      ctx.save(); ctx.globalAlpha *= 0.35; dot(ctx, x + s * w * 0.38, y + w * 0.2, w * 0.08, "#e8707a"); ctx.restore();
    });
    var my = y + w * 0.27, m = w * 0.13;
    ctx.beginPath(); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.lineCap = "round";
    if (f[2] === "smile") { ctx.moveTo(x - m, my); ctx.quadraticCurveTo(x, my + m, x + m, my); ctx.stroke(); }
    else if (f[2] === "grin") { ctx.moveTo(x - m * 1.2, my); ctx.quadraticCurveTo(x, my + m * 2.2, x + m * 1.2, my); ctx.closePath(); ctx.fillStyle = "#7a2f3d"; ctx.fill(); ctx.stroke(); }
    else if (f[2] === "o") { dot(ctx, x, my + m * 0.3, m * 0.65, "#7a2f3d", lw); }
    else if (f[2] === "frown") { ctx.moveTo(x - m, my + m * 0.6); ctx.quadraticCurveTo(x, my - m * 0.5, x + m, my + m * 0.6); ctx.stroke(); }
    else if (f[2] === "wavy") stroke(ctx, [[x - m, my + 4], [x - m * 0.4, my - 3], [x + m * 0.3, my + 5], [x + m, my - 2]], INK, lw);
    else stroke(ctx, [[x - m * 0.7, my], [x + m * 0.7, my]], INK, lw);
  }

  function dims(kit, art) { var d = drawingOf(kit, art); return d && d.size ? d.size : [400, 400]; }

  KINDS_X.xbeing = {
    draw: function (ctx, p, kit) {
      var d = drawingOf(kit, p.art), size = dims(kit, p.art), k = p.h / size[1];
      var parts = partsOf(d, p.form);
      var foot = (d && d.foot) || [size[0] / 2, size[1]];
      var live = 1 - p.stiff, c = p.clock * 2.6 + p.phase * 2;
      var main = mainColor(kit, p.art, "#d9b98a");
      var x = p.x + Math.sin(p.clock * 38) * p.wig * 10, y = p.y;
      var fc = d && d.face ? d.face : [size[0] / 2, size[1] * 0.45, size[0] * 0.5];
      function at(q) { return [(q[0] - foot[0]) * k, (q[1] - foot[1]) * k]; }
      var hands = (d && d.hands) || [[size[0] * 0.12, size[1] * 0.6], [size[0] * 0.88, size[1] * 0.6]];
      var aw = clamp(p.h * 0.035, 8, 24);
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate((p.tilt + Math.sin(c) * 1.6 * live) * Math.PI / 180);
      ctx.scale(p.sx * (p.wide || 1) * (1 - 0.014 * Math.sin(c * 1.4) * live), p.sy * (1 + 0.022 * Math.sin(c * 1.4) * live));
      ctx.lineJoin = "round"; ctx.lineCap = "round";
      if (p.arms > 0.05) hands.forEach(function (q) {
        var from = at([size[0] / 2, Math.max(fc[1], size[1] * 0.55)]), a = at(q);
        stroke(ctx, [from, a], INK, aw + 10); stroke(ctx, [from, a], greyed(main, p.grey), aw);
      });
      ctx.save(); ctx.scale(k, k); ctx.translate(-foot[0], -foot[1]);
      if (parts) parts.forEach(function (q) {
        var path = P(q.d);
        if (q.fill) { ctx.fillStyle = greyed(q.fill, p.grey); ctx.fill(path); }
        if (q.line) { ctx.strokeStyle = INK; ctx.lineWidth = clamp((q.lw || 0) * k || 6, 3, 10) / k; ctx.stroke(path); }
      });
      ctx.restore();
      if (!parts) {
        ctx.beginPath(); ctx.ellipse(0, -p.h / 2, p.h * 0.45, p.h / 2, 0, 0, Math.PI * 2);
        ctx.fillStyle = greyed(main, p.grey); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 6; ctx.stroke();
      }
      if (p.arms > 0.05) hands.forEach(function (q, i) {
        var a = at(q), v = i ? p.armR : p.armL;
        var b = [a[0] + v[0] * p.h * p.arms, a[1] + v[1] * p.h * p.arms + Math.sin(c * 1.7) * 6 * live];
        stroke(ctx, [a, b], INK, aw + 10); stroke(ctx, [a, b], greyed(main, p.grey), aw);
        dot(ctx, b[0], b[1], aw * 0.95, greyed(main, p.grey), 5);
      });
      var fp = at(fc);
      face(ctx, fp[0], fp[1], fc[2] * k, p);
      if (p.mood === "asleep") {
        var z = (p.clock * 0.7 + p.phase) % 1, zx = fp[0] + fc[2] * k * 0.5 + z * 20, zy = fp[1] - fc[2] * k * 0.4 - z * 50, s = 8 + z * 12;
        stroke(ctx, [[zx, zy], [zx + s, zy], [zx, zy + s], [zx + s, zy + s]], PAPER, 6);
      }
      ctx.restore();
    },
    box: function (p) { var w = p.h * (p.ratio || 1) * p.sx * (p.wide || 1); return [p.x - w / 2, p.y - p.h * p.sy, p.x + w / 2, p.y]; }
  };

  var SORTS = { well: ["#bbdae2", "#41a058"], cold: ["#689fd2", "#e9f3fc"], hot: ["#e9a06a", "#d9b98a"], rest: ["#333e6f", "#27305a"] };
  function floorColor(ctx, art, parts) {
    if (art in floorCache) return floorCache[art];
    var found = null;
    if (parts && ctx.isPointInPath) {
      ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
      for (var i = parts.length - 1; i >= 0 && !found; i--)
        if (parts[i].fill && ctx.isPointInPath(P(parts[i].d), 14, 1440)) found = parts[i].fill;
      ctx.restore();
    }
    floorCache[art] = found;
    return found;
  }
  function paintPlace(ctx, p, kit, sort) {
    var s = SORTS[sort] || SORTS.well, parts = partsOf(drawingOf(kit, p.art));
    var tint = sort === "well" ? 0 : sort === "rest" ? 0.7 : 0.6, open = p.open > 0.5, i;
    ctx.fillStyle = s[0]; ctx.fillRect(0, 0, kit.W, kit.H);
    if (parts) {
      ctx.save(); ctx.translate(0, -190);
      parts.forEach(function (q, n) {
        if (!q.fill) return;
        ctx.fillStyle = mix(q.fill, n === 0 ? s[0] : mix(s[0], s[1], n / parts.length), tint);
        ctx.fill(P(q.d));
      });
      ctx.restore();
      if (open) { ctx.fillStyle = mix("#8a6244", s[0], sort === "well" ? 0 : 0.45); ctx.fillRect(0, 1725, kit.W, 195); }
    } else {
      ctx.fillStyle = mix(s[0], "#ffffff", 0.25);
      for (i = 0; i < 4; i++) dot(ctx, 120 + i * 300, 1260, 190 + 60 * rnd(i), ctx.fillStyle);
      if (open) {
        ctx.fillStyle = s[1]; ctx.fillRect(0, 1230, kit.W, 100);
        ctx.fillStyle = mix("#8a6244", s[0], sort === "well" ? 0 : 0.45); ctx.fillRect(0, 1320, kit.W, 600);
      }
    }
    if (!open) {
      var fl = floorColor(ctx, p.art, parts) || (sort === "well" ? "#c99a6b" : s[1]);
      fl = mix(fl, s[1], tint);
      ctx.fillStyle = fl; ctx.fillRect(0, 1230, kit.W, kit.H - 1230);
      ctx.fillStyle = mix(fl, "#ffffff", 0.22); ctx.fillRect(0, 1230, kit.W, 18);
      ctx.fillStyle = mix(fl, "#1e2c45", 0.12); ctx.fillRect(0, 1340, kit.W, kit.H - 1340);
    }
    var t = p.clock, j;
    if (sort === "well") {
      ctx.save(); ctx.globalAlpha *= 0.6;
      for (j = 0; j < 3; j++) {
        var cx = ((rnd(j) * 1300 + t * (14 + j * 5)) % 1400) - 160, cy = 190 + j * 150;
        dot(ctx, cx, cy, 46, "#ffffff"); dot(ctx, cx + 55, cy + 8, 36, "#ffffff"); dot(ctx, cx - 52, cy + 12, 30, "#ffffff");
      }
      ctx.restore();
    } else {
      for (j = 0; j < 26; j++) {
        var px = rnd(j) * 1080, speed = sort === "rest" ? 8 : 130;
        var py = (rnd(j + 40) * 1200 + t * speed * (sort === "hot" ? -1 : 1)) % 1200;
        if (py < 0) py += 1200;
        dot(ctx, px, py, sort === "rest" ? 3 + 2 * Math.abs(Math.sin(t * 2 + j)) : 7, sort === "hot" ? "#fbe3b0" : "#ffffff");
      }
    }
  }
  function ground(ctx, p) {
    for (var i = 0; i < 16; i++) dot(ctx, rnd(i + 3) * 1080, 1560 + rnd(i + 70) * 320, 10 + rnd(i) * 20, "#b39a7e", 4);
    var x = 540 + Math.sin(p.clock * 0.35) * 320, pts = [];
    for (var j = 0; j < 7; j++) pts.push([x + j * 18, 1700 + Math.sin(p.clock * 5 + j) * 8]);
    stroke(ctx, pts, INK, 34); stroke(ctx, pts, "#e79a93", 24);
    dot(ctx, pts[6][0], pts[6][1] - 6, 6, "#ffffff", 3); dot(ctx, pts[6][0] + 1, pts[6][1] - 6, 2.5, INK);
  }
  KINDS_X.xplace = {
    draw: function (ctx, p, kit) {
      if (p.mix < 1) paintPlace(ctx, p, kit, p.from);
      ctx.save();
      if (p.mix < 1) {
        if (p.sweep) {
          var edge = p.mix * 1300 - 100;
          ctx.beginPath(); ctx.moveTo(-10, -10);
          for (var y = -10; y <= 1930; y += 97) ctx.lineTo(edge + 70 * Math.sin(y / 110), y);
          ctx.lineTo(-10, 1930); ctx.closePath(); ctx.clip();
        } else ctx.globalAlpha *= p.mix;
      }
      paintPlace(ctx, p, kit, p.to);
      ctx.restore();
      if (p.open > 0.5) ground(ctx, p);
    },
    box: function () { return [0, 0, 1080, 1920]; }
  };
  KINDS_X.xwin = {
    draw: function (ctx, p, kit) {
      ctx.save(); ctx.beginPath(); ctx.arc(p.x, p.y, Math.max(1, p.r), 0, Math.PI * 2); ctx.clip();
      var base = p.body ? "#2e4483" : "#236469";
      if (p.sort === "hot") base = mix(base, "#e9a06a", 0.55);
      else if (p.sort === "cold") base = mix(base, "#689fd2", 0.6);
      else if (p.sort === "rest") base = mix(base, "#333e6f", 0.65);
      ctx.fillStyle = base; ctx.fillRect(0, 0, 1080, 1920);
      var parts = p.art ? partsOf(drawingOf(kit, p.art)) : null, i;
      if (parts) parts.forEach(function (q) { if (q.fill) { ctx.fillStyle = p.sort === "well" ? q.fill : mix(q.fill, base, 0.45); ctx.fill(P(q.d)); } });
      if (!parts && p.body) {
        var d = drawingOf(kit, p.body), size = dims(kit, p.body), k = Math.min(980 / size[0], 1040 / size[1]);
        ctx.save(); ctx.translate(540, 760); ctx.scale(k, k); ctx.translate(-size[0] / 2, -size[1] / 2);
        var path;
        if (d && d.hollow) path = P(d.hollow);
        else { path = new Path2D(); path.ellipse(size[0] / 2, size[1] / 2, size[0] * 0.48, size[1] * 0.48, 0, 0, Math.PI * 2); }
        ctx.fillStyle = mix(base, mainColor(kit, p.body, PAPER), 0.3); ctx.fill(path);
        ctx.strokeStyle = PAPER; ctx.lineWidth = 12 / k; ctx.stroke(path);
        ctx.restore();
      }
      ctx.globalAlpha *= 0.22;
      for (i = 0; i < 34; i++) dot(ctx, rnd(i) * 1080 + Math.sin(p.clock + i) * 18, (rnd(i + 9) * 1920 + p.clock * 22) % 1920, 8 + rnd(i + 5) * 26, PAPER);
      ctx.restore();
      ctx.beginPath(); ctx.arc(p.x, p.y, Math.max(1, p.r), 0, Math.PI * 2);
      ctx.lineWidth = 22; ctx.strokeStyle = "#ffffff"; ctx.stroke();
    },
    box: function (p) { return [p.x - p.r, p.y - p.r, p.x + p.r, p.y + p.r]; }
  };
  KINDS_X.xgrain = {
    draw: function (ctx) {
      ctx.save(); ctx.globalAlpha *= 0.07;
      for (var i = 0; i < 900; i++) { ctx.fillStyle = i % 2 ? "#ffffff" : INK; ctx.fillRect(rnd(i) * 1080, rnd(i + 999) * 1920, 3, 3); }
      ctx.restore();
    },
    box: function () { return [0, 0, 1080, 1920]; }
  };
  KINDS_X.xfield = {
    draw: function (ctx, p, kit) {
      var n = Math.round(108 * clamp(p.part, 0, 1));
      for (var i = 0; i < n; i++) {
        var j = (i * 41) % 108, r = Math.floor(j / 9), c = j % 9;
        tiny(ctx, kit, p.art, p.form, 80 + c * 112 + (r % 2 ? 24 : -24), 250 + r * 96 + Math.sin(p.clock * 3 + j) * 6, 70, 3);
      }
    },
    box: function () { return [20, 200, 1060, 1360]; }
  };
  function curve(p) {
    var a = [p.x, p.y], b = [p.x2, p.y2], mx = (a[0] + b[0]) / 2 - (b[1] - a[1]) * 0.18, my = (a[1] + b[1]) / 2 + (b[0] - a[0]) * 0.18;
    return function (u) { var v = 1 - u; return [v * v * a[0] + 2 * v * u * mx + u * u * b[0], v * v * a[1] + 2 * v * u * my + u * u * b[1]]; };
  }
  function flowBox(p) { return [Math.min(p.x, p.x2), Math.min(p.y, p.y2), Math.max(p.x, p.x2), Math.max(p.y, p.y2)]; }
  KINDS_X.xflow = {
    draw: function (ctx, p) {
      var at = curve(p);
      for (var j = 0; j < p.n; j++) {
        var u = (j / p.n + p.clock * 0.55) % 1;
        if (u <= p.part) {
          var q = at(u), r = p.br;
          ctx.save(); ctx.translate(q[0], q[1]); ctx.rotate(p.clock * 3 + j);
          ctx.beginPath(); ctx.moveTo(-r, -r * 0.6); ctx.lineTo(r * 0.7, -r); ctx.lineTo(r, r * 0.6); ctx.lineTo(-r * 0.5, r); ctx.closePath();
          ctx.fillStyle = p.color; ctx.fill(); ctx.lineJoin = "round"; ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.stroke();
          ctx.restore();
        }
      }
    },
    box: flowBox
  };
  KINDS_X.xstream = {
    draw: function (ctx, p, kit) {
      var at = curve(p);
      for (var j = 0; j < p.n; j++) {
        var u = (j / p.n + p.clock * 0.45) % 1;
        if (u > p.part) continue;
        var q = at(u);
        tiny(ctx, kit, p.art, p.form, q[0], q[1], p.hh * (0.65 + 0.35 * u), 6);
      }
    },
    box: flowBox
  };
  KINDS_X.xlinks = {
    draw: function (ctx, p) {
      var n = p.pts.length, count = p.closed ? n : n - 1;
      for (var i = 0; i < count; i++) {
        var a = p.pts[i], b = p.pts[(i + 1) % n], w = Math.sin(p.clock * 4 + i) * 22 * (1 - p.stiff);
        var m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + w];
        if (p.gap > 0.02 && i === Math.floor(count / 2)) {
          var u = 0.5 - p.gap * 0.35;
          [[a, b], [b, a]].forEach(function (e) {
            var q = [e[0][0] + (e[1][0] - e[0][0]) * u, e[0][1] + (e[1][1] - e[0][1]) * u + 40 * p.gap];
            stroke(ctx, [e[0], q], INK, 24); stroke(ctx, [e[0], q], p.color, 13);
          });
        } else { stroke(ctx, [a, m, b], INK, 24); stroke(ctx, [a, m, b], p.color, 13); dot(ctx, m[0], m[1], 17, p.color, 5); }
      }
    },
    box: function () { return [0, 300, 1080, 1200]; }
  };
  KINDS_X.xhand = {
    draw: function (ctx, p) {
      var x = p.x, y = p.y + Math.sin(p.clock * 6) * 4, skin = "#f2bd95";
      stroke(ctx, [[x + 60, y], [x + 900, y + 120]], INK, 130); stroke(ctx, [[x + 60, y], [x + 900, y + 120]], skin, 116);
      stroke(ctx, [[x + 170, y + 15], [x + 900, y + 120]], "#4b78b5", 122);
      dot(ctx, x + 70, y, 76, skin, 7);
      [[-35, -35], [-55, 5], [-35, 45]].forEach(function (f) {
        stroke(ctx, [[x + 55, y + f[1]], [x + f[0], y + f[1]]], INK, 46); stroke(ctx, [[x + 55, y + f[1]], [x + f[0], y + f[1]]], skin, 33);
      });
      if (p.piece > 0.05) dot(ctx, x - 40, y + 5, 58 * p.piece, p.color, 6);
    },
    box: function (p) { return [p.x - 60, p.y - 90, p.x + 900, p.y + 180]; }
  };

  /* ---------- own record of what is on screen, and the ledger of each being ---------- */
  var CUR = {}, GEN = {}, DEAD = {}, ALIVE = {}, ART = {}, BORN = {};
  var FORM = {}, HARM = {};
  var FIXED = "", NOGREY = false, NOWIN = false, WINART = "", INSIDE = "", SELF = "";
  function nid(name) {
    var c = CUR[name];
    if (c && !DEAD[c]) return c;
    GEN[name] = (GEN[name] || 0) + 1;
    CUR[name] = GEN[name] > 1 ? name + "~" + GEN[name] : name;
    return CUR[name];
  }
  function add(kit, id, kind, props, at, how) { ALIVE[id] = 1; BORN[id] = at; kit.add(id, kind, props, at, how); }
  function drop(kit, id, at, d) { delete ALIVE[id]; DEAD[id] = 1; kit.remove(id, at, d); }
  function clear(kit, t, keep) {
    Object.keys(ALIVE).forEach(function (id) {
      if (id.indexOf("win") !== 0 && (!keep || keep.indexOf(id) < 0)) drop(kit, id, t, 0.25);
    });
  }

  /* ---------- reading the call ---------- */
  function facts(kit) { return kit.facts || []; }
  function fact(kit, id) { return facts(kit).filter(function (f) { return f[0] === id; })[0]; }
  function role(kit, id) { var f = fact(kit, id); return f ? f[2] : ""; }
  function isBeing(kit, id) { return (!!fact(kit, id) || !!drawingOf(kit, id)) && role(kit, id) !== "place"; }
  function isPlace(kit, id) { return !!id && (role(kit, id) === "place" || (!fact(kit, id) && !!drawingOf(kit, id) && !drawingOf(kit, id).face)); }
  function hero(kit) {
    var h = kit.head && kit.head.hero;
    if (h && isBeing(kit, h)) return h;
    var f = facts(kit).filter(function (r) { return r[2] !== "place"; })[0];
    return f ? f[0] : "hero";
  }
  function targets(kit, call) {
    var list = String(call.target || "").split(/[,;+]/).map(function (s) { return s.trim(); }).filter(function (s) { return isBeing(kit, s); });
    if (!list.length) { kit.fault("call " + call.n + ": no known being in the target, the hero is shown instead"); list = [hero(kit)]; }
    return list;
  }
  function places(kit) {
    var all = facts(kit).filter(function (f) { return f[2] === "place"; });
    var inner = all.filter(function (f) { return /inner|inside/i.test(f[0] + " " + f[1]); })[0];
    var main = all.filter(function (f) { return f !== inner; })[0];
    return { main: main ? main[0] : "", inner: inner ? inner[0] : "" };
  }
  function S(call) { return call.settings || {}; }
  function says(call, re) { return re.test(String(S(call).act || "") + " " + String(call.idea || "")); }
  function overlay(c) { return c.name === "Sign" || c.name === "Hand"; }
  function carriedPlace(kit, call) {
    var list = (kit.calls || []).filter(function (c) { return c.n <= call.n; }).sort(function (a, b) { return a.n - b.n; });
    var out = "";
    list.forEach(function (c) { if (isPlace(kit, S(c).place)) out = S(c).place; });
    return out;
  }
  function holds(kit, place) {
    var f = fact(kit, place);
    if (!f || !/inside|within/i.test(String(f[1]))) return "";
    var r = facts(kit).filter(function (x) { return x[2] !== "place" && (" " + String(f[1]).toLowerCase() + " ").split(/[^a-z0-9_]+/i).indexOf(String(x[0]).toLowerCase()) >= 0; })[0];
    return r ? r[0] : "";
  }
  function timing(kit, call) {
    var t = call.first === 0 ? 0 : Math.max(0, call.t0 - (overlay(call) ? 0 : 0.15));
    var end = kit.length;
    (kit.calls || []).forEach(function (c) {
      if (c.n !== call.n && !overlay(c) && c.t0 - 0.15 > t + 0.2) end = Math.min(end, c.t0 - 0.15);
    });
    var w = S(call).act_word; if (w === undefined || w === null) w = call.last;
    var act = clamp(kit.t(w), t + 0.5, Math.max(t + 0.3, end - 0.4));
    return { t: t, act: act, end: end, d: clamp(end - act - 0.03, 0.2, 0.5) };
  }

  /* ---------- the stage ---------- */
  function live(kit, id, at) { kit.to(id, { clock: kit.length }, at + 0.01, Math.max(0.1, kit.length - at - 0.01), "linear"); }
  function size(kit, art, maxW, maxH) { var s = dims(kit, art); return Math.min(maxH, maxW * s[1] / s[0]); }
  function greyFor(art, mood) {
    var pain = !NOGREY && /\b(pain|sick|dead|ill|hurt)\b/.test(mood || "") ? 0.55 : 0;
    return Math.max(HARM[art] || 0, pain);
  }
  function formFor(kit, art, mood) {
    var d = drawingOf(kit, art);
    if (!d || !d.forms) return "";
    if (mood && d.forms[mood] && art !== FIXED) FORM[art] = mood;
    if (!FORM[art]) FORM[art] = Object.keys(d.forms)[0];
    return FORM[art];
  }
  function widthOf(g) { return g.h * g.ratio * (g.wide || 1); }
  function put(kit, name, art, o, t) {
    var s = dims(kit, art), ratio = s[0] / s[1], key = nid(name);
    var p = { art: art, ratio: ratio, x: o.x, y: o.y, h: o.h, mood: o.mood || "calm", z: o.z || (o.main ? 22 : 20), gx: o.gx || 0, gy: 0, grey: greyFor(art, o.mood), sx: 1, sy: 1, tilt: 0, arms: 0, wig: 0, stiff: 0, form: formFor(kit, art, o.mood), wide: o.main ? clamp(380 / (o.h * ratio), 1, 3) : 1 };
    ART[key] = art;
    if (ALIVE[key]) {
      var was = kit.get(key), dist = Math.abs(was.x - p.x) + Math.abs(was.y - p.y) + Math.abs(was.h - p.h);
      delete p.z;
      kit.to(key, p, t, clamp(dist / 900, 0.4, 0.7));
    } else {
      p.armL = [-0.18, -0.1]; p.armR = [0.18, -0.1];
      p.clock = t; p.phase = rnd(key.length * 7 + key.charCodeAt(key.length - 1)) * 3;
      add(kit, key, "xbeing", p, t, { how: o.how || "pop", dur: 0.3 });
      live(kit, key, t);
    }
    return key;
  }
  function closeInner(kit, t) { var w = nid("win"); INSIDE = ""; if (ALIVE[w]) drop(kit, w, t, 0.35); }
  function openInner(kit, t, x, y, body, z) {
    if (NOWIN) return t;
    var w = nid("win");
    if (ALIVE[w]) { kit.to(w, { art: WINART, body: body || "" }, t, 0.02); return t; }
    var sort = kit.has("place") ? kit.get("place").to : "well";
    add(kit, w, "xwin", { x: x || 540, y: y || 760, r: 30, z: z || 10, art: WINART, body: body || "", sort: sort, clock: t }, t, { how: "none" });
    live(kit, w, t);
    kit.to(w, { x: 540, y: 800, r: 1500 }, t + 0.03, 0.65, "in");
    return t + 0.7;
  }
  function turn(kit, sort, at, sweep, dur) {
    var cur = kit.get("place").to;
    if (cur === sort) return;
    kit.to("place", { from: cur, to: sort, mix: 0, sweep: sweep }, at, 0.01);
    kit.to("place", { mix: 1 }, at + 0.02, dur, "linear");
    var w = nid("win");
    if (ALIVE[w]) kit.to(w, { sort: sort }, at, dur);
  }
  function mood(kit, key, m, at) {
    if (!ALIVE[key] || !m) return;
    var art = ART[key], next = { mood: m, grey: greyFor(art, m) }, d = drawingOf(kit, art);
    if (d && d.forms && d.forms[m] && art !== FIXED) next.form = FORM[art] = m;
    kit.to(key, next, at, 0.2);
  }
  function arms(kit, key, L, R, at, d) { if (ALIVE[key]) kit.to(key, { arms: 1, armL: L, armR: R }, at, d || 0.3, "back"); }
  function hop(kit, key, at, d) {
    kit.to(key, { sy: 0.9, sx: 1.08 }, at, d * 0.4, "out");
    kit.to(key, { sy: 1, sx: 1 }, at + d * 0.4, d * 0.6, "back");
  }
  function labels(call, kit, T) {
    var list = (call.row && call.row.labels) || [], used = [];
    list.forEach(function (l, k) {
      var text = l[2]; if (!text) return;
      var at = clamp(kit.t(l[0]), T.t + 0.1, Math.max(T.t + 0.1, T.end - 0.5));
      var px = 58, w = kit.measure(text, px) * 1.12 + 44;
      if (w > 940) { px = Math.max(56, px * 940 / w); w = 960; }
      var x = 540, y = 250, key = nid("b_" + l[1]);
      if (ALIVE[key]) { var g = kit.get(key); x = g.x; y = g.y - g.h - 65; }
      x = clamp(x, 60 + w / 2, 1020 - w / 2); y = clamp(y, 200, 1250);
      while (used.some(function (u) { return Math.abs(u - y) < 100; })) y += 105;
      used.push(y);
      var end = Math.max(at + 0.6, T.end);
      var r = "lab_r" + call.n + "_" + k, tx = "lab_t" + call.n + "_" + k;
      kit.add(r, "rect", { x: x - w / 2, y: y - 44, w: w, h: 88, r: 22, fill: PAPER, stroke: INK, lw: 6, z: 60 }, at, { how: "fade", dur: 0.2 });
      kit.add(tx, "text", { x: x, y: y, text: text, size: px, color: INK, font: "Patrick Hand", align: "center", z: 61 }, at, { how: "fade", dur: 0.2 });
      if (end < kit.length - 0.05) { kit.remove(r, end - 0.14, 0.12); kit.remove(tx, end - 0.14, 0.12); }
    });
  }
  var INNER = { "Step inside": 1, "Pull back": 1, "Surround": 1, "Chain": 1 };
  function piece(name, fn) {
    PIECES[name] = function (call, kit) {
      var T = timing(kit, call), s = S(call), tg = targets(kit, call), pl = places(kit), inside = !!INNER[name];
      var carried = carriedPlace(kit, call);
      if (s.place && !isPlace(kit, s.place)) kit.fault("call " + call.n + ": the place " + s.place + " is not a known place");
      var art = inside ? (isPlace(kit, s.place) ? s.place : carried && carried !== pl.main ? carried : pl.inner) : (carried || pl.main);
      var winOpen = !!ALIVE[nid("win")];
      NOWIN = false; NOGREY = false; FIXED = "";
      SELF = "";
      if (name !== "Step inside") {
        SELF = holds(kit, art) || (winOpen && (inside || overlay(call)) ? INSIDE : "");
        if (SELF && tg.indexOf(SELF) >= 0) {
          var others = tg.filter(function (x) { return x !== SELF; });
          if (others.length) tg = others;
          else {
            if (holds(kit, art)) art = pl.main;
            SELF = ""; NOWIN = inside; closeInner(kit, T.t);
            if (overlay(call)) clear(kit, T.t);
          }
        }
      }
      var back = inside && !NOWIN ? (carried || pl.main) : art;
      if (!overlay(call) || s.place) kit.to("place", { art: back }, T.t, 0.02);
      if (!overlay(call) || s.ground) kit.to("place", { open: s.ground === "open" && back !== pl.inner ? 1 : 0 }, T.t, 0.02);
      WINART = art;

      var fa = "", fname = s.form, wasOn = false;
      if (fname) {
        fa = tg.concat([hero(kit)]).filter(function (a) { var d = drawingOf(kit, a); return d && d.forms && d.forms[fname]; })[0] || "";
        if (!fa) kit.fault("call " + call.n + ": no drawing of the target has the form " + fname);
        else {
          FIXED = fa;
          wasOn = Object.keys(ALIVE).some(function (id) { return ART[id] === fa; });
          if (!wasOn) FORM[fa] = fname;
        }
      }
      if (!overlay(call) && name !== "World turn" && kit.get("place").to === "rest" && !/night|dark/i.test(call.idea || "")) turn(kit, "well", T.t, 0, 0.4);
      fn(call, kit, T, tg, s);
      if (fa) {
        FORM[fa] = fname;
        Object.keys(ALIVE).forEach(function (id) {
          if (ART[id] === fa) kit.to(id, { form: fname }, Math.max(T.act, BORN[id] + 0.01), 0.02);
        });
      }
      labels(call, kit, T);
      FIXED = ""; NOGREY = false;
    };
  }

  /* ---------- always ---------- */
  PIECES.always = PIECES.always || [];
  PIECES.always.push(function (kit) {
    var pl = places(kit);
    var firstCall = (kit.calls || []).slice().sort(function (a, b) { return a.n - b.n; })[0];
    var art = (firstCall && carriedPlace(kit, firstCall)) || pl.main;
    var open = firstCall && S(firstCall).ground === "open" && art !== pl.inner ? 1 : 0;
    kit.add("place", "xplace", { art: art, open: open, from: "well", to: "well", mix: 1, sweep: 0, clock: 0, z: 0 }, 0, { how: "none" });
    live(kit, "place", 0);
    kit.add("grain", "xgrain", { z: 90 }, 0, { how: "none" });
    var words = kit.words || [], N = words.length, PX = 80;
    function width(list, px) { return list.reduce(function (a, w) { return a + kit.measure(w.w, px) * 1.1; }, 0) + (list.length - 1) * px * 0.32; }
    var best = [], take = [];
    best[N] = 0;
    for (var i = N - 1; i >= 0; i--) {
      best[i] = Infinity;
      for (var len = 1; len <= 4 && i + len <= N; len++) {
        if (len > 1 && width(words.slice(i, i + len), PX) > 960) continue;
        var cost = [100, 2, 1, 2][len - 1];
        for (var j = i; j < i + len - 1; j++) {
          if (/[.!?]$/.test(words[j].w)) cost += 40;
          else if (/[,;:]$/.test(words[j].w)) cost += 4;
          if (words[j + 1].s - words[j].e > 0.2) cost += 4;
        }
        if (cost + best[i + len] < best[i]) { best[i] = cost + best[i + len]; take[i] = len; }
      }
    }
    var groups = [];
    for (var a = 0; a < N; a += take[a]) groups.push(words.slice(a, a + take[a]));
    var starts = groups.map(function (gr, k) {
      if (k === 0) return Math.max(0, gr[0].s - 0.3);
      var prev = groups[k - 1][groups[k - 1].length - 1];
      return Math.max(gr[0].s - 0.3, Math.min(prev.e, gr[0].s), prev.s + 0.15);
    });
    groups.forEach(function (gr, k) {
      var px = PX, total = width(gr, px);
      if (total > 960) { px = Math.max(58, px * 960 / total); total = width(gr, px); }
      var x = 540 - total / 2, at = starts[k];
      gr.forEach(function (w, j) {
        var wd = kit.measure(w.w, px) * 1.1, id = "cap" + k + "_" + j;
        kit.add(id, "text", { x: x + wd / 2, y: 1440, text: w.w, size: px, color: "#ffffff", weight: "900", outline: INK, olw: 10, align: "center", z: 100 }, at, { how: "none" });
        kit.to(id, { color: VOICE }, Math.max(at, w.s), 0.01);
        if (j < gr.length - 1) kit.to(id, { color: "#ffffff" }, gr[j + 1].s, 0.01);
        if (k < groups.length - 1) kit.remove(id, starts[k + 1] - 0.07, 0.05);
        x += wd + px * 0.32;
      });
    });
  });

  /* ---------- pieces ---------- */
  piece("Stand", function (call, kit, T, tg, s) {
    closeInner(kit, T.t);
    var a = tg[0], two = tg[1] && tg[1] !== a;
    clear(kit, T.t, two ? [nid("b_" + a), nid("b_" + tg[1])] : [nid("b_" + a)]);
    var key = put(kit, "b_" + a, a, { x: two ? 370 : 540, y: 1285, h: size(kit, a, two ? 600 : 920, two ? 720 : 850), mood: s.mood, main: true }, T.t);
    if (two) put(kit, "b_" + tg[1], tg[1], { x: 860, y: 1285, h: size(kit, tg[1], 320, 480), mood: s.other_mood, gx: -1 }, T.t);
    var at = T.act, d = T.d;
    mood(kit, key, s.mood_after, at);
    if (says(call, /\bgo(es)?\b|leave|vanish|gone/)) {
      var r = clamp(kit.get(key).h * 0.45, 200, 380);
      kit.to(key, { x: 1600 }, at, 0.7, "in");
      add(kit, nid("x_empty"), "circle", { x: 540, y: 1285 - r, r: r, stroke: PAPER, lw: 8, dash: [24, 20], z: 15 }, at + 0.3, { how: "fade" });
      return;
    }
    if (says(call, /arrive|comes/)) { kit.to(key, { sy: 1.1 }, at, d / 2); kit.to(key, { sy: 1 }, at + d / 2, d / 2); }
    else if (says(call, /point/)) arms(kit, key, [-0.12, 0.08], [0.32, -0.18], at, d);
    else if (says(call, /wave/)) { arms(kit, key, [-0.12, 0.08], [0.2, -0.38], at, d * 0.6); arms(kit, key, [-0.12, 0.08], [0.32, -0.24], at + d * 0.6, d * 0.4); }
    else if (says(call, /shrug/)) arms(kit, key, [-0.24, -0.16], [0.24, -0.16], at, d);
    else if (says(call, /fold/)) arms(kit, key, [0.2, 0.04], [-0.2, 0.08], at, d);
    else if (says(call, /think|wonder/)) { arms(kit, key, [-0.1, 0.08], [-0.1, -0.12], at, d); kit.to(key, { tilt: -5 }, at, d); }
    else if (says(call, /reach|stretch/)) { arms(kit, key, [-0.14, -0.4], [0.14, -0.4], at, d); kit.to(key, { sy: 1.14, sx: 0.93 }, at, d, "back"); }
    else if (says(call, /cheer|joy|beam/)) { arms(kit, key, [-0.24, -0.32], [0.24, -0.32], at, d); hop(kit, key, at, d); }
    else hop(kit, key, at, d);
  });

  function bigOne(kit, a, moodName, t) {
    var key = nid("b_" + a);
    if (ALIVE[key]) {
      var g = kit.get(key);
      if (widthOf(g) >= 360 && g.x > 200 && g.x < 880 && g.h >= 420 && g.y > 1200) { mood(kit, key, moodName, t); return key; }
    }
    return put(kit, "b_" + a, a, { x: 540, y: 1285, h: size(kit, a, 880, 800), mood: moodName, main: true }, t);
  }

  piece("World turn", function (call, kit, T, tg, s) {
    var sort = s.to, harm = s.harm || (kit.head && kit.head.harm);
    if (harm !== "cold" && harm !== "hot") harm = (kit.calls || []).some(function (c) { return /heat|hot\b|fire|burn|oven|rush|haste/i.test(c.idea || ""); }) ? "hot" : "cold";
    if (!sort) sort = says(call, /morning|return|dawn|day\b|recover|back|well again/i) ? "well" : says(call, /night|dark|sleep|evening|dusk|wait/i) ? "rest" : says(call, /heat|hot|fire|burn|cold|freez|ice|storm|harm|trouble|sick|rush/i) ? "harm" : "";
    if (sort === "harm") sort = harm;
    closeInner(kit, T.t);
    clear(kit, T.t, [nid("b_" + tg[0])]);
    var key = bigOne(kit, tg[0], s.mood, T.t);
    var at = clamp(T.act - 0.35, T.t + 0.05, T.act);
    if (sort) {
      var cur = kit.get("place").to;
      var sweep = s.how ? (s.how === "sweep" ? 1 : 0) : (sort === "rest" || cur === "rest" ? 0 : 1);
      turn(kit, sort, at, sweep, 0.6);
    }
    var harmed = sort === "cold" || sort === "hot";
    if (harmed) HARM[tg[0]] = 0.45;
    if (sort === "well") HARM = {};
    mood(kit, key, s.mood_after, T.act);
    hop(kit, key, T.act, T.d);
    if (harmed) kit.to(key, { grey: greyFor(tg[0], s.mood_after) }, T.act + 0.21, 0.3);
    else if (sort === "well") kit.to(key, { grey: greyFor(tg[0], s.mood_after) }, T.act + 0.21, 0.3);
  });

  piece("Sign", function (call, kit, T, tg, s) {
    var a = tg[0], h0 = hero(kit), hk = nid("b_" + h0);
    if (h0 !== a && ALIVE[hk]) {
      var g = kit.get(hk), h = Math.min(g.h, size(kit, h0, 540, 800));
      kit.to(hk, { x: 340, h: h, gx: 1 }, T.t, 0.5);
    }
    var sh = size(kit, a, 380, 900), was = !!ALIVE[nid("b_" + a)];
    var key = put(kit, "b_" + a, a, { x: h0 === a ? 540 : 830, y: 1285, h: sh, z: 23, main: true }, T.t);
    var at = was ? T.act : Math.max(T.t + 0.35, T.act), d = T.d;
    if (says(call, /toppl|falls? over|fall|knock/)) {
      kit.to(key, { tilt: -78, x: 970, mood: "surprised" }, at, Math.max(0.35, d), "in");
    } else if (says(call, /sink|lower|drop/)) kit.to(key, { sy: 0.65 }, at, 0.6);
    else if (says(call, /rise|grows|higher/)) kit.to(key, { sy: 1.15 }, at, d, "back");
    else hop(kit, key, at, d);
  });

  piece("Hand", function (call, kit, T, tg, s) {
    var key = nid("b_" + tg[0]);
    if (!ALIVE[key]) { closeInner(kit, T.t); clear(kit, T.t); }
    key = bigOne(kit, tg[0], s.mood, T.t);
    var g = kit.get(key), w = widthOf(g), x = clamp(g.x + w * 0.3, 200, 880), y = clamp(g.y - g.h * 0.55, 350, 1150);
    var color = mainColor(kit, tg[0], PAPER);
    var come = Math.max(T.t, T.act - 0.6), id = nid("x_hand" + call.n);
    add(kit, id, "xhand", { x: 1250, y: y, piece: 0, color: color, clock: come, z: 40 }, come, { how: "none" });
    live(kit, id, come);
    var at = come + 0.6;
    kit.to(id, { x: x }, come + 0.02, 0.56, "out");
    mood(kit, key, s.mood_after, at);
    if (says(call, /tear|pull|take|pluck|pick/)) {
      kit.to(id, { piece: 1 }, at, 0.1);
      kit.to(key, { sx: 1.1 }, at, 0.15); kit.to(key, { sx: 1 }, at + 0.15, 0.25, "back");
      kit.to(id, { x: x + 230, y: y - 100 }, at + 0.05, 0.45, "out");
    } else {
      var gives = says(call, /give|feed|offer/);
      if (gives) kit.to(id, { piece: 1 }, come + 0.03, 0.05);
      kit.to(key, { sy: 0.9, sx: 1.07 }, at, 0.15); kit.to(key, { sy: 1, sx: 1 }, at + 0.15, 0.25, "back");
      if (gives) kit.to(id, { piece: 0 }, at, 0.2);
      kit.to(id, { x: x + 90 }, at + 0.15, 0.15); kit.to(id, { x: x }, at + 0.3, 0.15);
      if (T.end - at > 1.2) kit.to(id, { x: 1250 }, at + 0.7, 0.45, "in");
    }
  });

  piece("Beside others", function (call, kit, T, tg, s) {
    closeInner(kit, T.t);
    var list = tg.slice(0, 4), h0 = hero(kit);
    if (list.length < 2) {
      var other = facts(kit).filter(function (f) { return f[0] !== list[0] && f[0] !== SELF && f[2] !== "place" && (f[2] === "other" || f[0] === h0); })[0];
      if (other) list.push(other[0]);
    }
    var n = list.length;
    var spots = n === 1 ? [[540, 1285, 880, 800]] : n === 2 ? [[310, 1285, 500, 620], [810, 1285, 400, 500]] : n === 3 ? [[540, 1285, 420, 520], [180, 1285, 260, 340], [900, 1285, 260, 340]] : [[160, 1285, 240, 420], [420, 1285, 240, 340], [670, 1285, 240, 340], [920, 1285, 230, 340]];
    clear(kit, T.t, list.map(function (a) { return nid("b_" + a); }));
    var join = s.joiner_word !== undefined ? clamp(kit.t(s.joiner_word), T.t, T.act) : T.t;
    list.forEach(function (a, i) {
      var q = spots[i];
      var key = put(kit, "b_" + a, a, { x: q[0], y: q[1], h: size(kit, a, q[2], q[3]), mood: i ? s.other_mood : s.mood, gx: i ? -1 : 1, main: i === 0 && n < 3 }, i === 1 ? join : T.t);
      var at = T.act + Math.min(i, 2) * 0.08;
      mood(kit, key, i ? (s.other_mood || s.mood_after) : s.mood_after, at);
      if (says(call, /strain|try|push|work|struggl/)) {
        arms(kit, key, [-0.12, -0.25], [0.12, -0.25], at, T.d);
        kit.to(key, { wig: 0.8 }, at, 0.2);
      } else hop(kit, key, at, T.d);
      if (says(call, /small|flat|shrink|weak/)) kit.to(key, { h: kit.get(key).h * 0.9 }, at, T.d);
      if (s.they === "leave" && i) kit.to(key, { x: q[0] < 540 ? -300 : 1380 }, at, 0.7, "in");
    });
  });

  piece("Step inside", function (call, kit, T, tg, s) {
    var a = tg[0], ins = tg.filter(function (x) { return x !== a; })[0];
    if (!ins) {
      var part = facts(kit).filter(function (f) { return f[0] !== a && (f[2] === "part" || f[2] === "crowd"); })[0];
      ins = part ? part[0] : "";
    }
    var main = nid("b_" + a), x = 540, y = 760, had = !!ALIVE[main], open = !!ALIVE[nid("win")];
    if (had) { var g = kit.get(main); x = g.x; y = g.y - g.h / 2; }
    else if (!open) { clear(kit, T.t); put(kit, "b_" + a, a, { x: 540, y: 1180, h: size(kit, a, 640, 700), mood: s.mood, main: true }, T.t); y = 850; }
    var t0 = open ? T.t : T.t + (had ? 0.15 : 0.35);
    var cover = openInner(kit, t0, x, y, WINART ? "" : a, 30);
    clear(kit, cover, []);
    kit.to(nid("win"), { z: 10 }, cover + 0.28, 0.01);
    INSIDE = a;
    if (!ins) return;
    var at = cover + 0.3;
    var many = role(kit, ins) === "crowd", n = many ? 12 : 4, cols = many ? 4 : 2, keys = [];
    for (var i = 0; i < n; i++) {
      var row = Math.floor(i / cols);
      var px = (i % cols + 0.5) * 1080 / cols + (row % 2 ? 25 : -25), py = many ? 580 + row * 250 : 680 + row * 450;
      var h = many ? Math.max(130, size(kit, ins, 200, 190)) : Math.max(200, size(kit, ins, 360, 340));
      keys.push(put(kit, "c_" + ins + "_" + i, ins, { x: px, y: py, h: h, mood: s.other_mood || s.mood }, at + (i % 5) * 0.05));
    }
    var act = Math.max(T.act, at + 0.45);
    keys.forEach(function (k, j) {
      hop(kit, k, act + (j % 4) * 0.07, 0.35);
      if (says(call, /trouble|shak|panic/)) kit.to(k, { wig: 1 }, act, 0.2);
    });
  });

  piece("Pull back", function (call, kit, T, tg, s) {
    var a = tg[0], reverse = /many to one/.test(s.way || "");
    openInner(kit, T.t);
    var spots = [], r, c;
    for (r = 0; r < 5; r++) for (c = 0; c < 5; c++) {
      var x = 118 + c * 211 + (r % 2 ? 25 : -25), y = 420 + r * 175;
      if (Math.abs(x - 540) < 300 && y > 760) continue;
      spots.push([x, y]);
    }
    var names = spots.map(function (q, i) { return "c_" + a + "_p" + i; });
    clear(kit, T.t, names.map(nid).concat([nid("b_" + a)]));
    var cell = Math.max(130, size(kit, a, 170, 155)), big = size(kit, a, 480, 500), m0 = s.mood || s.other_mood;
    var one = put(kit, "b_" + a, a, { x: 540, y: 1270, h: big, mood: m0, main: true }, T.t);
    var keys = spots.map(function (q, i) {
      return put(kit, names[i], a, { x: q[0], y: q[1], h: cell, mood: m0 }, reverse ? T.t : T.t + 0.5 + (i % 7) * 0.07);
    });
    var field = nid("x_field" + call.n);
    ART[field] = a;
    add(kit, field, "xfield", { art: a, form: formFor(kit, a), part: reverse ? 1 : 0, clock: T.t, z: 15, a: 0.55 }, T.t + 0.4, { how: "fade", dur: 0.5 });
    live(kit, field, T.t + 0.4);
    var at = Math.max(T.act, T.t + 1.0);
    if (reverse) {
      keys.forEach(function (k) { drop(kit, k, at, 0.4); });
      kit.to(field, { part: 0 }, at, 0.6);
      kit.to(one, { y: 1150, mood: s.mood_after || "surprised" }, at, 0.7);
    } else {
      kit.to(field, { part: 1 }, T.t + 0.6, Math.max(0.6, at - T.t), "out");
      mood(kit, one, s.mood_after || "happy", at); hop(kit, one, at, 0.35);
      keys.forEach(function (k, n) { mood(kit, k, s.mood_after || "happy", at + 0.2 + (n % 6) * 0.06); });
    }
  });

  piece("Surround", function (call, kit, T, tg, s) {
    var a = tg[0], isLead = role(kit, a) === "crowd" && tg.length > 1;
    var one = isLead ? tg[1] : a;
    var small = isLead ? a : tg[1];
    if (!small) { var f = facts(kit).filter(function (r) { return r[2] === "crowd" && r[0] !== one && r[0] !== SELF; })[0]; small = f ? f[0] : one; }
    openInner(kit, T.t);
    var spots = isLead ? [[170, 480], [910, 480], [150, 900], [930, 900]] : [[180, 480], [900, 480], [140, 860], [940, 860], [270, 1260], [810, 1260]];
    var names = spots.map(function (q, i) { return "c_" + small + "_s" + i; });
    var keep = names.map(nid).concat([nid("b_" + one), nid("b_" + a)]);
    clear(kit, T.t, keep);
    var cy = isLead ? 610 : 760;
    var oh = isLead ? size(kit, one, 380, 370) : size(kit, one, 540, 540);
    var ok = put(kit, "b_" + one, one, { x: 540, y: cy + oh / 2, h: oh, mood: s.other_mood, main: !isLead }, T.t);
    var lead = isLead ? put(kit, "b_" + a, a, { x: 540, y: 1290, h: size(kit, a, 430, 440), mood: s.mood, main: true }, T.t) : null;
    var sh = Math.max(150, size(kit, small, 220, 230));
    var keys = spots.map(function (q, k) {
      return put(kit, names[k], small, { x: q[0], y: q[1], h: sh, mood: s.mood, gx: q[0] < 540 ? 1 : -1 }, T.t + 0.05 * k);
    });
    var take = s.they ? s.they === "take" : says(call, /nibbl|eat|take|steal|drain|feed on|munch/);
    var gives = s.they ? s.they === "give" : take || says(call, /give|feed|bring|send|blow|puff|fill/);
    var start = s.start_word !== undefined ? clamp(kit.t(s.start_word), T.t + 0.3, T.act) : T.t + 0.4;
    var ends = spots.map(function (q) { return [q[0], q[1] - sh / 2]; });
    if (lead) ends.push([540, 1290 - kit.get(lead).h * 0.75]);
    var color = mainColor(kit, take ? one : small, PAPER);
    if (take || gives) ends.forEach(function (q, k) {
      var id = nid("x_flow" + call.n + "_" + k), mid = [540, cy];
      var from = take ? mid : q, to = take ? q : mid;
      add(kit, id, "xflow", { x: from[0], y: from[1], x2: to[0], y2: to[1], part: 0, n: 2, br: 22, color: color, clock: start, z: 25 }, start, { how: "none" });
      live(kit, id, start);
      kit.to(id, { part: 1 }, start + 0.02, 0.5);
    });
    var at = T.act, d = Math.max(0.35, T.d), c = s.one;
    if (!c) c = says(call, /swell|blow|puff|grow|bigger|inflat/) ? "swells" : says(call, /shrink|away|nibbl|eat|smaller|drain/) ? "shrinks" : says(call, /harden|stiff|set\b|firm/) ? "hardens" : says(call, /soft|melt|limp/) ? "softens" : says(call, /recover|heal/) ? "recovers" : "holds";
    if (c === "swells") { var bh = Math.min(oh * 1.45, isLead ? 500 : 780); kit.to(ok, { h: bh, y: cy + bh / 2 }, at, d, "back"); }
    else if (c === "shrinks") { var low = oh * (isLead ? 0.45 : 0.62); kit.to(ok, { h: low, y: cy + low / 2 }, at, d); }
    else if (c === "hardens") kit.to(ok, { stiff: 1, sx: 1.06 }, at, d);
    else if (c === "softens") kit.to(ok, { sy: 0.8, sx: 1.18 }, at, d);
    else if (c === "recovers") { delete HARM[one]; kit.to(ok, { grey: 0 }, at, d); }
    else hop(kit, ok, at, d);
    if (lead) { mood(kit, lead, s.mood_after, at); hop(kit, lead, at, 0.35); }
    keys.forEach(function (k, j) {
      mood(kit, k, s.mood_after, at + j * 0.03); hop(kit, k, at + j * 0.05, 0.35);
      if (s.they === "go away") kit.to(k, { x: spots[j][0] < 540 ? -200 : 1280 }, at, 0.7, "in");
    });
  });

  piece("Chain", function (call, kit, T, tg, s) {
    var a = tg[0], mid = tg.filter(function (x) { return x !== a; })[0];
    openInner(kit, T.t);
    var spots = [[-10, 800], [160, 1030], [540, 1250], [920, 1030], [1090, 800]];
    var names = spots.map(function (q, i) { return i === 2 ? "b_" + a : "c_" + a + "_c" + i; });
    var keep = names.map(nid);
    if (mid) keep.push(nid("b_" + mid));
    clear(kit, T.t, keep);
    var bigH = size(kit, a, 440, 520), smallH = Math.max(150, size(kit, a, 230, 250));
    if (mid) put(kit, "b_" + mid, mid, { x: 540, y: 680, h: size(kit, mid, 360, 360), mood: s.other_mood }, T.t);
    var keys = spots.map(function (q, i) {
      return put(kit, names[i], a, { x: q[0], y: q[1], h: i === 2 ? bigH : smallH, mood: s.mood, main: i === 2 }, T.t + 0.05 * i);
    });
    var breaks = says(call, /break|snap|let go|loses/), joins = says(call, /join|link|hold hands|connect/);
    var id = nid("x_links" + call.n);
    var pts = spots.map(function (q, i) { return [q[0], q[1] - (i === 2 ? bigH : smallH) * 0.4]; });
    var color = mainColor(kit, a, PAPER);
    var at = T.act, d = Math.max(0.3, T.d), born = joins ? Math.max(T.t + 0.4, at - 0.1) : T.t + 0.3;
    add(kit, id, "xlinks", { pts: pts, closed: 0, gap: 0, stiff: 0, color: color, clock: T.t, z: 18 }, born, { how: "fade", dur: 0.3 });
    live(kit, id, born);
    keys.forEach(function (k, i) {
      mood(kit, k, s.mood_after, at + i * 0.03);
      if (says(call, /stiff|set\b|firm|keep|hard|stop/)) kit.to(k, { stiff: 1, sy: 1.05 }, at, d, "back");
      else if (says(call, /run|march|move|flow/)) kit.to(k, { x: spots[i][0] + 70 }, at, Math.max(0.6, T.end - at - 0.05), "linear");
      else hop(kit, k, at + i * 0.05, 0.35);
      if (says(call, /thin|pale|fade/)) kit.to(k, { sx: 0.8 }, at, d);
    });
    if (says(call, /stiff|set\b|firm|keep|hard/)) kit.to(id, { stiff: 1 }, at, d);
    if (breaks) kit.to(id, { gap: 1 }, at, d);
    if (says(call, /loose|relax/)) kit.to(id, { gap: 0.4 }, at, d);
    if (mid) mood(kit, nid("b_" + mid), s.other_mood, at);
  });

  piece("Route", function (call, kit, T, tg, s) {
    closeInner(kit, T.t);
    var a = isBeing(kit, s.from_part) && s.from_part !== SELF ? s.from_part : tg[0];
    var b = isBeing(kit, s.to_part) && s.to_part !== SELF ? s.to_part : tg[1];
    if (b === a) b = null;
    var first = tg[0];
    if (first !== a && first !== b) b = first;
    var keep = [nid("b_" + a)];
    if (b) keep.push(nid("b_" + b));
    clear(kit, T.t, keep);
    var ah = size(kit, a, b ? 440 : 560, 560), ax = b ? 290 : 540;
    var ak = put(kit, "b_" + a, a, { x: ax, y: 1285, h: ah, mood: s.mood, gx: b ? 1 : 0, main: a === first }, T.t);
    var bh = b ? size(kit, b, 400, 480) : 0;
    var bk = b ? put(kit, "b_" + b, b, { x: 810, y: 1285, h: bh, mood: s.other_mood, gx: -1, main: b === first }, T.t + 0.1) : null;
    var at = Math.max(T.t + 0.35, T.act - 0.45), way = String(s.way || "");
    var top = 1285 - ah, middle = 1285 - ah * 0.5;
    var paths = b ? [[ax, top + 30, 810, 1285 - bh * 0.8], [ax + 100, middle, 710, 1285 - bh * 0.45]]
      : /down/.test(way) ? [[420, 260, 460, middle - 60], [660, 260, 620, middle - 60]]
      : /\bin\b/.test(way) ? [[100, 420, 420, middle], [980, 420, 660, middle]]
      : /out/.test(way) ? [[440, middle, 110, 420], [640, middle, 970, 420]]
      : [[440, top + 40, 380, 260], [640, top + 40, 700, 260]];
    var art = b || a;
    paths.forEach(function (q, i) {
      var id = nid("x_route" + call.n + "_" + i);
      ART[id] = art;
      add(kit, id, "xstream", { x: q[0], y: q[1], x2: q[2], y2: q[3], part: 0, n: 4, hh: 140, art: art, form: formFor(kit, art), clock: at, z: 30 }, at + i * 0.06, { how: "none" });
      live(kit, id, at + i * 0.06);
      kit.to(id, { part: /halfway/.test(s.end || "") ? 0.5 : 1 }, at + i * 0.06 + 0.02, 0.55, "inout");
    });
    mood(kit, ak, s.mood_after || s.mood, T.act); hop(kit, ak, T.act, T.d);
    if (bk) { mood(kit, bk, s.other_mood, at + 0.5); hop(kit, bk, at + 0.55, 0.3); }
  });

  piece("Meet", function (call, kit, T, tg, s) {
    closeInner(kit, T.t);
    var a = tg[0], b = tg[1];
    if (!b) {
      var cand = [hero(kit)].concat(facts(kit).filter(function (f) { return f[2] === "other"; }).map(function (f) { return f[0]; }));
      b = cand.filter(function (x) { return x !== a && x !== SELF; })[0] || a;
    }
    var an = "b_" + a, bn = b === a ? "c_" + a + "_m" : "b_" + b;
    clear(kit, T.t, [nid(an), nid(bn)]);
    var right = s.side === "right", ax = right ? 750 : 320, bx = right ? 290 : 790, dir = bx > ax ? 1 : -1;
    var ah = size(kit, a, 460, 580), bh = size(kit, b, 400, 500);
    var swallow = says(call, /swallow|gulp|engulf|devour/);
    var push = !swallow && says(call, /push|shov|press|poke|hit/);
    NOGREY = push || says(call, /hold|grip|hug|catch|caught/);
    var ak = put(kit, an, a, { x: ax, y: 1285, h: ah, mood: s.mood, gx: dir, main: true }, T.t);
    var bk = put(kit, bn, b, { x: bx, y: 1285, h: bh, mood: s.other_mood, gx: -dir }, T.t);
    var at = T.act, d = Math.max(0.35, T.d);
    mood(kit, ak, s.mood_after, at);
    var L = [dir < 0 ? -0.34 : -0.08, -0.08], R = [dir > 0 ? 0.34 : 0.08, -0.08];
    if (swallow) {
      kit.to(ak, { sy: 1.15, sx: 1.1 }, at - 0.15, 0.15);
      kit.to(bk, { x: ax, y: 1285 - ah * 0.2, h: bh * 0.15, mood: "afraid" }, at, d, "in");
      drop(kit, bk, at + d, 0.15);
      kit.to(ak, { sy: 1, sx: 1 }, at + d, 0.3, "back");
      return;
    }
    if (push) {
      arms(kit, ak, L, R, at - 0.2, 0.2);
      kit.to(ak, { x: ax + dir * 90 }, at, d, "back");
      kit.to(bk, { x: bx + dir * 60, tilt: dir * 10, sx: 0.9 }, at + 0.1, d, "back");
    } else if (says(call, /loses|lets go|slip|release/)) {
      arms(kit, ak, L, R, T.t + 0.3, 0.2);
      kit.to(ak, { x: ax - dir * 40, arms: 0.4 }, at, d); kit.to(bk, { x: bx + dir * 60 }, at, d);
    } else if (says(call, /block|stop|refus/)) {
      arms(kit, ak, L, R, at, d); kit.to(bk, { x: bx - dir * 80 }, at, d * 0.5); kit.to(bk, { x: bx }, at + d * 0.5, d * 0.5, "back");
    } else if (says(call, /lets? .*(pass|through)/)) kit.to(bk, { x: ax - dir * 60 }, at, 0.8);
    else if (says(call, /give|take|hand|grab/)) {
      var takes = says(call, /take|grab/), id = nid("x_gift" + call.n);
      arms(kit, ak, L, R, at - 0.15, 0.2);
      add(kit, id, "circle", { x: takes ? bx : ax, y: 1285 - ah * 0.45, r: 40, fill: PAPER, stroke: INK, lw: 6, z: 30 }, at, { how: "pop" });
      kit.to(id, { x: takes ? ax : bx }, at + 0.1, 0.5); hop(kit, bk, at + 0.5, 0.3);
    } else if (says(call, /follow|chase/)) { kit.to(bk, { x: bx + dir * 80 }, at, d); kit.to(ak, { x: ax + dir * 140 }, at + 0.15, d); }
    else if (says(call, /watch|look|stare/)) { kit.to(ak, { tilt: dir * 7 }, at, d); hop(kit, bk, at, d); }
    else {
      arms(kit, ak, L, R, at - 0.1, d);
      kit.to(ak, { x: ax + dir * 80 }, at, d); kit.to(bk, { x: bx - dir * 40 }, at, d);
      if (says(call, /stretch/)) kit.to(ak, { sx: 1.18, sy: 0.92 }, at, d, "back");
      hop(kit, bk, at + d, 0.3);
    }
  });

  piece("Grow", function (call, kit, T, tg, s) {
    closeInner(kit, T.t);
    var a = tg[0], b = tg[1] || (kit.head && isBeing(kit, kit.head.sign) && kit.head.sign !== a ? kit.head.sign : null);
    if (b === a || b === SELF) b = null;
    var on = !!ALIVE[nid("b_" + a)], cur = on ? kit.get(nid("b_" + a)).h : 0;
    clear(kit, T.t, b ? [nid("b_" + a), nid("b_" + b)] : [nid("b_" + a)]);
    var maxBig = size(kit, a, b ? 720 : 940, 940), normal = size(kit, a, b ? 460 : 540, 540);
    var shrink = says(call, /shrink|smaller|deflat|wither/), burst = !shrink && says(call, /burst|pop|explod/), backTo = !shrink && !burst && says(call, /back to|normal/);
    var start, end;
    if (shrink) { start = cur >= maxBig * 0.7 ? Math.min(cur, maxBig) : maxBig * 0.9; end = start / 1.75; }
    else if (backTo) { start = cur >= normal * 1.6 ? Math.min(cur, maxBig) : Math.min(maxBig, normal * 1.75); end = Math.min(normal, start / 1.65); }
    else { start = Math.min(cur || normal, maxBig / 1.75); end = start * 1.75; }
    var x = b ? 410 : 540;
    var ak = put(kit, "b_" + a, a, { x: x, y: 1285, h: start, mood: s.mood, gx: 1, main: true }, T.t);
    var bk = b ? put(kit, "b_" + b, b, { x: 900, y: 1285, h: size(kit, b, 260, 760), mood: s.other_mood, gx: -1, z: 19 }, T.t) : null;
    var at = Math.max(T.act - 0.25, T.t + 0.72), d = clamp(T.end - at - 0.1, 0.35, 0.6);
    mood(kit, ak, s.mood_after, at + 0.2);
    if (shrink || backTo) kit.to(ak, { h: end, sx: 1, sy: 1 }, at, d);
    else if (burst) {
      kit.to(ak, { h: end, wig: 1 }, at, d * 0.6); kit.to(ak, { h: start * 0.75, wig: 0 }, at + d * 0.6, d * 0.5, "out");
    } else {
      kit.to(ak, { h: end }, at, d, "back");
      if (bk) kit.to(bk, { x: 960, tilt: 9, mood: s.other_mood || "surprised" }, at + 0.15, d);
    }
  });
})();

// ---- added later: Cut open, Watcher, Label, Step out, Thought, Mark, Number tag, Split view, Sheet, Stand in
(function () {
  var QINK = "#1e2c45", QPAPER = "#fbf6e9";
  var OVER = { "Watcher": 1, "Thought": 1, "Label": 1, "Mark": 1, "Number tag": 1 };
  var OWN = { "Cut open": 1, "Step out": 1, "Split view": 1, "Sheet": 1, "Stand in": 1 };

  function qlim(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function qdraw(kit, a) { return kit.assets && kit.assets.drawings && kit.assets.drawings[a]; }
  function qfact(kit, a) { return (kit.facts || []).filter(function (f) { return f[0] === a; })[0]; }
  function qrole(kit, a) { var f = qfact(kit, a); return f ? f[2] : ""; }
  function qbeing(kit, a) {
    if (!a || qrole(kit, a) === "place") return false;
    var d = qdraw(kit, a);
    return !!qfact(kit, a) || !!(d && d.face);
  }
  function qhero(kit) {
    var h = kit.head && kit.head.hero;
    if (qbeing(kit, h)) return h;
    var f = (kit.facts || []).filter(function (r) { return r[2] !== "place"; })[0];
    return f ? f[0] : "hero";
  }
  function qtargets(kit, call) {
    var list = String(call.target || "").split(/[,;+]/).map(function (s) { return s.trim(); }).filter(function (s) { return qbeing(kit, s); });
    if (!list.length) { kit.fault("call " + call.n + ": no known being in the target, the hero is shown instead"); list = [qhero(kit)]; }
    return list;
  }
  function qset(call) { return call.settings || {}; }
  function qsays(call, re) { return re.test(String(qset(call).act || "") + " " + String(call.idea || "")); }
  function qtime(kit, call) {
    var over = !!OVER[call.name];
    var t = call.first === 0 ? 0 : Math.max(0, call.t0 - (over ? 0 : 0.15));
    var end = kit.length, next = null;
    (kit.calls || []).forEach(function (c) {
      var at = c.t0 - 0.15;
      if (c.n !== call.n && !OVER[c.name] && c.name !== "Hand" && at > t + 0.2 && at < end) { end = at; next = c; }
    });
    var w = qset(call).act_word; if (w === undefined || w === null) w = call.last;
    var act = qlim(kit.t(w), t + 0.3, Math.max(t + 0.3, end - 0.5));
    return { t: t, act: act, end: end, next: next, d: qlim(end - act - 0.05, 0.2, 0.5) };
  }
  function qlive(kit, id, at) { kit.to(id, { clock: kit.length }, at + 0.01, Math.max(0.1, kit.length - at - 0.01), "linear"); }
  function qend(kit, id, T) {
    if (T.end >= kit.length - 0.05) return;
    var keep = !T.next || OWN[T.next.name] || OVER[T.next.name] ? 0 : 0.18;
    kit.remove(id, T.end + keep, 0.05);
  }
  function qthing(kit, T, id, kind, props, at, how) {
    kit.add(id, kind, props, at, { how: how || "none", dur: 0.25 });
    if (props.clock !== undefined) qlive(kit, id, at);
    qend(kit, id, T);
    return id;
  }
  function qsize(kit, a, mw, mh) { var d = qdraw(kit, a), s = d && d.size ? d.size : [400, 400]; return Math.min(mh, mw * s[1] / s[0]); }
  function qcolor(kit, a, fb) {
    var d = qdraw(kit, a);
    if (d && d.forms) {
      var p = d.forms[Object.keys(d.forms)[0]] || [];
      for (var i = 0; i < p.length; i++) if (p[i].fill) return p[i].fill;
    }
    return fb;
  }
  function qform(kit, a, want) {
    var d = qdraw(kit, a);
    if (!d || !d.forms) return "";
    return want && d.forms[want] ? want : Object.keys(d.forms)[0];
  }
  function qput(kit, T, id, a, o, at, how) {
    var d = qdraw(kit, a), s = d && d.size ? d.size : [400, 400];
    return qthing(kit, T, id, "xbeing", {
      art: a, ratio: s[0] / s[1], x: o.x, y: o.y, h: o.h, mood: o.mood || "calm", z: o.z || 48, gx: o.gx || 0, gy: 0,
      grey: o.grey || 0, sx: 1, sy: 1, tilt: 0, arms: 0, armL: [-0.18, -0.1], armR: [0.18, -0.1], wig: 0, stiff: 0,
      form: qform(kit, a, o.form || o.mood), wide: 1, clock: at, phase: (o.x % 29) / 10
    }, at, how || "pop");
  }
  function qhop(kit, id, at, d) {
    kit.to(id, { sy: 0.9, sx: 1.08 }, at, d * 0.4, "out");
    kit.to(id, { sy: 1, sx: 1 }, at + d * 0.4, d * 0.6, "back");
  }
  function qplaceArt(kit, call) {
    var out = "";
    (kit.calls || []).forEach(function (c) {
      var p = qset(c).place;
      if (c.n <= call.n && p && qrole(kit, p) === "place") out = p;
    });
    if (out) return out;
    var all = (kit.facts || []).filter(function (f) { return f[2] === "place"; });
    return all[0] ? all[0][0] : "";
  }
  function qsort(kit, at) { return kit.has("place") ? kit.get("place", at).to || "well" : "well"; }
  function qplace(kit, call, T) {
    var sort = qsort(kit, T.t);
    var art = kit.has("place") ? kit.get("place", T.t).art : qplaceArt(kit, call);
    qthing(kit, T, "qcov" + call.n, "xplace", { art: art || qplaceArt(kit, call), open: 0, from: sort, to: sort, mix: 1, sweep: 0, clock: T.t, z: 45 }, T.t);
  }
  function qback(kit, call, T, style) { qthing(kit, T, "qcov" + call.n, "qback", { style: style, clock: T.t, z: 45 }, T.t); }

  KINDS_X.qback = {
    draw: function (ctx, p) {
      var i;
      if (p.style === "card") {
        ctx.fillStyle = "#fbecc9"; ctx.fillRect(0, 0, 1080, 1920);
        ctx.fillStyle = "#f6dc9c";
        for (i = 0; i < 12; i++) {
          var a = i * Math.PI / 6 + p.clock * 0.18;
          ctx.beginPath(); ctx.moveTo(540, 760); ctx.arc(540, 760, 1600, a, a + Math.PI / 12); ctx.closePath(); ctx.fill();
        }
        return;
      }
      if (p.style === "desk") {
        ctx.fillStyle = "#9e6646"; ctx.fillRect(0, 0, 1080, 1920);
        ctx.strokeStyle = "#8a563a"; ctx.lineWidth = 6;
        for (i = 0; i < 12; i++) { ctx.beginPath(); ctx.moveTo(0, 90 + i * 165); ctx.quadraticCurveTo(540, 130 + i * 165, 1080, 80 + i * 165); ctx.stroke(); }
      } else {
        var g = ctx.createLinearGradient(0, 0, 0, 1920);
        g.addColorStop(0, "#2e4483"); g.addColorStop(1, "#19275d");
        ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
        ctx.strokeStyle = "rgba(255,255,255,0.07)"; ctx.lineWidth = 3;
        ctx.beginPath();
        for (i = 90; i < 1080; i += 110) { ctx.moveTo(i, 0); ctx.lineTo(i, 1920); }
        for (i = 90; i < 1920; i += 110) { ctx.moveTo(0, i); ctx.lineTo(1080, i); }
        ctx.stroke();
      }
      ctx.fillStyle = "rgba(251,246,233,0.35)";
      for (i = 0; i < 14; i++) {
        ctx.beginPath();
        ctx.arc(40 + (i * 317) % 1000 + Math.sin(p.clock + i) * 20, 1920 - ((i * 211 + p.clock * 40) % 1920), 5 + i % 4 * 2, 0, Math.PI * 2);
        ctx.fill();
      }
    },
    box: function () { return [0, 0, 1080, 1920]; }
  };

  KINDS_X.qhollow = {
    draw: function (ctx, p, kit) {
      var d = qdraw(kit, p.art), s = d && d.size ? d.size : [400, 400], k = p.h / s[1];
      var path;
      if (d && d.hollow) path = new Path2D(d.hollow);
      else { path = new Path2D(); path.ellipse(s[0] / 2, s[1] / 2, s[0] * 0.46, s[1] * 0.48, 0, 0, Math.PI * 2); }
      var top = d && d.top ? d.top[1] : 0, foot = d && d.foot ? d.foot[1] : s[1];
      function yOf(v) { return foot - (foot - top) * v; }
      ctx.save();
      ctx.translate(p.x, p.y); ctx.scale(k, k); ctx.translate(-s[0] / 2, -foot);
      ctx.fillStyle = "rgba(251,246,233,0.14)"; ctx.fill(path);
      ctx.save(); ctx.clip(path);
      var ly = yOf(p.level);
      ctx.beginPath(); ctx.moveTo(-s[0], s[1] * 2);
      for (var i = 0; i <= 24; i++) {
        var x = -20 + i * (s[0] + 40) / 24;
        ctx.lineTo(x, ly + Math.sin(i * 0.8 + p.clock * 4) * 9 / k);
      }
      ctx.lineTo(s[0] * 2, s[1] * 2); ctx.closePath();
      ctx.fillStyle = p.color; ctx.fill(); ctx.lineWidth = 7 / k; ctx.strokeStyle = QINK; ctx.stroke();
      ctx.restore();
      ctx.lineJoin = "round"; ctx.lineCap = "round";
      ctx.strokeStyle = QINK; ctx.lineWidth = 26 / k; ctx.stroke(path);
      ctx.strokeStyle = QPAPER; ctx.lineWidth = 13 / k; ctx.stroke(path);
      if (p.mark > 0) {
        ctx.setLineDash([22 / k, 18 / k]); ctx.lineWidth = 9 / k; ctx.strokeStyle = "#ffffff";
        ctx.beginPath(); ctx.moveTo(-20 / k, yOf(p.mark)); ctx.lineTo(s[0] + 20 / k, yOf(p.mark)); ctx.stroke(); ctx.setLineDash([]);
      }
      if (p.over > 0.02) {
        for (var j = 0; j < 10; j++) {
          var u = (p.clock * 0.9 + j * 0.137) % 1, side = j % 2 ? 1 : -1;
          ctx.beginPath();
          ctx.arc(s[0] / 2 + side * (s[0] * 0.18 + u * s[0] * 0.45), top + u * u * (foot - top), 18 * p.over / k, 0, Math.PI * 2);
          ctx.fillStyle = p.color; ctx.fill(); ctx.lineWidth = 5 / k; ctx.strokeStyle = QINK; ctx.stroke();
        }
      }
      ctx.restore();
    },
    box: function (p) { return [p.x - p.h / 2, p.y - p.h, p.x + p.h / 2, p.y]; }
  };

  KINDS_X.qmark = {
    draw: function (ctx, p) {
      var r = p.r, lines = p.sort === "cross" ? [[[-r, -r], [r, r]], [[r, -r], [-r, r]]] : [[[-r, 0], [-r * 0.3, r * 0.7], [r, -r * 0.8]]];
      ctx.save(); ctx.lineCap = "round"; ctx.lineJoin = "round";
      lines.forEach(function (pts, n) {
        var part = qlim(p.part * lines.length - n, 0, 1);
        if (part <= 0) return;
        var total = 0, i, len = [];
        for (i = 1; i < pts.length; i++) { len[i] = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); total += len[i]; }
        var left = total * part;
        ctx.beginPath(); ctx.moveTo(p.x + pts[0][0], p.y + pts[0][1]);
        for (i = 1; i < pts.length && left > 0; i++) {
          var f = Math.min(1, left / len[i]); left -= len[i];
          ctx.lineTo(p.x + pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, p.y + pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f);
        }
        ctx.strokeStyle = QINK; ctx.lineWidth = r * 0.48; ctx.stroke();
        ctx.strokeStyle = p.sort === "cross" ? "#e54336" : "#3f9f57"; ctx.lineWidth = r * 0.3; ctx.stroke();
      });
      ctx.restore();
    },
    box: function (p) { return [p.x - p.r, p.y - p.r, p.x + p.r, p.y + p.r]; }
  };

  KINDS_X.qcloud = {
    draw: function (ctx, p) {
      var y = p.y + Math.sin(p.clock * 2) * 6;
      var puffs = [[-230, 20, 100], [-110, -60, 130], [80, -70, 140], [220, 10, 110], [90, 60, 120], [-90, 65, 115]];
      function all(extra, fill) {
        ctx.fillStyle = fill;
        puffs.forEach(function (q) { ctx.beginPath(); ctx.arc(p.x + q[0], y + q[1], q[2] + extra, 0, Math.PI * 2); ctx.fill(); });
        [[-70, 215, 30], [-30, 270, 18]].forEach(function (q) { ctx.beginPath(); ctx.arc(p.x + q[0], y + q[1], q[2] + extra, 0, Math.PI * 2); ctx.fill(); });
      }
      all(7, QINK); all(0, QPAPER);
    },
    box: function (p) { return [p.x - 340, p.y - 220, p.x + 340, p.y + 290]; }
  };

  function qlabel(kit, T, id, text, x, y, at) {
    var px = 58, w = kit.measure(text, px) * 1.12 + 44;
    if (w > 940) { px = Math.max(56, px * 940 / w); w = 960; }
    x = qlim(x, 60 + w / 2, 1020 - w / 2); y = qlim(y, 180, 1260);
    var used = kit.ids("lab_r", at).concat(kit.ids("qlab_r", at)).concat(kit.ids("qnum_r", at)).map(function (i) { return kit.get(i, at); });
    var tries = 0;
    while (tries++ < 9 && used.some(function (u) { return Math.abs(u.y + u.h / 2 - y) < 100 && x - w / 2 < u.x + u.w && x + w / 2 > u.x; })) y += y > 700 ? -105 : 105;
    qthing(kit, T, "qlab_r" + id, "rect", { x: x - w / 2, y: y - 44, w: w, h: 88, r: 22, fill: QPAPER, stroke: QINK, lw: 6, z: 66 }, at, "pop");
    qthing(kit, T, "qlab_t" + id, "text", { x: x, y: y, text: text, size: px, color: QINK, font: "Patrick Hand", align: "center", z: 67 }, at, "fade");
    return ["qlab_r" + id, "qlab_t" + id];
  }
  function qrows(call) {
    return ((call.row && call.row.labels) || []).map(function (l) {
      return Array.isArray(l) ? { word: l[0], id: l[1], text: l[2] } : l;
    });
  }
  function qfind(kit, a, at) {
    var covered = kit.ids("qcov", at).length > 0;
    var ids = covered ? kit.ids("qb", at) : kit.ids("b_", at).concat(kit.ids("c_", at));
    for (var i = 0; i < ids.length; i++) {
      var p = kit.get(ids[i], at);
      if (p.art === a && p.x > 0 && p.x < 1080) return { id: ids[i], p: p };
    }
    return null;
  }
  function qrowLabels(call, kit, T) {
    qrows(call).forEach(function (l, i) {
      if (!l.text) return;
      var at = qlim(kit.t(l.word), T.t + 0.1, Math.max(T.t + 0.1, T.end - 0.5));
      var f = qfind(kit, l.id, at);
      qlabel(kit, T, call.n + "_" + i, l.text, f ? f.p.x : 540, f ? f.p.y - f.p.h - 65 : 220, at);
    });
  }
  function qpiece(name, fn) {
    PIECES[name] = function (call, kit) {
      var T = qtime(kit, call);
      fn(call, kit, T, qtargets(kit, call), qset(call));
      if (name !== "Label") qrowLabels(call, kit, T);
    };
  }

  qpiece("Cut open", function (call, kit, T, tg, s) {
    qback(kit, call, T, "outline");
    var a = tg[0], inner = tg[1] || a;
    var mode = s.level || (qsays(call, /run.* over|overflow|spill/) ? "runs over" : qsays(call, /stops? at|mark/) ? "stops at the mark" : qsays(call, /rise|fill|climb|build/) ? "rises" : qsays(call, /fall|drop|drain|empt|sink|lose/) ? "falls" : "holds");
    var from = 0.55, to = 0.55, mark = 0;
    if (mode === "rises") { from = 0.22; to = 0.72; }
    else if (mode === "falls") { from = 0.72; to = 0.22; }
    else if (/stops/.test(mode)) { from = 0.18; to = 0.68; mark = 0.68; }
    else if (/over/.test(mode)) { from = 0.4; to = 1.08; mark = 0.85; }
    var h = qsize(kit, a, 760, 1000), id = "qhol" + call.n;
    qthing(kit, T, id, "qhollow", { art: a, x: 540, y: 1290, h: h, level: from, mark: mark, over: 0, color: qcolor(kit, inner, "#e9a06a"), clock: T.t, z: 46 }, T.t);
    kit.to(id, { level: to }, T.act, T.d, /stops/.test(mode) ? "back" : "inout");
    if (/over/.test(mode)) kit.to(id, { over: 1 }, T.act + T.d * 0.7, 0.3);
    var others = tg.slice(1, 4);
    others.forEach(function (b, i) {
      var x = others.length === 1 ? 540 : 340 + i * 400 / (others.length - 1);
      var bh = qsize(kit, b, 220, 240), y = 1290 - h * from * 0.6;
      var bid = qput(kit, T, "qb" + call.n + "_" + i, b, { x: x, y: qlim(y, 500, 1270), h: bh, mood: s.other_mood }, T.t + 0.15 + i * 0.1);
      kit.to(bid, { y: qlim(1290 - h * to * 0.6 - i * 30, 450, 1270), mood: s.mood_after || s.other_mood || "calm" }, T.act, T.d);
      qhop(kit, bid, T.act + T.d, 0.35);
    });
    if (!others.length) {
      var d = qdraw(kit, a);
      var fy = d && d.face && d.size ? 1290 - h + d.face[1] * h / d.size[1] + 70 : 1290 - h * 0.4;
      var eid = qput(kit, T, "qb" + call.n + "_self", a, { x: 540, y: qlim(fy + 90, 500, 1270), h: qsize(kit, a, 220, 240), mood: s.mood }, T.t + 0.15);
      kit.to(eid, { mood: s.mood_after || "calm" }, T.act, 0.2);
      qhop(kit, eid, T.act, 0.4);
    }
  });

  qpiece("Step out", function (call, kit, T, tg, s) {
    var wins = kit.ids("win", T.t);
    var inArt = wins.length ? kit.get(wins[0], T.t).art : qplaceArt(kit, call);
    qplace(kit, call, T);
    var a = tg[0], h = qsize(kit, a, 940, 900);
    var trouble = /trouble/.test(s.act || ""), relieved = /relie/.test(s.act || "");
    var id = qput(kit, T, "qb" + call.n + "_0", a, { x: 540, y: 1290, h: h, mood: s.mood || (trouble ? "worried" : "calm") }, T.t, "none");
    var wid = "qwin" + call.n;
    kit.add(wid, "xwin", { x: 540, y: 800, r: 1500, art: inArt, body: "", sort: qsort(kit, T.t), clock: T.t, z: 55 }, T.t, { how: "none" });
    qlive(kit, wid, T.t);
    kit.to(wid, { x: 540, y: 1290 - h * 0.4, r: 20 }, T.t + 0.05, 0.65, "inout");
    kit.remove(wid, T.t + 0.72, 0.1);
    var at = Math.max(T.act, T.t + 0.7);
    kit.to(id, { mood: s.mood_after || (trouble ? "afraid" : relieved ? "happy" : "calm") }, at, 0.2);
    if (trouble) kit.to(id, { wig: 1 }, at, 0.2);
    else qhop(kit, id, at, 0.45);
  });

  qpiece("Split view", function (call, kit, T, tg, s) {
    qback(kit, call, T, "outline");
    var a = tg[0], better = s.better || "neither", sort = qsort(kit, T.t);
    var amount = tg[1] || (kit.facts || []).filter(function (f) { return f[2] === "crowd"; }).map(function (f) { return f[0]; })[0] || a;
    var more = s.more || (better === "lower" ? "lower" : "upper");
    var d = qdraw(kit, a), forms = d && d.forms ? Object.keys(d.forms) : [""];
    ["upper", "lower"].forEach(function (half, i) {
      var y0 = i ? 725 : 130, bad = better !== "neither" && better !== half;
      var fill = bad ? (sort === "hot" ? "#e9a06a" : "#689fd2") : "#bbdae2";
      qthing(kit, T, "qhalf" + call.n + "_" + i, "rect", { x: 40, y: y0, w: 1000, h: 575, r: 40, fill: fill, stroke: QPAPER, lw: 10, z: 46 }, T.t);
      var h = qsize(kit, a, 420, 420);
      var id = qput(kit, T, "qb" + call.n + "_" + i, a, { x: 310, y: y0 + 540, h: h, mood: s.mood, form: bad && forms[1] ? forms[1] : forms[0], grey: bad ? 0.5 : 0, gx: 1 }, T.t + i * 0.1);
      var n = half === more ? 9 : 3;
      for (var j = 0; j < n; j++) {
        var sid = qput(kit, T, "qb" + call.n + "_" + i + "_" + j, amount, { x: 640 + (j % 3) * 140, y: y0 + 220 + Math.floor(j / 3) * 160, h: qsize(kit, amount, 120, 130), mood: s.other_mood, z: 50 }, T.act + j * 0.05);
        qhop(kit, sid, T.act + 0.35 + j * 0.04, 0.35);
      }
      qhop(kit, id, T.act, T.d);
      kit.to(id, { mood: s.mood_after || s.mood || "calm" }, T.act, 0.2);
      if (better === half) {
        var mid = "qmk" + call.n;
        qthing(kit, T, mid, "qmark", { x: 130, y: y0 + 110, r: 60, sort: "tick", part: 0, z: 58 }, T.t);
        kit.to(mid, { part: 1 }, T.act + 0.2, 0.3);
      }
    });
  });

  qpiece("Sheet", function (call, kit, T, tg, s) {
    qback(kit, call, T, "desk");
    qthing(kit, T, "qpaper" + call.n, "rect", { x: 60, y: 260, w: 960, h: 1030, r: 24, fill: QPAPER, stroke: QINK, lw: 7, z: 46 }, T.t);
    qthing(kit, T, "qfold" + call.n, "line", { x: 540, y: 330, x2: 540, y2: 1220, color: QINK, lw: 5, dash: [22, 20], z: 47 }, T.t);
    var a = tg[0], works = s.works || "right";
    var spare = (kit.facts || []).filter(function (f) { return (f[2] === "other" || f[2] === "crowd" || f[2] === "part") && tg.indexOf(f[0]) < 0; }).map(function (f) { return f[0]; });
    var ways = [tg[1] || spare[0] || a, tg[2] || spare[1] || tg[1] || a];
    ["left", "right"].forEach(function (side, i) {
      var x = i ? 780 : 300, good = works === side || works === "both";
      var top = qput(kit, T, "qb" + call.n + "_w" + i, ways[i], { x: x, y: 650, h: qsize(kit, ways[i], 320, 270), mood: s.other_mood }, T.t + 0.15 + i * 0.15);
      var bot = qput(kit, T, "qb" + call.n + "_h" + i, a, { x: x, y: 970, h: qsize(kit, a, 330, 290), mood: s.mood }, T.t + 0.2 + i * 0.15);
      var at = T.act + (good ? 0.35 : 0);
      var mid = "qmk" + call.n + "_" + i;
      qthing(kit, T, mid, "qmark", { x: x, y: 1130, r: 80, sort: good ? "tick" : "cross", part: 0, z: 58 }, T.t);
      kit.to(mid, { part: 1 }, at, 0.3);
      kit.to(bot, { mood: good ? "happy" : "sad" }, at + 0.1, 0.2);
      qhop(kit, top, at, 0.4);
    });
  });

  qpiece("Stand in", function (call, kit, T, tg, s) {
    qback(kit, call, T, "card");
    var a = tg[0], h = qsize(kit, a, 760, 760), act = s.act || "lands";
    var id = qput(kit, T, "qb" + call.n + "_0", a, { x: 540, y: /lands/.test(act) ? 620 : 1220, h: h, mood: s.mood }, T.t, "pop");
    var at = T.act;
    if (/lands/.test(act)) {
      kit.to(id, { y: 1220 }, Math.max(T.t + 0.1, at - 0.3), 0.3, "in");
      qhop(kit, id, Math.max(T.t + 0.4, at), 0.45);
    } else if (/closes/.test(act)) {
      kit.to(id, { sx: 1.18, sy: 1.1 }, T.t + 0.3, Math.max(0.2, at - T.t - 0.3));
      kit.to(id, { sx: 1, sy: 1 }, at, 0.3, "back");
    } else if (/opens/.test(act)) {
      kit.to(id, { sy: 0.85, sx: 1.1 }, Math.max(T.t + 0.3, at - 0.2), 0.2);
      kit.to(id, { sy: 1.15, sx: 0.95 }, at, T.d, "back");
    } else {
      kit.to(id, { h: h * 0.45, grey: 0.6 }, at, Math.max(0.4, T.end - at - 0.1));
    }
    kit.to(id, { mood: s.mood_after || s.mood || "calm" }, at, 0.2);
  });

  qpiece("Watcher", function (call, kit, T, tg, s) {
    var a = kit.head && qbeing(kit, kit.head.trouble) ? kit.head.trouble : tg[0];
    var act = s.act || "stares", there = qfind(kit, a, T.t + 0.3), id, x, y, h;
    if (there) { id = there.id; x = there.p.x; y = there.p.y; h = there.p.h; }
    else {
      h = qsize(kit, a, 260, 260); x = 880; y = 450;
      var arrives = /arrives/.test(act);
      id = qput(kit, T, "qb" + call.n + "_w", a, { x: arrives ? 1260 : x, y: y, h: h, mood: s.mood || "sly", gx: -1, z: 58 }, T.t, arrives ? "none" : "pop");
      if (arrives) kit.to(id, { x: x }, T.t + 0.02, 0.5, "out");
      if (T.end < kit.length - 0.05 && !/goes/.test(act)) kit.to(id, { x: 1260 }, Math.max(T.t + 0.6, T.end - 0.3), 0.28, "in");
    }
    var at = Math.max(T.act, T.t + 0.55);
    kit.to(id, { mood: s.mood_after || "sly" }, at, 0.2);
    if (/blows/.test(act)) {
      var fid = "qflow" + call.n;
      qthing(kit, T, fid, "xflow", { x: x - h * 0.4, y: y - h * 0.4, x2: 420, y2: 760, part: 0, n: 5, br: 18, color: qcolor(kit, a, QPAPER), clock: at, z: 57 }, at);
      kit.to(fid, { part: 1 }, at + 0.02, 0.5);
      kit.to(id, { sx: 1.18, sy: 0.92 }, at, 0.3, "back");
    } else if (/turns/.test(act)) kit.to(id, { gx: 1, tilt: 14 }, at, 0.4);
    else if (/goes/.test(act)) kit.to(id, { x: 1300 }, at, 0.6, "in");
    else kit.to(id, { tilt: -10, gx: -1 }, at, 0.3, "back");
  });

  qpiece("Thought", function (call, kit, T, tg, s) {
    var a = tg[0], at = Math.max(T.t + 0.15, T.act - 0.3);
    var f = qfind(kit, a, at);
    var x = f ? qlim(f.p.x, 380, 700) : 540;
    var y = f ? qlim(f.p.y - f.p.h - 300, 330, 600) : 420;
    qthing(kit, T, "qcloud" + call.n, "qcloud", { x: x, y: y, clock: at, z: 68 }, at, "pop");
    var ask = s.ask === "yes" || s.ask === true;
    var pics = tg.slice(1, 3);
    if (!pics.length) {
      var t = kit.head && kit.head.trouble;
      pics = [qbeing(kit, t) && t !== a ? t : a];
    }
    var slots = pics.length + (ask ? 1 : 0);
    pics.forEach(function (b, i) {
      var id = qput(kit, T, "qb" + call.n + "_t" + i, b, { x: x + (i - (slots - 1) / 2) * 180, y: y + 80, h: qsize(kit, b, 165, 165), mood: s.other_mood, z: 69 }, at + 0.1 + i * 0.1);
      qhop(kit, id, T.act + 0.2 + i * 0.1, 0.35);
    });
    if (ask) {
      var qid = "qask" + call.n;
      qthing(kit, T, qid, "text", { x: x + ((slots - 1) / 2) * 180, y: y, text: "?", size: 170, color: QINK, weight: "900", align: "center", z: 70 }, T.act, "pop");
    }
  });

  qpiece("Label", function (call, kit, T, tg, s) {
    var rows = qrows(call).filter(function (l) { return l.text; });
    if (!rows.length) { kit.fault("call " + call.n + ": no text was written for the label"); return; }
    rows.forEach(function (l, i) {
      var a = qbeing(kit, l.id) ? l.id : tg[0];
      var at = qlim(l.word === undefined ? T.act : kit.t(l.word), T.t + 0.1, Math.max(T.t + 0.1, T.end - 0.5));
      var f = qfind(kit, a, at + 0.3);
      var x = f ? f.p.x : 540, y = f ? f.p.y - f.p.h - 80 : 240;
      var ids = qlabel(kit, T, call.n + "_" + i, l.text, x, y, at);
      if (/goes/.test(s.act || "")) {
        var off = Math.min(Math.max(at + 1, T.act), T.end - 0.1);
        ids.forEach(function (id) { kit.to(id, { a: 0 }, off, 0.2); });
      }
    });
  });

  qpiece("Mark", function (call, kit, T, tg, s) {
    var f = qfind(kit, tg[0], T.act);
    var x = f ? qlim(f.p.x + f.p.h * 0.32, 150, 930) : 800;
    var y = f ? qlim(f.p.y - f.p.h * 0.85, 250, 1200) : 420;
    var sort = s.sort === "cross" ? "cross" : "tick", id = "qmk" + call.n;
    qthing(kit, T, id, "qmark", { x: x, y: y, r: 90, sort: sort, part: 0, z: 72 }, T.act);
    kit.to(id, { part: 1 }, T.act + 0.02, 0.3);
    if (f) {
      kit.to(f.id, { mood: sort === "tick" ? "happy" : "sad" }, T.act + 0.2, 0.2);
      qhop(kit, f.id, T.act + 0.25, 0.35);
    }
  });

  qpiece("Number tag", function (call, kit, T, tg, s) {
    var m = null, re = /(\d+(?:\.\d+)?)\s*(%|°[CF]?)?/;
    var texts = qrows(call).map(function (l) { return l.text; });
    tg.forEach(function (a) { var f = qfact(kit, a); if (f) texts = texts.concat(f.slice(1)); });
    for (var i = 0; i < texts.length && !m; i++) m = String(texts[i] || "").match(re);
    if (!m) { kit.fault("call " + call.n + ": no number stands in the facts of the target"); return; }
    var v = parseFloat(m[1]), dec = (m[1].split(".")[1] || "").length, suf = m[2] || "";
    var at = Math.max(T.t + 0.1, T.act - 0.3), f2 = qfind(kit, tg[0], at + 0.3);
    var w = Math.min(600, kit.measure(m[1] + suf, 130) * 1.2 + 80);
    var x = f2 ? (f2.p.x > 540 ? f2.p.x - 260 : f2.p.x + 260) : 540;
    var y = f2 ? f2.p.y - f2.p.h - 90 : 340;
    x = qlim(x, 60 + w / 2, 1020 - w / 2); y = qlim(y, 220, 1150);
    var act = s.act || "appears";
    var from = /up/.test(act) ? 0 : /down/.test(act) ? v * 2 : v;
    qthing(kit, T, "qnum_r" + call.n, "rect", { x: x - w / 2, y: y - 90, w: w, h: 180, r: 28, fill: QPAPER, stroke: QINK, lw: 7, z: 74 }, at, "pop");
    var id = "qnum_t" + call.n;
    qthing(kit, T, id, "text", { x: x, y: y, num: from, dec: dec, pre: "", suf: suf, size: 130, color: QINK, font: "Patrick Hand", align: "center", z: 75 }, at, "fade");
    if (from !== v) kit.to(id, { num: v }, at + 0.25, qlim(T.end - at - 0.4, 0.3, 1), "out");
  });
})();

// ---- added later: Cut open, Route, Step inside, Label
(function () {
  var INK = "#1e2c45", PAPER = "#fbf6e9";
  var OVER = { "Watcher": 1, "Thought": 1, "Label": 1, "Mark": 1, "Number tag": 1, "Hand": 1, "Sign": 1 };
  var OWN = { "Cut open": 1, "Route": 1, "Step out": 1, "Split view": 1, "Sheet": 1, "Stand in": 1 };

  function lim(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function drawing(kit, a) { return kit.assets && kit.assets.drawings && kit.assets.drawings[a]; }
  function sizeOf(kit, a) { var d = drawing(kit, a); return d && d.size ? d.size : [400, 400]; }
  function fit(kit, a, w, h) { var s = sizeOf(kit, a); return Math.min(h, w * s[1] / s[0]); }
  function factOf(kit, a) { return (kit.facts || []).filter(function (f) { return f[0] === a; })[0]; }
  function roleOf(kit, a) { var f = factOf(kit, a); return f ? f[2] : ""; }
  function being(kit, a) {
    if (!a || roleOf(kit, a) === "place") return false;
    var d = drawing(kit, a);
    return !!factOf(kit, a) || !!(d && d.face);
  }
  function heroOf(kit) {
    var h = kit.head && kit.head.hero;
    if (being(kit, h)) return h;
    var f = (kit.facts || []).filter(function (r) { return r[2] !== "place"; })[0];
    return f ? f[0] : "hero";
  }
  function targets(kit, call) {
    var list = String(call.target || "").split(/[,;+]/).map(function (s) { return s.trim(); })
      .filter(function (s, i, all) { return being(kit, s) && all.indexOf(s) === i; });
    if (!list.length) { kit.fault("call " + call.n + ": no known being in the target, the hero is shown instead"); list = [heroOf(kit)]; }
    return list;
  }
  function formOf(kit, a, want) {
    var d = drawing(kit, a);
    if (!d || !d.forms) return "";
    return want && d.forms[want] ? want : Object.keys(d.forms)[0];
  }
  function colorOf(kit, a, fallback) {
    var d = drawing(kit, a), parts = d && d.forms ? d.forms[formOf(kit, a)] : [];
    for (var i = 0; i < parts.length; i++) if (parts[i].fill) return parts[i].fill;
    return fallback;
  }
  function timing(kit, call) {
    var t = call.first === 0 ? 0 : Math.max(0, call.t0 - (OVER[call.name] ? 0 : 0.15));
    var end = kit.length, next = null;
    (kit.calls || []).forEach(function (c) {
      var at = c.t0 - 0.15;
      if (c.n !== call.n && !OVER[c.name] && at > t + 0.2 && at < end) { end = at; next = c; }
    });
    var w = (call.settings || {}).act_word; if (w === undefined || w === null) w = call.last;
    var act = lim(kit.t(w), t + 0.3, Math.max(t + 0.3, end - 0.5));
    return { t: t, act: act, end: end, next: next, d: lim(end - act - 0.05, 0.2, 0.5) };
  }
  function ending(kit, T, id) {
    if (T.end >= kit.length - 0.05) return;
    var keep = !T.next ? 0 : T.next.name === "Step inside" ? 1.1 : OWN[T.next.name] ? 0 : 0.18;
    kit.remove(id, T.end + keep, 0.05);
  }
  function thing(kit, T, id, kind, props, at, how) {
    kit.add(id, kind, props, at, { how: how || "none", dur: 0.25 });
    if (props.clock !== undefined) kit.to(id, { clock: kit.length }, at + 0.01, Math.max(0.1, kit.length - at - 0.01), "linear");
    ending(kit, T, id);
    return id;
  }
  function put(kit, T, id, a, o, at) {
    var s = sizeOf(kit, a);
    return thing(kit, T, id, "xbeing", {
      art: a, ratio: s[0] / s[1], x: o.x, y: o.y, h: o.h, mood: o.mood || "calm", z: o.z || 48, gx: o.gx || 0, gy: 0,
      grey: 0, sx: 1, sy: 1, tilt: 0, arms: 0, armL: [-0.18, -0.1], armR: [0.18, -0.1], wig: 0, stiff: 0,
      form: formOf(kit, a, o.mood), wide: 1, clock: at, phase: (o.x % 29) / 10
    }, at, "pop");
  }
  function hop(kit, id, at, d) {
    kit.to(id, { sy: 0.9, sx: 1.08 }, at, d * 0.4, "out");
    kit.to(id, { sy: 1, sx: 1 }, at + d * 0.4, d * 0.6, "back");
  }
  function rows(call) {
    return ((call.row && call.row.labels) || []).map(function (l) {
      return Array.isArray(l) ? { word: l[0], id: l[1], text: l[2] } : l;
    });
  }
  function find(kit, a, at) {
    var covered = kit.ids("qcov", at).length > 0;
    var ids = kit.ids("khol", at).concat(kit.ids("qb", at));
    if (!covered) ids = ids.concat(kit.ids("b_", at), kit.ids("c_", at));
    for (var i = 0; i < ids.length; i++) {
      var p = kit.get(ids[i], at);
      if (p.art === a && p.x > 0 && p.x < 1080) return { id: ids[i], p: p };
    }
    return null;
  }

  function tag(kit, T, key, a, text, at) {
    var look = Math.min(at + 0.4, Math.max(at, T.end - 0.1));
    var f = find(kit, a, look), p;
    if (f) p = f.p;
    else {
      var h = fit(kit, a, 300, 300);
      put(kit, T, "qb" + key + "_named", a, { x: 290, y: 900, h: h, z: 62 }, at);
      p = { x: 290, y: 900, h: h, ratio: sizeOf(kit, a)[0] / sizeOf(kit, a)[1] };
    }
    var px = 58, w = kit.measure(text, px) * 1.12 + 44;
    var half = p.h * (p.ratio || 1) * (p.wide || 1) / 2, top = p.y - p.h;
    var x, y = lim(p.y - p.h * 0.62, 190, 1250), from, to;
    var right = p.x + half + 36 + w <= 1026, left = p.x - half - 36 - w >= 54;
    if (right && (p.x <= 540 || !left)) { x = p.x + half + 36 + w / 2; from = [p.x + half * 0.8, y]; to = [x - w / 2, y]; }
    else if (left) { x = p.x - half - 36 - w / 2; from = [p.x - half * 0.8, y]; to = [x + w / 2, y]; }
    else {
      var above = top - 80 >= 190;
      x = lim(p.x + half * 0.4, 60 + w / 2, 1020 - w / 2);
      y = above ? Math.min(1250, top - 80) : lim(p.y - p.h * 0.1, 190, 1270);
      from = above ? [p.x, top + 12] : [p.x, y - 90];
      to = above ? [x, y + 44] : [x, y - 44];
    }
    var used = kit.ids("lab_r", at).concat(kit.ids("qlab_r", at), kit.ids("qnum_r", at)).map(function (i) { return kit.get(i, at); });
    var tries = 0, step = y > 700 ? -100 : 100;
    while (tries++ < 8 && used.some(function (u) { return Math.abs(u.y + u.h / 2 - y) < 96 && x - w / 2 < u.x + u.w && x + w / 2 > u.x; })) { y += step; to[1] += step; }
    var ids = ["qlab_s" + key, "qlab_r" + key, "qlab_t" + key];
    thing(kit, T, ids[0], "line", { x: from[0], y: from[1], x2: to[0], y2: to[1], color: INK, lw: 6, z: 64 }, at, "fade");
    thing(kit, T, ids[1], "rect", { x: x - w / 2, y: y - 44, w: w, h: 88, r: 22, fill: PAPER, stroke: INK, lw: 6, z: 66 }, at, "pop");
    thing(kit, T, ids[2], "text", { x: x, y: y, text: text, size: px, color: INK, font: "Patrick Hand", align: "center", z: 67 }, at, "fade");
    return ids;
  }
  function rowTags(call, kit, T, tg) {
    rows(call).forEach(function (l, i) {
      if (!l.text) return;
      var at = lim(kit.t(l.word), T.t + 0.1, Math.max(T.t + 0.1, T.end - 0.5));
      tag(kit, T, "k" + call.n + "_" + i, being(kit, l.id) ? l.id : tg[0], l.text, at);
    });
  }

  KINDS_X.khollow = {
    draw: function (ctx, p, kit) {
      var d = drawing(kit, p.art), s = sizeOf(kit, p.art), k = p.h / s[1];
      var foot = d && d.foot ? d.foot[1] : s[1], top = d && d.top ? d.top[1] : 0;
      var path = new Path2D();
      if (d && d.hollow) path = new Path2D(d.hollow);
      else if (d && d.forms) d.forms[formOf(kit, p.art)].forEach(function (q) { if (q.fill) path.addPath(new Path2D(q.d)); });
      else path.ellipse(s[0] / 2, s[1] / 2, s[0] * 0.46, s[1] * 0.48, 0, 0, Math.PI * 2);
      function yOf(v) { return foot - (foot - top) * v; }
      ctx.save();
      ctx.translate(p.x, p.y); ctx.scale(k, k); ctx.translate(-s[0] / 2, -foot);
      ctx.lineJoin = "round"; ctx.lineCap = "round";
      ctx.strokeStyle = INK; ctx.lineWidth = 40 / k; ctx.stroke(path);
      ctx.strokeStyle = PAPER; ctx.lineWidth = 26 / k; ctx.stroke(path);
      ctx.fillStyle = "#d5def0"; ctx.fill(path);
      ctx.save(); ctx.clip(path);
      var ly = yOf(p.level);
      ctx.beginPath(); ctx.moveTo(-s[0], s[1] * 2);
      for (var i = 0; i <= 24; i++) {
        var x = -20 + i * (s[0] + 40) / 24;
        ctx.lineTo(x, ly + Math.sin(i * 0.8 + p.clock * 4) * 9 / k);
      }
      ctx.lineTo(s[0] * 2, s[1] * 2); ctx.closePath();
      ctx.fillStyle = p.color; ctx.fill(); ctx.lineWidth = 7 / k; ctx.strokeStyle = INK; ctx.stroke();
      ctx.restore();
      if (p.mark > 0) {
        ctx.setLineDash([22 / k, 18 / k]);
        ctx.beginPath(); ctx.moveTo(0, yOf(p.mark)); ctx.lineTo(s[0], yOf(p.mark));
        ctx.lineWidth = 16 / k; ctx.strokeStyle = INK; ctx.stroke();
        ctx.lineWidth = 8 / k; ctx.strokeStyle = "#ffffff"; ctx.stroke();
        ctx.setLineDash([]);
      }
      if (p.over > 0.02) {
        for (var j = 0; j < 10; j++) {
          var u = (p.clock * 0.9 + j * 0.137) % 1, side = j % 2 ? 1 : -1;
          ctx.beginPath();
          ctx.arc(s[0] / 2 + side * (s[0] * 0.15 + u * s[0] * 0.36), top + u * u * (foot - top), 18 * p.over / k, 0, Math.PI * 2);
          ctx.fillStyle = p.color; ctx.fill(); ctx.lineWidth = 5 / k; ctx.strokeStyle = INK; ctx.stroke();
        }
      }
      ctx.restore();
      var only = { assets: { drawings: {} } };
      only.assets.drawings[p.art] = { size: s, face: d && d.face ? d.face : [s[0] / 2, s[1] * 0.45, s[0] * 0.4], foot: [s[0] / 2, foot], forms: { x: [] } };
      KINDS_X.xbeing.draw(ctx, { art: p.art, form: "x", x: p.x, y: p.y, h: p.h, mood: p.mood, sx: 1, sy: 1, tilt: 0, arms: 0, wig: 0, stiff: 1, grey: 0, gx: 0, gy: 0, phase: 0.7, clock: p.clock, wide: 1 }, only);
    },
    box: function (p) { var w = p.h * p.ratio; return [p.x - w / 2, p.y - p.h, p.x + w / 2, p.y]; }
  };

  PIECES["Cut open"] = function (call, kit) {
    var T = timing(kit, call), tg = targets(kit, call), s = call.settings || {};
    thing(kit, T, "qcov" + call.n, "qback", { style: "outline", clock: T.t, z: 45 }, T.t);
    var a = tg[0], others = tg.slice(1, 4), words = String(s.act || "") + " " + String(call.idea || "");
    var mode = s.level || (/run.* over|overflow|spill/i.test(words) ? "runs over" : /stops? at|mark/i.test(words) ? "stops at the mark" : /rise|fill|climb|build/i.test(words) ? "rises" : /fall|drop|drain|empt|sink|lose/i.test(words) ? "falls" : "holds");
    var from = 0.5, to = 0.5, mark = 0;
    if (mode === "rises") { from = 0.2; to = 0.7; }
    else if (mode === "falls") { from = 0.7; to = 0.2; }
    else if (/stops/.test(mode)) { from = 0.15; to = 0.65; mark = 0.65; }
    else if (/over/.test(mode)) { from = 0.4; to = 1.08; mark = 0.85; }
    var h = others.length ? fit(kit, a, 600, 900) : fit(kit, a, 820, 950);
    var ratio = sizeOf(kit, a)[0] / sizeOf(kit, a)[1], id = "khol" + call.n;
    thing(kit, T, id, "khollow", { art: a, ratio: ratio, x: others.length ? 390 : 540, y: 1280, h: h, level: from, mark: mark, over: 0, color: colorOf(kit, others[0] || a, "#e9a06a"), mood: s.mood || "calm", clock: T.t, z: 46 }, T.t);
    kit.to(id, { level: to }, T.act, T.d, /stops/.test(mode) ? "back" : "inout");
    kit.to(id, { mood: s.mood_after || s.mood || "calm" }, T.act, 0.2);
    if (/over/.test(mode)) kit.to(id, { over: 1 }, T.act + T.d * 0.7, 0.3);
    others.forEach(function (b, i) {
      var bid = put(kit, T, "qb" + call.n + "_" + i, b, { x: 870, y: 1270 - i * 290, h: fit(kit, b, 230, 250), mood: s.other_mood, gx: -1 }, T.t + 0.15 + i * 0.1);
      kit.to(bid, { mood: s.mood_after || s.other_mood || "calm" }, T.act, 0.2);
      hop(kit, bid, T.act + i * 0.08, 0.4);
    });
    rowTags(call, kit, T, tg);
  };

  function bez(p, u) {
    var v = 1 - u;
    return [v * v * p.x + 2 * v * u * p.cx + u * u * p.x2, v * v * p.y + 2 * v * u * p.cy + u * u * p.y2];
  }
  KINDS_X.kroute = {
    draw: function (ctx, p, kit) {
      if (p.part <= 0.01) return;
      var i, q;
      ctx.save(); ctx.lineCap = "round"; ctx.setLineDash([2, 30]);
      ctx.beginPath(); ctx.moveTo(p.x, p.y);
      for (i = 1; i <= 30; i++) { q = bez(p, p.part * i / 30); ctx.lineTo(q[0], q[1]); }
      ctx.strokeStyle = INK; ctx.lineWidth = 18; ctx.stroke();
      ctx.strokeStyle = PAPER; ctx.lineWidth = 10; ctx.stroke();
      ctx.restore();
      for (var j = 0; j < p.n; j++) {
        var u = (j / p.n + p.clock * 0.32) % 1, scale = 1;
        if (p.fro) { u = 1 - Math.abs(1 - 2 * ((p.clock * 0.3 + j * 0.09) % 1)); if (u > p.part) continue; }
        else if (p.halt > 0) {
          u = Math.max(0.04, p.part - j * 0.14) + Math.sin(p.clock * 9 + j) * 0.008;
        } else if (p.stay && j === 0) u = 0.14;
        else {
          if (u > p.part) continue;
          scale = lim(Math.min(u, 1 - u) * 7, 0.05, 1);
        }
        q = bez(p, u);
        var h = p.hh * scale;
        if (!p.art) {
          ctx.beginPath(); ctx.arc(q[0], q[1], h * 0.2, 0, Math.PI * 2);
          ctx.fillStyle = PAPER; ctx.fill(); ctx.lineWidth = 6; ctx.strokeStyle = INK; ctx.stroke();
          continue;
        }
        KINDS_X.xbeing.draw(ctx, { art: p.art, form: formOf(kit, p.art), x: q[0], y: q[1] + h / 2, h: h, mood: p.mood, sx: 1, sy: 1, tilt: Math.sin(p.clock * 9 + j) * 6, arms: 0, wig: 0, stiff: 0, grey: 0, gx: p.x2 > p.x ? 1 : -1, gy: 0, phase: j, clock: p.clock, wide: 1 }, kit);
      }
    },
    box: function (p) { return [Math.min(p.x, p.x2, p.cx), Math.min(p.y, p.y2, p.cy), Math.max(p.x, p.x2, p.cx), Math.max(p.y, p.y2, p.cy)]; }
  };

  PIECES["Route"] = function (call, kit) {
    var T = timing(kit, call), tg = targets(kit, call), s = call.settings || {};
    var sort = kit.has("place") ? kit.get("place", T.t).to || "well" : "well";
    var art = kit.has("place") ? kit.get("place", T.t).art : "";
    thing(kit, T, "qcov" + call.n, "xplace", { art: art, open: 0, from: sort, to: sort, mix: 1, sweep: 0, clock: T.t, z: 45 }, T.t);
    var fp = being(kit, s.from_part) ? s.from_part : null, tp = being(kit, s.to_part) ? s.to_part : null;
    var runner = tg.filter(function (x) { return roleOf(kit, x) === "crowd"; })[0] || null;
    if (!runner) {
      var parts = [fp, tp].filter(function (x) { return x && (tg.length > 1 || tg.indexOf(x) < 0); });
      runner = parts[0] || (kit.facts || []).filter(function (f) { return f[2] === "crowd" && tg.indexOf(f[0]) < 0; }).map(function (f) { return f[0]; })[0] || null;
    }
    var ends = tg.filter(function (x) { return x !== runner; });
    var a = fp && fp !== runner ? fp : null, b = tp && tp !== runner && tp !== a ? tp : null;
    if (!a) a = ends.filter(function (x) { return x !== b; })[0] || null;
    if (!b) b = ends.filter(function (x) { return x !== a; })[0] || null;
    if (!a) { a = b || heroOf(kit); b = null; }
    if (a === runner) runner = null;
    var extra = ends.filter(function (x) { return x !== a && x !== b; }).slice(0, 3);
    var at = Math.max(T.t + 0.3, T.act - 0.5), way = String(s.way || "");
    var ah = fit(kit, a, b ? 360 : 500, b ? 440 : 520), ax = b ? 260 : 540;
    var ak = put(kit, T, "qb" + call.n + "_a", a, { x: ax, y: 1285, h: ah, mood: s.mood, gx: b ? 1 : 0 }, T.t);
    var bh = 0, bk = null;
    if (b) {
      bh = fit(kit, b, 340, 420);
      bk = put(kit, T, "qb" + call.n + "_b", b, { x: 820, y: 1285, h: bh, mood: s.other_mood, gx: -1 }, T.t + 0.1);
    }
    extra.forEach(function (x, i) {
      put(kit, T, "qb" + call.n + "_e" + i, x, { x: 540 + (i - (extra.length - 1) / 2) * 310, y: 500, h: fit(kit, x, 260, 250), mood: s.other_mood }, T.t + 0.15 + i * 0.1);
    });
    var top = 1285 - ah, mid = 1285 - ah * 0.5, paths;
    if (b) {
      var y1 = top - 50, y2 = 1285 - bh - 50;
      paths = [[ax + 30, y1, 540, Math.min(y1, y2) - 240, 800, y2]];
    } else if (/down/.test(way)) paths = [[180, 320, 420, 340, 440, top + 20], [900, 320, 660, 340, 640, top + 20]];
    else if (/\bin\b/.test(way)) paths = [[120, 420, 300, 500, 420, mid], [960, 420, 780, 500, 660, mid]];
    else if (/out/.test(way)) paths = [[420, mid, 300, 500, 120, 420], [660, mid, 780, 500, 960, 420]];
    else paths = [[440, top + 20, 420, 420, 160, 320], [640, top + 20, 660, 420, 920, 320]];
    var halt = /halfway/.test(s.end || "") ? 1 : 0;
    paths.forEach(function (q, i) {
      var back = /against/.test(way) && i % 2;
      var id = "qroute" + call.n + "_" + i;
      thing(kit, T, id, "kroute", {
        x: back ? q[4] : q[0], y: back ? q[5] : q[1], cx: q[2], cy: q[3], x2: back ? q[0] : q[4], y2: back ? q[1] : q[5],
        part: 0, n: paths.length > 1 ? 3 : 4, hh: 140, art: runner || "", mood: s.mood || "happy",
        halt: halt, stay: /behind/.test(s.end || "") ? 1 : 0, fro: /fro/.test(way) ? 1 : 0, clock: at, z: 52
      }, at);
      kit.to(id, { part: halt ? 0.55 : 1 }, at + 0.02 + i * 0.06, 0.7, "inout");
    });
    kit.to(ak, { mood: s.mood_after || s.mood || "calm" }, T.act, 0.2);
    hop(kit, ak, T.act, T.d);
    if (bk) { kit.to(bk, { mood: s.other_mood || "calm" }, at + 0.6, 0.2); hop(kit, bk, at + 0.65, 0.3); }
    rowTags(call, kit, T, tg);
  };

  var inner = PIECES["Step inside"];
  PIECES["Step inside"] = function (call, kit) {
    var a = targets(kit, call)[0], win = null, k2 = {};
    for (var key in kit) k2[key] = typeof kit[key] === "function" ? kit[key].bind(kit) : kit[key];
    k2.add = function (id, kind, props, at, how) {
      if (kind === "xwin") {
        win = id;
        var f = find(kit, a, at);
        if (f) {
          var p = {}, n;
          for (n in props) p[n] = props[n];
          var d = drawing(kit, a), s = sizeOf(kit, a), k = f.p.h / s[1];
          var foot = d && d.foot ? d.foot[1] : s[1];
          var face = d && d.face ? d.face : [s[0] / 2, s[1] * 0.45, s[0] * 0.5];
          var mouth = f.p.y - (foot - face[1]) * k + face[2] * k * 0.45;
          p.x = f.p.x;
          p.y = Math.min(f.p.y - 15, Math.max(mouth + 60, f.p.y - f.p.h * 0.22));
          if (kit.ids("qcov", at).length) p.z = 62;
          props = p;
        }
      }
      return kit.add(id, kind, props, at, how);
    };
    k2.to = function (id, props, at, dur, ease) {
      if (id === win && props.r >= 1000) props = { r: 2300 };
      return kit.to(id, props, at, dur, ease);
    };
    inner(call, k2);
  };

  PIECES["Label"] = function (call, kit) {
    var T = timing(kit, call), tg = targets(kit, call), s = call.settings || {};
    var list = rows(call).filter(function (l) { return l.text; });
    if (!list.length) { kit.fault("call " + call.n + ": no text was written for the label"); return; }
    list.forEach(function (l, i) {
      var a = being(kit, l.id) ? l.id : tg[0];
      var at = lim(l.word === undefined ? T.act : kit.t(l.word), T.t + 0.1, Math.max(T.t + 0.1, T.end - 0.5));
      var ids = tag(kit, T, "k" + call.n + "_" + i, a, l.text, at);
      if (/goes/.test(s.act || "")) {
        var off = Math.min(Math.max(at + 1, T.act), T.end - 0.25);
        ids.forEach(function (id) { kit.to(id, { a: 0 }, off, 0.2); });
      }
    });
  };
})();