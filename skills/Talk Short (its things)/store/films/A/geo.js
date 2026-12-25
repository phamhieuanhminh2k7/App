// Things in space, built once from points. aux = material, edge, u, v
class Geo{constructor(){this.p=[];this.n=[];this.a=[];this.i=[]}
 get c(){return this.p.length/3}
 v(p,n,a){this.p.push(...p);this.n.push(...n);this.a.push(...a);return this.p.length/3-1}
 grid(nu,nv,f){const b=this.c;for(let v=0;v<=nv;v++)for(let u=0;u<=nu;u++){const q=f(u/nu,v/nv);this.v(q[0],q[1],q[2])}for(let v=0;v<nv;v++)for(let u=0;u<nu;u++){const k=b+v*(nu+1)+u;this.i.push(k,k+1,k+nu+1,k+1,k+nu+2,k+nu+1)}return this}
 done(){const va=gl.createVertexArray();gl.bindVertexArray(va);[[this.p,3],[this.n,3],[this.a,4]].forEach(([d,s],k)=>{const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(d),gl.STATIC_DRAW);gl.enableVertexAttribArray(k);gl.vertexAttribPointer(k,s,gl.FLOAT,false,0,0)});const e=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,e);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint32Array(this.i),gl.STATIC_DRAW);gl.bindVertexArray(null);return{va,n:this.i.length}}}
// a polyline with rounded corners -> many points
function bend(P,rad,step=.012){const out=[P[0]];for(let i=1;i<P.length-1;i++){const a=P[i-1],b=P[i],c=P[i+1],r=Array.isArray(rad)?rad[i-1]:rad;const u=v3.n(v3.s(a,b)),w=v3.n(v3.s(c,b));const A=v3.a(b,v3.k(u,r)),C=v3.a(b,v3.k(w,r));for(let k=0;k<=10;k++){const s=k/10;out.push([0,1,2].map(j=>(1-s)**2*A[j]+2*(1-s)*s*b[j]+s*s*C[j]))}}out.push(P[P.length-1]);return resample(out,step)}
function resample(P,step){const L=[0];for(let i=1;i<P.length;i++)L.push(L[i-1]+Math.hypot(...v3.s(P[i],P[i-1])));const T=L[L.length-1],n=Math.max(2,Math.round(T/step)),o=[];let k=0;for(let i=0;i<=n;i++){const s=T*i/n;while(k<L.length-2&&L[k+1]<s)k++;o.push(v3.m(P[k],P[k+1],cl((s-L[k])/((L[k+1]-L[k])||1))))}o.len=T;return o}
// a tube along points; r number or fn(u). par: how aux.z runs
function tube(g,P,r,mat,seg=12,o={}){const n=P.length,b=g.c;let nr=null;const u0=o.u0||0,u1=o.u1??1;const R=u=>typeof r=='function'?r(u):r;
 for(let i=0;i<n;i++){const t=v3.n(v3.s(P[Math.min(n-1,i+1)],P[Math.max(0,i-1)]));if(o.closed&&(i==0||i==n-1))t.splice(0,3,...v3.n(v3.s(P[1],P[n-2])));if(!nr){nr=Math.abs(t[1])<.9?[0,1,0]:[1,0,0]}nr=v3.n(v3.s(nr,v3.k(t,v3.d(nr,t))));const bi=v3.x(t,nr),rr=R(i/(n-1));
  for(let k=0;k<=seg;k++){const a=k/seg*2*Math.PI,d=v3.a(v3.k(nr,Math.cos(a)),v3.k(bi,Math.sin(a)));g.v(v3.a(P[i],v3.k(d,rr)),d,[mat,0,mix(u0,u1,i/(n-1)),k/seg])}}
 for(let i=0;i<n-1;i++)for(let k=0;k<seg;k++){const q=b+i*(seg+1)+k;g.i.push(q,q+1,q+seg+1,q+1,q+seg+2,q+seg+1)}
 if(!o.closed)for(const e of [0,n-1]){const t=v3.k(v3.n(v3.s(P[e?n-1:1],P[e?n-2:0])),e?1:-1),c=g.v(P[e],t,[mat,0,e?u1:u0,0]);const f=g.c;for(let k=0;k<=seg;k++){const s=(b+e*(seg+1)+k)*3;g.v([g.p[s],g.p[s+1],g.p[s+2]],t,[mat,0,e?u1:u0,0])}for(let k=0;k<seg;k++)g.i.push(c,f+k,f+k+1)}
 return g}
// turned things: profile [[radius,height]...] round an axis; sharp corners by doubled points
function lathe(g,prof,mat,seg=96,ax='y'){for(let j=0;j<prof.length-1;j++){const a=prof[j],b=prof[j+1],d=[b[1]-a[1],-(b[0]-a[0])],l=Math.hypot(...d)||1;const nr=d[0]/l,ny=d[1]/l;
  // smooth where the neighbours turn only a little
  const nn=(p,q)=>{const e=[q[1]-p[1],-(q[0]-p[0])],m=Math.hypot(...e)||1;return[e[0]/m,e[1]/m]};let n0=[nr,ny],n1=[nr,ny];if(j>0){const m=nn(prof[j-1],a);if(m[0]*nr+m[1]*ny>.75)n0=[m[0]+nr,m[1]+ny]}if(j<prof.length-2){const m=nn(b,prof[j+2]);if(m[0]*nr+m[1]*ny>.75)n1=[m[0]+nr,m[1]+ny]}
  g.grid(seg,1,(u,v)=>{const t=u*2*Math.PI,q=v?b:a;let m=v?n1:n0;const ml=Math.hypot(...m);m=[m[0]/ml,m[1]/ml];const c=Math.cos(t),s=Math.sin(t);return ax=='y'?[[q[0]*c,q[1],q[0]*s],[m[0]*c,m[1],m[0]*s],[mat,0,u,v]]:[[q[0]*c,q[0]*s,q[1]],[m[0]*c,m[0]*s,m[1]],[mat,0,u,v]]})}return g}
const move=(g,f,M)=>{const a=g.c;f(g);for(let i=a;i<g.c;i++){const p=M4.p(M,[g.p[i*3],g.p[i*3+1],g.p[i*3+2]]),n=[0,1,2].map(r=>M[r]*g.n[i*3]+M[4+r]*g.n[i*3+1]+M[8+r]*g.n[i*3+2]);const l=Math.hypot(...n)||1;for(let k=0;k<3;k++){g.p[i*3+k]=p[k];g.n[i*3+k]=n[k]/l}}return g};
const dome=(g,r,h,mat,seg=14)=>{const p=[];for(let k=0;k<=5;k++){const a=k/5*Math.PI/2;p.push([r*Math.cos(a)+1e-5,h*Math.sin(a)])}return lathe(g,p,mat,seg)};

// ---- the classroom chair (metres, front = +z, feet on y = 0)
const RRC=(w,d,r,n)=>{ // rounded field, points on its edge
 const o=[];const c=[[w-r,d-r,0],[-(w-r),d-r,1],[-(w-r),-(d-r),2],[w-r,-(d-r),3]];const pts=[];for(const [x,y,q] of c)for(let k=0;k<=12;k++){const a=(q+k/12)*Math.PI/2;pts.push([x+r*Math.cos(a),y+r*Math.sin(a),0])}pts.push(pts[0]);return resample(pts,1e9*0+perim(pts)/n).slice(0,n)};
const perim=p=>{let s=0;for(let i=1;i<p.length;i++)s+=Math.hypot(...v3.s(p[i],p[i-1]));return s};
const SEAT={w:.200,d:.200,r:.055,f:(x,z)=>{let y=.452-.020*(1-(x*x)/.04)*sst(.2,-.02,Math.abs(z+.02))+ .010*(x*x)/.04;if(z>.10)y-=1.9*(z-.10)*(z-.10);if(z<-.13)y+=1.1*(z+.13)*(z+.13);return y}};
const BACK={w:.198,d:.100,r:.052,cy:.735,f:(x,y)=>-.205-.20*(y-.60)-.030*(1-(x*x)/.04)+.10*(y-.735)*(y-.735)*4};
function sheet(g,S,back,seg=96,rings=10,th=.0115){const E=RRC(S.w,S.d,S.r,seg);const pos=(x,q)=>back?[x,S.cy+q,S.f(x,S.cy+q)]:[x,S.f(x,q),q];
 const nor=(x,q)=>{const e=.002;const a=v3.s(pos(x+e,q),pos(x-e,q)),b=v3.s(pos(x,q+e),pos(x,q-e));let n=v3.n(v3.x(b,a));if(back?n[2]<0:n[1]<0)n=v3.k(n,-1);return n};
 for(const s of [1,-1])g.grid(seg,rings,(u,v)=>{const e=E[Math.round(u*seg)%seg],k=1-Math.pow(1-v,1.6),x=e[0]*k,q=e[1]*k,n=nor(x,q);return[v3.a(pos(x,q),v3.k(n,s*th/2)),v3.k(n,s),[0,Math.pow(k,2.2),back?q+s*3:x+s*3+7,back?x:q]]});
 g.grid(seg,8,(u,v)=>{const i=Math.round(u*seg)%seg,e=E[i],a=E[(i+1)%seg],b=E[(i+seg-1)%seg];const n=nor(e[0],e[1]);const tg=v3.n(v3.s(pos(a[0],a[1]),pos(b[0],b[1])));let o=v3.x(tg,n);const c=pos(0,0),pp=pos(e[0],e[1]);if(v3.d(o,v3.s(pp,c))<0)o=v3.k(o,-1);const f=(v-.5)*Math.PI,N_=v3.a(v3.k(o,Math.cos(f)),v3.k(n,-Math.sin(f)));return[v3.a(v3.a(pp,v3.k(n,-Math.sin(f)*th/2)),v3.k(o,Math.cos(f)*th*.32)),N_,[0,1.0001+v*.999,e[0]*1.7+1,e[1]*1.7]]});
 return E.map(e=>v3.a(pos(e[0],e[1]),v3.k(nor(e[0],e[1]),0)))}
const LEGS=(()=>{const L=[];for(const s of [-1,1]){
  L.push(bend([[s*.205,.012,.215],[s*.176,.425,.150],[s*.172,.428,-.150]],[.055]));           // front leg, runs back under the seat
  L.push(bend([[s*.205,.012,-.262],[s*.172,.40,-.176],[s*.168,.455,-.172],[s*.158,.820,-.246]],[.05,.05])); // back leg, goes up to the back
  L.push(resample([[s*.1945,.165,.191],[s*.1945,.165,-.228]],.05))}
 L.push(resample([[-.172,.426,.075],[.172,.426,.075]],.05),resample([[-.172,.426,-.120],[.172,.426,-.120]],.05));return L})();
let seatE,backE;
function makeChair(){const g=new Geo();seatE=sheet(g,SEAT,false);backE=sheet(g,BACK,true);
 LEGS.forEach((L,i)=>tube(g,L,i<6?(i%3==2?.0068:.0105):.0085,1,12));
 for(const s of [-1,1])for(const z of [[.215,.205],[-.262,.205]])tube(g,[[s*z[1],0,z[0]],[s*z[1]*.998,.012,z[0]*.998],[s*z[1]*.988,.036,z[0]*.985]],.0150,2,14);
 for(const s of [-1,1]){for(const y of [.700,.772]){const z=BACK.f(s*.155,y);move(g,q=>dome(q,.0095,.0055,1),M4.c(M4.T(s*.157,y,z+.0058),M4.RX(Math.PI/2)));move(g,q=>dome(q,.0085,.005,1),M4.c(M4.T(s*.157,y,z-.018),M4.RX(-Math.PI/2)))}
  for(const z of [.075,-.120])move(g,q=>dome(q,.0095,.0045,1),M4.T(s*.12,SEAT.f(s*.12,z)+.0055,z))}
 return g.done()}
// the same chair as a drawn line of light: it runs from the back's upper corner through the whole frame
function makeLine(r=.0042){const g=new Geo();const loop=(E,k0)=>{const o=[];for(let i=0;i<=E.length;i++)o.push(E[(i+k0)%E.length]);return o};
 const nearest=(E,p)=>E.reduce((b,e,i)=>{const d=Math.hypot(...v3.s(e,p));return d<b[0]?[d,i]:b},[9,0])[1];
 const flip=a=>a.slice().reverse();
 // [points, begins, ends]
 const B=loop(backE,nearest(backE,[-.2,.84,-.25]));const h=Math.ceil(B.length/2);
 const S=loop(seatE,nearest(seatE,[-.2,.45,-.2]));const hs=Math.ceil(S.length/2);
 const list=[[B.slice(0,h+1),0,.34],[flip(B.slice(h)),0,.34],[S.slice(0,hs+1),.42,.78],[flip(S.slice(hs)),.42,.78]];
 LEGS.forEach((L,i)=>{const k=i%3;if(i<6){if(k==1)list.push([flip(L),.16,.80]);if(k==0)list.push([flip(L),.52,1]);if(k==2)list.push([flip(L),.78,.95])}});
 for(const [P,a,b] of list)tube(g,resample(P,.012),r,20,8,{u0:a,u1:Math.min(b,.999)});return g.done()}

// ---- the table
function makeTable(){const g=new Geo();const R=.95,y=.745,t=.042;lathe(g,[[1e-4,y],[R-.02,y],[R-.006,y-.004],[R,y-.012],[R+.001,y-t+.010],[R-.008,y-t],[1e-4,y-t]].map(q=>q),4,160);
 lathe(g,[[R-.16,y-t],[R-.16,y-t-.075],[R-.185,y-t-.075],[R-.185,y-t]],4,120);
 for(let k=0;k<4;k++){const a=k*Math.PI/2+Math.PI/4,c=Math.cos(a),s=Math.sin(a);tube(g,resample([[c*.70,y-t,s*.70],[c*.78,0,s*.78]],.1),u=>mix(.040,.022,u),4,18)}return g.done()}
// ---- the round window of the station: opening of radius 1, axis z
function makeRing(){const g=new Geo();const A=k=>k;
 lathe(g,[[.985,-.50],[.985,-.05],[1.0,.0],[1.012,.018],[1.055,.022],[1.062,.014],[1.066,-.03],[1.082,-.034],[1.088,.02],[1.10,.052],[1.125,.060],[1.300,.060],[1.322,.050],[1.334,.028],[1.338,-.06],[1.352,-.066],[1.40,-.066],[1.414,-.078],[1.42,-.14],[1.42,-.42]],5,220,'z');
 for(let k=0;k<28;k++){const a=k/28*2*Math.PI+.05,r=1.212;const big=k%7==3;move(g,q=>{lathe(q,[[.047,0],[.047,.008],[.043,.012],[.036,.012]],6,24);lathe(q,[[.036,.006],[.036,.034],[.031,.040],[1e-4,.040]],6,6)},M4.c(M4.T(r*Math.cos(a),r*Math.sin(a),.060),M4.RZ(a+k*.7),M4.RX(Math.PI/2)));
  if(k%2==0){const b=a+Math.PI/28;move(g,q=>dome(q,.013,.009,6),M4.c(M4.T(1.378*Math.cos(b),1.378*Math.sin(b),-.066),M4.RX(Math.PI/2)))}}
 // clamps, as on the windows in the footage
 for(const a of [.95,2.35,4.35]){move(g,q=>{tube(q,resample([[-.085,0,0],[.085,0,0]],.06),.030,6,16);tube(q,bend([[-.07,.0,0],[-.07,0,.075],[.07,0,.075],[.07,0,0]],.03),.013,6,12)},M4.c(M4.T(1.335*Math.cos(a),1.335*Math.sin(a),.040),M4.RZ(a+Math.PI/2)))}
 return g.done()}
function makeHole(){const g=new Geo();g.grid(96,1,(u,v)=>{const a=u*2*Math.PI,r=v*.99;return[[r*Math.cos(a),r*Math.sin(a),-.10],[0,0,1],[9,0,u,v]]});return g.done()}
function makeFloor(){const g=new Geo();g.grid(1,1,(u,v)=>[[(u-.5)*120,0,(v-.5)*120],[0,1,0],[10,0,0,0]]);return g.done()}
// ---- threads: s, angle, number; the vertex shader lays them
function makeThreads(n,seg,r,rad=8){const g=new Geo();for(let k=0;k<n;k++)g.grid(rad,seg,(u,v)=>[[v,u*2*Math.PI,k],[0,1,0],[7,r,v,u]]);return g.done()}
// ---- a pin of steel
function makePin(){const g=new Geo();tube(g,[[0,-.05,0],[0,.30,0]],.011,1,14);const p=[];for(let k=0;k<=14;k++){const a=-Math.PI/2+k/14*Math.PI;p.push([.052*Math.cos(a)+1e-5,.33+.052*Math.sin(a)])}lathe(g,p,1,40);lathe(g,[[.012,.272],[.030,.276],[.030,.288],[.012,.292]],1,30);return g.done()}
// ---- letters or land as cut card: outline taken from a picture's alpha. w = width in metres, th = thickness; lying: on the floor, else standing
function makeCut(cv,w,th,o={}){const cw=cv.width,ch=cv.height,st=o.step||2,h=w*ch/cw;const sf=mk(cw,ch),sx=sf.getContext('2d',{willReadFrequently:true});sx.filter=`blur(${o.soft??1.9}px)`;sx.drawImage(cv,0,0);const d=sx.getImageData(0,0,cw,ch).data;const nx=Math.floor(cw/st),ny=Math.floor(ch/st);
 const A=(x,y)=>x<0||y<0||x>=nx||y>=ny?0:d[(Math.min(ch-1,y*st)*cw+Math.min(cw-1,x*st))*4+3]/255;
 const g=new Geo();const at=(x,y,z)=>o.lie?[(x*st/cw-.5)*w,z,(y*st/ch-.5)*h]:[(x*st/cw-.5)*w,(1-y*st/ch)*h-(o.base||0)*h,z];
 const nn=(x,y)=>{const e=2.2,s=(a,b)=>{const i=Math.floor(a),j=Math.floor(b),f=a-i,k=b-j;return mix(mix(A(i,j),A(i+1,j),f),mix(A(i,j+1),A(i+1,j+1),f),k)};const gx=s(x-e,y)-s(x+e,y)+.5*(s(x-1,y)-s(x+1,y)),gy=s(x,y-e)-s(x,y+e)+.5*(s(x,y-1)-s(x,y+1)),l=Math.hypot(gx,gy)||1;return o.lie?[gx/l,0,gy/l]:[gx/l,-gy/l,0]};
 for(let y=-1;y<ny;y++)for(let x=-1;x<nx;x++){const a=A(x,y)-.5,b=A(x+1,y)-.5,c=A(x+1,y+1)-.5,e=A(x,y+1)-.5;const P=[];if(a*b<0)P.push([x+a/(a-b),y]);if(b*c<0)P.push([x+1,y+b/(b-c)]);if(c*e<0)P.push([x+1-c/(c-e),y+1]);if(e*a<0)P.push([x,y+1-e/(e-a)]);
  for(let k=0;k+1<P.length;k+=2){const p=P[k],q=P[k+1],n0=nn(...p),n1=nn(...q),i=g.c;const z0=o.lie?0:-th/2,z1=o.lie?th:th/2;g.v(at(...p,z0),n0,[3,0,0,0]);g.v(at(...q,z0),n1,[3,0,0,0]);g.v(at(...p,z1),n0,[3,0,1,0]);g.v(at(...q,z1),n1,[3,0,1,0]);g.i.push(i,i+1,i+2,i+1,i+3,i+2)}}
 const F=(z,n)=>g.grid(1,1,(u,v)=>[o.lie?[(u-.5)*w,z,(v-.5)*h]:[(u-.5)*w,(1-v)*h-(o.base||0)*h,z],n,[12,0,u,v]]);if(o.lie)F(th,[0,1,0]);else{F(th/2,[0,0,1]);F(-th/2,[0,0,-1])}
 const m=g.done();m.tex=upl(cv,{mip:true});m.w=w;m.h=h;return m}
