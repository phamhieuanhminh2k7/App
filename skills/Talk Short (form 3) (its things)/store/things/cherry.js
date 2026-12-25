THING("cherry",{
 about:'a dark red cherry on a short green-brown stem, hanging; can be unripe (dull grey-green) and ripen. With stone:1 it is instead a cherry stone: a slightly oval pale tan pit with a small pointed tip and one fine raised seam from end to end, about .2 long, lying on its side on y = 0',
 size:[.23,.40,.2],
 origin:'hang',
 states:{ripe:'0 unripe .. 1 red (left out: red)',stone:'1 = only the bare cherry stone, its underside at the origin (left out: the cherry on its stem)'},
 colours:[],
 pictures:{0:'c0.png',1:'c1.png',2:'c2.png',3:'c3.png',4:'c4.png',5:'c5.png'},
 make(){
  // long axis along x, the pointed end towards +x, the seam on the front
  const L=.096,W=.074,D=.066,TIP=.017,TILT=10*Math.PI/180,e=.002;
  const ct=Math.cos(TILT),st=Math.sin(TILT);
  const turn=p=>[p[0]*ct-p[1]*st,p[0]*st+p[1]*ct,p[2]];
  const seamAt=th=>.30+.16*Math.sin(th);
  const raw=(f,th)=>{
   const s=Math.sin(th),c=Math.cos(th);
   const n=[c,s*Math.sin(f),s*Math.cos(f)];
   let d=f-seamAt(th);
   d=Math.atan2(Math.sin(d),Math.cos(d));
   const ridge=.022*Math.exp(-Math.pow(d*s/.085,2))*Math.min(1,s*3);
   // shallow wrinkles of a dried pit, no holes
   const grain=.0060*Math.sin(n[0]*13+4*n[1])*Math.sin(n[1]*17-n[2]*9)*Math.sin(n[2]*15+n[0]*7)
    +.0028*Math.sin(n[0]*31-n[2]*23+n[1]*11)*Math.sin(n[1]*37+n[0]*19);
   const k=1+ridge+grain*Math.min(1,s*2.5);
   const r=s*(1-.11*Math.pow(Math.max(0,c),3));
   const tip=TIP*Math.pow(Math.max(0,1-th/.40),1.6);
   return turn([L*c*(1+grain*.4*s)+tip,W*r*n[1]/(s||1)*k,D*r*n[2]/(s||1)*k]);
  };
  let low=0;
  for(let i=0;i<=96;i++)for(let j=1;j<96;j++)low=Math.min(low,raw(i/96*2*Math.PI,j/96*Math.PI)[1]);
  const surf=(f,th)=>{const p=raw(f,th);return [p[0],p[1]-low,p[2]]};
  const normal=(f,th)=>{
   th=Math.max(.008,Math.min(Math.PI-.008,th));
   const df=v3.s(surf(f+e,th),surf(f-e,th));
   const dt=v3.s(surf(f,th+e),surf(f,th-e));
   let m=v3.n(v3.x(df,dt));
   const out=turn([Math.cos(th)/L,Math.sin(th)*Math.sin(f)/W,Math.sin(th)*Math.cos(f)/D]);
   if(m[0]*out[0]+m[1]*out[1]+m[2]*out[2]<0)m=v3.k(m,-1);
   return m;
  };
  const g=new Geo();
  g.grid(200,150,(u,v)=>{
   const f=u*2*Math.PI,th=(1-v)*Math.PI;
   return [surf(f,th),normal(f,th),[MAT.clay,.2,u,v]];
  });
  // the fine seam: a low rounded welt that thins out into both ends
  const welt=(u,th)=>{
   const s=Math.sin(th),t=Math.min(1,s*2.5);
   const f=seamAt(th)+u*(.0006+.0022*t)/(W*Math.max(s,.07));
   return v3.a(surf(f,th),v3.k(normal(f,th),.0003+.0018*t*(1-u*u)));
  };
  const h=new Geo();
  h.grid(10,150,(u,v)=>{
   const x=u*2-1,th=mix(Math.PI-.04,.015,v);
   const du=v3.s(welt(x+.05,th),welt(x-.05,th));
   const dv=v3.s(welt(x,th-.004),welt(x,th+.004));
   const out=normal(seamAt(th),th);
   let m=v3.n(v3.x(du,dv));
   if(m[0]*out[0]+m[1]*out[1]+m[2]*out[2]<0)m=v3.k(m,-1);
   return [welt(x,th),m,[MAT.clay,.2,u,v]];
  });
  const body=part(g.done(),{col:[.58,.40,.21]});
  const seam=part(h.done(),{col:[.42,.26,.12]});
  return [body,seam];
 },
 objs(M,o,parts){
  if(o.state.stone){
   return parts.map(function(q,i){
    return {m:q.mesh,M:M4.mul(M,q.M),col:q.col,seed:(o.seed||0)+i*.01,li:1};
   });
  }
  const FR=[[2.3,.34],[2.3,-.30],[2.3,.12]],K=.11/130;
  const v=Math.floor((o.seed||0)*100)%3;
  const p=Math.round(cl(o.state.ripe??1)*24)/24;
  const r=TH.I['cherry/'+v];
  const u=TH.I['cherry/'+(v+3)];
  let q=r;
  if(p<=0)q=u;
  else if(p<1){
   q=mixed('cherry'+v+p,r.w,r.h,function(x,c){
    x.drawImage(r.im,0,0);
    x.globalCompositeOperation='destination-in';
    const y=mix(150,600,p);
    const g=x.createLinearGradient(0,y-70,30,y+70);
    g.addColorStop(0,'#000');
    g.addColorStop(1,'rgba(0,0,0,0)');
    x.fillStyle=g;
    x.fillRect(0,0,r.w,r.h);
    x.globalCompositeOperation='destination-over';
    x.drawImage(u.im,0,0);
   });
  }
  const sx=FR[v][1]*(Math.sin(2.6)*.75+.35)+.03*Math.sin(FR[v][0]*3.1+FR[v][1]*7);
  return [picObj(M,q,r.w/2+sx*130,1.2*130,K,o)];
 }
});
