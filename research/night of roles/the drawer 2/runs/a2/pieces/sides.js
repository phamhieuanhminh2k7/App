KINDS["sides"] = (function(){
  var NAMES = ["plain","first","both","counted"];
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
  function geo(p){
    var x0=p.x-p.w/2, y0=p.y-p.h/2, top=Math.max(220,p.h*0.22);
    var mx=x0, my=y0+top, mw=p.w, mh=p.h-top;
    return {x0:x0,y0:y0,top:top,mx:mx,my:my,mw:mw,mh:mh,
      pts:p.places.map(function(q){ return [mx+mw*(0.13+0.74*q[1]), my+mh*(0.11+0.78*q[2])]; })};
  }
  function coast(g){
    var out=[], cx=g.mx+g.mw/2, cy=g.my+g.mh/2;
    for(var i=0;i<72;i++){
      var a=i/72*Math.PI*2, k=0.955+0.025*Math.sin(a*7+1)+0.018*Math.sin(a*13+2);
      var ca=Math.cos(a), sa=Math.sin(a);
      out.push([cx+(ca<0?-1:1)*Math.pow(Math.abs(ca),0.33)*g.mw/2*k, cy+(sa<0?-1:1)*Math.pow(Math.abs(sa),0.33)*g.mh/2*k]);
    }
    return out;
  }
  function cell(poly,pts,i){
    var A=pts[i];
    pts.forEach(function(B,j){
      if(j===i || !poly.length) return;
      var nx=B[0]-A[0], ny=B[1]-A[1];
      if(!nx && !ny) return;
      var m=(nx*(A[0]+B[0])+ny*(A[1]+B[1]))/2, out=[];
      poly.forEach(function(P,k){
        var Q=poly[(k+1)%poly.length], dp=nx*P[0]+ny*P[1]-m, dq=nx*Q[0]+ny*Q[1]-m;
        if(dp<=0) out.push(P);
        if((dp<=0)!==(dq<=0)){ var t=dp/(dp-dq); out.push([P[0]+(Q[0]-P[0])*t, P[1]+(Q[1]-P[1])*t]); }
      });
      poly=out;
    });
    return poly;
  }
  function path(c,poly){
    c.beginPath();
    poly.forEach(function(q,i){ if(i) c.lineTo(q[0],q[1]); else c.moveTo(q[0],q[1]); });
    c.closePath();
  }
  function over(a,b){
    return Math.max(0, Math.min(a[2],b[2])-Math.max(a[0],b[0])) * Math.max(0, Math.min(a[3],b[3])-Math.max(a[1],b[1]));
  }
  function draw(c,p,kit){
    var s=cl(p.s,0,3), g=geo(p), land=coast(g);
    c.save();
    c.textAlign="center"; c.textBaseline="middle";
    var cells=g.pts.map(function(q,i){ return cell(land,g.pts,i); });
    p.places.forEach(function(q,i){
      var poly=cells[i];
      if(!poly.length) return;
      path(c,poly); c.fillStyle=mix(p.col.paper,p.col.ink,0.08); c.fill();
      var t=ease(q[3]===0 ? s : s-1);
      if(t>0){
        var A=g.pts[i], R=0;
        poly.forEach(function(v){ R=Math.max(R,Math.hypot(v[0]-A[0],v[1]-A[1])); });
        c.save(); path(c,poly); c.clip();
        c.beginPath(); c.arc(A[0],A[1],R*t+1,0,Math.PI*2);
        c.fillStyle=q[3]===0?p.col.accent:p.col.second; c.fill();
        c.restore();
      }
    });
    cells.forEach(function(poly){
      if(!poly.length) return;
      path(c,poly); c.lineJoin="round"; c.lineWidth=5; c.strokeStyle=p.col.ink; c.stroke();
    });
    c.font="bold 44px sans-serif";
    var used=[];
    p.places.forEach(function(q,i){
      var A=g.pts[i], w=Math.min(c.measureText(q[0]).width,300)+24, h=58, best=null;
      [0,-64,64,-128,128].forEach(function(dy){
        [0,-70,70,-150,150].forEach(function(dx){
          var x=cl(A[0]+dx,g.mx+w/2+8,g.mx+g.mw-w/2-8), y=cl(A[1]+dy,g.my+h/2+8,g.my+g.mh-h/2-8);
          var r=[x-w/2,y-h/2,x+w/2,y+h/2], sc=Math.abs(dx)*30+Math.abs(dy)*35;
          used.forEach(function(u){ sc+=over(r,u)*20; });
          if(!best || sc<best.sc) best={sc:sc,x:x,y:y,r:r};
        });
      });
      used.push(best.r);
      c.fillStyle=p.col.paper; rr(c,best.r[0],best.r[1],w,h,14); c.fill();
      c.fillStyle=p.col.ink; c.fillText(q[0],best.x,best.y+2,300);
    });
    var t=cl(s-2,0,1);
    if(t>0){
      var cw=(p.w-30)/2, ch=g.top-20;
      [0,1].forEach(function(k){
        var x=g.x0+k*(cw+30), y=g.y0+4;
        var n=p.places.filter(function(q){ return q[3]===k; }).length;
        c.globalAlpha=ease(t*3);
        c.fillStyle=p.col.paper; rr(c,x,y,cw,ch,24); c.fill();
        c.fillStyle=k?p.col.second:p.col.accent; rr(c,x+24,y+ch-28,cw-48,16,8); c.fill();
        c.fillStyle=p.col.ink;
        c.font="bold 110px sans-serif";
        c.fillText(String(Math.round(n*ease(t))),x+cw/2,y+ch*0.34,cw-40);
        c.font="bold 44px sans-serif";
        c.fillText(p.sideNames[k],x+cw/2,y+ch*0.68,cw-40);
      });
    }
    c.restore();
  }
  return {
    draw:draw,
    box:function(p){
      var g=geo(p), xs=coast(g).map(function(q){return q[0];}), ys=coast(g).map(function(q){return q[1];});
      if(p.s>2) return [g.x0, g.y0+4, g.x0+p.w, Math.max.apply(null,ys)+3];
      return [Math.min.apply(null,xs)-3, Math.min.apply(null,ys)-3, Math.max.apply(null,xs)+3, Math.max.apply(null,ys)+3];
    },
    report:function(p){
      var g=geo(p), a={};
      p.places.forEach(function(q,i){ a[q[0]]=g.pts[i]; });
      return {state:NAMES[Math.round(cl(p.s,0,3))], anchors:a};
    }
  };
})();
