// 1 STATES: 0 walks in with a book; 1 sitting on a chair at a desk with a lamp; 2 bent over the open book; 3 head on folded arms with z letters; 4 upright, eyes open, lit bulb.
// 2 MOVES: x, hips, lean, head, hands, book place and opening, eyelids, folded arms, z fade and bulb size glide; half way: mid stride, half seated, book half open, head half down, head half up with bulb growing.
// 3 BOX: about 85-95% of slot width, 65-85% of height; box(p) is the union of the bounds of the same shapes draw paints.
// 4 ANCHORS: feet = slot centre + scale * (point between the two shoes, floor y).
// 5 INPUTS: only the name; tag width is capped, text is squeezed to fit, tag clamped inside the slot.
// 6 LEAST SIZES: text and z >= 42 px; eyes and lamp parts >= 24 px.
// 7 DEPTH: student, chair, desk, lamp, book and bulb have two tones, floor shadows, and edges, pages or filament.
// 8 EDGES: tag, z letters and bulb could leave; x positions are clamped and their heights stay below the slot top.
KINDS["student"] = (function(){
  const cl=v=>Math.max(0,Math.min(1,v)), L=(a,b,f)=>a+(b-a)*f, names=["coming","sitting","reading","asleep","idea"], GY=460;
  const mix=(a,b,f)=>{const h=x=>[1,3,5].map(i=>parseInt(x.slice(i,i+2),16));const A=h(a),B=h(b);return "rgb("+A.map((v,i)=>Math.round(L(v,B[i],f))).join(",")+")";};
  function ik(a,b,l1,l2,bend){let dx=b[0]-a[0],dy=b[1]-a[1];const g=Math.atan2(dy,dx),d=Math.max(Math.abs(l1-l2)+1,Math.min(l1+l2-.1,Math.hypot(dx,dy)));const A=Math.acos((l1*l1+d*d-l2*l2)/(2*l1*d))*bend;return [a,[a[0]+l1*Math.cos(g+A),a[1]+l1*Math.sin(g+A)],[a[0]+d*Math.cos(g),a[1]+d*Math.sin(g)]];}
  function build(p){
    const k=Math.min(p.w/960,p.h/1100), col=p.col, out=[], t=p.t||0;
    const P=(pts,f,a)=>out.push({t:"p",pts,f,a}), S=(pts,w,f,a)=>out.push({t:"s",pts,w,f,a}), E=(x,y,rx,ry,f,a)=>out.push({t:"e",x,y,rx,ry,f,a});
    const R=(x,y,w,h,f,a)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],f,a);
    const s=cl(p.s/4)*4, i=Math.min(3,Math.floor(s)), r=s-i, f=r*r*(3-2*r), at=v=>L(v[i],v[i+1],f);
    const x=at([-290,-80,-80,-80,-80]), step=at([1,0,0,0,0])+(i===0?Math.sin(Math.PI*r)*.4:0), sit=at([0,1,1,1,1]);
    const lean=at([.06,.05,.45,.95,0]), ph=Math.PI/2+(x+290)/45;
    const hy=L(GY-290+12,GY-175,sit), sx=x+230*Math.sin(lean), sy=hy-230*Math.cos(lean);
    const hdx=sx+at([8,8,62,112,0]), hdy=sy+at([-100,-100,-78,-22,-100]);
    const sleep=cl(1-Math.abs(s-3)*1.25), open=cl(Math.abs(s-3)*2-.4);
    const skin=mix(col.paper,col.accent,.35), shirt=col.second, shirtD=mix(col.second,col.ink,.3), wood=mix(col.third,col.ink,.2), woodD=mix(col.third,col.ink,.45), hair=mix(col.ink,col.accent,.25);
    E(-90,GY+8,115,16,col.ink,.22); E(240,GY+8,230,20,col.ink,.22);
    R(-185,110,30,350,woodD); R(-185,290,190,30,wood); R(-30,320,24,140,woodD); R(-195,110,50,100,wood);
    R(70,235,30,225,woodD); R(410,235,30,225,woodD); R(40,210,430,36,wood); R(40,210,430,10,col.third);
    const lit=cl(s);
    E(410,100,90,110,col.paper,.14*lit);
    R(385,190,70,20,col.ink); S([[420,192],[448,110],[412,62]],24,mix(col.ink,col.paper,.25)); P([[375,35],[425,35],[462,100],[338,100]],col.accent); P([[415,35],[425,35],[462,100],[430,100]],mix(col.accent,col.ink,.3)); E(400,102,30,14,col.paper);
    const swing=side=>[sx+side*70*Math.sin(ph),sy+220];
    const hands=[
      [swing(-1),[x+105,hy-75]],
      [[x+100,hy-15],[110,195]],
      [[120,200],[190,198]],
      [[270,190],[130,192]],
      [[x+95,hy-10],[110,195]]];
    const arm=(n,c1)=>{const a=hands[i][n],b=hands[i+1][n];const j=ik([sx,sy+15],[L(a[0],b[0],f),L(a[1],b[1],f)],130,120,1);S(j,46,c1);E(j[2][0],j[2][1],26,26,skin);};
    const feet=[];
    const leg=(side,c1)=>{const o=Math.sin(ph)*side;const walk=[x+o*95*step+side*25*(1-step),GY-22-Math.max(0,Math.cos(ph)*side)*45*step];
      const foot=[L(walk[0],x+150+side*30,sit),L(walk[1],GY-22,sit)];const j=ik([x,hy],foot,150,150,-1);feet.push(j[2][0]);S(j,58,c1);S([[j[2][0]-10,j[2][1]],[j[2][0]+38,j[2][1]]],40,col.ink);};
    arm(0,shirtD); leg(-1,mix(col.ink,col.paper,.15)); leg(1,mix(col.ink,col.paper,.3));
    S([[x,hy-10],[sx,sy]],108,shirt); S([[x-32,hy-20],[sx-32,sy+10]],28,shirtD);
    const q=cl(s), qe=q*q*(3-2*q), bx=L(x+105,at([150,150,185,365,190]),qe), by=L(hy-90,196,qe), op=cl(s-1);
    const tilt=1-qe;
    if(op<1){R(bx-50,by-18-45*tilt,100,30+90*tilt,col.accent,1-op);R(bx-42,by-2+35*tilt,88,10,col.paper,1-op);}
    if(op>0){const w=L(50,95,op);S([[bx-w,by+8],[bx,by+14],[bx+w,by+8]],18,col.accent,op);P([[bx-w,by-10*op],[bx,by+8],[bx,by-6],[bx-w+8,by-26*op]],col.paper,op);P([[bx,by+8],[bx+w,by-10*op],[bx+w-8,by-26*op],[bx,by-6]],mix(col.paper,col.ink,.12),op);}
    if(sleep>0){S([[180-60*sleep,193],[180+110*sleep,193]],40*sleep,shirt);S([[190,205],[190+90*sleep,205]],22*sleep,shirtD);E(180+120*sleep,194,24*sleep,20*sleep,skin);}
    E(hdx,hdy,72,72,skin);
    E(hdx-12,hdy-35,76,48,hair); E(hdx-48,hdy-2,34,52,hair); E(hdx-8,hdy-58,38,15,mix(hair,col.paper,.2));
    if(open>.05)E(hdx+36,hdy-2,12,13*open,col.ink);
    if(open<1)S([[hdx+22,hdy+1],[hdx+36,hdy+9],[hdx+50,hdy+1]],8,col.ink,1-open);
    E(hdx+68,hdy+16,16,14,skin); S([[hdx+20,hdy+38],[hdx+44,hdy+35]],9,col.ink);
    arm(1,shirt);
    const fs=Math.max(48,42/k), name=String(p.name), tw=Math.min(420,name.length*fs*.6+44);
    const tx=Math.max(-475+tw/2,Math.min(475-tw/2,hdx)), ty=hdy-175;
    R(tx-tw/2,ty-fs*.75+7,tw,fs*1.5,mix(col.paper,col.ink,.4)); R(tx-tw/2,ty-fs*.75,tw,fs*1.5,col.paper);
    out.push({t:"t",x:tx,y:ty,str:name,fs,mw:tw-28,f:col.ink});
    const z=cl(1-Math.abs(s-3)*2.5);
    if(z>0)for(let n=0;n<3;n++)out.push({t:"t",x:Math.min(440,hdx+60+n*55),y:ty-fs*1.5-n*fs*1.15+Math.sin(t*2+n)*5,str:"z",fs:fs*(1+n*.15),mw:fs*1.2,f:col.paper,a:z});
    const b=cl((s-3.4)/.6);
    if(b>0){const g=b*(1+.25*Math.sin(Math.PI*b)), cx=hdx, cy=ty-165, yel=mix(col.third,col.paper,.45);
      E(cx,cy,92*g,92*g,yel,.25*b);
      for(let n=0;n<7;n++){const a=Math.PI*(.85+n*.217);S([[cx+Math.cos(a)*76*g,cy+Math.sin(a)*76*g],[cx+Math.cos(a)*108*g,cy+Math.sin(a)*108*g]],24*g,yel);}
      E(cx,cy,56*g,56*g,yel); E(cx-18*g,cy-18*g,15*g,18*g,col.paper); S([[cx-16*g,cy+30*g],[cx-10*g,cy],[cx,cy+14*g],[cx+10*g,cy],[cx+16*g,cy+30*g]],8*g,col.accent);
      R(cx-27*g,cy+48*g,54*g,40*g,mix(col.ink,col.paper,.45)); S([[cx-27*g,cy+68*g],[cx+27*g,cy+68*g]],8*g,col.ink);}
    return {out,k,s,fx:(feet[0]+feet[1])/2};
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
      for(const o of out){if(o.a!==undefined&&o.a<=.001)continue;if(o.pts)o.pts.forEach(q=>add(q[0],q[1],(o.w||0)/2,(o.w||0)/2));else if(o.t==="e")add(o.x,o.y,o.rx,o.ry);else add(o.x,o.y,Math.min(o.mw,o.str.length*o.fs*.6)/2,o.fs/2);}
      return [p.x+a*k,p.y+b*k,p.x+d*k,p.y+e*k];},
    report(p){const b=build(p);return {state:names[Math.round(b.s)],anchors:{feet:[p.x+b.fx*b.k,p.y+GY*b.k]}};}
  };
})();
