KINDS["student"] = (function(){
  const names=["coming","sitting","reading","asleep","idea"], FL=430, SKIN="#e8b48c", HAIR="#4a2f22";
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
  const kf=(s,v)=>{s=clamp(s,0,v.length-1);const i=Math.floor(s),j=Math.min(i+1,v.length-1);return v[i]+(v[j]-v[i])*(s-i);};
  const L=(pts,w,col,a=1)=>({t:"L",pts,w,col,a});
  const C=(x,y,r,col,a=1)=>({t:"E",x,y,rx:r,ry:r,col,a});
  const E=(x,y,rx,ry,col,a=1)=>({t:"E",x,y,rx,ry,col,a});
  const P=(pts,col,a=1)=>({t:"P",pts,col,a});
  const R=(x,y,w,h,col,a=1)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],col,a);
  const ik=(a,b,l,px,py)=>{const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1,h=Math.sqrt(Math.max(0,l*l-d*d/4)),nx=-dy/d,ny=dx/d,g=clamp((nx*px+ny*py)*3,-1,1);return [(a[0]+b[0])/2+nx*h*g,(a[1]+b[1])/2+ny*h*g];};
  function scene(p){
    const s=clamp(p.s,0,4),col=p.col,t=p.t||0,k=Math.min(p.w/960,p.h/1100),o=[],fs=Math.max(44,40/k);
    const x=kf(s,[-300,-70,-70,-70,-70]), hy=kf(s,[150,285,285,285,285]), lean=kf(s,[0.08,0.05,0.45,1.0,0]);
    const sit=clamp(s,0,1), w=clamp(1-s,0,1)+4*sit*(1-sit)*0.6, ww=clamp(w,0,1), ph=(x+300)/60+1.2;
    const foot=(q,side)=>{const wx=x+side*35*(1-ww)+80*ww*Math.sin(q),wy=FL-20-45*ww*Math.max(0,Math.cos(q));return [wx+(x+140+side*25-wx)*sit,wy+(FL-20-wy)*sit];};
    const f1=foot(ph,1),f2=foot(ph+Math.PI,-1);
    const hip=[x,hy], breathe=clamp(1-Math.abs(s-3),0,1)*4*Math.sin(t*2);
    const sh=[x+230*Math.sin(lean),hy-230*Math.cos(lean)+breathe];
    const head=[sh[0]+kf(s,[8,8,48,110,0]),sh[1]+kf(s,[-105,-105,-92,-80,-112])];
    const tilt=kf(s,[0,0,0.4,1.15,0]), open=kf(s,[1,1,0.7,0,1.15]);
    const V=(ax,ay)=>[kf(s,ax),kf(s,ay)];
    const e1=V([-290,-45,40,150,-55],[30,160,160,158,158]), h1=V([-210,70,150,300,55],[60,158,160,148,160]);
    const e2=V([-320,-70,55,285,-85],[30,150,155,158,150]), h2=V([-230,40,225,170,25],[75,160,158,150,162]);
    const bk=V([-185,140,150,150,150],[35,158,155,158,155]), op=kf(s,[0,0,1,1,1]);
    o.push(E(x+40*sit,FL,130,16,"#000",0.22));
    o.push(L([[-170,105],[-165,420]],24,col.third),R(-185,315,210,28,col.third),L([[5,335],[10,420]],24,col.third),R(-190,105,45,90,col.third));
    const leg=(ft,dim)=>{const kn=ik(hip,ft,140,1,-0.6),pts=[hip,kn,ft];o.push(L(pts,56,col.third),L([ft,[ft[0]+38,ft[1]]],40,col.ink));if(dim)o.push(L(pts,56,"#000",0.25));};
    const arm=(el,hd,dim)=>{const pts=[sh,el,hd];o.push(L(pts,44,col.accent));if(dim)o.push(L(pts,44,"#000",0.22));o.push(C(hd[0],hd[1],25,SKIN));};
    leg(f2,true);
    o.push(L([hip,sh],112,col.accent));
    leg(f1,false);
    o.push(R(375,195,32,235,col.ink),R(45,172,400,28,col.second),R(45,192,400,8,"#000",0.25));
    const lit=clamp(s,0,1);
    o.push(P([[345,-5],[405,30],[390,172],[210,172]],"#ffe9a0",0.18*lit));
    o.push(E(420,166,40,10,col.ink),L([[420,165],[445,60],[385,0]],14,col.ink),P([[370,-35],[420,5],[405,35],[330,-5]],col.accent),C(368,15,15,"#ffe9a0"));
    arm(e2,h2,true);
    const bx=bk[0],by=bk[1];
    o.push(P([[bx-45-40*op,by-18-22*op],[bx,by-18],[bx,by+16],[bx-45-40*op,by+16-18*op]],col.second),P([[bx,by-18],[bx+45+40*op,by-18-22*op],[bx+45+40*op,by+16-18*op],[bx,by+16]],col.second));
    o.push(P([[bx-38-40*op,by-18-18*op],[bx,by-12],[bx,by+8],[bx-38-40*op,by+6-16*op]],col.paper,op),P([[bx,by-12],[bx+38+40*op,by-18-18*op],[bx+38+40*op,by+6-16*op],[bx,by+8]],col.paper,op),L([[bx,by-16],[bx,by+14]],6,col.ink));
    const hx=head[0],hh=head[1],ct=Math.cos(tilt),st=Math.sin(tilt),H=(a,b)=>[hx+a*ct-b*st,hh+a*st+b*ct];
    o.push(C(hx,hh,78,SKIN));
    const hair=[];for(let n=0;n<=14;n++){const a=1.85+n*(3.9/14);hair.push(H(83*Math.cos(a),83*Math.sin(a)));}
    hair.push(H(10,-35),H(-20,10));
    o.push(P(hair,HAIR));
    const nose=H(77,10),eye=H(38,-6);
    o.push(C(nose[0],nose[1],14,SKIN));
    if(open>0.15)o.push(E(eye[0],eye[1],9,11*open,"#222"));else o.push(L([H(24,-6),H(38,0),H(52,-6)],7,"#222"));
    o.push(L([H(24,36),H(52,33-6*clamp(s-3,0,1))],7,"#7a3b30"));
    arm(e1,h1,false);
    const z=clamp(1-Math.abs(s-3)*1.8,0,1);
    for(let n=0;n<3;n++){const r=13+n*6,zx=head[0]+100+n*38,zy=head[1]-40-n*58+6*Math.sin(t*2+n);o.push(L([[zx-r,zy-r],[zx+r,zy-r],[zx-r,zy+r],[zx+r,zy+r]],9,col.paper,z));}
    const name=String(p.name||""),tw=Math.min(460,name.length*fs*0.66+44),th=fs+20;
    const tx=clamp(head[0],-478+tw/2,478-tw/2),ty=head[1]-145;
    const b=clamp((s-3.4)/0.6,0,1),bs=b*(1+0.35*Math.sin(Math.PI*b));
    if(b>0){const cx=head[0],cy=ty-150;
      o.push(C(cx,cy,85*bs,"#ffe45c",0.25*b),C(cx,cy,50*bs,"#ffe45c"),R(cx-22*bs,cy+40*bs,44*bs,36*bs,col.third),L([[cx-18*bs,cy+55*bs],[cx+18*bs,cy+55*bs]],5*bs,col.ink),L([[cx-16*bs,cy+5*bs],[cx,cy-12*bs],[cx+16*bs,cy+5*bs]],6*bs,"#c98a00"));
      for(let n=0;n<7;n++){const a=Math.PI*(0.85+n*0.217),r=(92+4*Math.sin(t*5))*bs;o.push(L([[cx+r*Math.cos(a),cy+r*Math.sin(a)],[cx+(r+30*bs)*Math.cos(a),cy+(r+30*bs)*Math.sin(a)]],10*bs,"#ffe45c",b));}}
    if(name){o.push(R(tx-tw/2,ty-th/2,tw,th,col.paper),P([[tx-14,ty+th/2],[tx+14,ty+th/2],[tx,ty+th/2+18]],col.paper));o.push({t:"T",s:name,x:tx,y:ty,fs,w:tw-24,col:col.ink,a:1});}
    return {o,k,feet:[(f1[0]+f2[0])/2,FL]};
  }
  return {
    draw(c,p){const g=scene(p);c.save();c.translate(p.x,p.y);c.scale(g.k,g.k);c.lineCap="round";c.lineJoin="round";
      for(const q of g.o){if(q.a<0.02)continue;c.globalAlpha=q.a;c.fillStyle=q.col;c.strokeStyle=q.col;c.beginPath();
        if(q.t==="E"){c.ellipse(q.x,q.y,q.rx,q.ry,0,0,Math.PI*2);c.fill();}
        else if(q.t==="T"){c.font="bold "+q.fs+"px Arial";c.textAlign="center";c.textBaseline="middle";c.fillText(q.s,q.x,q.y,q.w);}
        else{q.pts.forEach((v,n)=>n?c.lineTo(v[0],v[1]):c.moveTo(v[0],v[1]));if(q.t==="L"){c.lineWidth=q.w;c.stroke();}else{c.closePath();c.fill();}}}
      c.restore();},
    box(p){const g=scene(p);let a=1e9,b=1e9,d=-1e9,e=-1e9;const add=(x,y,rx,ry)=>{a=Math.min(a,x-rx);b=Math.min(b,y-ry);d=Math.max(d,x+rx);e=Math.max(e,y+ry);};
      for(const q of g.o){if(q.a<0.02||q.t==="T")continue;if(q.t==="E")add(q.x,q.y,q.rx,q.ry);else{const r=q.t==="L"?q.w/2:0;q.pts.forEach(v=>add(v[0],v[1],r,r));}}
      return [p.x+a*g.k,p.y+b*g.k,p.x+d*g.k,p.y+e*g.k];},
    report(p){const g=scene(p);return {state:names[Math.round(clamp(p.s,0,4))],anchors:{feet:[p.x+g.feet[0]*g.k,p.y+g.feet[1]*g.k]}};}
  };
})();
