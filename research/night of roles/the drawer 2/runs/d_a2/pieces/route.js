KINDS["route"] = (function(){
  var NAMES = ["land","named","route","arrived"];
  function cl(v,a,b){ return Math.max(a, Math.min(b, v)); }
  function ease(t){ t = cl(t,0,1); return t*t*(3-2*t); }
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
  function points(p){
    var b=slot(p);
    return p.places.map(function(q){ return [b[0]+p.w*(0.13+0.74*q[1]), b[1]+p.h*(0.13+0.74*q[2])]; });
  }
  function land(c,p){
    c.beginPath();
    for(var i=0;i<72;i++){
      var a=i/72*Math.PI*2, k=0.955+0.025*Math.sin(a*7+1)+0.018*Math.sin(a*13+2);
      var ca=Math.cos(a), sa=Math.sin(a);
      var x=p.x+(ca<0?-1:1)*Math.pow(Math.abs(ca),0.33)*p.w/2*k;
      var y=p.y+(sa<0?-1:1)*Math.pow(Math.abs(sa),0.33)*p.h/2*k;
      if(i) c.lineTo(x,y); else c.moveTo(x,y);
    }
    c.closePath();
  }
  function over(a,b){
    return Math.max(0, Math.min(a[2],b[2])-Math.max(a[0],b[0])) * Math.max(0, Math.min(a[3],b[3])-Math.max(a[1],b[1]));
  }
  function place(ax,ay,w,h,b,obs){
    var dirs=[[1,0],[-1,0],[0,-1],[0,1],[1,-1],[-1,-1],[1,1],[-1,1]], best=null;
    [20,45,80,130].forEach(function(g,gi){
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
  function truck(c,x,y,dir,k,p){
    c.save(); c.translate(x,y); c.scale(k*dir,k);
    c.lineWidth=5; c.strokeStyle=p.col.ink; c.lineJoin="round";
    c.fillStyle=p.col.second; rr(c,-55,-78,70,56,8); c.fill(); c.stroke();
    c.fillStyle=p.col.paper; rr(c,17,-62,40,40,8); c.fill(); c.stroke();
    c.fillStyle=p.col.ink;
    [-33,33].forEach(function(wx){ c.beginPath(); c.arc(wx,-18,14,0,Math.PI*2); c.fill(); });
    c.restore();
  }
  function draw(c,p,kit){
    var s=cl(p.s,0,3), b=slot(p), pts=points(p), n=pts.length;
    c.save();
    rr(c,b[0],b[1],p.w,p.h,36); c.clip();
    c.fillStyle=mix(p.col.third,p.col.paper,0.45); c.fillRect(b[0],b[1],p.w,p.h);
    land(c,p); c.fillStyle=mix(p.col.paper,p.col.ink,0.05); c.fill();
    c.lineWidth=6; c.strokeStyle=mix(p.col.third,p.col.ink,0.3); c.stroke();
    var len=[], total=0;
    for(var i=1;i<n;i++){ len.push(Math.hypot(pts[i][0]-pts[i-1][0], pts[i][1]-pts[i-1][1])); total+=len[i-1]; }
    function at(d){
      for(var i=0;i<len.length;i++){
        if(d<=len[i] || i===len.length-1){
          var t=len[i]?cl(d/len[i],0,1):1, A=pts[i], B=pts[i+1];
          return {x:A[0]+(B[0]-A[0])*t, y:A[1]+(B[1]-A[1])*t, i:i, dir:B[0]<A[0]?-1:1};
        }
        d-=len[i];
      }
      return {x:pts[0][0], y:pts[0][1], i:0, dir:1};
    }
    var lt=ease(s-1);
    if(lt>0 && n>1){
      var end=at(total*lt);
      c.beginPath(); c.moveTo(pts[0][0],pts[0][1]);
      for(var j=1;j<=end.i;j++) c.lineTo(pts[j][0],pts[j][1]);
      c.lineTo(end.x,end.y);
      c.lineCap="round"; c.lineJoin="round"; c.lineWidth=18; c.strokeStyle=p.col.accent; c.stroke();
    }
    pts.forEach(function(q){
      c.beginPath(); c.arc(q[0],q[1],17,0,Math.PI*2); c.fillStyle=p.col.ink; c.fill();
      c.lineWidth=5; c.strokeStyle=p.col.paper; c.stroke();
    });
    var tt=cl(s-2,0,1);
    if(tt>0 && n){
      var pos=at(total*ease(tt));
      truck(c,pos.x,pos.y-10,pos.dir,ease(tt*6),p);
    }
    var na=ease(s);
    if(na>0){
      c.font="bold 44px sans-serif"; c.textAlign="center"; c.textBaseline="middle";
      var obs=pts.map(function(q){ return {r:[q[0]-22,q[1]-22,q[0]+22,q[1]+22],k:4}; });
      if(n){ var L=pts[n-1]; obs.push({r:[L[0]-62,L[1]-92,L[0]+62,L[1]],k:4}); }
      for(var d=0;d<=total;d+=28){ var u=at(d); obs.push({r:[u.x-12,u.y-12,u.x+12,u.y+12],k:0.6}); }
      p.places.forEach(function(q,i){
        var tw=Math.min(c.measureText(q[0]).width, 360);
        var lab=place(pts[i][0],pts[i][1],tw+24,58,b,obs);
        obs.push({r:lab.r,k:20});
        c.globalAlpha=na;
        c.fillStyle=p.col.paper; rr(c,lab.r[0],lab.r[1],tw+24,58,14); c.fill();
        c.fillStyle=p.col.ink; c.fillText(q[0],lab.x,lab.y+2,360);
      });
    }
    c.restore();
  }
  return {
    draw:draw,
    box:function(p){ return slot(p); },
    report:function(p){
      var pts=points(p), a={};
      p.places.forEach(function(q,i){ a[q[0]]=pts[i]; });
      return {state:NAMES[Math.round(cl(p.s,0,3))], anchors:a};
    }
  };
})();
