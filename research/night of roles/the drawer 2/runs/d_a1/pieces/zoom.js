KINDS["zoom"] = (function(){
  var NAMES=["whole","pin","near","distance"];
  function cl(v){return Math.max(0,Math.min(1,v));}
  function ease(v){v=cl(v);return v*v*(3-2*v);}
  function lerp(a,b,t){return a+(b-a)*t;}
  function mix(a,b,t){var o="#",i,x,y;for(i=1;i<7;i+=2){x=parseInt(a.substr(i,2),16);y=parseInt(b.substr(i,2),16);o+=("0"+Math.round(x+(y-x)*t).toString(16)).slice(-2);}return o;}
  function idx(p,n){for(var i=0;i<p.places.length;i++)if(p.places[i][0]===n)return i;return 0;}
  function view(p,s){
    var L=p.x-p.w/2,T=p.y-p.h/2;
    var W=p.places.map(function(q){return [L+110+q[1]*(p.w-220),T+170+q[2]*(p.h-270)];});
    var fi=idx(p,p.focus),oi=idx(p,p.other),F=W[fi],O=W[oi];
    var near=2.6,far=Math.min(near,(p.w/2-150)/Math.max(1,Math.abs(O[0]-F[0])),(p.h/2-170)/Math.max(1,Math.abs(O[1]-F[1])));
    var z=ease(s-1),k=s<=2?lerp(1,near,z):lerp(near,far,ease((s-2)/.6));
    var cam=[lerp(p.x,F[0],z),lerp(p.y,F[1],z)];
    function tr(q){return [p.x+(q[0]-cam[0])*k,p.y+(q[1]-cam[1])*k];}
    return {L:L,T:T,fi:fi,oi:oi,z:z,k:k,tr:tr,pts:W.map(tr)};
  }
  function over(a,b){return Math.max(0,Math.min(a[2],b[2])-Math.max(a[0],b[0]))*Math.max(0,Math.min(a[3],b[3])-Math.max(a[1],b[1]));}
  function gap(a,b){return Math.max(a[0]-b[2],b[0]-a[2],a[1]-b[3],b[1]-a[3]);}
  function pad(r){return [r[0]-10,r[1]-10,r[2]+10,r[3]+10];}
  function place(x,y,w,h,obs,B){
    var best=null,bs=Infinity,n=0;
    [30,65,110,170,240].forEach(function(d){
      [[-w/2,d],[d,-h/2],[-d-w,-h/2],[-w/2,-d-h],[d*.7,d*.5],[-d*.7-w,d*.5],[d*.7,-d*.5-h],[-d*.7-w,-d*.5-h]].forEach(function(o){
        var X=Math.max(B[0],Math.min(B[2]-w,x+o[0])),Y=Math.max(B[1],Math.min(B[3]-h,y+o[1]));
        var r=[X,Y,X+w,Y+h],s=n++;
        obs.forEach(function(q){s+=over(r,q.r)*q.k;});
        if(s<bs){bs=s;best=r;}
      });
    });
    return best;
  }
  function layout(c,p,s){
    var v=view(p,s),P=v.pts,B=[v.L+10,v.T+10,v.L+p.w-10,v.T+p.h-10],F=P[v.fi],O=P[v.oi];
    var obs=P.map(function(q){return {r:[q[0]-30,q[1]-30,q[0]+30,q[1]+30],k:5};});
    if(s>=1)obs.push({r:[F[0]-48,F[1]-140,F[0]+48,F[1]],k:6});
    var dist=null;
    c.font="bold 52px sans-serif";
    if(s>2){
      var dw=Math.min(p.w-80,c.measureText(p.distance).width+36),mx=(F[0]+O[0])/2,my=(F[1]+O[1])/2;
      var r=place(mx,my,dw,72,obs,B);
      dist={dx:r[0]-mx,dy:r[1]-my,w:dw};
      obs.push({r:pad(r),k:20});
    }
    c.font="bold 44px sans-serif";
    var order=[v.fi,v.oi].concat(P.map(function(_,i){return i;})),off=[];
    order.forEach(function(i){
      if(off[i])return;
      var w=Math.min(p.w-80,c.measureText(p.places[i][0]).width+28);
      var r=place(P[i][0],P[i][1],w,60,obs,B);
      obs.push({r:pad(r),k:20});
      off[i]={dx:r[0]-P[i][0],dy:r[1]-P[i][1],w:w};
    });
    return {off:off,dist:dist};
  }
  return {
    draw:function(c,p,kit){
      var col=p.col,s=Math.max(0,Math.min(3,p.s)),v=view(p,s),P=v.pts,F=P[v.fi],O=P[v.oi],i;
      c.save();
      c.beginPath();c.rect(v.L,v.T,p.w,p.h);c.clip();
      c.fillStyle=mix(col.third,col.paper,.45);c.fillRect(v.L,v.T,p.w,p.h);
      c.beginPath();
      for(i=0;i<64;i++){
        var a=i/64*Math.PI*2,ca=Math.cos(a),sa=Math.sin(a),j=1-.018*(1+Math.sin(a*7)+.6*Math.sin(a*13+1))/1.6;
        var q=v.tr([p.x+Math.sign(ca)*Math.pow(Math.abs(ca),.35)*(p.w/2-18)*j,p.y+Math.sign(sa)*Math.pow(Math.abs(sa),.35)*(p.h/2-18)*j]);
        i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]);
      }
      c.closePath();c.fillStyle=col.paper;c.fill();c.lineWidth=6;c.strokeStyle=mix(col.ink,col.paper,.4);c.stroke();
      var d=ease((s-2)/.7);
      if(d>0){
        c.save();c.setLineDash([24,18]);c.lineWidth=10;c.strokeStyle=col.second;
        c.beginPath();c.moveTo(F[0],F[1]);c.lineTo(lerp(F[0],O[0],d),lerp(F[1],O[1],d));c.stroke();c.restore();
      }
      P.forEach(function(q,i){
        c.beginPath();c.arc(q[0],q[1],i===v.fi?18+16*v.z:18,0,7);c.fillStyle=i===v.fi?col.accent:col.ink;c.fill();
        c.lineWidth=5;c.strokeStyle=col.ink;c.stroke();
      });
      var pa=cl(s*3);
      if(pa>0){
        var y=F[1]-(1-Math.pow(ease(s),2))*260+(s>=1?Math.sin((p.t||0)*3)*3-3:0);
        c.save();c.globalAlpha=pa;c.translate(F[0],y);
        c.beginPath();c.moveTo(0,0);c.bezierCurveTo(-12,-42,-44,-58,-44,-92);c.arc(0,-92,44,Math.PI,0);c.bezierCurveTo(44,-58,12,-42,0,0);
        c.fillStyle=col.accent;c.fill();c.lineWidth=6;c.strokeStyle=col.ink;c.stroke();
        c.beginPath();c.arc(0,-92,16,0,7);c.fillStyle=col.paper;c.fill();c.restore();
      }
      var a0=Math.min(2,Math.floor(s)),t=ease(s-a0);
      var A=layout(c,p,a0),Z=layout(c,p,a0+1);
      c.textAlign="center";c.textBaseline="middle";c.lineWidth=3;c.strokeStyle=col.ink;
      function rect(x,y,w,h){
        x=Math.max(v.L+4,Math.min(v.L+p.w-4-w,x));y=Math.max(v.T+4,Math.min(v.T+p.h-4-h,y));
        return [x,y,x+w,y+h];
      }
      function chip(text,r,alpha){
        if(alpha<=0)return;
        var w=r[2]-r[0],h=r[3]-r[1];
        c.globalAlpha=alpha;c.fillStyle=col.paper;c.fillRect(r[0],r[1],w,h);c.strokeRect(r[0],r[1],w,h);
        c.fillStyle=col.ink;c.fillText(text,r[0]+w/2,r[1]+h/2+1,w-20);c.globalAlpha=1;
      }
      c.font="bold 44px sans-serif";
      var shown=[],done=[];
      [v.fi,v.oi].concat(P.map(function(_,i){return i;})).forEach(function(i){
        if(done[i])return;
        done[i]=true;
        var q=P[i],inside=Math.min(q[0]-v.L,v.L+p.w-q[0],q[1]-v.T,v.T+p.h-q[1]);
        var r=rect(q[0]+lerp(A.off[i].dx,Z.off[i].dx,t),q[1]+lerp(A.off[i].dy,Z.off[i].dy,t),A.off[i].w,60);
        var al=cl(inside/50);
        shown.forEach(function(o){al*=cl(gap(r,o)/8);});
        if(al>0)shown.push(r);
        chip(p.places[i][0],r,al);
      });
      if(s>2&&Z.dist){
        c.font="bold 52px sans-serif";
        var dr=rect((F[0]+O[0])/2+Z.dist.dx,(F[1]+O[1])/2+Z.dist.dy,Z.dist.w,72),da=cl((s-2.5)*2);
        shown.forEach(function(o){da*=cl(gap(dr,o)/8);});
        chip(p.distance,dr,da);
      }
      c.restore();
    },
    box:function(p){return [p.x-p.w/2,p.y-p.h/2,p.x+p.w/2,p.y+p.h/2];},
    report:function(p){
      var s=Math.max(0,Math.min(3,p.s)),v=view(p,s),a={};
      p.places.forEach(function(q,i){a[q[0]]=v.pts[i];});
      return {state:NAMES[Math.round(s)],anchors:a};
    }
  };
})();
