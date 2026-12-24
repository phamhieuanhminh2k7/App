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
      n += ch.charCodeAt(0) > 0x2E80 ? 1 : /[il.,:;'!| ]/.test(ch) ? 0.3 : /[mwMW@%]/.test(ch) ? 0.92 : /[A-Z]/.test(ch) ? 0.73 : 0.61;
    });
    return n*size;
  }
  function words(str){ return String(str).split(/\s+/).filter(Boolean); }
  // wraps between words only; a word is never cut
  function wrap(str,size,max){
    var out = [], cur = '';
    words(str).forEach(function(word){
      var t = cur ? cur+' '+word : word;
      if(!cur || est(t,size) <= max){ cur = t; return; }
      out.push(cur);
      cur = word;
    });
    if(cur) out.push(cur);
    return out;
  }
  function longest(list,size){
    return list.reduce(function(m,s){ return Math.max(m,est(s,size)); },0);
  }
  function nameLayout(items,col,h){
    var all = items.map(function(it){ return String(it[0]); });
    var allWords = all.reduce(function(a,s){ return a.concat(words(s)); },[]);
    var size, names, lines;
    function count(list){ return list.reduce(function(m,a){ return Math.max(m,a.length); },1); }
    for(size = 56; size >= 40; size -= 4){
      if(longest(allWords,size) > col-28) continue;
      names = all.map(function(s){ return wrap(s,size,col-28); });
      lines = count(names);
      if(lines <= 3) return {turn:false, size:size, names:names, cardH:Math.max(150, lines*size*1.15+48)};
    }
    // too narrow for level text: names read upward, whole words
    size = col >= 140 ? 48 : 40;
    var allowed = Math.max(1, Math.floor((col-20)/(size*1.15)));
    var len = Math.max(longest(allWords,size), Math.min(h*0.3, longest(all,size)));
    var limit = longest(all,size);
    names = all.map(function(s){ return wrap(s,size,len); });
    while(count(names) > allowed && len < limit){
      len += 20;
      names = all.map(function(s){ return wrap(s,size,len); });
    }
    var used = names.reduce(function(m,a){ return Math.max(m,longest(a,size)); },0);
    return {turn:true, size:size, names:names, cardH:Math.max(150, used+40)};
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
    var N = nameLayout(items,col,p.h);
    var fy = y0+p.h - N.cardH - 18;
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
    return {x0:x0, y0:y0, col:col, N:N, fy:fy, bars:bars, big:big, g:g, bigText:bigText};
  }
  return {
    draw: function(c,p,kit){
      var L = layout(p), C = p.col, s = p.s, N = L.N;
      var hi = ez(s-1), dim = ez(s-2);
      c.save();
      c.textAlign = 'center';
      L.bars.forEach(function(b,i){
        var isBig = i === L.big;
        c.globalAlpha = isBig ? 1 : 1-0.7*dim;
        c.fillStyle = isBig ? mix(C.paper,C.accent,hi) : C.paper;
        if(b.h > 0) c.fillRect(b.cx-b.w/2, L.fy-b.h, b.w, b.h);

        c.globalAlpha = 1;
        c.fillStyle = C.paper;
        c.fillRect(b.cx-L.col/2+4, L.fy+18, L.col-8, N.cardH);
        c.fillStyle = C.ink;
        c.font = 'bold ' + N.size + 'px sans-serif';
        c.textBaseline = 'middle';
        var lines = N.names[i], step = N.size*1.15;
        c.save();
        c.translate(b.cx, L.fy+18+N.cardH/2);
        if(N.turn) c.rotate(-Math.PI/2);
        lines.forEach(function(line,j){
          c.fillText(line, 0, (j-(lines.length-1)/2)*step, N.turn ? N.cardH-20 : L.col-20);
        });
        c.restore();

        if(!isBig){
          var a = cl(s*2-0.4) * (1-cl((s-2)*2));
          if(a > 0){
            c.globalAlpha = a;
            c.fillStyle = C.paper;
            c.textBaseline = 'alphabetic';
            c.font = 'bold 42px sans-serif';
            c.fillText(formatter(b.v,String(p.unit || ''),L.col-10)(b.v*L.g), b.cx, L.fy-b.h-18, L.col-10);
          }
        }
      });
      var t = L.bigText, av = cl(s*2-0.4);
      if(t && av > 0){
        c.globalAlpha = av;
        c.textBaseline = 'alphabetic';
        c.fillStyle = mix(C.paper,C.accent,hi);
        c.font = 'bold ' + t.size + 'px sans-serif';
        c.fillText(t.str, t.x, t.y, t.w);
      }
      c.globalAlpha = 1;
      c.fillStyle = C.paper;
      c.fillRect(L.x0, L.fy, p.w, 10);
      c.restore();
    },
    box: function(p){
      var L = layout(p), top = L.fy;
      L.bars.forEach(function(b,i){
        top = Math.min(top, L.fy-b.h);
        if(i !== L.big && p.s > 0.2 && p.s < 2.5) top = Math.min(top, L.fy-b.h-18-42*0.74);
      });
      if(L.bigText && p.s > 0.2) top = Math.min(top, L.bigText.y-L.bigText.size*0.74);
      return [L.x0, top, L.x0+p.w, L.fy+18+L.N.cardH];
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
