THING("cherry stone",(()=>{
 const rot=(p,a,c)=>{const s=Math.sin(a),k=Math.cos(a),q=[...p],i=(c+1)%3,j=(c+2)%3;q[i]=p[i]*k-p[j]*s;q[j]=p[i]*s+p[j]*k;return q};
 const G=(v,w)=>Math.exp(-(v/w)*(v/w));
 const sm=x=>{const t=Math.max(0,Math.min(1,(x+.35)/.9));return t*t*(3-2*t)};
 // uneven grain of the shell (value noise, so that no pattern repeats)
 const hs=(i,j,k)=>{const v=Math.sin(i*127.1+j*311.7+k*74.7)*43758.5453;return v-Math.floor(v)};
 const noise=(x,y,z)=>{const i=Math.floor(x),j=Math.floor(y),k=Math.floor(z),f=t=>t*t*(3-2*t),a=f(x-i),b=f(y-j),c=f(z-k),L=(p,q,t)=>p+(q-p)*t,H=(d,e,g)=>hs(i+d,j+e,k+g);
  return L(L(L(H(0,0,0),H(1,0,0),a),L(H(0,1,0),H(1,1,0),a),b),L(L(H(0,0,1),H(1,0,1),a),L(H(0,1,1),H(1,1,1),a),b),c)*2-1};
 const width=y=>.35+.65*Math.sqrt(Math.max(0,1-y*y));
 // local: long axis y (point at +y), seam in the x-y plane, the strong ridge on +x
 const S=n=>{const [x,y,z]=n,side=sm(x),d=Math.abs(z)/width(y),ends=1-Math.pow(Math.abs(y),14);
  const taper=1-.11*Math.pow(Math.max(0,y),3);
  let p=[x*.056*taper,y*.0595+.0085*Math.pow(Math.max(0,y),12),z*.048*taper];
  // a narrow sharp seam, a furrow on each side, then a low rib
  let h=(.0010+.0026*side)*Math.exp(-Math.pow(d/.045,1.5))-(.0003+.0009*side)*G(d-.11,.04)+(.0004+.0012*side)*G(d-.22,.055);
  h*=ends;
  const e=Math.acos(Math.max(-1,Math.min(1,-y)));h+=-.0042*G(e,.17)+.0015*G(e-.27,.09);
  const free=1-G(d,.26);
  h+=(.00065*noise(x*4+3,y*3,z*4)+.00035*noise(x*9,y*8+5,z*9)-.0007*Math.pow(Math.max(0,noise(x*13+7,y*13,z*13)),2)*2)*free;
  return v3.a(p,v3.k(n,h))};
 // lying on the paper: the ridge turned up and to the front, the point raised, to the right
 const s=Math.sin(38*RAD),c=Math.cos(38*RAD);
 const R0=p=>{let q=[p[1],p[0]*s+p[2]*c,p[0]*c-p[2]*s];q=rot(q,13*RAD,2);return rot(q,18*RAD,1)};
 const dir=(a,b)=>[Math.cos(b)*Math.cos(a),Math.sin(b),Math.cos(b)*Math.sin(a)];
 let low=0;for(let i=0;i<=120;i++)for(let j=0;j<=80;j++)low=Math.min(low,R0(S(dir(i/120*2*Math.PI,(j/80-.5)*Math.PI)))[1]);
 const R=p=>{const q=R0(p);q[1]-=low;return q};
 const frame=n=>{const t=v3.n(v3.x(Math.abs(n[1])>.9?[1,0,0]:[0,1,0],n));return[t,v3.x(n,t)]};
 const nor=n=>{const [t,u]=frame(n),e=.005,f=(d,k)=>S(v3.n(v3.a(n,v3.k(d,k))));return v3.n(v3.x(v3.s(f(t,e),f(t,-e)),v3.s(f(u,e),f(u,-e))))};
 const turnN=m=>v3.s(R(m),R([0,0,0]));
 const at=(n,h)=>R(v3.a(S(n),v3.k(nor(n),h)));
 const shell=(name,mt,col)=>{const g=new Geo();g.grid(256,192,(u,v)=>{const n=dir(u*2*Math.PI,(v-.5)*Math.PI);return[R(S(n)),turnN(nor(n)),[MAT[mt],.2,u*.4,v*.3]]});return part(g.done(),{name,mat:mt,col})};
 // the dark lines in the furrows
 const furrows=(name,mt,col)=>{const L=[];for(const side of [1,-1]){const pts=[];for(let i=0;i<=60;i++){const b=-1.35+2.7*i/60,y=Math.sin(b),z=side*.11*width(y),x=Math.sqrt(Math.max(0,1-y*y-z*z));pts.push(at(v3.n([x,y,z]),-.0001))}
   L.push(P.tube(pts,.0005,{name,mat:mt,col,straight:true,sides:8}))}return L};
 // a torn shred of flesh lying over the ridge
 const shred=()=>{const n0=v3.n([.85,.12,.22]),[t,u]=frame(n0),col=[.23,.006,.014];
  const P0=(a,r)=>{const k=1+.28*Math.sin(3*a+1)+.17*Math.sin(7*a)+.1*Math.sin(13*a+2),n=v3.n(v3.a(n0,v3.a(v3.k(t,Math.cos(a)*r*k*.30),v3.k(u,Math.sin(a)*r*k*.47))));
   return at(n,-.0005+(1-r*r*r)*(.0034+.0012*Math.sin(9*a*r+4*r)*r+.0007*Math.sin(23*r+5*a)*r))};
  const g=new Geo();g.grid(96,20,(a0,v)=>{const a=a0*2*Math.PI,r=Math.max(.02,v),e=.02;let m=v3.n(v3.x(v3.s(P0(a,r+e),P0(a,r-e)),v3.s(P0(a+e,r),P0(a-e,r))));const out=v3.s(P0(a,r),R([0,0,0]));if(m[0]*out[0]+m[1]*out[1]+m[2]*out[2]<0)m=v3.k(m,-1);return[P0(a,v),m,[MAT.gloss,.2,a0,v]]});
  const tail=[[.86,.12,.2],[.78,.33,.42],[.64,.42,.62]].map((n,i)=>at(v3.n(n),.0012+i*i*.0012));
  return[part(g.done(),{name:'shred',mat:'gloss',col}),P.tube(tail,.0014,{name:'shred',mat:'gloss',col})]};
 return{about:'a bare cherry stone, round with a small point, pale brown hard wood with a narrow raised seam; wet: shining, a torn shred of red flesh on the ridge',
  size:[.13,.11,.11],origin:'feet',states:{wet:[false,true]},colours:[],
  pose:st=>st&&st.wet?{dry:null}:{wet:null,shred:null},
  make(){return[shell('dry','clay',[.57,.39,.21]),furrows('dry','clay',[.25,.13,.055]),
   shell('wet','gloss',[.43,.24,.10]),furrows('wet','gloss',[.18,.08,.032]),shred()]}}})());
