// 1 STATES: s0 pale ring and label; s1 filled arc and percent; s2 slice pulled out; s3 ring small at left, huge percent at right.
// 2 MOVES: sweep and count glide 0-1; slice offset glides 1-2; ring size and place, text size and place glide 2-3.
// 3 BOX: union of ring, slice, shadow and text; about 75% of the width or more in s0-s2 and over 70% in s3, with text widths from one shared estimate that also caps the painted width.
// 4 ANCHORS: ring centre, middle of the slice and percent centre, from the layout.
// 5 INPUTS: the label wraps (up to 4 lines, font 60 down to 40); percent is 0-100, a tiny one keeps one decimal.
// 6 LEAST SIZES: text 40 px or more; ring thickness over 50 px.
// 7 DEPTH: top face and darker side under it, soft contact shadow, light rim line.
// 8 EDGES: radius leaves room for the pull and the label; text is fitted to its column. All text on the ground is in the paper colour.
KINDS["ring"] = (function(){
  var TAU = Math.PI*2;
  function cl(v){ return Math.max(0, Math.min(1, v)); }
  function sm(v){ v = cl(v); return v*v*(3-2*v); }
  function lp(a,b,t){ return a+(b-a)*t; }
  function mix(a,b,t){
    var x = parseInt(a.slice(1),16), y = parseInt(b.slice(1),16);
    return "rgb(" + [16,8,0].map(function(k){ return Math.round(lp((x>>k)&255, (y>>k)&255, t)); }).join(",") + ")";
  }
  function font(px){ return "bold " + px + "px Arial, Helvetica, sans-serif"; }
  function em(ch){
    if(" .,:;'!|ijlI/".indexOf(ch) >= 0) return 0.28;
    if("ft()-[]".indexOf(ch) >= 0) return 0.34;
    if(ch === "r") return 0.39;
    if("0123456789aceksvxyz$_".indexOf(ch) >= 0) return 0.56;
    if(ch === "%" || ch === "m") return 0.89;
    if(ch === "M" || ch === "W" || ch === "@") return 0.95;
    if(ch === "w") return 0.78;
    if(ch >= "A" && ch <= "Z") return 0.72;
    if(ch.charCodeAt(0) >= 0x2E80) return 1;
    return 0.61;
  }
  function wid(t,px){
    return Array.from(String(t)).reduce(function(s,ch){ return s+em(ch); }, 0)*px;
  }
  function wrap(text,px,max){
    var lines = [], cur = "";
    String(text).split(/\s+/).forEach(function(word){
      var t = cur ? cur + " " + word : word;
      if(wid(t,px) <= max){ cur = t; return; }
      if(cur) lines.push(cur);
      cur = "";
      Array.from(word).forEach(function(ch){
        if(cur && wid(cur+ch,px) > max){ lines.push(cur); cur = ch; } else cur += ch;
      });
    });
    if(cur) lines.push(cur);
    return lines;
  }
  function layout(p){
    var L = p.x-p.w/2, colW = p.w*0.52;
    var px = 60, lines = wrap(p.label,px,colW);
    while(px > 40 && lines.length > 3){ px -= 4; lines = wrap(p.label,px,colW); }
    if(lines.length > 4){ lines.length = 4; lines[3] = lines[3].slice(0,-1) + "…"; }
    var lh = px*1.2, labH = lines.length*lh;
    var pc = Math.max(0, Math.min(100, Number(p.percent)||0));
    var f = sm(p.s), a = sm(p.s-1), e = sm(p.s-2);
    var R = Math.min(p.w*0.38, (p.h-labH-90)/2.3);
    var cy0 = p.y - (labH+50)/2;
    var r1 = Math.min(p.w*0.175, p.h*0.3);
    var r = lp(R,r1,e), cx = lp(p.x, L+r1*1.13+10, e), cy = lp(cy0, p.y, e);
    var dec = Number.isInteger(pc) ? 0 : 1;
    var endText = pc.toFixed(dec) + "%", text = (pc*f).toFixed(dec) + "%";
    var colX = L + p.w - colW/2 - 10;
    var small = Math.min(150, R*0.4);
    var huge = Math.min(260, Math.floor(colW/Math.max(0.01, wid(endText,1))));
    var numPx = lp(small, huge, e);
    var numX = lp(p.x, colX, e), numY = lp(cy0, p.y - (labH+20)/2, e);
    var labX = lp(p.x, colX, e);
    var labY = lp(cy0 + R*1.14 + 40, p.y - (labH+20)/2 + huge*0.55 + 24, e);
    var sweep = TAU*pc*f/100, mid = -Math.PI/2 + sweep/2, pull = r*0.12*a;
    return { r:r, ri:r*0.66, cx:cx, cy:cy, sx:cx+Math.cos(mid)*pull, sy:cy+Math.sin(mid)*pull, sweep:sweep, mid:mid, f:f, text:text, numPx:numPx, numX:numX, numY:numY, lines:lines, px:px, lh:lh, labX:labX, labY:labY, colW:colW };
  }
  function arc(c,x,y,r,ri,sw){
    var a0 = -Math.PI/2;
    c.beginPath();
    if(sw >= TAU-0.001){
      c.arc(x,y,r,0,TAU); c.moveTo(x+ri,y); c.arc(x,y,ri,0,TAU,true);
    } else {
      c.arc(x,y,r,a0,a0+sw); c.arc(x,y,ri,a0+sw,a0,true); c.closePath();
    }
    c.fill();
  }
  return {
    draw: function(c,p){
      var q = layout(p), k = p.col, depth = q.r*0.05;
      c.save();
      c.fillStyle = "rgba(0,0,0,0.16)";
      c.beginPath(); c.ellipse(q.cx, q.cy+q.r+depth, q.r*0.7, depth*0.8, 0, 0, TAU); c.fill();
      c.fillStyle = mix(k.paper,k.ink,0.25); arc(c,q.cx,q.cy+depth,q.r,q.ri,TAU);
      c.fillStyle = k.paper; arc(c,q.cx,q.cy,q.r,q.ri,TAU);
      if(q.sweep > 0){
        c.fillStyle = mix(k.accent,"#000000",0.3); arc(c,q.sx,q.sy+depth,q.r,q.ri,q.sweep);
        c.fillStyle = k.accent; arc(c,q.sx,q.sy,q.r,q.ri,q.sweep);
        c.strokeStyle = "rgba(255,255,255,0.4)"; c.lineWidth = 6;
        c.beginPath(); c.arc(q.sx,q.sy,q.r-8,-Math.PI/2,-Math.PI/2+q.sweep); c.stroke();
      }
      c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
      var al = cl(q.f*4);
      if(al > 0){
        var nw = wid(q.text,q.numPx);
        c.globalAlpha = al; c.font = font(q.numPx);
        c.strokeStyle = k.ground; c.lineWidth = 10; c.strokeText(q.text, q.numX, q.numY, nw);
        c.fillStyle = k.paper; c.fillText(q.text, q.numX, q.numY, nw);
      }
      c.globalAlpha = 1; c.fillStyle = k.paper; c.font = font(q.px);
      q.lines.forEach(function(line,i){ c.fillText(line, q.labX, q.labY+i*q.lh, Math.min(q.colW, wid(line,q.px))); });
      c.restore();
    },
    box: function(p){
      var q = layout(p), depth = q.r*0.05;
      var x0 = q.cx-q.r, x1 = q.cx+q.r, y0 = q.cy-q.r, y1 = q.cy+q.r+depth*1.8;
      function add(a,b,c,d){ x0 = Math.min(x0,a); y0 = Math.min(y0,b); x1 = Math.max(x1,c); y1 = Math.max(y1,d); }
      if(q.sweep > 0) for(var i=0;i<=40;i++){
        var t = -Math.PI/2 + q.sweep*i/40, x = q.sx+Math.cos(t)*q.r, y = q.sy+Math.sin(t)*q.r;
        add(x,y,x,y+depth);
      }
      var w = 0;
      q.lines.forEach(function(l){ w = Math.max(w, Math.min(q.colW, wid(l,q.px))); });
      if(q.lines.length) add(q.labX-w/2, q.labY-q.px*0.45, q.labX+w/2, q.labY+(q.lines.length-1)*q.lh+q.px*0.5);
      if(q.f > 0){
        var n = wid(q.text,q.numPx)/2;
        add(q.numX-n, q.numY-q.numPx*0.4, q.numX+n, q.numY+q.numPx*0.4);
      }
      return [x0,y0,x1,y1];
    },
    report: function(p){
      var q = layout(p), m = (q.r+q.ri)/2;
      return { state: ["empty","filled","apart","beside"][Math.round(Math.max(0,Math.min(3,p.s)))],
        anchors: { ring: [q.cx,q.cy], slice: [q.sx+Math.cos(q.mid)*m, q.sy+Math.sin(q.mid)*m], percent: [q.numX,q.numY] } };
    }
  };
})();
