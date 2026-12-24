KINDS["line"] = (function(){
  function cl(v){ return Math.max(0, Math.min(1, v)); }
  function ez(v){ v = cl(v); return v*v*(3-2*v); }
  function est(s,size){
    var n = 0;
    Array.from(s).forEach(function(ch){
      n += ch.charCodeAt(0) > 0x2E80 ? 1 : /[il.,:;'!| ]/.test(ch) ? 0.3 : /[mwMW@%]/.test(ch) ? 0.9 : /[A-Z]/.test(ch) ? 0.7 : 0.6;
    });
    return n*size;
  }
  function fmt(v,unit){
    var q = String(Math.round(Math.abs(v)*100)/100).split('.');
    q[0] = q[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    return (v < 0 ? '-' : '') + unit + q.join('.');
  }
  function layout(p){
    var pts = (p.points || []).slice().sort(function(a,b){ return a[0]-b[0]; });
    if(!pts.length) pts = [[0,0]];
    var x0 = p.x-p.w/2, y0 = p.y-p.h/2;
    var first = pts[0], last = pts[pts.length-1];
    var str = fmt(+last[1], String(p.unit || ''));
    var size = Math.max(40, Math.min(120, p.w*0.55/Math.max(1,est(str,1))));
    var bw = Math.min(p.w-60, est(str,size)+56), bh = size+44;
    var left = x0+110, right = x0+p.w-110;
    var top = y0+bh+90, base = y0+p.h-120;
    var vals = pts.map(function(q){ return +q[1]; });
    var lo = Math.min.apply(null, vals.concat([0])), hi = Math.max.apply(null, vals.concat([0]));
    var span = (hi-lo) || 1, ys = (last[0]-first[0]) || 1;
    var xy = pts.map(function(q){ return [left+(q[0]-first[0])/ys*(right-left), base-(q[1]-lo)/span*(base-top)]; });
    var frac = p.s <= 1 ? 0.5*ez(p.s) : 0.5+0.5*ez(p.s-1);
    var end = left+(right-left)*frac;
    var dot = xy[xy.length-1];
    var bx1 = Math.min(x0+p.w-30, right+80), bx0 = bx1-bw;
    var high = dot[1];
    var path = [xy[0]], open = true;
    for(var i=1;i<xy.length;i++){
      var a = xy[i-1], b = xy[i];
      if(b[0] >= bx0){
        high = Math.min(high, b[1]);
        if(a[0] < bx0) high = Math.min(high, a[1]+(b[1]-a[1])*(bx0-a[0])/((b[0]-a[0]) || 1));
        else high = Math.min(high, a[1]);
      }
      if(!open) continue;
      if(b[0] <= end){ path.push(b); continue; }
      if(end > a[0]) path.push([end, a[1]+(b[1]-a[1])*(end-a[0])/(b[0]-a[0])]);
      open = false;
    }
    return {x0:x0, y0:y0, left:left, right:right, top:top, base:base, first:first, last:last,
      path:path, dot:dot, str:str, size:size, bw:bw, bh:bh, bx0:bx0, by:Math.max(y0+24, high-56-bh)};
  }
  function trace(c,path){
    c.beginPath();
    path.forEach(function(q,i){ if(i) c.lineTo(q[0],q[1]); else c.moveTo(q[0],q[1]); });
  }
  function round(c,x,y,w,h,r){
    r = Math.max(0, Math.min(r, w/2, h/2));
    c.beginPath();
    c.moveTo(x+r,y);
    c.arcTo(x+w,y,x+w,y+h,r);
    c.arcTo(x+w,y+h,x,y+h,r);
    c.arcTo(x,y+h,x,y,r);
    c.arcTo(x,y,x+w,y,r);
    c.closePath();
  }
  return {
    draw: function(c,p,kit){
      var L = layout(p), C = p.col, m = ez(p.s-2);
      c.save();
      c.fillStyle = C.paper;
      round(c, L.x0, L.y0, p.w, p.h, 40);
      c.fill();

      c.strokeStyle = C.ink;
      c.lineWidth = 3; c.lineCap = 'butt'; c.lineJoin = 'round';
      c.globalAlpha = 0.15;
      for(var g=1;g<=4;g++){
        var gy = L.base-(L.base-L.top)*g/4;
        c.beginPath(); c.moveTo(L.left, gy); c.lineTo(L.right, gy); c.stroke();
      }
      c.globalAlpha = 1;

      if(m > 0 && L.path.length > 1){
        c.globalAlpha = 0.35*m;
        c.fillStyle = C.accent;
        trace(c, L.path);
        c.lineTo(L.path[L.path.length-1][0], L.base);
        c.lineTo(L.left, L.base);
        c.closePath();
        c.fill();
        c.globalAlpha = 1;
      }

      c.lineWidth = 10;
      c.beginPath();
      c.moveTo(L.left, L.top-30);
      c.lineTo(L.left, L.base);
      c.lineTo(L.right+30, L.base);
      c.stroke();
      c.fillStyle = C.ink;
      c.textAlign = 'center'; c.textBaseline = 'alphabetic';
      c.font = 'bold 56px sans-serif';
      c.fillText(String(L.first[0]), L.left, L.base+76, 180);
      c.fillText(String(L.last[0]), L.right, L.base+76, 180);

      if(L.path.length > 1){
        c.lineCap = 'round';
        trace(c, L.path);
        c.strokeStyle = C.ink; c.lineWidth = 26; c.stroke();
        c.strokeStyle = C.accent; c.lineWidth = 16; c.stroke();
      }

      if(m > 0){
        var dx = L.dot[0], dy = L.dot[1]-(1-m)*60;
        var r = 40*m+2*Math.sin((p.t || 0)*3)*m;
        r = Math.max(0, r);
        var by = L.by-(1-m)*20;
        c.globalAlpha = m;
        c.strokeStyle = C.ink; c.lineWidth = 6;
        c.beginPath(); c.moveTo(dx, L.by+L.bh); c.lineTo(dx, L.dot[1]); c.stroke();
        c.fillStyle = C.accent;
        c.lineWidth = 10;
        c.beginPath(); c.arc(dx, dy, r, 0, Math.PI*2); c.fill(); c.stroke();
        c.fillStyle = C.ink;
        round(c, L.bx0, by, L.bw, L.bh, 24);
        c.fill();
        c.fillStyle = C.paper;
        c.textBaseline = 'middle';
        c.font = 'bold ' + L.size + 'px sans-serif';
        c.fillText(L.str, L.bx0+L.bw/2, by+L.bh/2, L.bw-40);
      }
      c.restore();
    },
    box: function(p){
      return [p.x-p.w/2, p.y-p.h/2, p.x+p.w/2, p.y+p.h/2];
    },
    report: function(p){
      var L = layout(p), tip = L.path[L.path.length-1];
      return {
        state: ['axes','half','full','marked'][Math.max(0,Math.min(3,Math.round(p.s)))],
        anchors: {tip: [tip[0],tip[1]], last: [L.dot[0],L.dot[1]]}
      };
    }
  };
})();
