KINDS["courier"] = (function(){
  const G=460, N=["walking","door","down","knock","leaving"];
  const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
  //  fx, hipX, hipY, lean, dir, walk, boxX, boxY, h1x, h1y, h2x, h2y
  const K=[
    [-270,-270,235,0.05, 1,1,-188,160,-150,185,-215,195],
    [ 110, 110,230,0,    1,0, 192,160, 230,185, 165,195],
    [ 100,  45,285,1.1,  1,0, 250,410, 285,370, 215,370],
    [ 120, 120,230,0.03, 1,0, 250,410, 272,  0,  95,235],
    [-270,-270,235,-0.05,-1,1,250,410,-330,215,-210,215]];
  function ik(a,b,l,side){
    const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1,h=Math.sqrt(Math.max(0,l*l-d*d/4));
    return [a[0]+dx/2-dy/d*h*side, a[1]+dy/2+dx/d*h*side];
  }
  function build(p){
    const s=cl(p.s||0,0,4),i=Math.min(3,Math.floor(s)),f=s-i,t=p.t||0;
    const [fx,hx,hy,lean,dir,wk,bx,by,h1x,h1y,h2x,h2y]=K[i].map((v,j)=>v+(K[i+1][j]-v)*f);
    const u=Math.min(p.w/960,p.h/1100),col=p.col,o=[];
    const L=(pts,w,fl,a=1)=>o.push({k:"l",pts,w,f:fl,a});
    const P=(pts,fl,a=1)=>o.push({k:"p",pts,f:fl,a});
    const C=(x,y,r,fl,a=1)=>o.push({k:"c",x,y,r,f:fl,a});
    const R=(x,y,w,h,fl,a)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],fl,a);
    R(245,-175,200,635,col.second);
    R(275,-140,140,220,col.paper,0.35);
    C(405,150,13,col.accent);
    L([[-470,G+8],[470,G+8]],6,col.ink);
    const ph=Math.PI/2+(fx+270)*Math.PI/150;
    const hip=[hx,hy];
    const neck=[hx+Math.sin(lean)*180*dir,hy-Math.cos(lean)*180];
    const sh=[neck[0],neck[1]+16];
    const leg=(sg,c2)=>{
      const foot=[fx+sg*(22*(1-wk)+75*wk*Math.sin(ph)),G-10-wk*35*Math.max(0,sg*Math.cos(ph))];
      L([hip,ik(hip,foot,120,-dir),foot],38,c2);
      L([foot,[foot[0]+dir*30,foot[1]]],24,col.ink);
    };
    const kn=cl(1-Math.abs(s-3)*2.5);
    const arm=(hand)=>{
      L([sh,ik(sh,hand,108,dir),hand],30,col.accent);
      C(hand[0],hand[1],20,col.paper);
    };
    arm([h2x,h2y]);
    leg(-1,col.third);
    leg(1,col.third);
    L([hip,neck],78,col.accent);
    const hd=[neck[0]+Math.sin(lean)*35*dir,neck[1]-62+Math.sin(t*2)*2];
    C(hd[0],hd[1],56,col.paper);
    C(hd[0]+dir*24,hd[1]-4,7,col.ink);
    L([[hd[0]+dir*14,hd[1]+26],[hd[0]+dir*34,hd[1]+22]],2,col.ink);
    const cap=[];
    for(let k=0;k<=10;k++){const a=Math.PI+k*Math.PI/10;cap.push([hd[0]+58*Math.cos(a),hd[1]-18+52*Math.sin(a)]);}
    P(cap,col.third);
    L([[hd[0]+dir*20,hd[1]-22],[hd[0]+dir*88,hd[1]-18]],14,col.third);
    R(bx-65,by-50,130,100,col.paper);
    R(bx-13,by-50,26,100,col.accent);
    arm([h1x-kn*16*Math.abs(Math.sin(t*9)),h1y]);
    if(kn>0){
      L([[278,-35],[302,-68]],7,col.ink,kn);
      L([[292,-5],[335,-12]],7,col.ink,kn);
      L([[282,30],[308,55]],7,col.ink,kn);
    }
    const z=Math.max(46,42/u),name=String(p.name==null?"":p.name);
    const tw=Math.min(880,name.length*z*0.62);
    const tx=cl(hd[0],-455+tw/2,455-tw/2),ty=hd[1]-135;
    R(tx-tw/2-18,ty-z*0.7,tw+36,z*1.4,col.paper);
    o.push({k:"t",s:name,x:tx,y:ty,z,tw,f:col.ink,a:1});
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
          c.fillText(q.s,q.x,q.y,q.tw||1);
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
