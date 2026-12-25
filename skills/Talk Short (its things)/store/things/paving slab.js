THING("paving slab",(()=>{
const H=.12,N=480,CACHE={};
const hash=(x,y,z)=>{const s=Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453;return s-Math.floor(s)};
const noise=(x,y,z)=>{const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z),f=t=>t*t*(3-2*t),u=f(x-X),v=f(y-Y),w=f(z-Z),l=(a,b,t)=>a+(b-a)*t,h=(i,j,k)=>hash(X+i,Y+j,Z+k);
 return l(l(l(h(0,0,0),h(1,0,0),u),l(h(0,1,0),h(1,1,0),u),v),l(l(h(0,0,1),h(1,0,1),u),l(h(0,1,1),h(1,1,1),u),v),w)*2-1};
const rnd=s=>()=>{s=(s*16807)%2147483647;return s/2147483647};
// outlines, [x,z] in metres, each a broken and uneven stone
const SHAPES={
 plain:[[-.45,-.33],[-.1,-.352],[.43,-.34],[.452,-.05],[.43,.31],[.36,.35],[-.05,.338],[-.43,.35],[-.448,.12]],
 round:Array.from({length:28},(_,i)=>{const a=i/28*6.2832,r=.41*(1+.035*noise(i*.6,3,1));return[Math.cos(a)*r,Math.sin(a)*r]}),
 long:[[-.66,-.16],[-.2,-.185],[.3,-.17],[.65,-.18],[.672,.02],[.63,.17],[.1,.18],[-.4,.165],[-.65,.175],[-.675,0]],
 small:[[-.18,-.18],[.175,-.19],[.19,.17],[.02,.188],[-.188,.178]],
 large:[[-.68,-.5],[-.1,-.56],[.55,-.53],[.7,-.3],[.66,.46],[.2,.55],[-.6,.52],[-.71,.1]],
 hex:[[-.45,.01],[-.23,-.38],[.22,-.395],[.45,-.005],[.225,.388],[-.22,.392]],
 broad:[[-.68,-.43],[-.15,-.465],[.64,-.445],[.685,-.1],[.665,.42],[.15,.462],[-.62,.45],[-.69,.15]]};
const F={E:[.6,[[.6,1],[0,1],[0,0],[.6,0]],[[0,.5],[.48,.5]]],N:[.66,[[0,0],[0,1],[.66,0],[.66,1]]],
 G:[.68,[[.66,.83],[.48,1],[.18,1],[0,.78],[0,.22],[.18,0],[.5,0],[.68,.18],[.68,.45],[.38,.45]]],I:[0,[[0,0],[0,1]]],
 R:[.64,[[0,0],[0,1],[.45,1],[.62,.86],[.62,.64],[.45,.5],[0,.5]],[[.3,.5],[.64,0]]],
 S:[.62,[[.6,.86],[.45,1],[.16,1],[0,.84],[0,.66],[.15,.54],[.47,.46],[.62,.33],[.62,.16],[.46,0],[.15,0],[0,.14]]],
 C:[.66,[[.66,.82],[.48,1],[.18,1],[0,.78],[0,.22],[.18,0],[.48,0],[.66,.18]]],
 P:[.62,[[0,0],[0,1],[.45,1],[.62,.86],[.62,.62],[.45,.48],[0,.48]]],Y:[.68,[[0,1],[.34,.5],[.68,1]],[[.34,.5],[.34,0]]]};
function letters(word,wide){const L=[...word].filter(c=>F[c]),gap=.36,tot=L.reduce((s,c)=>s+F[c][0],0)+gap*(L.length-1),sx=Math.min(wide*.82/tot,.15),h=Math.min(sx*2,.27),w=Math.min(h*.1,sx*.17),seg=[];
 let x=-tot*sx/2;for(const c of L){for(const line of F[c].slice(1))for(let i=1;i<line.length;i++){const q=p=>[x+p[0]*sx,h/2-p[1]*h];seg.push([...q(line[i-1]),...q(line[i])])}x+=(F[c][0]+gap)*sx}
 return{seg,w,box:[tot*sx/2+w*2,h/2+w*2]}}
function build(shape,word){const seed=Object.keys(SHAPES).indexOf(shape)*7+3,R=rnd(seed*131+11),P=SHAPES[shape];
 // walk the outline evenly, round its corners, then break it
 const len=P.map((p,i)=>Math.hypot(P[(i+1)%P.length][0]-p[0],P[(i+1)%P.length][1]-p[1])),all=len.reduce((a,b)=>a+b);
 let Q=[],j=0,acc=0;for(let i=0;i<N;i++){const s=i/N*all;while(s>acc+len[j]){acc+=len[j];j++}const t=(s-acc)/len[j],a=P[j],b=P[(j+1)%P.length];Q.push([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t])}
 const k=Math.round(.028/(all/N));for(let pass=0;pass<2;pass++)Q=Q.map((_,i)=>{let x=0,z=0;for(let d=-k;d<=k;d++){const q=Q[(i+d+N)%N];x+=q[0];z+=q[1]}return[x/(2*k+1),z/(2*k+1)]});
 const nrm=A=>A.map((p,i)=>{const a=A[(i+N-3)%N],b=A[(i+3)%N];let x=b[1]-a[1],z=a[0]-b[0];const l=Math.hypot(x,z)||1;if(x*p[0]+z*p[1]<0){x=-x;z=-z}return[x/l,z/l]});
 const n0=nrm(Q),chips=Array.from({length:6},()=>{const i=Math.floor(R()*N);return{x:Q[i][0],z:Q[i][1],s:.025+R()*.045,d:.5+R()*.7}});
 const chip=(x,z)=>chips.reduce((s,c)=>{const d=((x-c.x)**2+(z-c.z)**2)/(c.s*c.s);return d<6?s+c.d*Math.exp(-d):s},0);
 const O=Q.map((p,i)=>{const e=.009*noise(p[0]*14+seed,p[1]*14,1)+.004*noise(p[0]*45,p[1]*45,seed)-.022*chip(p[0],p[1]);return[p[0]+n0[i][0]*e,p[1]+n0[i][1]*e]});
 const Nn=nrm(O),rad=O.map(p=>.018+.008*noise(p[0]*9,p[1]*9,seed+4)),In=O.map((p,i)=>[p[0]-n0[i][0]*rad[i],p[1]-n0[i][1]*rad[i]]);
 const T=word?letters(word,Math.max(...P.map(p=>p[0]))*2):null;
 const dist=(x,z)=>{if(!T||Math.abs(x)>T.box[0]||Math.abs(z)>T.box[1])return 1;let m=1;for(const [ax,az,bx,bz] of T.seg){const dx=bx-ax,dz=bz-az,t=cl(((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz),0,1),d=Math.hypot(x-ax-dx*t,z-az-dz*t);if(d<m)m=d}return m};
 const top=(x,z)=>{let y=H+.0055*noise(x*5+seed,z*5,2)+.0022*noise(x*19,z*19,seed)+.0008*noise(x*70,z*70,5);
  const pit=noise(x*38+9,z*38,seed+2);if(pit>.42)y-=(pit-.42)*.011;
  y-=.015*chip(x,z);
  if(T){const t=cl((T.w*1.3-dist(x,z))/(T.w*.55),0,1);y-=.017*t*t*(3-2*t)}return y};
 const tn=(x,z)=>{const e=.0025;return v3.n([-(top(x+e,z)-top(x-e,z))/(2*e),1,-(top(x,z+e)-top(x,z-e))/(2*e)])};
 const out=[],stone=[.53,.50,.44],add=(g,col,tint)=>out.push({m:g.done(),col,tint}),at=u=>Math.round(u*N)%N,M=MAT.clay;
 // the top, in bands
 const rings=word?200:120,band=50;
 for(let a=0;a<rings;a+=band){const g=new Geo(),n=Math.min(band,rings-a);g.grid(N,n,(u,v)=>{const i=at(u),t=Math.max((a+v*n)/rings,.0015),x=In[i][0]*t,z=In[i][1]*t;return[[x,top(x,z),z],tn(x,z),[M,.2,x,z]]});add(g,stone,1)}
 // worn edge, split sides, underside
 const rows=[];
 for(let s=0;s<=8;s++){const a=s/8*Math.PI/2;rows.push(O.map((p,i)=>{const r=rad[i],x=p[0]-n0[i][0]*r*(1-Math.sin(a)),z=p[1]-n0[i][1]*r*(1-Math.sin(a));return[x,top(In[i][0],In[i][1])-r*(1-Math.cos(a)),z]}))}
 const upper=rows[8];
 for(let s=1;s<=22;s++){const f=s/22;rows.push(O.map((p,i)=>{const y=upper[i][1]*(1-f)+.014*f,w=Math.sin(Math.PI*f),
   e=w*(.011*noise(p[0]*16,y*45,p[1]*16+seed)+.005*noise(p[0]*55,y*90,p[1]*55)+(noise(p[0]*4,seed,p[1]*4)*.012+y-.06>0?.004:-.006));
   return[p[0]+Nn[i][0]*e,y,p[1]+Nn[i][1]*e]}))}
 for(let s=1;s<=4;s++){const a=s/4*Math.PI/2;rows.push(O.map((p,i)=>[p[0]-n0[i][0]*.014*(1-Math.cos(a)),.014*(1-Math.sin(a)),p[1]-n0[i][1]*.014*(1-Math.cos(a))]))}
 for(const t of [.6,.001])rows.push(O.map((p,i)=>[(p[0]-n0[i][0]*.014)*t,0,(p[1]-n0[i][1]*.014)*t]));
 {const g=new Geo(),K=rows.length-1;g.grid(N,K,(u,v)=>{const i=at(u),s=Math.round(v*K),p=rows[s][i],du=v3.s(rows[s][(i+2)%N],rows[s][(i+N-2)%N]),dv=v3.s(rows[Math.min(K,s+1)][i],rows[Math.max(0,s-1)][i]);
   let n=v3.n(v3.x(du,dv));const ref=s<5?[n0[i][0]*.5,1,n0[i][1]*.5]:s>K-4?[0,-1,0]:[n0[i][0],0,n0[i][1]];if(n[0]*ref[0]+n[1]*ref[1]+n[2]*ref[2]<0)n=v3.k(n,-1);
   if(s>=K-1)n=[0,-1,0];return[p,n,[M,.2,i/N*all,p[1]]]});add(g,stone,1)}
 // grain of the stone: dark and light flecks
 const lo=[Math.min(...P.map(p=>p[0])),Math.min(...P.map(p=>p[1]))],hi=[Math.max(...P.map(p=>p[0])),Math.max(...P.map(p=>p[1]))],area=(hi[0]-lo[0])*(hi[1]-lo[1]);
 for(const [col,num] of [[[.30,.28,.25],170],[[.66,.63,.56],110],[[.42,.37,.29],90]]){const g=new Geo();let done=0;const want=Math.round(num*area);
  for(let tries=0;done<want&&tries<want*4;tries++){const i=Math.floor(R()*N),t=Math.sqrt(R())*.96,x=In[i][0]*t,z=In[i][1]*t,r=.0018+R()**3*.006,a0=R()*6;if(dist(x,z)<(T?T.w*2:0))continue;done++;
   g.grid(7,1,(u,v)=>{const a=u*6.2832+a0,q=v*r*(1+.4*Math.sin(a*3+a0)),px=x+Math.cos(a)*q,pz=z+Math.sin(a)*q*.7;return[[px,top(px,pz)+.0009,pz],tn(px,pz),[M,.2,px,pz]]})}
  add(g,col)}
 // blue lying in the pressed letters
 if(T){const g=new Geo(),w=T.w;for(const [ax,az,bx,bz] of T.seg){const L=Math.hypot(bx-ax,bz-az),dx=(bx-ax)/L,dz=(bz-az)/L,nu=Math.ceil((L+2*w)/.003);
   g.grid(nu,8,(u,v)=>{const s=-w+u*(L+2*w),over=s<0?-s:s>L?s-L:0,hw=Math.sqrt(Math.max(0,w*w-over*over)),c=(v*2-1)*hw,x=ax+dx*s-dz*c,z=az+dz*s+dx*c;return[[x,top(x,z)+.0018,z],tn(x,z),[M,.2,x,z]]})}
  add(g,COL.blue)}
 return out}
return{about:'a thick flagstone of pale worn stone, 0.12 m thick, lying flat, its underside at y = 0; tilt it towards the camera with M. state.shape: plain (0.9 x 0.7), round, long (narrow), small (square), large, hex (six corners), broad (1.37 x 0.92). state.word: ENGINEERING, SCIENCE or PEGGY, pressed deep and blue into the top (leave out for a blank stone; PEGGY is meant for broad)',
 size:[.9,.12,.7],origin:'feet',states:{shape:Object.keys(SHAPES),word:['','ENGINEERING','SCIENCE','PEGGY']},colours:[],
 make(){return []},
 objs(M,o){const word=String(o.state.word||'').toUpperCase(),shape=SHAPES[o.state.shape]?o.state.shape:word=='PEGGY'?'broad':'plain',key=shape+'|'+word,L=CACHE[key]||(CACHE[key]=build(shape,word));
  return L.map((q,i)=>({m:q.m,M,col:q.tint&&o.colour?colour(o.colour):q.col,seed:o.seed+i*.01,li:o.li??1,a:o.a??1})).map(q=>({...q,li:1,a:1}))}}
})());
