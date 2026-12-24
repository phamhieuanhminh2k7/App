KINDS["courier"] = (function(){
  var G = 440, NAMES = ["walking","door","down","knock","leaving"];
  function cl(v,a,b){ return Math.max(a,Math.min(b,v)); }
  function mix(a,b,f){ return a+(b-a)*f; }
  function ik(a,t,l,bend){
    var dx=t[0]-a[0], dy=t[1]-a[1], r=Math.hypot(dx,dy)||1, d=cl(r,20,2*l-0.5), ux=dx/r, uy=dy/r;
    var h=Math.sqrt(Math.max(0,l*l-d*d/4))*bend;
    return [[a[0]+ux*d/2+uy*h, a[1]+uy*d/2-ux*h],[a[0]+ux*d, a[1]+uy*d]];
  }
  function scene(p){
    var k=Math.min(p.w/960,p.h/1100), s=cl(p.s||0,0,4), t=p.t||0, col=p.col, ink=col.ink, out=[];
    function key(a){ var i=Math.min(Math.floor(s),3); return mix(a[i],a[i+1],s-i); }
    function line(a,b,w,c,al){ out.push({k:"l",pts:[a,b],w:w,c:c,al:al}); }
    function circ(x,y,r,c,al,o){ out.push({k:"c",x:x,y:y,r:r,c:c,al:al,o:o}); }
    function poly(pts,c,al,o){ out.push({k:"p",pts:pts,c:c,al:al,o:o}); }
    function rect(x,y,w,h,c,al){ poly([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],c,al,true); }
    function limb(a,j,b,w,c){ line(a,j,w+10,ink); line(j,b,w+10,ink); line(a,j,w,c); line(j,b,w,c); }

    var face=cl(key([1,1,1,1,-1])*2.5,-1,1), walk=key([1,0,0,0,1]);
    var hx=key([-230,170,150,170,-250]), lean=key([0.08,0.04,1.2,0.02,0.08]);
    var ph=Math.PI/2+(hx+230)/55+0.22*Math.sin(t*3)*walk;
    var hy=G-key([228,232,170,232,228])-walk*5*Math.abs(Math.cos(ph));
    var hip=[hx,hy], u=[Math.sin(lean)*face,-Math.cos(lean)];
    var sh=[hx+u[0]*165,hy+u[1]*165], hd=[hx+u[0]*245,hy+u[1]*245];
    var px=key([-130,275,320,320,320]), py=G-key([300,300,48,48,48]), hold=key([1,1,1,0,0]);
    var knock=cl(1-Math.abs(s-3)*2,0,1);
    var feet=[], legs=[], arms=[], i;
    for(i=0;i<2;i++){
      var a=ph+i*Math.PI, side=i?1:-1;
      var f=[mix(hx+side*36, hx+face*68*Math.sin(a), walk), G-walk*36*Math.max(0,Math.cos(a))];
      feet.push(f); legs.push(ik(hip,f,120,face));
      var free=[sh[0]+side*14-walk*face*60*Math.sin(a), sh[1]+180];
      var grip=[px+(i?22:-50), py+(i?22:8)];
      var hand=[mix(free[0],grip[0],hold), mix(free[1],grip[1],hold)];
      if(i===1){
        var w=cl(1-Math.abs(s-3),0,1);
        hand=[mix(hand[0],312-24*Math.max(0,Math.sin(t*10))*knock,w), mix(hand[1],G-350,w)];
      }
      arms.push(ik(sh,hand,95,-face));
    }
    // door
    rect(262,G-610,196,610,col.second);
    rect(280,G-592,160,592,col.third);
    rect(304,G-560,112,170,col.third);
    rect(304,G-250,112,190,col.third);
    circ(418,G-290,14,col.paper,1,true);
    // floor, in paper so it shows on any ground
    line([-465,G+20],[465,G+20],10,col.paper);
    function leg(i){
      limb(hip,legs[i][0],legs[i][1],46,col.second);
      var e=legs[i][1]; line([e[0],e[1]],[e[0]+face*30,e[1]],32,ink);
    }
    function arm(i){
      limb(sh,arms[i][0],arms[i][1],36,col.accent);
      circ(arms[i][1][0],arms[i][1][1],22,col.paper,1,true);
    }
    leg(0); arm(0); leg(1);
    line(hip,sh,106,ink); line(hip,sh,94,col.accent);
    // parcel
    rect(px-65,py-48,130,96,col.paper);
    rect(px-14,py-48,28,96,col.accent);
    line([px-65,py-12],[px+65,py-12],6,ink);
    arm(1);
    var x=hd[0], y=hd[1];
    circ(x,y,58,col.paper,1,true);
    circ(x+face*14,y-4,7,ink); circ(x+face*40,y-4,7,ink);
    line([x+face*18,y+28],[x+face*38,y+26],6,ink);
    poly([[x-58,y-22],[x-48,y-52],[x-24,y-70],[x+24,y-70],[x+48,y-52],[x+58,y-22]],col.accent,1,true);
    line([x+face*30,y-25],[x+face*88,y-22],16,ink);
    if(knock>0){
      var h=arms[1][1];
      line([h[0]+8,h[1]-36],[h[0]+18,h[1]-72],9,ink,knock);
      line([h[0]+32,h[1]-24],[h[0]+62,h[1]-50],9,ink,knock);
      line([h[0]+38,h[1]+4],[h[0]+76,h[1]+2],9,ink,knock);
    }
    var fs=Math.max(44,42/k), name=String(p.name), tw=cl(name.length*fs*0.62+40,110,460), th=fs*1.4;
    var tx=cl(x,-474+tw/2,474-tw/2), ty=y-85-th/2;
    rect(tx-tw/2,ty-th/2,tw,th,col.paper);
    out.push({k:"t",s:name,x:tx,y:ty,fs:fs,c:ink,mw:tw-24,al:1});
    return {out:out,k:k,s:s,feet:[(feet[0][0]+feet[1][0])/2,(feet[0][1]+feet[1][1])/2]};
  }
  return {
    draw:function(c,p,kit){
      var S=scene(p);
      c.save(); c.translate(p.x,p.y); c.scale(S.k,S.k); c.lineCap="round"; c.lineJoin="round";
      S.out.forEach(function(q){
        var al=q.al===undefined?1:q.al;
        if(al<=0.01) return;
        c.save(); c.globalAlpha*=al;
        if(q.k==="l"){ c.strokeStyle=q.c; c.lineWidth=q.w; c.beginPath(); c.moveTo(q.pts[0][0],q.pts[0][1]); c.lineTo(q.pts[1][0],q.pts[1][1]); c.stroke(); }
        else if(q.k==="t"){ c.fillStyle=q.c; c.font="bold "+q.fs+"px sans-serif"; c.textAlign="center"; c.textBaseline="middle"; c.fillText(q.s,q.x,q.y,q.mw); }
        else {
          c.beginPath();
          if(q.k==="c") c.arc(q.x,q.y,q.r,0,Math.PI*2);
          else { q.pts.forEach(function(v,i){ if(i) c.lineTo(v[0],v[1]); else c.moveTo(v[0],v[1]); }); c.closePath(); }
          c.fillStyle=q.c; c.fill();
          if(q.o){ c.strokeStyle=p.col.ink; c.lineWidth=6; c.stroke(); }
        }
        c.restore();
      });
      c.restore();
    },
    box:function(p){
      var S=scene(p), b=[1e9,1e9,-1e9,-1e9];
      function add(x,y,r){ b[0]=Math.min(b[0],x-r); b[1]=Math.min(b[1],y-r); b[2]=Math.max(b[2],x+r); b[3]=Math.max(b[3],y+r); }
      S.out.forEach(function(q){
        if(q.al!==undefined&&q.al<=0.01) return;
        if(q.k==="c") add(q.x,q.y,q.r+(q.o?3:0));
        else if(q.k==="t"){ add(q.x-q.mw/2,q.y,q.fs*0.6); add(q.x+q.mw/2,q.y,q.fs*0.6); }
        else q.pts.forEach(function(v){ add(v[0],v[1],q.k==="l"?q.w/2:(q.o?3:0)); });
      });
      return [p.x+b[0]*S.k,p.y+b[1]*S.k,p.x+b[2]*S.k,p.y+b[3]*S.k];
    },
    report:function(p){
      var S=scene(p);
      return {state:NAMES[Math.round(S.s)],anchors:{feet:[p.x+S.feet[0]*S.k,p.y+S.feet[1]*S.k]}};
    }
  };
})();
