KINDS["student"] = (function(){
  const G=460, CX=35, CY=100, N=["coming","sitting","reading","asleep","idea"];
  const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
  //  fx, hipX, hipY, lean, walk, headDX, headDY, bookX, bookY, h1x, h1y, h2x, h2y
  const K=[
    [-250,-250,235,0.05,1,  4,-62,-178,150,-155,175,-210,180],
    [  50, -60,325,0.05,0,  4,-62, 195,215,  90,215,  55,220],
    [  50, -60,325,0.45,0, 30,-58, 175,212, 235,215, 110,215],
    [  50, -60,325,1.0, 0, 55,-48, 300,215,  90,212, 205,212],
    [  50, -60,325,0,   0,  0,-64, 190,212, 120,215,  40,235]];
  function ik(a,b,l,side){
    const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1,h=Math.sqrt(Math.max(0,l*l-d*d/4));
    return [a[0]+dx/2-dy/d*h*side, a[1]+dy/2+dx/d*h*side];
  }
  function build(p){
    const s=cl(p.s||0,0,4),i=Math.min(3,Math.floor(s)),f=s-i,t=p.t||0;
    const [fx,hx,hy,lean,wk,hdx,hdy,bx,by,h1x,h1y,h2x,h2y]=K[i].map((v,j)=>v+(K[i+1][j]-v)*f);
    const u=Math.min(p.w/880,p.h/780),col=p.col,o=[];
    const L=(pts,w,fl,a=1)=>o.push({k:"l",pts,w,f:fl,a});
    const P=(pts,fl,a=1)=>o.push({k:"p",pts,f:fl,a});
    const C=(x,y,r,fl,a=1)=>o.push({k:"c",x,y,r,f:fl,a});
    const R=(x,y,w,h,fl,a)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],fl,a);
    L([[-395,G+8],[465,G+8]],6,col.ink);
    L([[-130,180],[-130,455]],18,col.third);
    L([[-130,360],[0,360]],18,col.third);
    L([[-5,360],[-5,455]],18,col.third);
    const ph=Math.PI/2+(fx+250)*Math.PI/175;
    const hip=[hx,hy],neck=[hx+Math.sin(lean)*180,hy-Math.cos(lean)*180],sh=[neck[0],neck[1]+16];
    const leg=(sg)=>{
      const foot=[fx+sg*(22*(1-wk)+75*wk*Math.sin(ph)),G-10-wk*35*Math.max(0,sg*Math.cos(ph))];
      L([hip,ik(hip,foot,120,-1),foot],38,col.third);
      L([foot,[foot[0]+30,foot[1]]],24,col.ink);
    };
    const arm=(hand)=>{
      L([sh,ik(sh,hand,100,1),hand],30,col.accent);
      C(hand[0],hand[1],19,col.paper);
    };
    leg(-1);leg(1);
    L([hip,neck],76,col.accent);
    R(70,235,390,30,col.second);
    L([[100,265],[100,455]],18,col.second);
    L([[435,265],[435,455]],18,col.second);
    const glow=cl(s);
    P([[365,85],[435,85],[455,233],[300,233]],col.paper,0.22*glow);
    L([[420,230],[440,150],[400,70]],10,col.third);
    P([[375,45],[425,45],[450,95],[350,95]],col.third);
    R(390,222,60,13,col.third);
    arm([h2x,h2y]);
    const op=cl(s-1),bw=45+35*op;
    if(op<1)R(bx-45,by-14,90,30,col.second,1-op);
    if(op>0){
      P([[bx,by],[bx-bw,by-18],[bx-bw,by+10],[bx,by+22]],col.paper,op);
      P([[bx,by],[bx+bw,by-18],[bx+bw,by+10],[bx,by+22]],col.paper,op);
      L([[bx-bw+14,by-5],[bx-14,by+6]],3,col.ink,op);
      L([[bx+14,by+6],[bx+bw-14,by-5]],3,col.ink,op);
    }
    arm([h1x,h1y]);
    const sleep=cl(1-Math.abs(s-3)*1.5);
    const hd=[neck[0]+hdx,neck[1]+hdy+Math.sin(t*2)*2];
    C(hd[0],hd[1],56,col.paper);
    const hair=[];
    for(let k=0;k<=10;k++){const a=Math.PI*0.85+k*Math.PI/9;hair.push([hd[0]+60*Math.cos(a),hd[1]+60*Math.sin(a)]);}
    P(hair,col.third);
    const eo=1-sleep;
    for(const ex of [8,36]){
      L([[hd[0]+ex-7,hd[1]+2],[hd[0]+ex+7,hd[1]+2]],2,col.ink,sleep);
      C(hd[0]+ex,hd[1]+1,1+6*eo,col.ink,cl(eo*2));
    }
    L([[hd[0]+14,hd[1]+28],[hd[0]+32,hd[1]+26]],2,col.ink);
    const z=Math.max(46,42/u),name=String(p.name==null?"":p.name);
    const tw=Math.min(820,name.length*z*0.62);
    const tx=cl(hd[0],-384+tw/2,454-tw/2),ty=hd[1]-125;
    R(tx-tw/2-18,ty-z*0.7,tw+36,z*1.4,col.paper);
    o.push({k:"t",s:name,x:tx,y:ty,z,tw,f:col.ink,a:1});
    const za=cl(1-Math.abs(s-3)*2);
    if(za>0){
      for(let k=0;k<3;k++)
        o.push({k:"t",s:"z",x:hd[0]-100-k*60,y:hd[1]-14-k*20+Math.sin(t*2+k)*3,z,tw:z*0.65,f:col.paper,a:za});
    }
    const pop=cl((s-3.35)/0.65);
    if(pop>0){
      const cx=hd[0],cy=ty-z*0.7-100,r=48*pop;
      R(cx-20*pop,cy+r-4,40*pop,28*pop,col.third,pop);
      C(cx,cy,r,col.accent,cl(pop*2));
      for(let k=0;k<7;k++){
        const a=Math.PI*(0.85+k*1.3/6),r1=r+14*pop,r2=r+(36+Math.sin(t*5)*4)*pop;
        L([[cx+Math.cos(a)*r1,cy+Math.sin(a)*r1],[cx+Math.cos(a)*r2,cy+Math.sin(a)*r2]],7,col.accent,pop);
      }
    }
    return {o,u,fx,s};
  }
  return {
    draw(c,p,kit){
      const b=build(p);
      c.save();c.translate(p.x,p.y);c.scale(b.u,b.u);c.translate(-CX,-CY);c.lineCap="round";c.lineJoin="round";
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
      return [p.x+(x0-CX)*b.u,p.y+(y0-CY)*b.u,p.x+(x1-CX)*b.u,p.y+(y1-CY)*b.u];
    },
    report(p){
      const b=build(p);
      return {state:N[Math.round(b.s)],anchors:{feet:[p.x+(b.fx-CX)*b.u,p.y+(G-CY)*b.u]}};
    }
  };
})();
