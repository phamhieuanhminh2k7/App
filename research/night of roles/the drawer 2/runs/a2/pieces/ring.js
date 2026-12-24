KINDS["ring"] = (function(){
  function cl(v){ return Math.max(0, Math.min(1, v)); }
  function ez(v){ v = cl(v); return v*v*(3-2*v); }
  function lerp(a,b,t){ return a+(b-a)*t; }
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
  function layout(p){
    var x0 = p.x-p.w/2, y0 = p.y-p.h/2;
    var pc = Math.max(0,Math.min(100,+p.percent || 0));
    var dec = String(pc).indexOf('.') >= 0 ? 1 : 0;
    var k = cl(p.s-2), e = ez(k), kr = ez(k*2);
    var R1 = Math.max(60, Math.min(p.w*0.38, (p.h-300)/2.24));
    var R2 = Math.min(p.w*0.18, p.h*0.3);
    var R = lerp(R1,R2,kr);
    var cy1 = y0+20+R1*1.12;
    var cx = lerp(p.x, x0+R2*1.15+4, kr), cy = lerp(cy1, p.y, kr);
    var shown = pc*ez(p.s);
    var a0 = -Math.PI/2, a1 = a0+Math.PI*2*shown/100;
    var d = R*0.12*ez(p.s-1), mid = (a0+a1)/2;
    var rw = p.w*0.54, rx = x0+p.w-rw/2-4;
    var small = R1*0.54;
    var large = Math.min(280, rw/est('100%',1), p.h*0.3);
    var size = Math.max(40, lerp(small,large,e)*(1-0.6*Math.sin(Math.PI*k)));
    var str = shown.toFixed(dec)+'%';
    var tx = lerp(p.x,rx,k*k), ty = lerp(cy1, p.y-20, e)+size*0.35;
    var lines = wrap(p.label || '', 54, rw, 3);
    var ly = lerp(cy1+R1*1.12+70, p.y+large*0.35+70, k*k*k);
    return {x0:x0, y0:y0, cx:cx, cy:cy, R:R, T:R*0.28, a0:a0, a1:a1, shown:shown,
      ox:Math.cos(mid)*d, oy:Math.sin(mid)*d, str:str, size:size, tx:tx, ty:ty,
      lines:lines, lx:lerp(p.x,rx,e), ly:ly, rw:rw};
  }
  return {
    draw: function(c,p,kit){
      var L = layout(p), C = p.col;
      c.save();
      c.fillStyle = C.ink;
      c.globalAlpha = 0.15;
      c.beginPath();
      c.arc(L.cx,L.cy,L.R,0,Math.PI*2);
      c.arc(L.cx,L.cy,L.R-L.T,Math.PI*2,0,true);
      c.fill();
      c.globalAlpha = 1;
      if(L.shown > 0){
        var x = L.cx+L.ox, y = L.cy+L.oy;
        c.fillStyle = C.accent;
        c.beginPath();
        c.arc(x,y,L.R,L.a0,L.a1);
        c.arc(x,y,L.R-L.T,L.a1,L.a0,true);
        c.closePath();
        c.fill();
      }
      c.textAlign = 'center'; c.textBaseline = 'alphabetic';
      var a = cl(p.s*3);
      if(a > 0){
        c.globalAlpha = a;
        c.fillStyle = C.ink;
        c.font = 'bold ' + L.size + 'px sans-serif';
        c.fillText(L.str, L.tx, L.ty, L.rw);
      }
      c.globalAlpha = 1;
      c.fillStyle = C.ink;
      c.font = 'bold 54px sans-serif';
      L.lines.forEach(function(line,i){ c.fillText(line, L.lx, L.ly+i*64, L.rw); });
      c.restore();
    },
    box: function(p){
      var L = layout(p);
      var b = [L.cx-L.R, L.cy-L.R, L.cx+L.R, L.cy+L.R];
      function add(x0,y0,x1,y1){ b = [Math.min(b[0],x0), Math.min(b[1],y0), Math.max(b[2],x1), Math.max(b[3],y1)]; }
      if(L.shown > 0) L.lines.length;
      if(p.s > 0){
        var w = Math.min(L.rw, est(L.str,L.size));
        add(L.tx-w/2, L.ty-L.size*0.8, L.tx+w/2, L.ty);
        for(var i=0;i<=24;i++){
          var a = L.a0+(L.a1-L.a0)*i/24;
          var x = L.cx+L.ox+Math.cos(a)*L.R, y = L.cy+L.oy+Math.sin(a)*L.R;
          add(x,y,x,y);
        }
      }
      L.lines.forEach(function(line,i){
        var w = Math.min(L.rw, est(line,54));
        add(L.lx-w/2, L.ly+i*64-44, L.lx+w/2, L.ly+i*64+14);
      });
      return b;
    },
    report: function(p){
      var L = layout(p);
      return {
        state: ['empty','filled','apart','beside'][Math.max(0,Math.min(3,Math.round(p.s)))],
        anchors: {ring: [L.cx,L.cy], percent: [L.tx, L.ty-L.size*0.35], label: [L.lx,L.ly]}
      };
    }
  };
})();
