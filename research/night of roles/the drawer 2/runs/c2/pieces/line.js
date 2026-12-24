// 1 STATES: s0 axes and two years; s1 line to the middle year; s2 line to the last year; s3 big dot and its value.
// 2 MOVES: the line's right end glides 0-2; the dot drops and grows 2-3, then the value fades in.
// 3 BOX: about the full width and over 75% of the height in every state: axes and years, plus the falling dot.
// 4 ANCHORS: the line's tip and the last point, from the same scale as draw.
// 5 INPUTS: any count of points fits the width; large values turn compact; only two years are written.
// 6 LEAST SIZES: text 44 px or more; line 24 px thick; final dot radius 30 px.
// 7 DEPTH: line with a darker under-edge and light top stripe; dot with two tones, shadow and highlight.
// 8 EDGES: a right gutter holds the value; headroom above the plot holds the falling dot.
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
    var label = fmt(last[1], p.unit), px = 60;
    var tw = label.length*px*0.6;
    if(c){ c.font = font(px); tw = c.measureText(label).width; }
    var lw = Math.min(p.w*0.3, tw);
    var left = L+40, right = L+p.w-lw-60, top = T+190, base = T+p.h-110;
    var vals = pts.map(function(q){ return q[1]; });
    var lo = Math.min.apply(null,[0].concat(vals)), hi = Math.max.apply(null,[0].concat(vals));
    if(hi === lo) hi = lo+1;
    var span = (last[0]-first[0]) || 1;
    var P = pts.map(function(q){ return [ lp(left+30, right, (q[0]-first[0])/span), lp(base-30, top, (q[1]-lo)/(hi-lo)) ]; });
    var s = p.s, prog = s <= 1 ? 0.5*sm(s) : 0.5+0.5*sm(s-1);
    var end = P[P.length-1] || [right,base];
    var rx = lp(left+30, right, prog), shown = [], tip = P[0] || [left,base];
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
    return { L:L, left:left, right:right, top:top, base:base, end:end, shown:shown, tip:tip, prog:prog, d:d, drop:drop,
      dotY: end[1]-(1-drop)*120, dotR: 30*cl(d*3), label:label, lw:lw, first:first[0], last:last[0] };
  }
  function path(c,a,dy){
    c.beginPath();
    a.forEach(function(q,i){ if(i) c.lineTo(q[0],q[1]+dy); else c.moveTo(q[0],q[1]+dy); });
  }
  return {
    draw: function(c,p){
      var q = layout(c,p), k = p.col;
      c.save();
      c.lineCap = "round"; c.lineJoin = "round";
      c.fillStyle = k.ink;
      c.fillRect(q.left-12, q.top-50, 12, q.base-q.top+62);
      c.fillRect(q.left-12, q.base, q.L+p.w-10-q.left+12, 12);
      c.fillStyle = "rgba(0,0,0,0.16)";
      c.fillRect(q.left, q.base+12, q.L+p.w-10-q.left, 8);
      c.fillStyle = k.ink; c.font = font(44); c.textBaseline = "middle";
      c.textAlign = "left"; c.fillText(String(q.first), q.left, q.base+60, 200);
      c.textAlign = "center"; c.fillText(String(q.last), Math.min(q.right, q.L+p.w-100), q.base+60, 200);
      if(q.prog > 0 && q.shown.length > 1){
        var a = q.shown;
        c.globalAlpha = 0.16; c.fillStyle = k.accent;
        path(c,a,0); c.lineTo(q.tip[0],q.base); c.lineTo(a[0][0],q.base); c.closePath(); c.fill();
        c.globalAlpha = 1;
        c.lineWidth = 24; c.strokeStyle = mix(k.accent,"#000000",0.3); path(c,a,7); c.stroke();
        c.strokeStyle = k.accent; path(c,a,0); c.stroke();
        c.lineWidth = 6; c.strokeStyle = "rgba(255,255,255,0.35)"; path(c,a,-6); c.stroke();
      }
      if(q.d > 0){
        c.fillStyle = "rgba(0,0,0," + (0.22*q.drop) + ")";
        c.beginPath(); c.ellipse(q.end[0]+6, q.end[1]+16, 30, 20, 0, 0, Math.PI*2); c.fill();
        c.fillStyle = mix(k.accent,"#000000",0.3);
        c.beginPath(); c.arc(q.end[0], q.dotY, q.dotR, 0, Math.PI*2); c.fill();
        c.fillStyle = k.accent;
        c.beginPath(); c.arc(q.end[0]-2, q.dotY-3, q.dotR*0.82, 0, Math.PI*2); c.fill();
        c.fillStyle = "rgba(255,255,255,0.6)";
        c.beginPath(); c.arc(q.end[0]-9, q.dotY-11, q.dotR*0.22, 0, Math.PI*2); c.fill();
        var al = cl((q.d-0.5)*2);
        if(al > 0){
          c.globalAlpha = al; c.fillStyle = k.ink; c.font = font(60); c.textAlign = "left";
          c.fillText(q.label, q.end[0]+44, q.end[1], q.lw);
        }
      }
      c.restore();
    },
    box: function(p){
      var q = layout(null,p), y0 = q.top-50;
      if(q.d > 0) y0 = Math.min(y0, q.dotY-q.dotR);
      return [q.left-12, y0, q.L+p.w-10, q.base+86];
    },
    report: function(p){
      var q = layout(null,p);
      return { state: ["axes","half","full","marked"][Math.round(Math.max(0,Math.min(3,p.s)))],
        anchors: { tip: [q.tip[0],q.tip[1]], last: [q.end[0],q.end[1]] } };
    }
  };
})();
