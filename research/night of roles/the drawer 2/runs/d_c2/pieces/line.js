// 1 STATES: s0 pale axes, grid lines and the two years; s1 line to the middle of the years; s2 line to the last year; s3 big ringed dot, value tag and a dashed level line to the y axis.
// 2 MOVES: the line's right end glides 0-2; between 2 and 3 the dot drops and grows, the dashed line extends leftwards and the tag fades in.
// 3 BOX: width is slot width minus the margins (left 40-14, right 10), over 75% of the height; x0=left-14, x1=L+w-10, y0=min(axis top, dot top), y1=year baseline+1.
// 4 ANCHORS: tip of the drawn line and the last point, from the same scale as draw.
// 5 INPUTS: any count of points fits the width; large values turn compact; the tag font shrinks and the plot narrows for long units; only two years are written.
// 6 LEAST SIZES: text 44 px for years, 40 px or more for the value; line 24 px thick; dot radius 46 px.
// 7 DEPTH: line with darker under-edge and light stripe; dot with ring, contact shadow and highlight; tag with shadow and accent edge.
// 8 EDGES: a right gutter sized to the tag holds the value; headroom holds the falling dot; low points sit above the axis and the tag is kept above it.
KINDS["line"] = (function(){
  function cl(v){ return Math.max(0, Math.min(1, v)); }
  function sm(v){ v = cl(v); return v*v*(3-2*v); }
  function lp(a,b,t){ return a+(b-a)*t; }
  function mix(a,b,t){
    var x = parseInt(a.slice(1),16), y = parseInt(b.slice(1),16);
    return "rgb(" + [16,8,0].map(function(k){ return Math.round(lp((x>>k)&255, (y>>k)&255, t)); }).join(",") + ")";
  }
  function font(px){ return "bold " + px + "px sans-serif"; }
  function fmt(v,unit){
    var a = Math.abs(v), u = ["","K","M","B","T"], i = 0, t;
    if(a >= 10000){
      while(a >= 999.5 && i < 4){ a /= 1000; i++; }
      t = (a >= 100 ? Math.round(a) : Math.round(a*10)/10) + u[i];
    } else t = String(Math.round(a*100)/100);
    return (v<0?"-":"") + (unit||"") + t;
  }
  function layout(c,p){
    var pts = (p.points||[]).slice().sort(function(a,b){ return a[0]-b[0]; });
    var L = p.x-p.w/2, T = p.y-p.h/2, last = pts[pts.length-1] || [0,0], first = pts[0] || [0,0];
    var label = fmt(last[1], p.unit), px = 72, max = p.w*0.34-48;
    function width(){
      if(!c) return label.length*px*0.62;
      c.save(); c.font = font(px); var w = c.measureText(label).width; c.restore();
      return w;
    }
    var tw = width();
    if(tw > max){ px = Math.max(40, Math.floor(px*max/tw)); tw = width(); }
    tw = Math.min(tw, max);
    var tagW = tw+48;
    var xEnd = L+p.w-10, left = L+40, right = xEnd-tagW-60, top = T+190, base = T+p.h-110;
    var vals = pts.map(function(q){ return q[1]; });
    var lo = Math.min.apply(null,[0].concat(vals)), hi = Math.max.apply(null,[0].concat(vals));
    if(hi === lo) hi = lo+1;
    var span = (last[0]-first[0]) || 1;
    var P = pts.map(function(q){ return [ lp(left+30, right, (q[0]-first[0])/span), lp(base-50, top, (q[1]-lo)/(hi-lo)) ]; });
    var s = p.s, prog = s <= 1 ? 0.5*sm(s) : 0.5+0.5*sm(s-1);
    var end = P[P.length-1] || [right,base-50];
    var rx = lp(left+30, right, prog), shown = [], tip = P[0] || [left,base-50];
    for(var i=0;i<P.length;i++){
      if(P[i][0] <= rx+0.001){ shown.push(P[i]); tip = P[i]; }
      else {
        if(i > 0){
          var A = P[i-1], B = P[i];
          tip = [rx, lp(A[1],B[1],(rx-A[0])/((B[0]-A[0])||1))];
          shown.push(tip);
        }
        break;
      }
    }
    var d = cl(s-2), drop = sm(d/0.7);
    return { L:L, xEnd:xEnd, left:left, right:right, top:top, base:base, end:end, shown:shown, tip:tip, prog:prog, d:d, drop:drop,
      dotY: end[1]-(1-drop)*120, dotR: 46*cl(d*3), label:label, px:px, tw:tw, tagW:tagW,
      tagY: Math.min(end[1], base-62), first:first[0], last:last[0] };
  }
  function path(c,a,dy){
    c.beginPath();
    a.forEach(function(q,i){ if(i) c.lineTo(q[0],q[1]+dy); else c.moveTo(q[0],q[1]+dy); });
  }
  function disc(c,x,y,r){ c.beginPath(); c.arc(x,y,r,0,Math.PI*2); c.fill(); }
  return {
    draw: function(c,p){
      var q = layout(c,p), k = p.col;
      c.save();
      c.lineCap = "round"; c.lineJoin = "round";
      c.fillStyle = k.paper;
      c.globalAlpha = 0.07;
      c.fillRect(q.left, q.top-50, q.xEnd-q.left, q.base-q.top+50);
      c.globalAlpha = 0.22;
      for(var g=0; g<4; g++) c.fillRect(q.left, lp(q.top, q.base-50, g/4), q.xEnd-q.left, 5);
      c.globalAlpha = 1;
      c.fillRect(q.left-14, q.top-50, 14, q.base-q.top+66);
      c.fillRect(q.left-14, q.base, q.xEnd-q.left+14, 16);
      c.fillStyle = "rgba(0,0,0,0.18)";
      c.fillRect(q.left, q.base+16, q.xEnd-q.left, 8);
      c.fillStyle = k.paper; c.font = font(44); c.textBaseline = "alphabetic";
      c.textAlign = "left"; c.fillText(String(q.first), q.left-14, q.base+76, 200);
      c.textAlign = "center"; c.fillText(String(q.last), q.right, q.base+76, 200);
      var guide = (q.end[0]-q.left)*sm((q.d-0.3)/0.7);
      for(var x=0; x<guide; x+=40){
        var w = Math.min(24, guide-x);
        c.fillRect(q.end[0]-x-w, q.end[1]-4, w, 8);
      }
      if(q.prog > 0 && q.shown.length > 1){
        var a = q.shown;
        c.globalAlpha = 0.22; c.fillStyle = k.accent;
        path(c,a,0); c.lineTo(q.tip[0],q.base); c.lineTo(a[0][0],q.base); c.closePath(); c.fill();
        c.globalAlpha = 1;
        c.lineWidth = 24; c.strokeStyle = mix(k.accent,"#000000",0.3); path(c,a,7); c.stroke();
        c.strokeStyle = k.accent; path(c,a,0); c.stroke();
        c.lineWidth = 6; c.strokeStyle = "rgba(255,255,255,0.35)"; path(c,a,-6); c.stroke();
      }
      if(q.d > 0){
        c.fillStyle = "rgba(0,0,0," + (0.25*q.drop) + ")";
        c.beginPath(); c.ellipse(q.end[0]+6, q.end[1]+18, q.dotR, q.dotR*0.65, 0, 0, Math.PI*2); c.fill();
        c.fillStyle = k.paper; disc(c, q.end[0], q.dotY, q.dotR);
        c.fillStyle = mix(k.accent,"#000000",0.3); disc(c, q.end[0], q.dotY, q.dotR*0.74);
        c.fillStyle = k.accent; disc(c, q.end[0]-2, q.dotY-3, q.dotR*0.62);
        c.fillStyle = "rgba(255,255,255,0.6)"; disc(c, q.end[0]-10, q.dotY-12, q.dotR*0.16);
        var al = cl((q.d-0.35)/0.45);
        if(al > 0){
          var tx = q.end[0]+60, ty = q.tagY-52;
          c.globalAlpha = al;
          c.fillStyle = "rgba(0,0,0,0.25)"; c.fillRect(tx, ty+8, q.tagW, 104);
          c.fillStyle = k.paper; c.fillRect(tx, ty, q.tagW, 104);
          c.fillStyle = k.accent; c.fillRect(tx, ty, 10, 104);
          c.fillStyle = k.ink; c.font = font(q.px); c.textAlign = "center"; c.textBaseline = "middle";
          c.fillText(q.label, tx+q.tagW/2+3, q.tagY, q.tw);
        }
      }
      c.restore();
    },
    box: function(p){
      var q = layout(null,p), y0 = q.top-50;
      if(q.d > 0) y0 = Math.min(y0, q.dotY-q.dotR);
      return [q.left-14, y0, q.xEnd, q.base+77];
    },
    report: function(p){
      var q = layout(null,p);
      return { state: ["axes","half","full","marked"][Math.round(Math.max(0,Math.min(3,p.s)))],
        anchors: { tip: [q.tip[0],q.tip[1]], last: [q.end[0],q.end[1]] } };
    }
  };
})();
