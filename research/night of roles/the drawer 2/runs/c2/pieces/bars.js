// 1 STATES: s0 floor and names; s1 bars with values; s2 biggest turns accent; s3 others dim and biggest value is large on top.
// 2 MOVES: bar height and counted value glide 0-1; colour blends 1-2; other bars and values fade, then the big value rises and grows 2-3.
// 3 BOX: width 100% always; height runs from the highest painted thing (floor, value or big value) down to the last name line.
// 4 ANCHORS: floor middle and the top of the biggest bar, from the same layout as draw.
// 5 INPUTS: columns are w/n; names wrap to 3 lines with an ellipsis; wide values turn compact (K, M, B), then squeeze.
// 6 LEAST SIZES: text 40 px; floor 24 px; bar width at least 70 px (a tiny value keeps its true height, with a 6 px nub).
// 7 DEPTH: bar face and darker side, shadow on the floor, light top edge; floor has a top and a darker front.
// 8 EDGES: the big value is fitted to w-40; header space is reserved above the bars; names stay inside their columns.
KINDS["bars"] = (function(){
  function cl(v){ return Math.max(0, Math.min(1, v)); }
  function sm(v){ v = cl(v); return v*v*(3-2*v); }
  function lp(a,b,t){ return a+(b-a)*t; }
  function mix(a,b,t){
    var x = parseInt(a.slice(1),16), y = parseInt(b.slice(1),16);
    return "rgb(" + [16,8,0].map(function(k){ return Math.round(lp((x>>k)&255, (y>>k)&255, t)); }).join(",") + ")";
  }
  function font(px){ return "bold " + px + "px sans-serif"; }
  function est(t,px){ return String(t).length*px*0.6; }
  function wid(c,t,px){ if(!c) return est(t,px); c.font = font(px); return c.measureText(t).width; }
  function short(v){
    var a = Math.abs(v), u = ["","K","M","B","T"], i = 0;
    while(a >= 999.5 && i < 4){ a /= 1000; i++; }
    return (v<0?"-":"") + (a >= 100 ? Math.round(a) : Math.round(a*10)/10) + u[i];
  }
  function fmt(v,final,unit,comp){
    var t;
    if(comp) t = short(Math.abs(v));
    else {
      var d = Number.isInteger(final) ? 0 : 2, q = Math.abs(v).toFixed(d).split(".");
      t = q[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",") + (q[1] ? "." + q[1] : "");
    }
    return (v<0 && Number(Math.abs(v).toFixed(2))>0 ? "-" : "") + (unit||"") + t;
  }
  function wrap(c,text,max,n){
    var words = String(text).split(/\s+/), lines = [], cur = "";
    words.forEach(function(word){
      var t = cur ? cur + " " + word : word;
      if(wid(c,t,40) <= max){ cur = t; return; }
      if(cur) lines.push(cur);
      cur = "";
      Array.from(word).forEach(function(ch){
        if(cur && wid(c,cur+ch,40) > max){ lines.push(cur); cur = ch; } else cur += ch;
      });
    });
    if(cur) lines.push(cur);
    if(lines.length > n){
      lines.length = n;
      var last = lines[n-1];
      while(last.length > 1 && wid(c,last+"…",40) > max) last = last.slice(0,-1);
      lines[n-1] = last + "…";
    }
    return lines;
  }
  function layout(c,p){
    var items = p.items || [], n = Math.max(1, items.length);
    var L = p.x - p.w/2, T = p.y - p.h/2, col = p.w/n;
    var names = items.map(function(it){ return wrap(c, it[0], col-14, 3); });
    var rows = Math.max.apply(null, [1].concat(names.map(function(a){ return a.length; })));
    var base = T + p.h - (rows*46 + 48);
    var big = 0;
    items.forEach(function(it,i){ if(it[1] > items[big][1]) big = i; });
    var max = Math.max.apply(null, [0].concat(items.map(function(it){ return it[1]; }))) || 1;
    var full = base - (T + 270);
    var comp = items.some(function(it){ return wid(c, fmt(it[1],it[1],p.unit,false), 40) > col-10; });
    var g = sm(p.s), a = sm(p.s-1), d = cl(p.s-2), e = sm((d-0.4)/0.6);
    var bw = Math.min(190, Math.max(70, col*0.66));
    var bars = items.map(function(it,i){
      var h = Math.max(0, it[1])/max*full*g;
      if(g > 0) h = Math.max(h, 6*g);
      return { x: L + col*(i+0.5), h: h, text: fmt(it[1]*g, it[1], p.unit, comp) };
    });
    var hero = null;
    if(items.length){
      var it = items[big], end = fmt(it[1],it[1],p.unit,false);
      var px = Math.min(170, Math.floor(170*(p.w-60)/Math.max(1, wid(c,end,170))));
      px = Math.max(64, px);
      var text = e > 0.5 ? end : bars[big].text;
      hero = { x: lp(bars[big].x, p.x, e), y: lp(base - bars[big].h - 36, T + 110, e), px: lp(40, px, e), max: lp(col-8, p.w-40, e), text: text };
    }
    return { L:L, T:T, col:col, base:base, names:names, rows:rows, big:big, bars:bars, hero:hero, bw:bw, g:g, a:a, d:d };
  }
  return {
    draw: function(c,p){
      var q = layout(c,p), k = p.col, dim = sm(q.d/0.6), gone = 1 - cl(q.d/0.4), show = cl(q.g*3);
      c.save();
      c.textAlign = "center"; c.textBaseline = "middle";
      c.fillStyle = k.paper; c.fillRect(q.L, q.base, p.w, 14);
      c.fillStyle = mix(k.paper, k.ink, 0.3); c.fillRect(q.L, q.base+14, p.w, 10);
      q.bars.forEach(function(b,i){
        var hero = i === q.big, al = hero ? 1 : lp(1, 0.25, dim), x = b.x - q.bw/2;
        if(b.h > 0){
          c.globalAlpha = al*0.22*show; c.fillStyle = "#000000";
          c.beginPath(); c.ellipse(b.x+6, q.base+5, q.bw*0.55, 8, 0, 0, Math.PI*2); c.fill();
          var face = hero ? mix(k.second, k.accent, q.a) : k.second;
          c.globalAlpha = al; c.fillStyle = face; c.fillRect(x, q.base-b.h, q.bw, b.h);
          c.fillStyle = "rgba(0,0,0,0.22)"; c.fillRect(x+q.bw*0.76, q.base-b.h, q.bw*0.24, b.h);
          c.fillStyle = "rgba(255,255,255,0.35)"; c.fillRect(x, q.base-b.h, q.bw, Math.min(8, b.h));
        }
        var va = show*(hero ? 0 : gone);
        if(va > 0){
          c.globalAlpha = va; c.fillStyle = k.ink; c.font = font(40);
          c.fillText(b.text, b.x, q.base-b.h-36, q.col-8);
        }
        c.globalAlpha = al; c.fillStyle = k.ink; c.font = font(40);
        q.names[i].forEach(function(line,j){ c.fillText(line, b.x, q.base+54+j*46, q.col-8); });
      });
      if(q.hero && show > 0){
        c.globalAlpha = show; c.fillStyle = k.ink; c.font = font(q.hero.px);
        c.fillText(q.hero.text, q.hero.x, q.hero.y, q.hero.max);
      }
      c.restore();
    },
    box: function(p){
      var q = layout(null,p), y0 = q.base;
      if(q.g > 0){
        q.bars.forEach(function(b,i){
          y0 = Math.min(y0, q.base-b.h);
          if(i !== q.big && q.d < 0.4) y0 = Math.min(y0, q.base-b.h-60);
        });
        if(q.hero) y0 = Math.min(y0, q.hero.y - q.hero.px*0.55);
      }
      return [q.L, y0, q.L+p.w, q.base+54+(q.rows-1)*46+24];
    },
    report: function(p){
      var q = layout(null,p), b = q.bars[q.big];
      return { state: ["axis","grown","biggest","alone"][Math.round(Math.max(0,Math.min(3,p.s)))],
        anchors: { floor: [p.x, q.base], biggest: b ? [b.x, q.base-b.h] : [p.x, q.base] } };
    }
  };
})();
