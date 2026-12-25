THING("earth curve",(()=>{
 const R=14,HALF=10,TM=Math.asin(HALF/R),CY=-Math.sqrt(R*R-HALF*HALF),TOP=R+CY;
 const hash=(x,y,z)=>{let h=Math.imul(x,374761393)^Math.imul(y,668265263)^Math.imul(z,1442695041);h=Math.imul(h^(h>>>13),1274126177);return((h^(h>>>16))>>>0)/4294967295};
 const noise=(x,y,z)=>{const i=Math.floor(x),j=Math.floor(y),k=Math.floor(z),f=x-i,g=y-j,h=z-k,u=f*f*(3-2*f),v=g*g*(3-2*g),w=h*h*(3-2*h),L=(a,b,t)=>a+(b-a)*t;
  return L(L(L(hash(i,j,k),hash(i+1,j,k),u),L(hash(i,j+1,k),hash(i+1,j+1,k),u),v),L(L(hash(i,j,k+1),hash(i+1,j,k+1),u),L(hash(i,j+1,k+1),hash(i+1,j+1,k+1),u),v),w)};
 const fbm=(x,y,z,n)=>{let s=0,a=.5,t=0;for(let i=0;i<n;i++){s+=a*noise(x,y,z);t+=a;a*=.58;x=x*2.03+11.3;y=y*2.03+5.7;z=z*2.03+2.9}return s/t};
 const step=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
 // two swirls of unlike size, set aslant so they never read as a pair: angle from top, angle round, size, turn
 const storms=[[.40,2.35,.13,3],[.60,.35,.065,2.6]].map(([t,p,s,k])=>{const c=[Math.sin(t)*Math.cos(p),Math.cos(t),Math.sin(t)*Math.sin(p)],e=v3.n(v3.x([0,0,1],c)),f=v3.x(c,e);return{c,e,f,s,k}});
 const cloud=(d,oct)=>{let [x,y,z]=d,arm=0,near=0;
  for(const S of storms){const c=S.c,dx=x-c[0],dy=y-c[1],dz=z-c[2],q=(dx*dx+dy*dy+dz*dz)/(S.s*S.s);if(q>7)continue;
   const g=Math.exp(-q*.6),an=S.k*Math.exp(-q*.5),co=Math.cos(an),si=Math.sin(an),dot=x*c[0]+y*c[1]+z*c[2];
   const X=x*co+(c[1]*z-c[2]*y)*si+c[0]*dot*(1-co),Y=y*co+(c[2]*x-c[0]*z)*si+c[1]*dot*(1-co),Z=z*co+(c[0]*y-c[1]*x)*si+c[2]*dot*(1-co);x=X;y=Y;z=Z;
   const a=Math.atan2(x*S.f[0]+y*S.f[1]+z*S.f[2],x*S.e[0]+y*S.e[1]+z*S.e[2]);
   arm+=g*(.16*Math.cos(2*a)+.12)-.3*Math.exp(-q*30);near=Math.max(near,g)}
  const wx=fbm(x*3+7,y*3,z*3,3)-.5,wy=fbm(x*3,y*3+9,z*3,3)-.5,wz=fbm(x*3,y*3,z*3+4,3)-.5;
  const n=fbm(x*5.5+wx*2.4,y*8+wy*2.4,z*9+wz*2.4,oct),fine=fbm(x*24+wx*8,y*24,z*31+wz*8,4),
   // weather comes in bands and clear stretches
   band=.07*Math.sin((z+.35*x+wx*.9)*11);
  return Math.max(0,Math.min(1,step(.50,.74,n+band+arm*(1-.3*near)+(fine-.5)*.42)))};
 const dir=(t,p)=>[Math.sin(t)*Math.cos(p),Math.cos(t),Math.sin(t)*Math.sin(p)];
 return{about:'the top of a great globe seen from space: deep blue sea, white clouds, a thin blue glow along its rim',size:[20,TOP,20],origin:'feet',states:{},colours:[],
 make(){
  const N=1024,c=mk(N,N),x=c.getContext('2d'),im=x.createImageData(N,N),D=im.data;
  for(let j=0;j<N;j++)for(let i=0;i<N;i++){const a=i/(N-1)*2-1,b=j/(N-1)*2-1,rr=Math.min(1.03,Math.hypot(a,b)),d=dir(rr*TM,Math.atan2(b,a)),k=(j*N+i)*4;
   const cl_=cloud(d,6),deep=step(.35,.68,fbm(d[0]*5+3,d[1]*5,d[2]*5,4)),sea=[6+8*deep,28+30*deep,76+52*deep],w=Math.pow(cl_,.9)*.96,shade=218+40*(fbm(d[0]*40,d[1]*40,d[2]*40,3)-.5),
    col=[sea[0]+(shade-sea[0])*w,sea[1]+(shade+3-sea[1])*w,sea[2]+(shade+8-sea[2])*w],
    // the air thickens to blue, then to pale light, at the edge
    air=step(.76,.985,rr)*.8,lit=step(.95,1,rr),far=[60+100*lit,140+75*lit,235+20*lit];
   for(let m=0;m<3;m++)D[k+m]=col[m]+(far[m]-col[m])*air;D[k+3]=255}
  x.putImageData(im,0,0);const tex=upl(c,{mip:true});
  const g=new Geo(),h=d=>.09*cloud(d,4);
  g.grid(300,90,(u,v)=>{const p=u*2*Math.PI,t=(1-v)*TM,d=dir(t,p),e1=[Math.cos(t)*Math.cos(p),-Math.sin(t),Math.cos(t)*Math.sin(p)],e2=[-Math.sin(p),0,Math.cos(p)],ep=.012,
    fade=step(0,.04,v),h0=h(d)*fade,g1=(h(v3.n(v3.a(d,v3.k(e1,ep))))*fade-h0)/(ep*R),g2=(h(v3.n(v3.a(d,v3.k(e2,ep))))*fade-h0)/(ep*R),
    n=v3.n(v3.s(d,v3.a(v3.k(e1,g1),v3.k(e2,g2)))),r=R+h0,q=.5*t/TM;
   return[[d[0]*r,d[1]*r+CY,d[2]*r],n,[18,0,.5+q*Math.cos(p),.5+q*Math.sin(p)]]});
  const under=new Geo();under.grid(150,2,(u,v)=>{const p=u*2*Math.PI;return[[Math.cos(p)*HALF*v,0,Math.sin(p)*HALF*v],[0,-1,0],[13,.2,u,v]]});
  const glow=mixed('earth curve glow',16,512,(y)=>{const G=y.createLinearGradient(0,0,0,512);
   [[0,'rgba(20,70,200,0)'],[.3,'rgba(30,100,230,0.16)'],[.55,'rgba(50,135,255,0.48)'],[.68,'rgba(100,180,255,0.9)'],[.76,'rgba(200,232,255,1)'],[.83,'rgba(110,185,255,0.95)'],[1,'rgba(70,150,240,0.7)']].forEach(s=>G.addColorStop(...s));y.fillStyle=G;y.fillRect(0,0,16,512)});
  // one short piece of the glowing rim, on a circle of radius 1
  const seg=new Geo(),SP=2*Math.PI/144;
  seg.grid(2,1,(u,v)=>{const a=u*SP,r=.988+v*.064;return[[Math.cos(a)*r,Math.sin(a)*r,0],[0,0,1],[19,0,.5,1-v]]});
  return[{mesh:g.done(),M:M4.I(),col:COL.white,tex},{mesh:under.done(),M:M4.I(),col:[.012,.035,.13]},{name:'glow',mesh:seg.done(),M:M4.I(),col:COL.white,tex:glow.t}]},
 objs(M,o,p){
  const li=o.li??1,al=o.a??1,L=p.filter(q=>q.name!='glow').map((q,i)=>{const {mesh,M:m,name,...rest}=q;return{...rest,m:mesh,M:M4.mul(M,m),seed:(o.seed||0)+i*.01,li,a:al}});
  const G=p.find(q=>q.name=='glow'),SP=2*Math.PI/144,glow=(m,f)=>L.push({m:G.mesh,M:m,col:G.col,tex:G.tex,soft:1,li:li*1.5,a:al*f});
  // the rim round the edge of the cap: what is seen from above
  for(let k=0;k<144;k++)glow(M4.c(M,M4.T(0,.02,0),M4.RX(-Math.PI/2),M4.S(HALF),M4.RZ(k*SP)),1);
  // the rim along the horizon: what is seen from low down
  let E=[0,CY+9,40];
  if(o.eye){const s2=M[0]*M[0]+M[1]*M[1]+M[2]*M[2]||1,d=v3.s(o.eye,[M[12],M[13],M[14]]);E=[0,4,8].map(k=>(M[k]*d[0]+M[k+1]*d[1]+M[k+2]*d[2])/s2)}
  const V=v3.s(E,[0,CY,0]),D=Math.max(R*1.05,Math.hypot(...V)),n=v3.n(V),r=v3.n(v3.x(Math.abs(n[1])>.995?[0,0,-1]:[0,1,0],n)),u=v3.x(n,r),
   pos=v3.a([0,CY,0],v3.k(n,R*R/D)),rad=R*Math.sqrt(1-R*R/(D*D));
  for(let k=0;k<144;k++){const a=(k+.5)*SP,y=pos[1]+rad*(Math.cos(a)*r[1]+Math.sin(a)*u[1]),f=Math.max(0,Math.min(1,(y+.1)/1.1));
   if(f>0)glow(M4.c(M,[...r,0,...u,0,...n,0,...pos,1],M4.S(rad),M4.RZ(k*SP)),f)}
  return L}
}})());
