THING("opened cherry",(()=>{
 const A=.080,B=.073,C=.074,CY=B,HY=-.004,HW=.036,HH=.043,HD=.034,ZCUT=.036,ZBITE=.031;
 const SKIN=[.17,.003,.012],FLESH=[.33,.006,.022],HALO=[.52,.045,.055],PIT=[.12,.002,.009],VEIN=[.60,.11,.10],STALK=[.17,.24,.045],NIB=[.23,.15,.055],STONE=[.66,.47,.27];
 const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
 // a point of the skin in the direction d, from the middle of the fruit
 const S=d=>{const[x,y,z]=d;let r=1/Math.hypot(x/A,y/B,z/C);const top=Math.acos(Math.max(-1,Math.min(1,y)));
  r*=1+.13*Math.max(0,y)*(1-y*y);r*=1-.21*Math.exp(-((top/.36)**2));r*=1-.018*Math.exp(-((x/.09)**2))*(z>0?1:.35);return[x*r,y*r,z*r]};
 const dir=(th,ph)=>[Math.sin(th)*Math.cos(ph),Math.sin(th)*Math.sin(ph),Math.cos(th)];
 const skinN=d=>{const e=v3.n(v3.x(Math.abs(d[1])>.9?[1,0,0]:[0,1,0],d)),f=v3.x(d,e),h=.004,q=(a,s)=>S(v3.n(v3.a(d,v3.k(a,s))));
  const n=v3.n(v3.x(v3.s(q(e,h),q(e,-h)),v3.s(q(f,h),q(f,-h))));return dot(n,d)<0?v3.k(n,-1):n};
 const up=p=>[p[0],p[1]+CY,p[2]];
 const make1=(name,col,m,nu,nv,f)=>{const g=new Geo();g.grid(nu,nv,(u,v)=>{const[p,n]=f(u,v);return[up(p),n,[MAT[m],.2,u*.5,v*.25]]});return part(g.done(),{name,col,mat:m})};
 const skin=(name,rim)=>make1(name,SKIN,'gloss',160,90,(u,v)=>{const ph=u*2*Math.PI,t0=rim?rim(ph):0,d=dir(Math.PI+(t0-Math.PI)*v,ph);return[S(d),skinN(d)]});
 // the outline of the hollow: the shape of a cherry stone
 const lip=(ph,z,k=1)=>{const s=Math.sin(ph);return[HW*k*Math.cos(ph),HY+HH*k*s*(1+.09*Math.max(0,s)**6),z]};
 const surfN=(f,u,v,want)=>{const h=.002,vv=Math.max(h,Math.min(1-h,v)),n=v3.n(v3.x(v3.s(f(u+h,vv),f(u-h,vv)),v3.s(f(u,vv+h),f(u,vv-h))));return dot(n,want)<0?v3.k(n,-1):n};
 const opened=(pre,rim,zl,bite)=>{
  const Q=ph=>S(dir(rim(ph),ph));
  const face=(u,t)=>{const ph=u*2*Math.PI,a=Q(ph),b=lip(ph,zl),p=[0,1,2].map(k=>a[k]+(b[k]-a[k])*t);
   p[2]+=.0045*Math.sin(Math.PI*t)+(bite?.0022:.0007)*Math.sin(Math.PI*t)*(Math.sin(11*ph+9*t)+.6*Math.sin(23*ph-14*t));return p};
  const band=(n,col,t0,t1)=>make1(pre+n,col,'gloss',160,14,(u,v)=>{const t=t0+(t1-t0)*v;return[face(u,t),surfN(face,u,t,[0,0,1])]});
  const bowl=(u,v)=>{const a=v*Math.PI/2*.985,p=lip(u*2*Math.PI,zl-HD*Math.sin(a),Math.cos(a));return p};
  const L=[skin(pre+'skin',rim),band('flesh',FLESH,0,.68),band('halo',HALO,.68,1),
   make1(pre+'pit',PIT,'gloss',96,28,(u,v)=>{const p=bowl(u,v);return[p,surfN(bowl,u,v,v3.s([0,HY,zl+.01],p))]}),
   make1(pre+'floor',PIT,'gloss',96,2,(u,v)=>{const a=Math.PI/2*.985,p=lip(u*2*Math.PI,zl-HD*Math.sin(a),Math.cos(a)*(1-v));return[p,[0,0,1]]})];
  const ring=(f,n)=>Array.from({length:n},(_,i)=>up(f(i/n*2*Math.PI)));
  L.push(P.tube(ring(Q,160),.0019,{name:pre+'edge',col:SKIN,mat:'gloss',straight:true,closed:true,sides:10}));
  L.push(P.tube(ring(ph=>lip(ph,zl),96),.0017,{name:pre+'lip',col:HALO,mat:'gloss',straight:true,closed:true,sides:10}));
  for(let i=0;i<17;i++){const u=(i+.35*Math.sin(i*7.3))/17,t1=.55+.16*Math.sin(i*3.1),pts=[];
   for(let j=0;j<=8;j++){const t=.97-(.97-(1-t1))*j/8,w=u+.008*Math.sin(j*1.1+i),p=face(w,t);p[2]+=.0001;pts.push(up(p))}
   L.push(P.tube(pts,.00065,{name:pre+'vein'+i,col:VEIN,mat:'gloss',straight:true,sides:6}))}
  return L};
 const stone=()=>{const R=d=>{const[x,y,z]=d;let r=1/Math.hypot(x/.0325,y/.0395,z/.029);r*=1+.11*Math.max(0,y)**8+.07*Math.exp(-((x/.11)**2))-.018*Math.abs(Math.sin(9*x+4*y))*Math.abs(Math.sin(8*y-5*z));return[x*r,y*r+HY,z*r+ZCUT-.005]};
  const f=(u,v)=>{const a=u*2*Math.PI,b=(Math.max(.001,Math.min(.999,v))-.5)*Math.PI;return R([Math.cos(b)*Math.cos(a),Math.sin(b),Math.cos(b)*Math.sin(a)])};
  return make1('stone',STONE,'clay',96,64,(u,v)=>{const p=f(u,v);return[p,surfN(f,u,Math.max(.004,Math.min(.996,v)),v3.s(p,[0,HY,ZCUT-.005]))]})};
 return{
  about:'a ripe dark red cherry on a green stalk, about 0.16 wide, 0.23 to the stalk tip at [0.028,0.23,0]. state.bite:1 = a bite snapped out of the front; state.cut:1 = cleanly cut open to the front; both show an empty stone hollow centred at [0,0.069,0.035]. state.stone: 0 none, 1 the pale stone seated in the hollow; between 0 and 1 it is on its way in from the front (only when open). To hang, dip or rock it, move it about the stalk tip.',
  size:[.16,.23,.15],origin:'feet',states:{bite:'0 or 1',cut:'0 or 1',stone:'0 to 1'},colours:[],
  make(){
   const cutRim=ph=>1.11+.012*Math.sin(3*ph+1);
   const biteRim=ph=>1.0+.24*Math.abs(Math.sin(4*ph+.35))**.8+.08*Math.sin(ph+2.2);
   const top=S([0,1,0])[1]+CY;
   return[skin('whole',null),...opened('c_',cutRim,ZCUT,false),...opened('b_',biteRim,ZBITE,true),stone(),
    P.tube([[0,top-.003,0],[-.001,.165,0],[.007,.196,.001],[.027,.227,.002]],.0033,{name:'stalk',col:STALK,sides:14}),
    P.ball(.0062,{name:'foot',col:STALK,squash:.55,at:[0,top+.0005,0]}),
    P.ball(.0062,{name:'nib',col:NIB,squash:.7,at:[.027,.227,.002],turn:[0,0,-35]})]},
  pose(s){const bite=(s.bite||0)>.5,cut=!bite&&(s.cut||0)>.5,k=Math.max(0,Math.min(1,s.stone||0)),o={};
   if(bite||cut)o.whole=null;
   for(const[pre,on]of[['c_',cut],['b_',bite]])if(!on){for(const n of['skin','flesh','halo','pit','floor','edge','lip'])o[pre+n]=null;for(let i=0;i<17;i++)o[pre+'vein'+i]=null}
   if(!k||!(bite||cut))o.stone=null;else if(k<1)o.stone=M4.T(0,(1-k)*.035,(1-k)*.2);
   return o}
 }})());
