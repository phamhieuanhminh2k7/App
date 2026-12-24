// 1 STATES: 0 stirring pot with spoon; 1 walking right to the jar shelf; 2 arm up taking the labelled jar; 3 walking back holding it; 4 jar tipped, grains fall, steam rises.
// 2 MOVES: x, facing, step, hands, jar position and tilt, grains and steam glide; half way: mid stride, turning, jar half off the shelf, jar half tipped with thin steam.
// 3 BOX: about 90-95% of slot width, 75-85% of height; box(p) is the union of the bounds of the same shapes draw paints.
// 4 ANCHORS: feet = slot centre + scale * (hip x, floor y).
// 5 INPUTS: long name is squeezed into a capped tag; a long label wraps to two lines and is squeezed to the jar width.
// 6 LEAST SIZES: text >= 42 px; grains 24 px across, spoon 24 px thick.
// 7 DEPTH: cook, stove, pot, shelf and jars have two tones, floor shadows, and rims, knobs, lids and apron pocket.
// 8 EDGES: the tag, the shelf jar and steam could leave; the tag is clamped, shelf and pot positions are fixed inside the slot.
KINDS["cook"] = (function(){
  const cl=v=>Math.max(0,Math.min(1,v)), L=(a,b,f)=>a+(b-a)*f, names=["stirring","going","taking","back","adding"], GY=460;
  const mix=(a,b,f)=>{const h=x=>[1,3,5].map(i=>parseInt(x.slice(i,i+2),16));const A=h(a),B=h(b);return "rgb("+A.map((v,i)=>Math.round(L(v,B[i],f))).join(",")+")";};
  function ik(a,b,l1,l2,bend){let dx=b[0]-a[0],dy=b[1]-a[1];const g=Math.atan2(dy,dx),d=Math.max(Math.abs(l1-l2)+1,Math.min(l1+l2-.1,Math.hypot(dx,dy)));const A=Math.acos((l1*l1+d*d-l2*l2)/(2*l1*d))*bend;return [a,[a[0]+l1*Math.cos(g+A),a[1]+l1*Math.sin(g+A)],[a[0]+d*Math.cos(g),a[1]+d*Math.sin(g)]];}
  function build(p){
    const k=Math.min(p.w/960,p.h/1100), col=p.col, out=[], t=p.t||0;
    const P=(pts,f,a)=>out.push({t:"p",pts,f,a}), S=(pts,w,f,a)=>out.push({t:"s",pts,w,f,a}), E=(x,y,rx,ry,f,a)=>out.push({t:"e",x,y,rx,ry,f,a});
    const R=(x,y,w,h,f,a)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],f,a);
    const s=cl(p.s/4)*4, i=Math.min(3,Math.floor(s)), r=s-i, f=r*r*(3-2*r), at=v=>L(v[i],v[i+1],f);
    const x=at([-120,40,130,-70,-50]), dir=at([-1,1,1,-1,-1]);
    const step=Math.min(1,at([0,1,0,1,0])+[0,0,0,0][i]*Math.sin(Math.PI*r));
    const ph=Math.PI/2+(s<2?(x-40)/50:(x+70)/50);
    const hy=GY-290+step*12, sx=x+dir*8, sy=hy-230, hdx=sx+dir*8, hdy=sy-100;
    const skin=mix(col.paper,col.accent,.35), shirt=col.second, shirtD=mix(col.second,col.ink,.3), white=col.paper, whiteD=mix(col.paper,col.ink,.2), metal=mix(col.ink,col.paper,.45), wood=mix(col.third,col.ink,.25);
    E(-330,GY+8,125,18,col.ink,.22); E(355,GY+8,120,16,col.ink,.22); E(x,GY+8,115,20,col.ink,.22);
    R(245,-170,24,630,mix(wood,col.ink,.25)); R(445,-170,24,630,mix(wood,col.ink,.25));
    [-170,70,330].forEach(y=>{R(230,y,245,26,wood);R(230,y,245,8,col.third);});
    [[300,70,col.accent],[400,70,col.second],[350,330,col.third]].forEach(v=>{R(v[0]-36,v[1]-92,72,92,mix(v[2],col.paper,.4));R(v[0]+14,v[1]-92,22,92,v[2]);R(v[0]-40,v[1]-116,80,26,col.ink);});
    R(-440,240,220,220,metal); R(-260,240,40,220,mix(metal,col.ink,.3)); R(-452,228,244,24,col.ink); E(-400,290,15,15,col.paper); E(-345,290,15,15,col.paper); R(-415,330,150,90,mix(metal,col.ink,.45));
    const st=cl((s-3.3)/.7);
    R(-415,130,170,98,mix(col.accent,col.ink,.15)); R(-285,130,40,98,mix(col.accent,col.ink,.4)); E(-330,130,95,22,col.ink); E(-330,132,78,13,mix(col.third,col.ink,.2));
    const stir=cl(1-s), wob=Math.sin(t*4)*30;
    const stirH=[-258+wob,45+Math.cos(t*4)*12];
    const a1=cl(s-2), jq=a1*a1*(3-2*a1), a4=cl(s-3), tip=a4*a4*(3-2*a4);
    const q2=cl(s-2), jx=L(L(340,x+dir*155,jq),-245,tip), jy=L(L(-260,-20,jq),10,tip), ang=-1.2*tip;
    const rot=(u,v)=>[jx+u*Math.cos(ang)-v*Math.sin(ang),jy+u*Math.sin(ang)+v*Math.cos(ang)];
    const grip=()=>{const g=rot(L(-dir*96,100,tip),15);return g;};
    const hand=(state,side)=>{
      if(state===0) return side>0?stirH:[sx-20,sy+210];
      if(state===1) return [sx+side*75*Math.sin(ph),sy+220];
      if(side>0) return grip();
      return [sx+dir*15,sy+215];};
    const arm=(side,c1)=>{const a=hand(i,side),b=hand(i+1,side);const j=ik([sx,sy+15],[L(a[0],b[0],f),L(a[1],b[1],f)],130,120,dir);S(j,48,c1);return j[2];};
    const leg=(side,c1)=>{const o=Math.sin(ph)*side;const foot=[x+side*30*(1-step)+o*95*step,GY-22-Math.max(0,Math.cos(ph)*side)*45*step];const j=ik([x,hy],foot,150,150,-dir);S(j,60,c1);S([[j[2][0]-12*dir,j[2][1]],[j[2][0]+38*dir,j[2][1]]],40,col.ink);};
    const h2=arm(-1,shirtD); E(h2[0],h2[1],27,27,skin); leg(-1,mix(col.ink,col.paper,.15)); leg(1,mix(col.ink,col.paper,.3));
    S([[x,hy-10],[sx,sy]],112,shirt);
    P([[sx-42+dir*14,sy+20],[sx+42+dir*14,sy+20],[x+60+dir*8,hy+75],[x-60+dir*8,hy+75]],white); R(x-30+dir*14,hy-15,60,45,whiteD); S([[x-55,hy-55],[x+55,hy-55]],16,whiteD);
    E(hdx,hdy,72,72,skin); E(hdx+32*dir,hdy-5,12,13,col.ink); E(hdx+68*dir,hdy+14,16,14,skin); S([[hdx+15*dir,hdy+36],[hdx+42*dir,hdy+32]],9,col.ink);
    R(hdx-55,hdy-140,110,88,white); E(hdx-40,hdy-145,44,42,white); E(hdx+40,hdy-145,44,42,white); E(hdx,hdy-160,50,48,white); R(hdx-58,hdy-78,116,24,whiteD);
    if(st>0) for(let n=0;n<6;n++){const u=(n/6+t*.25)%1;E(-330+Math.sin(u*7+n)*40,105-u*260*st,(18+u*26)*st,(18+u*26)*st,white,.75*(1-u*.7)*st);}
    const tipH=[L(-300,stirH[0],stir),L(40,stirH[1],stir)];
    S([[-345+wob*stir,125],tipH],24,wood);
    const glass=mix(col.paper,col.second,.15), quad=(u,v,w,h,c1)=>P([rot(u,v),rot(u+w,v),rot(u+w,v+h),rot(u,v+h)],c1);
    E(340,-170,95,10,col.ink,.25*(1-jq));
    quad(-100,-70,200,160,glass); quad(72,-70,28,160,mix(glass,col.ink,.18)); quad(-80,-92,160,26,col.accent); quad(-80,-74,160,8,mix(col.accent,col.ink,.35));
    quad(-92,-52,184,126,col.paper);
    const fs=Math.max(46,42/k), label=String(p.label);
    let lines=[label];
    if(label.length>7){let cut=-1;for(let n=1;n<label.length-1;n++)if(label[n]===" "&&(cut<0||Math.abs(n-label.length/2)<Math.abs(cut-label.length/2)))cut=n;
      if(cut<0&&label.length>10)cut=Math.ceil(label.length/2);
      if(cut>0)lines=[label.slice(0,cut).trim(),label.slice(cut).trim()];}
    lines.forEach((l,n)=>{const q=rot(0,11+(n-(lines.length-1)/2)*fs*1.1);out.push({t:"t",x:q[0],y:q[1],str:l,fs,mw:172,f:col.ink,ang});});
    const h1=arm(1,shirt); E(h1[0],h1[1],28,28,skin);
    const g=cl((s-3.5)*2);
    if(g>0){const m=rot(0,-96);for(let n=0;n<9;n++){const u=(n/9+t*.9)%1;E(L(m[0],-330,u)+((n%3)-1)*10,L(m[1],128,u*u),12*g,12*g,white);}}
    const name=String(p.name), tfs=Math.max(48,42/k), tw=Math.min(420,name.length*tfs*.6+44);
    const tx=Math.max(-475+tw/2,Math.min(475-tw/2,hdx)), ty=hdy-240;
    R(tx-tw/2,ty-tfs*.75+7,tw,tfs*1.5,mix(col.paper,col.ink,.4)); R(tx-tw/2,ty-tfs*.75,tw,tfs*1.5,col.paper);
    out.push({t:"t",x:tx,y:ty,str:name,fs:tfs,mw:tw-28,f:col.ink});
    return {out,k,s,hx:x};
  }
  return {
    draw(c,p,kit){const {out,k}=build(p);c.save();c.translate(p.x,p.y);c.scale(k,k);c.lineCap="round";c.lineJoin="round";
      for(const o of out){c.globalAlpha=o.a===undefined?1:o.a;c.fillStyle=o.f;c.strokeStyle=o.f;c.beginPath();
        if(o.t==="p"){o.pts.forEach((q,n)=>n?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath();c.fill();}
        else if(o.t==="s"){c.lineWidth=o.w;o.pts.forEach((q,n)=>n?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.stroke();}
        else if(o.t==="e"){c.ellipse(o.x,o.y,o.rx,o.ry,0,0,Math.PI*2);c.fill();}
        else{c.save();c.translate(o.x,o.y);c.rotate(o.ang||0);c.font="bold "+o.fs+"px sans-serif";c.textAlign="center";c.textBaseline="middle";c.fillText(o.str,0,0,o.mw);c.restore();}}
      c.restore();},
    box(p){const {out,k}=build(p);let a=1e9,b=1e9,d=-1e9,e=-1e9;const add=(x,y,rx,ry)=>{a=Math.min(a,x-rx);b=Math.min(b,y-ry);d=Math.max(d,x+rx);e=Math.max(e,y+ry);};
      for(const o of out){if(o.a!==undefined&&o.a<=.001)continue;if(o.pts)o.pts.forEach(q=>add(q[0],q[1],(o.w||0)/2,(o.w||0)/2));else if(o.t==="e")add(o.x,o.y,o.rx,o.ry);}
      return [p.x+a*k,p.y+b*k,p.x+d*k,p.y+e*k];},
    report(p){const b=build(p);return {state:names[Math.round(b.s)],anchors:{feet:[p.x+b.hx*b.k,p.y+GY*b.k]}};}
  };
})();
