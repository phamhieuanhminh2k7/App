KINDS["cook"] = (function(){
  const G=460, N=["stirring","going","taking","back","adding"];
  const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
  //  fx, dir, walk, jarX, jarY, tip, h1x, h1y
  const K=[
    [-80,-1,0, 345,-122, 0,   -235, 85],
    [ 60, 1,1, 345,-122, 0,    130,190],
    [200, 1,0, 300,-155, 0,    230,-135],
    [ 60,-1,1, -55, 135, 0,     15,155],
    [-70,-1,0,-205,  60,-1.85,-135, 80]];
  function ik(a,b,l,side){
    const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1,h=Math.sqrt(Math.max(0,l*l-d*d/4));
    return [a[0]+dx/2-dy/d*h*side, a[1]+dy/2+dx/d*h*side];
  }
  // generous estimate of bold sans width, in em
  function em(s){
    let w=0;
    for(const ch of s)
      w+="mwMW@".includes(ch)?0.95:"ijlI.,'!|:;".includes(ch)?0.32:"frt-() ".includes(ch)?0.42:ch!==ch.toLowerCase()?0.76:0.63;
    return w;
  }
  function wrap(s,max){
    const out=[];let line="";
    for(const word of s.split(/\s+/).filter(Boolean)){
      const both=line?line+" "+word:word;
      if(em(both)<=max){line=both;continue;}
      if(line)out.push(line);
      line="";
      for(const ch of word){
        if(line&&em(line+ch)>max){out.push(line);line="";}
        line+=ch;
      }
    }
    if(line)out.push(line);
    return out.length?out:[""];
  }
  function build(p){
    const s=cl(p.s||0,0,4),i=Math.min(3,Math.floor(s)),f=s-i,t=p.t||0;
    const u=Math.min(p.w/960,p.h/1100),col=p.col,o=[];
    const z=Math.max(44,41/u);
    const lines=wrap(String(p.label==null?"":p.label),310/z);
    const n=lines.length,lh=z*1.1;
    const lw=Math.max(...lines.map(em))*z;
    const jw=Math.max(120,lw+34);
    const half=Math.max(55,n*lh/2+10);
    const keys=K.map(k=>k.slice());
    keys[0][3]=keys[1][3]=Math.min(345,466-jw/2);
    keys[0][4]=keys[1][4]=-67-half;
    keys[2][3]=Math.min(300,466-jw/2);
    keys[2][4]=-155+(n-1)*lh/2;
    keys[4][3]=Math.min(-205,-140-lw/2);
    const [fx,dir,wk,jx,jy,tip,h1x,h1y]=keys[i].map((v,j)=>v+(keys[i+1][j]-v)*f);
    const L=(pts,w,fl,a=1)=>o.push({k:"l",pts,w,f:fl,a});
    const P=(pts,fl,a=1)=>o.push({k:"p",pts,f:fl,a});
    const C=(x,y,r,fl,a=1)=>o.push({k:"c",x,y,r,f:fl,a});
    const R=(x,y,w,h,fl,a)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],fl,a);
    L([[215,-50],[465,-50]],16,col.third);
    L([[215,80],[465,80]],16,col.third);
    R(260,10,65,62,col.second);R(360,0,70,72,col.accent);
    L([[-470,G+8],[470,G+8]],6,col.ink);
    const ph=Math.PI/2+(fx-60)*Math.PI/140;
    const hip=[fx,232],neck=[fx+dir*6,52],sh=[neck[0],70];
    const leg=(sg)=>{
      const foot=[fx+sg*(24*(1-wk)+70*wk*Math.sin(ph)),G-10-wk*35*Math.max(0,sg*Math.cos(ph))];
      L([hip,ik(hip,foot,119,-dir),foot],38,col.third);
      L([foot,[foot[0]+dir*30,foot[1]]],24,col.ink);
    };
    const arm=(hand)=>{
      L([sh,ik(sh,hand,110,dir),hand],30,col.second);
      C(hand[0],hand[1],20,col.paper);
    };
    const hold=cl(s-1);
    const h2=[(fx-dir*25)*(1-cl(s-3))+(jx+30)*cl(s-3),225*(1-cl(s-3))+(jy+55)*cl(s-3)];
    arm(h2);
    leg(-1);leg(1);
    L([hip,neck],80,col.second);
    P([[fx-32,115],[fx+32,115],[fx+48,310],[fx-48,310]],col.paper);
    const hd=[neck[0]+dir*4,-8+Math.sin(t*2)*2];
    C(hd[0],hd[1],56,col.paper);
    C(hd[0]+dir*24,hd[1]-4,7,col.ink);
    L([[hd[0]+dir*12,hd[1]+26],[hd[0]+dir*34,hd[1]+22]],2,col.ink);
    C(hd[0]-30,hd[1]-105,34,col.paper);C(hd[0]+30,hd[1]-105,34,col.paper);C(hd[0],hd[1]-122,40,col.paper);
    R(hd[0]-42,hd[1]-108,84,70,col.paper);
    const st=cl(1-s),stir=Math.sin(t*5)*18*st;
    const hand=[h1x+stir,h1y];
    const top=[hand[0]*st+(-225)*(1-st),hand[1]*st+105*(1-st)];
    L([top,[-300+stir*1.4,205]],12,col.third);
    R(-430,260,270,200,col.third);
    R(-400,300,210,110,col.paper,0.3);
    R(-385,155,180,105,col.accent);
    L([[-395,155],[-195,155]],16,col.accent);
    const st2=cl(s-3);
    if(st2>0)for(let k=0;k<3;k++){
      const q=(t*0.5+k/3)%1,x=-355+k*55,y=135-q*90-st2*30,pts=[];
      for(let m=0;m<=6;m++)pts.push([x+Math.sin(m*1.2+t*3+k)*14,y-m*18*st2]);
      L(pts,8,col.paper,st2*(1-q*0.6));
    }
    const ca=Math.cos(tip),sa=Math.sin(tip);
    const rot=(x,y)=>[jx+x*ca-y*sa,jy+x*sa+y*ca];
    const rr=(x,y,w,h,fl)=>P([rot(x,y),rot(x+w,y),rot(x+w,y+h),rot(x,y+h)],fl);
    rr(-jw/2,-half,jw,2*half+10,col.second);
    rr(-40,-half-22,80,22,col.third);
    const g=cl((s-3.6)/0.4);
    if(g>0){
      const m=rot(0,-half-27);
      for(let k=0;k<12;k++){
        const q=(t*1.3+k/12)%1;
        C(m[0]-q*40+((k%3)-1)*7,m[1]+(150-m[1])*q,6,col.paper,g);
      }
    }
    R(jx-lw/2-10,jy-n*lh/2-4,lw+20,n*lh+8,col.paper);
    lines.forEach((l,k)=>o.push({k:"t",s:l,x:jx,y:jy+(k-(n-1)/2)*lh,z,tw:em(l)*z,f:col.ink,a:1}));
    const side=-dir*hold;
    arm([hand[0]*(1-hold)+(jx+side*jw/2)*hold,hand[1]*(1-hold)+(jy+35)*hold]);
    const name=String(p.name==null?"":p.name);
    const nz=Math.max(41/u,Math.min(z,880/(em(name)||1)));
    const tw=em(name)*nz;
    const tx=cl(hd[0],-455+tw/2,455-tw/2),ty=hd[1]-215;
    R(tx-tw/2-18,ty-nz*0.7,tw+36,nz*1.4,col.paper);
    o.push({k:"t",s:name,x:tx,y:ty,z:nz,tw,f:col.ink,a:1});
    return {o,u,fx,s};
  }
  return {
    draw(c,p,kit){
      const b=build(p);
      c.save();c.translate(p.x,p.y);c.scale(b.u,b.u);c.lineCap="round";c.lineJoin="round";
      for(const q of b.o){
        if(q.a<=0.01)continue;
        c.save();c.globalAlpha*=q.a;
        if(q.k==="t"){
          c.font="bold "+q.z+"px sans-serif";c.textAlign="center";c.textBaseline="middle";c.fillStyle=q.f;
          c.fillText(q.s,q.x,q.y);
        } else {
          c.beginPath();
          if(q.k==="c")c.arc(q.x,q.y,q.r,0,Math.PI*2);
          else q.pts.forEach((v,j)=>j?c.lineTo(v[0],v[1]):c.moveTo(v[0],v[1]));
          if(q.k==="l"){
            c.strokeStyle=p.col.ink;c.lineWidth=q.w+8;c.stroke();
            c.strokeStyle=q.f;c.lineWidth=q.w;c.stroke();
          } else {
            c.closePath();c.fillStyle=q.f;c.fill();c.strokeStyle=p.col.ink;c.lineWidth=5;c.stroke();
          }
        }
        c.restore();
      }
      c.restore();
    },
    box(p){
      const b=build(p);let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
      const add=(x,y,mx,my)=>{x0=Math.min(x0,x-mx);y0=Math.min(y0,y-my);x1=Math.max(x1,x+mx);y1=Math.max(y1,y+my);};
      for(const q of b.o){
        if(q.a<=0.01)continue;
        if(q.k==="t")add(q.x,q.y,q.tw/2,q.z*0.6);
        else if(q.k==="c")add(q.x,q.y,q.r+3,q.r+3);
        else {const m=q.k==="l"?q.w/2+4:3;q.pts.forEach(v=>add(v[0],v[1],m,m));}
      }
      return [p.x+x0*b.u,p.y+y0*b.u,p.x+x1*b.u,p.y+y1*b.u];
    },
    report(p){
      const b=build(p);
      return {state:N[Math.round(b.s)],anchors:{feet:[p.x+b.fx*b.u,p.y+G*b.u]}};
    }
  };
})();
