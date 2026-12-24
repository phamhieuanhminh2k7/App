KINDS["courier"] = (function(){
  const names=["walking","door","down","knock","leaving"], FL=430, SKIN="#e8b48c", DIM="rgba(0,0,0,0.22)";
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
  const kf=(s,v)=>{s=clamp(s,0,v.length-1);const i=Math.floor(s),j=Math.min(i+1,v.length-1);return v[i]+(v[j]-v[i])*(s-i);};
  const L=(pts,w,col,a=1)=>({t:"L",pts,w,col,a});
  const C=(x,y,r,col,a=1)=>({t:"E",x,y,rx:r,ry:r,col,a});
  const E=(x,y,rx,ry,col,a=1)=>({t:"E",x,y,rx,ry,col,a});
  const P=(pts,col,a=1)=>({t:"P",pts,col,a});
  const R=(x,y,w,h,col,a=1)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],col,a);
  const ik=(a,b,l,px,py)=>{const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1,h=Math.sqrt(Math.max(0,l*l-d*d/4)),nx=-dy/d,ny=dx/d,g=clamp((nx*px+ny*py)*3,-1,1);return [(a[0]+b[0])/2+nx*h*g,(a[1]+b[1])/2+ny*h*g];};
  function scene(p){
    const s=clamp(p.s,0,4),col=p.col,t=p.t||0,k=Math.min(p.w/960,p.h/1100),o=[];
    const X=[-270,100,110,150,-260], x=kf(s,X), f=kf(s,[1,1,1,1,-1]), lean=kf(s,[0.08,0.04,1.0,0.03,0.08]), hy=kf(s,[150,150,240,150,150]);
    const i=Math.min(Math.floor(s),3),u=s-i;
    const w=clamp(kf(s,[1,0,0,0,1])+(Math.abs(X[i+1]-X[i])>60?4*u*(1-u):0),0,1);
    const ph=(x+270)/60+1.2;
    const foot=(q,side)=>[x+side*35*(1-w)+85*w*Math.sin(q),FL-20-45*w*Math.max(0,Math.cos(q))];
    const f1=foot(ph,1),f2=foot(ph+Math.PI,-1);
    const hip=[x,hy], sh=[x+f*230*Math.sin(lean),hy-230*Math.cos(lean)];
    const head=[sh[0]+f*105*Math.sin(lean*0.8),sh[1]-105*Math.cos(lean*0.8)];
    const knock=clamp(1-Math.abs(s-3)*2.5,0,1), sw=clamp((s-3)*1,0,1)*55*Math.sin(ph);
    const h1=[x+kf(s,[115,115,210,125,-30])-knock*22*(0.5+0.5*Math.sin(t*11))+sw, kf(s,[95,95,335,-60,115])];
    const h2=[x+kf(s,[75,75,185,-15,30])-sw, kf(s,[75,75,305,120,115])];
    const par=[kf(s,[-150,220,340,340,340]),kf(s,[40,40,370,370,370])];
    o.push(E(x,FL,110,16,"#000",0.22));
    o.push(R(260,-200,200,630,col.ink),R(275,-185,170,615,col.second),R(295,-160,130,200,DIM),R(295,80,130,310,DIM),C(420,65,13,col.paper));
    const leg=(ft,dim)=>{const kn=ik(hip,ft,140,f,-0.3),pts=[hip,kn,ft],sh2=[ft,[ft[0]+f*38,ft[1]]];o.push(L(pts,56,col.third),L(sh2,40,col.ink));if(dim)o.push(L(pts,56,"#000",0.22));};
    const arm=(hd,dim)=>{const el=ik(sh,hd,115,-f,0.7),pts=[sh,el,hd];o.push(L(pts,44,col.accent));if(dim)o.push(L(pts,44,"#000",0.22));o.push(C(hd[0],hd[1],26,SKIN));};
    leg(f2,true); arm(h2,true);
    o.push(L([hip,sh],112,col.accent));
    leg(f1,false);
    const px=par[0],py=par[1];
    o.push(R(px-75,py-60,150,120,"#c8945a"),R(px-14,py-60,28,120,"#8d6238"),L([[px-75,py-60],[px+75,py-60],[px+75,py+60],[px-75,py+60],[px-75,py-60]],6,"#6b4a2a"));
    o.push(C(head[0],head[1],78,SKIN),C(head[0]+f*76,head[1]+10,15,SKIN),C(head[0]+f*36,head[1]-4,9,"#222"),L([[head[0]+f*24,head[1]+36],[head[0]+f*52,head[1]+34]],7,"#7a3b30"));
    const cap=[];for(let n=0;n<=12;n++){const a=Math.PI+n*Math.PI/12;cap.push([head[0]+82*Math.cos(a),head[1]-25+68*Math.sin(a)]);}
    o.push(P(cap,col.second),L([[head[0]+f*30,head[1]-28],[head[0]+f*118,head[1]-24]],20,col.second));
    arm(h1,false);
    if(knock>0){const m=knock*(0.6+0.4*Math.sin(t*11));[[-1.9],[-2.5],[-3.14],[2.5]].forEach(q=>{const a=q[0];o.push(L([[310+40*Math.cos(a),-70+40*Math.sin(a)],[310+75*Math.cos(a),-70+75*Math.sin(a)]],9,col.paper,m));});}
    const fs=Math.max(44,40/k),name=String(p.name||""),tw=Math.min(460,name.length*fs*0.66+44),th=fs+20;
    const tx=clamp(head[0],-478+tw/2,478-tw/2),ty=head[1]-175;
    if(name){o.push(R(tx-tw/2,ty-th/2,tw,th,col.paper),P([[tx-14,ty+th/2],[tx+14,ty+th/2],[tx,ty+th/2+20]],col.paper));o.push({t:"T",s:name,x:tx,y:ty,fs,w:tw-24,col:col.ink,a:1});}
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
