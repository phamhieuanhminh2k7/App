THING("cherry stone",{about:'one pale tan cherry pit, smooth and almost round, a little oval, with a tiny pointed tip and one fine raised seam running from end to end',size:[.19,.15,.17],origin:'feet',states:{},colours:[],make(){
 const hash=(i,j,k)=>{const s=Math.sin(i*127.1+j*311.7+k*74.7)*43758.5453;return s-Math.floor(s)};
 const noise=(x,y,z)=>{const i=Math.floor(x),j=Math.floor(y),k=Math.floor(z),f=t=>t*t*(3-2*t),u=f(x-i),v=f(y-j),w=f(z-k),L=(a,b,t)=>a+(b-a)*t;
  return L(L(L(hash(i,j,k),hash(i+1,j,k),u),L(hash(i,j+1,k),hash(i+1,j+1,k),u),v),L(L(hash(i,j,k+1),hash(i+1,j,k+1),u),L(hash(i,j+1,k+1),hash(i+1,j+1,k+1),u),v),w)};
 const g2=x=>Math.exp(-x*x),SEAM=114*RAD,step=x=>{const t=Math.max(0,Math.min(1,x));return t*t*(3-2*t)};
 // a goes round the long axis, b from the blunt stalk end to the point
 const surf=(a,b,inner)=>{const cb=Math.max(0,Math.cos(b)),n=[cb*Math.cos(a),Math.sin(b),cb*Math.sin(a)];
  const turnTo=t=>Math.atan2(Math.sin(a-t),Math.cos(a-t))*cb;
  const d1=turnTo(SEAM),d2=turnTo(SEAM+Math.PI);
  const c=Math.cos(a-SEAM),s=Math.sin(a-SEAM),ra=1/Math.hypot(c/.080,s/.073);
  const egg=1-.025*n[1]-.04*Math.pow(step((n[1]-.6)/.4),1.5);
  let p=[ra*cb*Math.cos(a)*egg,.087*Math.sin(b),ra*cb*Math.sin(a)*egg];
  const fade=step((cb-.03)/.25),side=step((cb-.25)/.4);
  // one thin raised seam, much fainter on the back
  let h=(.0040*g2(d1/.030)+.0008*g2(d1/.13))*fade+.0008*g2(d2/.04)*fade;
  const lines=.0017*(g2((d1-.064)/.017)+g2((d1+.064)/.017))*side;
  // smooth hard shell: only a soft unevenness, a fine grain and a few faint veins from the stalk end
  const w=noise(n[0]*2.6+7,n[1]*2.6,n[2]*2.6),fine=noise(n[0]*14,n[1]*11+3,n[2]*14);
  const vein=g2(Math.sin(a*3.5+(w-.5)*4+n[1])/.09)*side*step((.1-n[1])/.8)*(1-g2(d1/.4));
  h+=.0018*(w-.5)+.0004*(fine-.5)+.0009*vein;
  // a few dried reddish traces of the fruit, mostly by the stalk end
  const red=step((noise(n[0]*5+2,n[1]*5,n[2]*5+9)-.62)/.2)*step((.2-n[1])/.9)*(1-g2(d1/.15));
  if(inner)h+=-.0013;
  else h+=-lines-.0018*red;
  const m=v3.n(p);p=p.map((x,i)=>x+m[i]*h);
  // a tiny sharp point; the stalk end blunt and closed
  const tip=Math.max(0,n[1]);
  p[1]+=.002*Math.pow(tip,10)+.008*Math.pow(tip,90);
  return p};
 const lay=p=>[p[1],-p[0],p[2]];
 let low=0;for(let i=0;i<120;i++)for(let j=0;j<=60;j++)low=Math.min(low,lay(surf(i/120*2*Math.PI,(j/60-.5)*Math.PI))[1]);
 const shell=(inner,col)=>{const g=new Geo(),e=.005,top=Math.PI/2-.004;
  g.grid(420,220,(u,v)=>{const a=u*2*Math.PI,b=(v-.5)*Math.PI,bb=Math.max(-top,Math.min(top,b));
   const p=lay(surf(a,b,inner)),da=v3.s(lay(surf(a+e,bb,inner)),lay(surf(a-e,bb,inner))),db=v3.s(lay(surf(a,bb+e,inner)),lay(surf(a,bb-e,inner)));
   const n=Math.abs(b)>top?[Math.sign(b),0,0]:v3.n(v3.x(db,da));
   return[[p[0],p[1]-low,p[2]],n,[MAT.clay,.2,u,v]]});
  return part(g.done(),{col,turn:[0,22,0]})};
 return[shell(false,[.70,.50,.30]),shell(true,[.44,.19,.11])]}});
