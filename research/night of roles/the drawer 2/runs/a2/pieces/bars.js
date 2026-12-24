KINDS["bars"] = (function(){
  function cl(v){ return Math.max(0, Math.min(1, v)); }
  function ez(v){ v = cl(v); return v*v*(3-2*v); }
  function lerp(a,b,t){ return a+(b-a)*t; }
  function mix(a,b,t){
    function h(s){ s = s.replace('#',''); if(s.length===3) s = s.replace(/(.)/g,'$1$1'); return [0,2,4].map(function(i){ return parseInt(s.substr(i,2),16); }); }
    var x = h(a), y = h(b);
    return 'rgb(' + x.map(function(v,i){ return Math.round(lerp(v,y[i],t)); }).join(',') + ')';
  }
  function est(s,size){
    var n = 0;
    Array.from(s).forEach(function(ch){
      n += ch.charCodeAt(0) > 0x2E80 ? 1 : /[il.,:;'!| ]/.test(ch) ? 0.3 : /[mwMW@%]/.test(ch) ? 0.9 : /[A-Z]/.test(ch) ? 0.7 : 0.6;
    });
    return n*size;
  }
  function wrap(str,size,max,lines){
    var out = [], cur = '';
    String(str).split(/\s+/).filter(Boolean).forEach(function(word){
      var t = cur ? cur+' '+word : word;
      if(est(t,size) <= max){ cur = t; return; }
      if(cur) out.push(cur);
      cur = '';
      Array.from(word).forEach(function(ch){
        if(cur && est(cur+ch,size) > max){ out.push(cur); cur = ''; }
        cur += ch;
      });
    });
    if(cur) out.push(cur);
    if(out.length > lines){
      out = out.slice(0,lines);
      var l = out[lines-1];
      while(l.length > 1 && est(l+'…',size) > max) l = l.slice(0,-1);
      out[lines-1] = l+'…';
    }
    return out;
  }
  function decimals(v){ var m = String(v).split('.')[1]; return m ? Math.min(2,m.length) : 0; }
  function full(v,unit,dec){
    var q = Math.abs(v).toFixed(dec).split('.');
    q[0] = q[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    return (v < 0 && +Math.abs(v).toFixed(dec) ? '-' : '') + unit + q.join('.');
  }
  function formatter(final,unit,max){
    var dec = decimals(final), a = Math.abs(final);
    if(est(full(final,unit,dec),42) <= max) return function(v){ return full(v,unit,dec); };
    var div = a >= 1e12 ? 1e12 : a >= 1e9 ? 1e9 : a >= 1e6 ? 1e6 : a >= 1e3 ? 1e3 : 1;
    var suf = {1:'',1000:'K',1000000:'M',1000000000:'B',1000000000000:'T'}[div];
    var d = est(full(final/div,unit,1)+suf,42) <= max ? 1 : 0;
    return function(v){ return full(v/div,unit,d).replace(/\.0$/,'') + suf; };
  }
  function layout(p){
    var items = p.items || [], n = Math.max(1,items.length);
    var x0 = p.x-p.w/2, y0 = p.y-p.h/2, col = (p.w-20)/n;
    var names = items.map(function(it){ return wrap(it[0],40,col-14,3); });
    var lines = names.reduce(function(m,a){ return Math.max(m,a.length); },1);
    var fy = y0+p.h - (lines*46+28);
    var top = y0+210;
    var vals = items.map(function(it){ return +it[1] || 0; });
    var max = Math.max.apply(null, vals.concat([0]));
    var big = Math.max(0, vals.indexOf(max));
    var g = ez(p.s);
    var bars = items.map(function(it,i){
      var h = max > 0 ? Math.max(0,vals[i])/max*(fy-top) : 0;
      return {cx: x0+10+col*(i+0.5), w: Math.min(190,col*0.68), h: h*g, v: vals[i]};
    });
    var k = ez((p.s-2)*2-1), bigText = null;
    if(bars.length){
      var b = bars[big], unit = String(p.unit || '');
      var f = formatter(b.v,unit,col-10);
      var finalStr = full(b.v,unit,decimals(b.v));
      var largeSize = Math.max(64, Math.min(150, (p.w-40)/Math.max(1,est(finalStr,1))));
      var str = k > 0.5 ? finalStr : f(b.v*g);
      var size = lerp(42,largeSize,k);
      var tw = Math.min(p.w-20, est(str,size));
      var tx = Math.max(x0+10+tw/2, Math.min(x0+p.w-10-tw/2, b.cx));
      bigText = {str:str, size:size, w:tw, x:tx, y:fy-b.h-18};
    }
    return {x0:x0, y0:y0, col:col, names:names, lines:lines, fy:fy, bars:bars, big:big, g:g, bigText:bigText};
  }
  return {
    draw: function(c,p,kit){
      var L = layout(p), C = p.col, s = p.s;
      var hi = ez(s-1), dim = ez(s-2);
      c.save();
      c.textAlign = 'center'; c.textBaseline = 'alphabetic';
      L.bars.forEach(function(b,i){
        var isBig = i === L.big;
        c.globalAlpha = isBig ? 1 : 1-0.75*dim;
        c.fillStyle = isBig ? mix(C.ink,C.accent,hi) : C.ink;
        if(b.h > 0) c.fillRect(b.cx-b.w/2, L.fy-b.h, b.w, b.h);
        c.fillStyle = C.ink;
        c.font = 'bold 40px sans-serif';
        L.names[i].forEach(function(line,j){ c.fillText(line, b.cx, L.fy+52+j*46, L.col-14); });
        if(!isBig){
          var a = cl(s*2-0.4) * (1-cl((s-2)*2));
          if(a > 0){
            c.globalAlpha = a;
            c.font = 'bold 42px sans-serif';
            c.fillText(formatter(b.v,String(p.unit || ''),L.col-10)(b.v*L.g), b.cx, L.fy-b.h-18, L.col-10);
          }
        }
      });
      var t = L.bigText, av = cl(s*2-0.4);
      if(t && av > 0){
        c.globalAlpha = av;
        c.fillStyle = mix(C.ink,C.accent,hi);
        c.font = 'bold ' + t.size + 'px sans-serif';
        c.fillText(t.str, t.x, t.y, t.w);
      }
      c.globalAlpha = 1;
      c.fillStyle = C.ink;
      c.fillRect(L.x0, L.fy, p.w, 6);
      c.restore();
    },
    box: function(p){
      var L = layout(p), top = L.fy;
      if(p.s > 0.2){
        L.bars.forEach(function(b){ top = Math.min(top, L.fy-b.h-52); });
        if(L.bigText) top = Math.min(top, L.bigText.y-L.bigText.size*0.8);
      }
      return [L.x0, top, L.x0+p.w, L.fy+62+(L.lines-1)*46];
    },
    report: function(p){
      var L = layout(p), b = L.bars[L.big];
      return {
        state: ['axis','grown','biggest','alone'][Math.max(0,Math.min(3,Math.round(p.s)))],
        anchors: {biggest: b ? [b.cx, L.fy-b.h] : [p.x,L.fy], floor: [p.x, L.fy]}
      };
    }
  };
})();
