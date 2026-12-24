KINDS["student"] = (function(){
  var G = 440, NAMES = ["coming","sitting","reading","asleep","idea"];
  function cl(v,a,b){ return Math.max(a,Math.min(b,v)); }
  function mix(a,b,f){ return a+(b-a)*f; }
  function ik(a,t,l,bend){
    var dx=t[0]-a[0], dy=t[1]-a[1], r=Math.hypot(dx,dy)||1, d=cl(r,20,2*l-0.5), ux=dx/r, uy=dy/r;
    var h=Math.sqrt(Math.max(0,l*l-d*d/4))*bend;
    return [[a[0]+ux*d/2+uy*h, a[1]+uy*d/2-ux*h],[a[0]+ux*d, a[1]+uy*d]];
  }
  function scene(p){
    var k=Math.min(p.w/960,p.h/1100), s=cl(p.s||0,0,4), t=p.t||0, col=p.col, ink=col.ink, out=[];
    var zoom=cl(s,0,1), m=mix(1,1.3,zoom), ox=mix(0,115,zoom), oy=mix(0,80,zoom);
    var L=ox-474/m, R=ox+474/m;
    function key(a){ var i=Math.min(Math.floor(s),3); return mix(a[i],a[i+1],s-i); }
    function line(a,b,w,c,al){ out.push({k:"l",pts:[a,b],w:w,c:c,al:al}); }
    function circ(x,y,r,c,al,o){ out.push({k:"c",x:x,y:y,r:r,c:c,al:al,o:o}); }
    function poly(pts,c,al,o){ out.push({k:"p",pts:pts,c:c,al:al,o:o}); }
    function rect(x,y,w,h,c,al){ poly([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],c,al,true); }
    function limb(a,j,b,w,c){ line(a,j,w+10,ink); line(j,b,w+10,ink); line(a,j,w,c); line(j,b,w,c); }

    var walk=cl(1-s,0,1);
    var hx=key([-300,-60,-60,-60,-60]), lean=key([0.08,0.04,0.55,0.99,-0.02]);
    var ph=Math.PI/2+(hx+300)/55+0.22*Math.sin(t*3)*walk;
    var hy=G-key([228,150,150,150,150])-walk*5*Math.abs(Math.cos(ph));
    var hip=[hx,hy], u=[Math.sin(lean),-Math.cos(lean)];
    var breathe=3*Math.sin(t*2);
    var sh=[hx+u[0]*165,hy+u[1]*165+breathe*(1-walk)], hd=[hx+u[0]*245,hy+u[1]*245+breathe*(1-walk)];
    var bx=key([-205,110,110,240,110]), by=G-key([300,236,236,236,236]);
    var open=key([0,0,1,1,1]), sleep=cl(1-Math.abs(s-3)*1.6,0,1), zz=cl(1-Math.abs(s-3)*2.5,0,1);
    var hands=[
      [key([-305,40,50,180,30]), G-key([220,238,240,240,240])],
      [key([-190,90,140,100,85]), G-key([285,240,242,232,240])]
    ];
    var feet=[], legs=[], arms=[], i;
    for(i=0;i<2;i++){
      var a=ph+i*Math.PI;
      var f=[mix(hx+68*Math.sin(a), hx+(i?125:85), zoom), G-walk*36*Math.max(0,Math.cos(a))];
      feet.push(f); legs.push(ik(hip,f,120,1));
      arms.push(ik(sh,hands[i],95,-1));
    }
    line([Math.max(-465,L+5),G+20],[Math.min(465,R-5),G+20],10,ink);
    // chair
    line([-135,G-118],[-145,G-300],22,col.third);
    line([-135,G-115],[-135,G],18,col.third);
    line([10,G-115],[10,G],18,col.third);
    rect(-145,G-126,170,24,col.third);
    function leg(i){
      limb(hip,legs[i][0],legs[i][1],46,col.second);
      var e=legs[i][1]; line([e[0],e[1]],[e[0]+30,e[1]],32,ink);
    }
    function arm(i){
      limb(sh,arms[i][0],arms[i][1],36,col.accent);
      circ(arms[i][1][0],arms[i][1][1],22,col.paper,1,true);
    }
    leg(0); arm(0); leg(1);
    line(hip,sh,106,ink); line(hip,sh,94,col.accent);
    // desk
    rect(40,G-220,400,24,col.third);
    line([200,G-190],[200,G],20,col.third);
    line([420,G-190],[420,G],20,col.third);
    // lamp
    poly([[345,G-370],[405,G-370],[440,G-222],[280,G-222]],col.paper,0.25);
    line([420,G-228],[420,G-410],14,ink);
    line([420,G-410],[380,G-420],14,ink);
    line([395,G-222],[445,G-222],18,ink);
    poly([[355,G-440],[398,G-440],[425,G-370],[328,G-370]],col.second,1,true);
    // book
    var hw=mix(45,82,open);
    if(open<0.999){
      var al=1-open;
      poly([[bx-45,by-30],[bx+45,by-30],[bx+45,by+16],[bx-45,by+16]],col.second,al,true);
      line([bx-30,by-12],[bx+30,by-12],8,col.paper,al);
    }
    if(open>0.001){
      poly([[bx-hw,by-20],[bx,by-4],[bx+hw,by-20],[bx+hw,by+10],[bx,by+18],[bx-hw,by+10]],col.second,open,true);
      poly([[bx-hw+8,by-32],[bx,by-14],[bx,by+6],[bx-hw+8,by-8]],col.paper,open,true);
      poly([[bx+hw-8,by-32],[bx,by-14],[bx,by+6],[bx+hw-8,by-8]],col.paper,open,true);
    }
    var x=hd[0], y=hd[1];
    circ(x,y,58,col.paper,1,true);
    var shut=sleep, look=key([0,0,12,10,-4]);
    [14,40].forEach(function(e){
      circ(x+e,y-4+look,7*(1-shut),ink,1-shut);
      line([x+e-9,y-2+look],[x+e+9,y-2+look],6,ink,shut);
    });
    line([x+18,y+30],[x+38,y+28],6,ink);
    poly([[x-58,y+8],[x-60,y-24],[x-40,y-56],[x,y-68],[x+38,y-56],[x+55,y-28],[x+14,y-38],[x-22,y-30],[x-30,y+4]],col.third,1,true);
    arm(1);
    var fs=Math.max(44,42/k), name=String(p.name), tw=cl(name.length*fs*0.62+40,110,460), th=fs*1.4;
    var tx=cl(x,L+tw/2,R-tw/2), ty=y-78-th/2;
    rect(tx-tw/2,ty-th/2,tw,th,col.paper);
    out.push({k:"t",s:name,x:tx,y:ty,fs:fs,c:ink,mw:tw-24,al:1});
    if(zz>0){
      var zx=Math.min(x+45,R-130), zy=Math.min(-45,ty-th/2-fs*0.7);
      for(i=0;i<3;i++) out.push({k:"t",s:"z",x:zx+i*40,y:zy-i*62+5*Math.sin(t*2+i),fs:fs,c:col.paper,mw:fs*0.7,al:zz});
    }
    var b=cl(s-3.4,0,0.6)/0.6;
    if(b>0){
      var r=b*(1+0.35*Math.sin(b*Math.PI)), cx=x, cy=Math.min(ty-th/2-90,G-610);
      cy=Math.max(cy,-230);
      circ(cx,cy,44*r,col.third,b,true);
      rect(cx-20*r,cy+36*r,40*r,26*r,col.second,b);
      for(i=0;i<7;i++){
        var an=Math.PI*(0.85+i*1.3/6), r0=58*r, r1=(78+4*Math.sin(t*5))*r;
        line([cx+Math.cos(an)*r0,cy+Math.sin(an)*r0],[cx+Math.cos(an)*r1,cy+Math.sin(an)*r1],9*r,col.accent,b);
      }
    }
    return {out:out,k:k*m,ox:ox,oy:oy,s:s,feet:[(feet[0][0]+feet[1][0])/2,(feet[0][1]+feet[1][1])/2]};
  }
  return {
    draw:function(c,p,kit){
      var S=scene(p);
      c.save(); c.translate(p.x,p.y); c.scale(S.k,S.k); c.translate(-S.ox,-S.oy); c.lineCap="round"; c.lineJoin="round";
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
      return [p.x+(b[0]-S.ox)*S.k,p.y+(b[1]-S.oy)*S.k,p.x+(b[2]-S.ox)*S.k,p.y+(b[3]-S.oy)*S.k];
    },
    report:function(p){
      var S=scene(p);
      return {state:NAMES[Math.round(S.s)],anchors:{feet:[p.x+(S.feet[0]-S.ox)*S.k,p.y+(S.feet[1]-S.oy)*S.k]}};
    }
  };
})();
