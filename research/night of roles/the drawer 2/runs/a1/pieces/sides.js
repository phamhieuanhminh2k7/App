KINDS["sides"] = (function(){
  var NAMES=["plain","first","both","counted"];
  function cl(v){return Math.max(0,Math.min(1,v));}
  function ease(v){v=cl(v);return v*v*(3-2*v);}
  function mix(a,b,t){var o="#",i,x,y;for(i=1;i<7;i+=2){x=parseInt(a.substr(i,2),16);y=parseInt(b.substr(i,2),16);o+=("0"+Math.round(x+(y-x)*t).toString(16)).slice(-2);}return o;}
  function geo(p){
    var L=p.x-p.w/2,T=p.y-p.h/2,top=Math.max(240,p.h*.22),M=[L+20,T+top,L+p.w-20,T+p.h-20];
    var w=M[2]-M[0],h=M[3]-M[1];
    return {L:L,T:T,top:top,M:M,pts:p.places.map(function(q){return [M[0]+w*(.08+.84*q[1]),M[1]+h*(.07+.86*q[2])];})};
  }
  function outline(M){
    var cx=(M[0]+M[2])/2,cy=(M[1]+M[3])/2,rx=(M[2]-M[0])/2,ry=(M[3]-M[1])/2,o=[];
    for(var i=0;i<40;i++){var a=i/40*Math.PI*2,ca=Math.cos(a),sa=Math.sin(a);o.push([cx+Math.sign(ca)*Math.pow(Math.abs(ca),.4)*rx,cy+Math.sign(sa)*Math.pow(Math.abs(sa),.4)*ry]);}
    return o;
  }
  function cell(pts,i,poly){
    var a=pts[i];
    pts.forEach(function(b,j){
      if(j===i||(a[0]===b[0]&&a[1]===b[1]))return;
      var nx=b[0]-a[0],ny=b[1]-a[1],mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,out=[];
      function d(q){return (q[0]-mx)*nx+(q[1]-my)*ny;}
      for(var k=0;k<poly.length;k++){
        var u=poly[k],v=poly[(k+1)%poly.length],du=d(u),dv=d(v);
        if(du<=0)out.push(u);
        if(du*dv<0){var t=du/(du-dv);out.push([u[0]+(v[0]-u[0])*t,u[1]+(v[1]-u[1])*t]);}
      }
      poly=out;
    });
    return poly;
  }
  function trace(c,q){c.beginPath();q.forEach(function(v,i){i?c.lineTo(v[0],v[1]):c.moveTo(v[0],v[1]);});c.closePath();}
  function over(a,b){return Math.max(0,Math.min(a[2],b[2])-Math.max(a[0],b[0]))*Math.max(0,Math.min(a[3],b[3])-Math.max(a[1],b[1]));}
  return {
    draw:function(c,p,kit){
      var g=geo(p),col=p.col,s=Math.max(0,Math.min(3,p.s)),P=g.pts;
      var side=[col.accent,col.second];
      c.save();
      c.beginPath();c.rect(g.L,g.T,p.w,p.h);c.clip();
      c.fillStyle=mix(col.third,col.paper,.75);c.fillRect(g.L,g.T,p.w,p.h);
      var base=outline(g.M),cells=P.map(function(_,i){return cell(P,i,base);});
      cells.forEach(function(q,i){
        if(q.length<3)return;
        var sd=p.places[i][3]?1:0,f=ease(s-sd);
        c.save();trace(c,q);c.fillStyle=mix(col.paper,col.ink,.08);c.fill();c.clip();
        if(f>0){
          var R=0;q.forEach(function(v){R=Math.max(R,Math.hypot(v[0]-P[i][0],v[1]-P[i][1]));});
          c.beginPath();c.arc(P[i][0],P[i][1],R*f+1,0,7);c.fillStyle=side[sd];c.fill();
        }
        c.restore();
      });
      c.lineJoin="round";c.lineWidth=6;c.strokeStyle=col.ink;
      cells.forEach(function(q){if(q.length>2){trace(c,q);c.stroke();}});
      c.textAlign="center";c.textBaseline="middle";c.font="bold 44px sans-serif";
      var placed=[];
      p.places.forEach(function(q,i){
        var w=Math.min(p.w-80,c.measureText(q[0]).width+28),h=60,best=null,bs=Infinity;
        [[0,0],[0,-66],[0,66],[-60,0],[60,0],[0,-132],[0,132],[-140,0],[140,0],[-120,-70],[120,70],[120,-70],[-120,70]].forEach(function(o,n){
          var x=Math.max(g.M[0],Math.min(g.M[2]-w,P[i][0]+o[0]-w/2)),y=Math.max(g.M[1],Math.min(g.M[3]-h,P[i][1]+o[1]-h/2));
          var r=[x,y,x+w,y+h],sc=n;
          placed.forEach(function(z){sc+=over(r,z)*20;});
          if(sc<bs){bs=sc;best=r;}
        });
        placed.push(best);
        c.fillStyle=col.paper;c.fillRect(best[0],best[1],w,h);
        c.fillStyle=col.ink;c.fillText(q[0],best[0]+w/2,best[1]+31,w-20);
      });
      var k=cl(s-2);
      if(k>0){
        c.globalAlpha=cl(k*4);
        [0,1].forEach(function(sd){
          var n=p.places.filter(function(q){return (q[3]?1:0)===sd;}).length;
          var w=p.w/2-30,x=g.L+20+sd*(w+20),y=g.T+16,h=g.top-34;
          c.fillStyle=col.paper;c.fillRect(x,y,w,h);
          c.fillStyle=side[sd];c.fillRect(x,y,w,18);c.fillRect(x,y+h-18,w,18);
          c.fillStyle=col.ink;
          c.font="bold 120px sans-serif";c.fillText(String(Math.round(n*ease(k))),x+w/2,y+h*.4,w-30);
          c.font="bold 44px sans-serif";c.fillText(p.sideNames[sd],x+w/2,y+h*.76,w-30);
        });
      }
      c.restore();
    },
    box:function(p){return [p.x-p.w/2,p.y-p.h/2,p.x+p.w/2,p.y+p.h/2];},
    report:function(p){
      var g=geo(p),a={};p.places.forEach(function(q,i){a[q[0]]=g.pts[i];});
      return {state:NAMES[Math.max(0,Math.min(3,Math.round(p.s)))],anchors:a};
    }
  };
})();
