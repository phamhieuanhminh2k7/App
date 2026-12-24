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
    var size = Math.max(40, Math.min(76, p.w*0.28/Math.max(1,est(str,1))));
    var tw = Math.min(p.w*0.3, est(str,size));
    var left = x0+80, right = x0+p.w-Math.max(90,tw+50);
    var top = y0+80, base = y0+p.h-90;
    var vals = pts.map(function(q){ return +q[1]; });
    var lo = Math.min.apply(null, vals.concat([0])), hi = Math.max.apply(null, vals.concat([0]));
    var span = (hi-lo) || 1, ys = (last[0]-first[0]) || 1;
    var xy = pts.map(function(q){ return [left+(q[0]-first[0])/ys*(right-left), base-(q[1]-lo)/span*(base-top)]; });
    var frac = p.s <= 1 ? 0.5*ez(p.s) : 0.5+0.5*ez(p.s-1);
    var end = left+(right-left)*frac;
    var path = [xy[0]];
    for(var i=1;i<xy.length;i++){
      if(xy[i][0] <= end){ path.push(xy[i]); continue; }
      var a = xy[i-1], b = xy[i];
      if(end > a[0]) path.push([end, a[1]+(b[1]-a[1])*(end-a[0])/(b[0]-a[0])]);
      break;
    }
    return {x0:x0, y0:y0, left:left, right:right, top:top, base:base, first:first, last:last,
      path:path, dot:xy[xy.length-1], str:str, size:size, tw:tw, frac:frac};
  }
  return {
    draw: function(c,p,kit){
      var L = layout(p), C = p.col;
      c.save();
      c.strokeStyle = C.ink; c.lineWidth = 6; c.lineCap = 'butt'; c.lineJoin = 'round';
      c.beginPath();
      c.moveTo(L.left, L.top-30);
      c.lineTo(L.left, L.base);
      c.lineTo(L.right+30, L.base);
      c.stroke();
      c.fillStyle = C.ink;
      c.textAlign = 'center'; c.textBaseline = 'alphabetic';
      c.font = 'bold 44px sans-serif';
      c.fillText(String(L.first[0]), L.left, L.base+62, 150);
      c.fillText(String(L.last[0]), L.right, L.base+62, 150);
      if(L.path.length > 1){
        c.strokeStyle = C.accent; c.lineWidth = 12; c.lineCap = 'round';
        c.beginPath();
        L.path.forEach(function(q,i){ if(i) c.lineTo(q[0],q[1]); else c.moveTo(q[0],q[1]); });
        c.stroke();
      }
      var m = ez(p.s-2);
      if(m > 0){
        c.globalAlpha = cl(m*2);
        c.fillStyle = C.accent;
        c.beginPath();
        c.arc(L.dot[0], L.dot[1]-(1-m)*50, 24*m+2*Math.sin((p.t || 0)*3)*m, 0, Math.PI*2);
        c.fill();
        c.globalAlpha = m;
        c.fillStyle = C.ink;
        c.textAlign = 'left';
        c.font = 'bold ' + L.size + 'px sans-serif';
        c.fillText(L.str, L.dot[0]+38, L.dot[1]+L.size*0.35, L.tw);
      }
      c.restore();
    },
    box: function(p){
      var L = layout(p);
      var x1 = L.right+Math.max(30, Math.min(75, est(String(L.last[0]),44)/2));
      var top = L.top-30;
      if(p.s > 2){
        x1 = Math.max(x1, L.dot[0]+38+L.tw);
        top = Math.min(top, L.dot[1]-76);
      }
      var lx = L.left-Math.min(75, est(String(L.first[0]),44)/2);
      return [Math.min(lx,L.left-3), top, x1, L.base+72];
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
