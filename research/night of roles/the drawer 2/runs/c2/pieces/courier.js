// 1 STATES: 0 walks in mid step with parcel; 1 at the door, parcel in both arms; 2 bent, parcel on the ground; 3 upright, fist on door, knock marks; 4 walking left, parcel left behind.
// 2 MOVES: x, lean, crouch, facing, step, hands and parcel glide; half way: mid stride, half lowered, half risen with fist going to the door, turning through front view; knock marks grow.
// 3 BOX: about 80-85% of slot width, 75-80% of height; box(p) is the union of the bounds of the same shapes draw paints.
// 4 ANCHORS: feet = slot centre + scale * (hip x, floor y).
// 5 INPUTS: only the name; tag width is capped, text is squeezed to fit it, and the tag is clamped inside the slot.
// 6 LEAST SIZES: text >= 42 px; smallest key part (knock mark stroke and eye) >= 24 px at the usual slot.
// 7 DEPTH: person, parcel and door each have light and dark tones, floor shadows, and tape, panels, knob, pocket or brim details.
// 8 EDGES: the bent head by the door and the tag at the left could leave; fixed positions keep the head inside and the tag x is clamped.
KINDS["courier"] = (function(){
  const cl=v=>Math.max(0,Math.min(1,v)), L=(a,b,f)=>a+(b-a)*f, names=["walking","door","down","knock","leaving"], GY=460;
  const mix=(a,b,f)=>{const h=x=>[1,3,5].map(i=>parseInt(x.slice(i,i+2),16));const A=h(a),B=h(b);return "rgb("+A.map((v,i)=>Math.round(L(v,B[i],f))).join(",")+")";};
  function ik(a,b,l1,l2,bend){let dx=b[0]-a[0],dy=b[1]-a[1];const g=Math.atan2(dy,dx),d=Math.max(Math.abs(l1-l2)+1,Math.min(l1+l2-.1,Math.hypot(dx,dy)));const A=Math.acos((l1*l1+d*d-l2*l2)/(2*l1*d))*bend;return [a,[a[0]+l1*Math.cos(g+A),a[1]+l1*Math.sin(g+A)],[a[0]+d*Math.cos(g),a[1]+d*Math.sin(g)]];}
  function build(p){
    const k=Math.min(p.w/960,p.h/1100), col=p.col, out=[];
    const P=(pts,f,a)=>out.push({t:"p",pts,f,a}), S=(pts,w,f,a)=>out.push({t:"s",pts,w,f,a}), E=(x,y,rx,ry,f,a)=>out.push({t:"e",x,y,rx,ry,f,a});
    const R=(x,y,w,h,f,a)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],f,a);
    const s=cl(p.s/4)*4, i=Math.min(3,Math.floor(s)), r=s-i, f=r*r*(3-2*r), at=v=>L(v[i],v[i+1],f);
    const x=at([-190,140,90,100,-210]), dir=at([1,1,1,1,-1]), lean=at([.08,0,.9,0,.08])*dir, drop=at([10,0,120,0,10]);
    const step=Math.min(1,at([1,0,0,0,1])+[1,0,0,1][i]*Math.sin(Math.PI*r));
    const ph=Math.PI/2+(s<2?(x+190)/55:(x+210)/55);
    const hx=x, hy=GY-290+drop+step*12;
    const sx=hx+230*Math.sin(lean), sy=hy-230*Math.cos(lean);
    const hdx=sx+100*Math.sin(lean), hdy=sy-100*Math.cos(lean);
    const skin=mix(col.paper,col.accent,.35), shirt=col.accent, shirtD=mix(col.accent,col.ink,.3), pant=col.second, pantD=mix(col.second,col.ink,.3);
    E(375,GY+8,105,18,col.ink,.22); E(hx,GY+8,115,20,col.ink,.22);
    R(285,-330,180,790,mix(col.third,col.ink,.45)); R(300,-315,150,775,col.third);
    R(325,-270,100,260,mix(col.third,col.ink,.18)); R(325,60,100,300,mix(col.third,col.ink,.18)); E(320,40,16,16,col.paper);
    const q=cl(s-1), qe=q*q*(3-2*q);
    const bx=L(hx+105*dir,225,qe), by=L(hy-95,GY-62,qe);
    const hand=(state,side)=>{
      if(state<=2) return [bx-dir*30+side*42,by+(side>0?35:5)];
      if(state===3) return side>0?[292-Math.abs(Math.sin((p.t||0)*8))*16,sy-5]:[sx+25,sy+215];
      return [sx+side*75*Math.sin(ph),sy+220];};
    const arm=(side,c1)=>{const a=hand(i,side),b=hand(i+1,side);const j=ik([sx,sy+15],[L(a[0],b[0],f),L(a[1],b[1],f)],130,120,dir);S(j,48,c1);E(j[2][0],j[2][1],28,28,skin);};
    const leg=(side,c1)=>{const o=Math.sin(ph)*side;const foot=[hx+side*30*(1-step)+o*100*step,GY-22-Math.max(0,Math.cos(ph)*side)*45*step];const j=ik([hx,hy],foot,150,150,-dir);S(j,62,c1);S([[j[2][0]-12*dir,j[2][1]],[j[2][0]+38*dir,j[2][1]]],40,col.ink);};
    arm(-1,shirtD); leg(-1,pantD); leg(1,pant);
    S([[hx,hy-10],[sx,sy]],112,shirt); S([[hx-35*dir,hy-20],[sx-35*dir,sy+5]],30,shirtD); S([[hx-48,hy],[hx+48,hy]],26,col.ink);
    E(hdx,hdy,72,72,skin); E(hdx+34*dir,hdy-5,12,13,col.ink); E(hdx+68*dir,hdy+14,16,14,skin);
    S([[hdx+15*dir,hdy+36],[hdx+42*dir,hdy+34]],9,col.ink);
    P([[hdx-76,hdy-28],[hdx-62,hdy-78],[hdx,hdy-102],[hdx+62,hdy-78],[hdx+76,hdy-28]],shirt);
    S([[hdx-68,hdy-32],[hdx+68,hdy-32]],20,shirtD); S([[hdx+30*dir,hdy-32],[hdx+105*dir,hdy-28]],22,shirtD);
    E(bx,GY+8,95,14,col.ink,.22*qe);
    const card=mix(col.third,col.paper,.55);
    R(bx-75,by-60,150,122,mix(card,col.ink,.2)); R(bx-75,by-60,150,26,card); R(bx-68,by-34,136,89,mix(card,col.ink,.08)); R(bx-14,by-60,28,122,col.paper);
    arm(1,shirt);
    const m=cl(1-Math.abs(s-3)*2);
    if(m>0){[[-60,-48],[0,-70],[60,-48]].forEach((v,n)=>{const y0=sy-5+v[0]*.7,x0=270;S([[x0,y0],[x0-(n===1?52:42)*m,y0+v[0]*.45*m]],Math.max(14,25*m),col.ink,m);});}
    const fs=Math.max(48,42/k), name=String(p.name), tw=Math.min(460,name.length*fs*.6+44);
    const tx=Math.max(-475+tw/2,Math.min(475-tw/2,hdx)), ty=hdy-175;
    R(tx-tw/2,ty-fs*.75+7,tw,fs*1.5,mix(col.paper,col.ink,.4)); R(tx-tw/2,ty-fs*.75,tw,fs*1.5,col.paper);
    out.push({t:"t",x:tx,y:ty,str:name,fs,mw:tw-28,f:col.ink});
    return {out,k,s,hx};
  }
  return {
    draw(c,p,kit){const {out,k}=build(p);c.save();c.translate(p.x,p.y);c.scale(k,k);c.lineCap="round";c.lineJoin="round";
      for(const o of out){c.globalAlpha=o.a===undefined?1:o.a;c.fillStyle=o.f;c.strokeStyle=o.f;c.beginPath();
        if(o.t==="p"){o.pts.forEach((q,n)=>n?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath();c.fill();}
        else if(o.t==="s"){c.lineWidth=o.w;o.pts.forEach((q,n)=>n?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.stroke();}
        else if(o.t==="e"){c.ellipse(o.x,o.y,o.rx,o.ry,0,0,Math.PI*2);c.fill();}
        else{c.font="bold "+o.fs+"px sans-serif";c.textAlign="center";c.textBaseline="middle";c.fillText(o.str,o.x,o.y,o.mw);}}
      c.restore();},
    box(p){const {out,k}=build(p);let a=1e9,b=1e9,d=-1e9,e=-1e9;const add=(x,y,rx,ry)=>{a=Math.min(a,x-rx);b=Math.min(b,y-ry);d=Math.max(d,x+rx);e=Math.max(e,y+ry);};
      for(const o of out){if(o.a!==undefined&&o.a<=.001)continue;if(o.pts)o.pts.forEach(q=>add(q[0],q[1],(o.w||0)/2,(o.w||0)/2));else if(o.t==="e")add(o.x,o.y,o.rx,o.ry);}
      return [p.x+a*k,p.y+b*k,p.x+d*k,p.y+e*k];},
    report(p){const b=build(p);return {state:names[Math.round(b.s)],anchors:{feet:[p.x+b.hx*b.k,p.y+GY*b.k]}};}
  };
})();
