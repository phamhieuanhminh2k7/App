KINDS["route"] = (function(){
  var NAMES=["land","named","route","arrived"];
  function cl(v){return Math.max(0,Math.min(1,v));}
  function ease(v){v=cl(v);return v*v*(3-2*v);}
  function mix(a,b,t){var o="#",i,x,y;for(i=1;i<7;i+=2){x=parseInt(a.substr(i,2),16);y=parseInt(b.substr(i,2),16);o+=("0"+Math.round(x+(y-x)*t).toString(16)).slice(-2);}return o;}
  function geo(p){
    var L=p.x-p.w/2,T=p.y-p.h/2;
    return {L:L,T:T,pts:p.places.map(function(q){return [L+110+q[1]*(p.w-220),T+150+q[2]*(p.h-260)];})};
  }
  function over(a,b){return Math.max(0,Math.min(a[2],b[2])-Math.max(a[0],b[0]))*Math.max(0,Math.min(a[3],b[3])-Math.max(a[1],b[1]));}
  function place(x,y,w,h,obs,B){
    var best=null,bs=Infinity,n=0;
    [26,55,95,150,220].forEach(function(d){
      [[d,-h/2],[-d-w,-h/2],[-w/2,d],[-w/2,-d-h],[d*.7,d*.5],[-d*.7-w,d*.5],[d*.7,-d*.5-h],[-d*.7-w,-d*.5-h]].forEach(function(o){
        var X=Math.max(B[0],Math.min(B[2]-w,x+o[0])),Y=Math.max(B[1],Math.min(B[3]-h,y+o[1]));
        var r=[X,Y,X+w,Y+h],s=n++;
        obs.forEach(function(q){s+=over(r,q.r)*q.k;});
        if(s<bs){bs=s;best=r;}
      });
    });
    return best;
  }
  function land(c,L,T,w,h){
    var i,n=48,pts=[];
    for(i=0;i<n;i++){
      var a=i/n*Math.PI*2,ca=Math.cos(a),sa=Math.sin(a),j=1-.018*(1+Math.sin(a*7)+.6*Math.sin(a*13+1))/1.6;
      pts.push([L+w/2+Math.sign(ca)*Math.pow(Math.abs(ca),.35)*(w/2-18)*j,T+h/2+Math.sign(sa)*Math.pow(Math.abs(sa),.35)*(h/2-18)*j]);
    }
    c.beginPath();c.moveTo(pts[0][0],pts[0][1]);
    for(i=1;i<n;i++)c.lineTo(pts[i][0],pts[i][1]);
    c.closePath();
  }
  function along(pts,f){
    var lens=[],tot=0,i;
    for(i=1;i<pts.length;i++){var l=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);lens.push(l);tot+=l;}
    var d=tot*f,path=[pts[0]],dir=1;
    for(i=0;i<lens.length;i++){
      var a=pts[i],b=pts[i+1];
      if(b[0]!==a[0])dir=b[0]>a[0]?1:-1;
      if(d<=lens[i]||i===lens.length-1){
        var t=lens[i]?cl(d/lens[i]):1,q=[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
        path.push(q);return {path:path,end:q,dir:dir};
      }
      d-=lens[i];path.push(b);
    }
    return {path:path,end:pts[0],dir:1};
  }
  return {
    draw:function(c,p,kit){
      var g=geo(p),col=p.col,s=Math.max(0,Math.min(3,p.s)),P=g.pts;
      c.save();
      c.beginPath();c.rect(g.L,g.T,p.w,p.h);c.clip();
      c.fillStyle=mix(col.third,col.paper,.45);c.fillRect(g.L,g.T,p.w,p.h);
      land(c,g.L,g.T,p.w,p.h);c.fillStyle=col.paper;c.fill();c.lineWidth=6;c.strokeStyle=mix(col.ink,col.paper,.4);c.stroke();
      if(!P.length){c.restore();return;}
      var f=ease(s-1);
      c.lineJoin="round";c.lineCap="round";
      if(f>0){
        var a=along(P,f);
        c.beginPath();a.path.forEach(function(q,i){i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]);});
        c.lineWidth=18;c.strokeStyle=col.accent;c.stroke();
      }
      P.forEach(function(q){c.beginPath();c.arc(q[0],q[1],18,0,7);c.fillStyle=col.ink;c.fill();c.lineWidth=5;c.strokeStyle=col.paper;c.stroke();});
      var ta=cl((s-2)/.15);
      if(ta>0){
        var t=along(P,ease((s-2.1)/.9)),bob=Math.sin((p.t||0)*5)*2;
        c.save();c.globalAlpha=ta;c.translate(t.end[0],t.end[1]-22+bob);c.scale(t.dir,1);
        c.lineWidth=5;c.strokeStyle=col.ink;
        c.fillStyle=col.second;c.fillRect(-60,-76,74,58);c.strokeRect(-60,-76,74,58);
        c.beginPath();c.moveTo(14,-60);c.lineTo(44,-60);c.lineTo(62,-40);c.lineTo(62,-18);c.lineTo(14,-18);c.closePath();c.fillStyle=col.accent;c.fill();c.stroke();
        [-36,38].forEach(function(x){c.beginPath();c.arc(x,-14,15,0,7);c.fillStyle=col.ink;c.fill();c.beginPath();c.arc(x,-14,5,0,7);c.fillStyle=col.paper;c.fill();});
        c.restore();
      }
      var na=cl(s);
      if(na>0){
        var obs=P.map(function(q){return {r:[q[0]-22,q[1]-22,q[0]+22,q[1]+22],k:5};});
        var e=P[P.length-1];obs.push({r:[e[0]-70,e[1]-105,e[0]+70,e[1]-18],k:4});
        for(var i=1;i<P.length;i++)for(var j=1;j<12;j++){var x=P[i-1][0]+(P[i][0]-P[i-1][0])*j/12,y=P[i-1][1]+(P[i][1]-P[i-1][1])*j/12;obs.push({r:[x-10,y-10,x+10,y+10],k:.6});}
        c.globalAlpha=na;c.font="bold 44px sans-serif";c.textAlign="center";c.textBaseline="middle";
        p.places.forEach(function(q,i){
          var w=Math.min(p.w-80,c.measureText(q[0]).width+28);
          var r=place(P[i][0],P[i][1],w,60,obs,[g.L+8,g.T+8,g.L+p.w-8,g.T+p.h-8]);
          obs.push({r:r,k:20});
          c.fillStyle=col.paper;c.fillRect(r[0],r[1],w,60);c.lineWidth=3;c.strokeStyle=col.ink;c.strokeRect(r[0],r[1],w,60);
          c.fillStyle=col.ink;c.fillText(q[0],r[0]+w/2,r[1]+31,w-20);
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
