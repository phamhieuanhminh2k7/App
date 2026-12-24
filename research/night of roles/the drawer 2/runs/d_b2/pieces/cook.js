KINDS["cook"] = (function(){
  const names=["stirring","going","taking","back","adding"], FL=430, SKIN="#e8b48c";
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
  const kf=(s,v)=>{s=clamp(s,0,v.length-1);const i=Math.floor(s),j=Math.min(i+1,v.length-1);return v[i]+(v[j]-v[i])*(s-i);};
  const L=(pts,w,col,a=1)=>({t:"L",pts,w,col,a});
  const C=(x,y,r,col,a=1)=>({t:"E",x,y,rx:r,ry:r,col,a});
  const E=(x,y,rx,ry,col,a=1)=>({t:"E",x,y,rx,ry,col,a});
  const P=(pts,col,a=1)=>({t:"P",pts,col,a});
  const R=(x,y,w,h,col,a=1)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],col,a);
  const ik=(a,b,l,px,py)=>{const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1,h=Math.sqrt(Math.max(0,l*l-d*d/4)),nx=-dy/d,ny=dx/d,g=clamp((nx*px+ny*py)*3,-1,1);return [(a[0]+b[0])/2+nx*h*g,(a[1]+b[1])/2+ny*h*g];};
  const em=ch=>/[mwMW@%]/.test(ch)?0.95:/[ijlI.,:;'!| ]/.test(ch)?0.34:/[frt()\-]/.test(ch)?0.42:/[A-Z&]/.test(ch)?0.74:ch.charCodeAt(0)>0x2E7F?1.02:0.61;
  const wide=(s,fs)=>Array.from(s).reduce((n,ch)=>n+em(ch),0)*fs;
  const wrap=(text,fs,max)=>{
    const out=[];let line="";
    for(const word of text.split(/\s+/).filter(Boolean)){
      const joined=line?line+" "+word:word;
      if(wide(joined,fs)<=max){line=joined;continue;}
      if(line)out.push(line);
      let rest=Array.from(word);
      while(wide(rest.join(""),fs)>max&&rest.length>2){
        const even=Math.ceil(rest.length/Math.ceil(wide(rest.join(""),fs)/max));
        let n=Math.min(even,rest.length-1);
        while(n>1&&wide(rest.slice(0,n).join("")+"-",fs)>max)n--;
        out.push(rest.slice(0,n).join("")+"-");rest=rest.slice(n);
      }
      line=rest.join("");
    }
    if(line)out.push(line);
    return out;
  };
  function scene(p){
    const s=clamp(p.s,0,4),col=p.col,t=p.t||0,k=Math.min(p.w/960,p.h/1100),o=[],fs=Math.max(44,40/k),lh=fs*1.08;
    const X=[-120,0,120,-60,-50], x=kf(s,X), f=kf(s,[-1,1,1,-1,-1]), lean=kf(s,[0.12,0.08,0,0.05,0.05]);
    const i=Math.min(Math.floor(s),3),u=s-i;
    const w=clamp(kf(s,[0,1,0,1,0])+(Math.abs(X[i+1]-X[i])>60?4*u*(1-u):0),0,1);
    const ph=(x-0)/60+1.2;
    const foot=(q,side)=>[x+side*35*(1-w)+80*w*Math.sin(q),FL-20-45*w*Math.max(0,Math.cos(q))];
    const f1=foot(ph,1),f2=foot(ph+Math.PI,-1);
    const hip=[x,150], sh=[x+f*230*Math.sin(lean),150-230*Math.cos(lean)];
    const head=[sh[0]+f*8,sh[1]-105];
    const stir=clamp(1-s,0,1), sx=Math.cos(t*4), sy=Math.sin(t*4);
    const sw=45*w*Math.sin(ph);
    const h1=[kf(s,[-245,75,250,-200,-170])+stir*22*sx, kf(s,[-25,100,-205,80,-75])+stir*9*sy];
    const h2=[kf(s,[-170,-65,215,-175,-185])+(s<1.5?-sw*(1-stir):0), kf(s,[70,105,-215,85,-40])];
    const jx=kf(s,[300,300,300,-230,-240]);
    const jy=kf(s,[-235,-235,-285,10,-90])+(s>2&&s<3?4*(s-2)*(3-s)*150:0);
    const ja=kf(s,[0,0,0,0,-1.4]);
    const add=clamp((s-3.5)*2,0,1);
    const lines=wrap(String(p.label||""),fs,264);
    const hw=clamp(Math.max(0,...lines.map(v=>wide(v,fs)))/2+18,90,146);
    const card=Math.max(84,lines.length*lh+10), ex=Math.max(0,card+45-150);
    o.push(E(x,FL,110,16,"#000",0.22));
    o.push(R(-440,170,270,260,col.third),R(-440,170,270,28,col.ink),R(-410,235,210,155,"#000",0.25),C(-390,215,10,col.paper),C(-220,215,10,col.paper));
    o.push(R(195,-150,275,28,col.ink),P([[420,-122],[455,-122],[455,-70]],col.ink),R(398,-245,66,95,col.paper,0.75),R(402,-262,58,18,col.third),R(404,-215,54,61,col.accent,0.7));
    const tip=[-300+stir*35*sx,120],top=[-250+(h1[0]+250)*stir,-5+(h1[1]+5)*stir];
    o.push(L([tip,top],18,"#b98552"));
    o.push(R(-385,62,170,108,col.second),R(-393,55,186,20,col.second),R(-393,68,186,7,"#000",0.25),L([[-390,100],[-418,100]],18,col.ink),L([[-210,100],[-186,100]],18,col.ink),R(-368,85,18,65,"#fff",0.3));
    for(let n=0;n<3;n++){const pts=[],m=(t*0.5+n/3)%1;for(let q=0;q<=8;q++)pts.push([-355+n*55+18*Math.sin(q*0.9+t*3+n),45-q*18-m*50]);o.push(L(pts,13,col.paper,add*0.7*(1-m*0.6)));}
    const leg=(ft,dim)=>{const kn=ik(hip,ft,140,f,-0.3),pts=[hip,kn,ft];o.push(L(pts,56,col.third),L([ft,[ft[0]+f*38,ft[1]]],40,col.ink));if(dim)o.push(L(pts,56,"#000",0.22));};
    const arm=(hd,dim)=>{const el=ik(sh,hd,115,-f,0.7),pts=[sh,el,hd];o.push(L(pts,44,col.accent));if(dim)o.push(L(pts,44,"#000",0.22));o.push(C(hd[0],hd[1],26,SKIN));};
    leg(f2,true); arm(h2,true);
    o.push(L([hip,sh],112,col.accent));
    leg(f1,false);
    o.push(P([[sh[0]-30+f*18,sh[1]+40],[sh[0]+30+f*18,sh[1]+40],[x+52+f*14,235],[x-52+f*14,235]],col.paper),L([[x-50,115],[x+50,115]],10,col.ink));
    o.push(C(head[0],head[1],78,SKIN),C(head[0]+f*76,head[1]+10,15,SKIN),C(head[0]+f*36,head[1]-8,9,"#222"),L([[head[0]+f*22,head[1]+36],[head[0]+f*52,head[1]+32]],7,"#7a3b30"));
    const hx=head[0],hyy=head[1];
    o.push(R(hx-55,hyy-155,110,100,col.paper),C(hx-45,hyy-150,45,col.paper),C(hx+45,hyy-150,45,col.paper),C(hx,hyy-165,55,col.paper),R(hx-60,hyy-70,120,24,col.paper),L([[hx-55,hyy-72],[hx+55,hyy-72]],5,col.third));
    const ca=Math.cos(ja),sa=Math.sin(ja),J=(a,b)=>[jx+a*ca-b*sa,jy+a*sa+b*ca];
    const Q=(a,b,w2,h,cc,al)=>P([J(a,b),J(a+w2,b),J(a+w2,b+h),J(a,b+h)],cc,al);
    o.push(Q(-hw,-65-ex,2*hw,150+ex,col.paper),Q(-hw+20,-85-ex,2*hw-40,24,col.third),Q(-hw+6,-38-ex,2*hw-12,card,"#fff"));
    lines.forEach((v,n)=>{const m=J(0,-38-ex+card/2+(n-(lines.length-1)/2)*lh);o.push({t:"T",s:v,x:m[0],y:m[1],rot:ja,fs,col:"#222",a:1});});
    if(add>0){const m=J(0,-88-ex);for(let n=0;n<14;n++){const q=(n/14+t*1.4)%1;o.push(C(m[0]+(-310-m[0])*q+((n*7)%5-2)*5,m[1]+(60-m[1])*q*q,7,col.paper,add));}}
    arm(h1,false);
    const tags=wrap(String(p.name||""),fs,480);
    if(tags.length){
      const tw=Math.max(...tags.map(v=>wide(v,fs)))+44,th=tags.length*lh+20;
      const tx=clamp(head[0],-478+tw/2,478-tw/2),bot=head[1]-231,ty=bot-th/2;
      o.push(R(tx-tw/2,ty-th/2,tw,th,col.paper),P([[tx-14,bot],[tx+14,bot],[tx,bot+18]],col.paper));
      tags.forEach((v,n)=>o.push({t:"T",s:v,x:tx,y:ty+(n-(tags.length-1)/2)*lh,rot:0,fs,col:col.ink,a:1}));
    }
    return {o,k,feet:[(f1[0]+f2[0])/2,FL]};
  }
  return {
    draw(c,p){const g=scene(p);c.save();c.translate(p.x,p.y);c.scale(g.k,g.k);c.lineCap="round";c.lineJoin="round";
      for(const q of g.o){if(q.a<0.02)continue;c.globalAlpha=q.a;c.fillStyle=q.col;c.strokeStyle=q.col;c.beginPath();
        if(q.t==="E"){c.ellipse(q.x,q.y,q.rx,q.ry,0,0,Math.PI*2);c.fill();}
        else if(q.t==="T"){c.save();c.translate(q.x,q.y);c.rotate(q.rot);c.font="bold "+q.fs+"px Arial";c.textAlign="center";c.textBaseline="middle";c.fillText(q.s,0,0);c.restore();}
        else{q.pts.forEach((v,n)=>n?c.lineTo(v[0],v[1]):c.moveTo(v[0],v[1]));if(q.t==="L"){c.lineWidth=q.w;c.stroke();}else{c.closePath();c.fill();}}}
      c.restore();},
    box(p){const g=scene(p);let a=1e9,b=1e9,d=-1e9,e=-1e9;const add=(x,y,rx,ry)=>{a=Math.min(a,x-rx);b=Math.min(b,y-ry);d=Math.max(d,x+rx);e=Math.max(e,y+ry);};
      for(const q of g.o){if(q.a<0.02||q.t==="T")continue;if(q.t==="E")add(q.x,q.y,q.rx,q.ry);else{const r=q.t==="L"?q.w/2:0;q.pts.forEach(v=>add(v[0],v[1],r,r));}}
      return [p.x+a*g.k,p.y+b*g.k,p.x+d*g.k,p.y+e*g.k];},
    report(p){const g=scene(p);return {state:names[Math.round(clamp(p.s,0,4))],anchors:{feet:[p.x+g.feet[0]*g.k,p.y+g.feet[1]*g.k]}};}
  };
})();
