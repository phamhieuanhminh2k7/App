KINDS["zoom"] = (function(){
  var NAMES = ["whole","pin","near","distance"];
  function cl(v,a,b){ return Math.max(a, Math.min(b, v)); }
  function ease(t){ t = cl(t,0,1); return t*t*(3-2*t); }
  function lerp(a,b,t){ return a+(b-a)*t; }
  function mix(a,b,t){
    function h(s){ s=s.slice(1); if(s.length===3) s=s[0]+s[0]+s[1]+s[1]+s[2]+s[2]; return [0,2,4].map(function(i){ return parseInt(s.substr(i,2),16); }); }
    var x=h(a), y=h(b);
    return "rgb("+x.map(function(v,i){ return Math.round(v+(y[i]-v)*t); }).join(",")+")";
  }
  function rr(c,x,y,w,h,r){
    c.beginPath(); c.moveTo(x+r,y); c.arcTo(x+w,y,x+w,y+h,r); c.arcTo(x+w,y+h,x,y+h,r);
    c.arcTo(x,y+h,x,y,r); c.arcTo(x,y,x+w,y,r); c.closePath();
  }
  function slot(p){ return [p.x-p.w/2, p.y-p.h/2, p.x+p.w/2, p.y+p.h/2]; }
  function world(p){
    var b=slot(p);
    return p.places.map(function(q){ return [b[0]+p.w*(0.13+0.74*q[1]), b[1]+p.h*(0.13+0.74*q[2])]; });
  }
  function find(p,name,d){
    for(var i=0;i<p.places.length;i++) if(p.places[i][0]===name) return i;
    return d;
  }
  function camera(p,s){
    var w=world(p), fi=find(p,p.focus,0), oi=find(p,p.other,p.places.length>1?1:0);
    var f=w[fi], o=w[oi];
    var near=2.6;
    var fit=Math.min(near, (p.w/2-130)/Math.max(1,Math.abs(o[0]-f[0])), (p.h/2-130)/Math.max(1,Math.abs(o[1]-f[1])));
    var zt=ease(s-1), dt=ease(s-2);
    var z=Math.pow(near,zt)*Math.pow(fit/near,dt);
    var fx=lerp(f[0],p.x,zt), fy=lerp(f[1],p.y,zt);
    function T(q){ return [fx+(q[0]-f[0])*z, fy+(q[1]-f[1])*z]; }
    return {T:T, z:z, zt:zt, fi:fi, oi:oi, pts:w.map(T)};
  }
  function over(a,b){
    return Math.max(0, Math.min(a[2],b[2])-Math.max(a[0],b[0])) * Math.max(0, Math.min(a[3],b[3])-Math.max(a[1],b[1]));
  }
  function place(ax,ay,w,h,b,obs){
    var dirs=[[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,1],[1,-1],[-1,-1]], best=null;
    [24,50,90,140].forEach(function(g,gi){
      dirs.forEach(function(d,di){
        var x=cl(ax+d[0]*(g+w/2), b[0]+w/2+8, b[2]-w/2-8);
        var y=cl(ay+d[1]*(g+h/2), b[1]+h/2+8, b[3]-h/2-8);
        var r=[x-w/2,y-h/2,x+w/2,y+h/2], sc=gi*600+di*20;
        obs.forEach(function(o){ sc+=over(r,o.r)*o.k; });
        if(!best || sc<best.sc) best={sc:sc,x:x,y:y,r:r};
      });
    });
    return best;
  }
  function layout(c,p,s){
    var cam=camera(p,s), b=slot(p), P=cam.pts, f=P[cam.fi], o=P[cam.oi], k=1+0.5*cam.zt;
    var obs=P.map(function(q){ return {r:[q[0]-26,q[1]-26,q[0]+26,q[1]+26],k:4}; });
    obs.push({r:[f[0]-42*k,f[1]-112*k,f[0]+42*k,f[1]+10],k:8});
    var dist=null;
    c.font="bold 52px sans-serif";
    var dw=Math.min(c.measureText(p.distance).width,360)+32;
    if(s>2){
      var m=[(f[0]+o[0])/2,(f[1]+o[1])/2];
      var d=place(m[0],m[1],dw,70,b,obs);
      dist={dx:d.x-m[0],dy:d.y-m[1],w:dw};
      obs.push({r:d.r,k:20});
      for(var i=0;i<=20;i++){ var x=lerp(f[0],o[0],i/20), y=lerp(f[1],o[1],i/20); obs.push({r:[x-12,y-12,x+12,y+12],k:0.6}); }
    }
    c.font="bold 44px sans-serif";
    var order=[cam.fi,cam.oi];
    P.forEach(function(q,i){ if(i!==cam.fi && i!==cam.oi) order.push(i); });
    var labs=[];
    order.forEach(function(i){
      if(labs[i]) return;
      var q=P[i], w=Math.min(c.measureText(p.places[i][0]).width,360)+24;
      var l=place(q[0],q[1],w,58,b,obs);
      if(q[0]>b[0] && q[0]<b[2] && q[1]>b[1] && q[1]<b[3]) obs.push({r:l.r,k:20});
      labs[i]={dx:l.x-q[0],dy:l.y-q[1],w:w};
    });
    return {labs:labs,dist:dist,dw:dw};
  }
  function draw(c,p,kit){
    var s=cl(p.s,0,3), b=slot(p), cam=camera(p,s), P=cam.pts;
    c.save();
    rr(c,b[0],b[1],p.w,p.h,36); c.clip();
    c.fillStyle=mix(p.col.third,p.col.paper,0.45); c.fillRect(b[0],b[1],p.w,p.h);
    c.beginPath();
    for(var i=0;i<96;i++){
      var a=i/96*Math.PI*2, k=0.955+0.025*Math.sin(a*7+1)+0.018*Math.sin(a*13+2);
      var ca=Math.cos(a), sa=Math.sin(a);
      var q=cam.T([p.x+(ca<0?-1:1)*Math.pow(Math.abs(ca),0.33)*p.w/2*k, p.y+(sa<0?-1:1)*Math.pow(Math.abs(sa),0.33)*p.h/2*k]);
      if(i) c.lineTo(q[0],q[1]); else c.moveTo(q[0],q[1]);
    }
    c.closePath();
    c.fillStyle=mix(p.col.paper,p.col.ink,0.05); c.fill();
    c.lineWidth=6; c.strokeStyle=mix(p.col.third,p.col.ink,0.3); c.stroke();
    var f=P[cam.fi], o=P[cam.oi], lt=ease(s-2);
    if(lt>0){
      c.beginPath(); c.moveTo(f[0],f[1]); c.lineTo(lerp(f[0],o[0],lt),lerp(f[1],o[1],lt));
      c.setLineDash([26,18]); c.lineWidth=10; c.strokeStyle=p.col.ink; c.stroke(); c.setLineDash([]);
    }
    P.forEach(function(q,i){
      var r=16+(i===cam.fi?14*cam.zt:4*cam.zt);
      c.beginPath(); c.arc(q[0],q[1],r,0,Math.PI*2); c.fillStyle=p.col.ink; c.fill();
      c.lineWidth=5; c.strokeStyle=p.col.paper; c.stroke();
    });
    var pt=cl(s,0,1);
    if(pt>0){
      var sc=1+0.5*cam.zt;
      c.save();
      c.globalAlpha=cl(pt*4,0,1);
      c.translate(f[0], f[1]-(1-pt*pt)*p.h*0.4); c.scale(sc,sc);
      c.beginPath(); c.moveTo(0,0);
      c.bezierCurveTo(-12,-30,-40,-44,-40,-70);
      c.arc(0,-70,40,Math.PI,0);
      c.bezierCurveTo(40,-44,12,-30,0,0);
      c.closePath();
      c.fillStyle=p.col.accent; c.fill(); c.lineWidth=5; c.strokeStyle=p.col.ink; c.stroke();
      c.beginPath(); c.arc(0,-70,15,0,Math.PI*2); c.fillStyle=p.col.paper; c.fill();
      c.restore();
    }
    var A=layout(c,p,1), B=layout(c,p,2), C=layout(c,p,3);
    var zt=cam.zt, dt=ease(s-2);
    c.textAlign="center"; c.textBaseline="middle";
    function pill(text,x,y,w,h,alpha,max){
      x=cl(x,b[0]+w/2+6,b[2]-w/2-6); y=cl(y,b[1]+h/2+6,b[3]-h/2-6);
      c.globalAlpha=alpha;
      c.fillStyle=p.col.paper; rr(c,x-w/2,y-h/2,w,h,14); c.fill();
      c.fillStyle=p.col.ink; c.fillText(text,x,y+2,max);
      c.globalAlpha=1;
    }
    c.font="bold 44px sans-serif";
    P.forEach(function(q,i){
      var inside=Math.min(q[0]-b[0], b[2]-q[0], q[1]-b[1], b[3]-q[1]);
      var al=cl(inside/40,0,1);
      if(!al) return;
      var dx=lerp(lerp(A.labs[i].dx,B.labs[i].dx,zt),C.labs[i].dx,dt);
      var dy=lerp(lerp(A.labs[i].dy,B.labs[i].dy,zt),C.labs[i].dy,dt);
      pill(p.places[i][0],q[0]+dx,q[1]+dy,A.labs[i].w,58,al,360);
    });
    var da=ease((s-2.5)*2);
    if(da>0 && C.dist){
      var f3=camera(p,3).pts;
      c.font="bold 52px sans-serif";
      pill(p.distance,(f[0]+o[0])/2+C.dist.dx,(f[1]+o[1])/2+C.dist.dy,C.dist.w,70,da,360);
    }
    c.restore();
  }
  return {
    draw:draw,
    box:function(p){ return slot(p); },
    report:function(p){
      var cam=camera(p,cl(p.s,0,3)), a={};
      p.places.forEach(function(q,i){ a[q[0]]=cam.pts[i]; });
      return {state:NAMES[Math.round(cl(p.s,0,3))], anchors:a};
    }
  };
})();
