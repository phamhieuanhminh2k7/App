{let tPath;
function buildPaths(){const N_=1024;const make=(a,b,c,sag,L,x0,it)=>{let P_=[];for(let i=0;i<=60;i++)P_.push([mix(-L,-2*a-.12*a,i/60),0,0]);for(let i=0;i<=200;i++){const t=mix(-2.02,2.02,i/200);P_.push([(t**3-3*t)*a,(t**5-10*t)*c*(1-.0*t),-(t**4-4*t*t)*b])}for(let i=0;i<=60;i++)P_.push([mix(2*a+.12*a,L,i/60),0,0]);P_=resample(P_,.01);for(let k=0;k<it;k++){const Q=P_.map(p=>[...p]);for(let i=1;i<P_.length-1;i++)for(let j=0;j<3;j++)P_[i][j]=(Q[i-1][j]+2*Q[i][j]+Q[i+1][j])/4}
  P_=P_.map(p=>[p[0]+x0,p[1]+.26,p[2]+sag*(1-(p[0]/L)**2)]);return resample(P_,perimO(P_)/(N_-1)).slice(0,N_)};
 // the tight one is really pulled tight: the line shortens itself, and where it touches itself it pushes itself away
 const tight=(D,it)=>{const st=.02,L=3.2;const hy=[[0,0],[.518,0],[1.2,-.11],[1.73,-.11],[1.932,.21],[2.02,.21]],Y=t=>{const s=Math.sign(t),a=Math.abs(t);let i=0;while(i<hy.length-2&&hy[i+1][0]<a)i++;return s*mix(hy[i][1],hy[i+1][1],sst(hy[i][0],hy[i+1][0],a))};const A=.36,B=.20;let Q=[];const e=2.182*A+.02;
  for(let i=0;i<60;i++){const u=i/60;Q.push([mix(-L,-e,u),-.21*sst(.75,1,u),0])}for(let i=0;i<=300;i++){const t=mix(-2.02,2.02,i/300);Q.push([(t**3-3*t)*A,Y(t),-(t**4-4*t*t)*B-.0])}for(let i=1;i<=60;i++){const u=i/60;Q.push([mix(e,L,u),.21*(1-sst(0,.25,u)),0])}Q=resample(Q,st);
  const m=Math.ceil(1.55*D/st);for(let k=0;k<it;k++){const n=Q.length,F=Q.map((p,i)=>i==0||i==n-1?[0,0,0]:[0,1,2].map(j=>.36*(Q[i-1][j]+Q[i+1][j]-2*p[j])));let a=0,b=n-1;while(a<n&&Q[a][0]<-1.3)a++;while(b>0&&Q[b][0]>1.3)b--;
   for(let i=a;i<b;i++)for(let j=i+m;j<=b;j++){const dx=Q[i][0]-Q[j][0],dy=Q[i][1]-Q[j][1],dz=Q[i][2]-Q[j][2],q=dx*dx+dy*dy+dz*dz;if(q<D*D){const l=Math.sqrt(q)||1e-6,f=(D-l)/l*.22;F[i][0]+=dx*f;F[i][1]+=dy*f;F[i][2]+=dz*f;F[j][0]-=dx*f;F[j][1]-=dy*f;F[j][2]-=dz*f}}
   for(let i=0;i<n;i++)for(let j=0;j<3;j++)Q[i][j]+=cl(F[i][j],-.02,.02);if(k%10==9)Q=resample(Q,st)}
  for(let k=0;k<6;k++){const R=Q.map(p=>[...p]);for(let i=1;i<Q.length-1;i++)for(let j=0;j<3;j++)Q[i][j]=(R[i-1][j]+2*R[i][j]+R[i+1][j])/4}
  let mi=9,ma=-9;for(const p of Q)if(Math.abs(p[1])>.03){mi=Math.min(mi,p[0]);ma=Math.max(ma,p[0])}Q=Q.map(p=>[p[0]-(mi<ma?(mi+ma)/2:0),p[1]+.26,p[2]]);return resample(Q,perimO(Q)/(N_-1)).slice(0,N_)};
 const lo=make(.42,.17,.013,.40,3.2,.06,900),ti=tight(.158,1500);const d=new Float32Array(N_*4*4);[lo,ti].forEach((P_,r)=>{let nr=[0,1,0];for(let i=0;i<N_;i++){const p=P_[Math.min(i,P_.length-1)];d.set([...p,1],(r*N_+i)*4);const a=P_[Math.max(0,Math.min(i,P_.length-1)-2)],b=P_[Math.min(P_.length-1,i+2)],T=v3.n(v3.s(b,a));nr=v3.n(v3.s(nr,v3.k(T,v3.d(nr,T))));d.set([...nr,0],((r+2)*N_+i)*4)}});
 tPath=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tPath);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,N_,4,0,gl.RGBA,gl.FLOAT,d);for(const [a,b] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,a,b)}
const perimO=p=>{let s=0;for(let i=1;i<p.length;i++)s+=Math.hypot(...v3.s(p[i],p[i-1]));return s};

THING('knotted cord',{about:'a loose bundle of blue and grey threads lying across the picture; pulled tight it becomes one firm twisted cord with a knot in the middle',size:[6.4,.5,.8],origin:'middle',states:{tight:'0 loose .. 1 pulled tight with a knot'},colours:[],
 make(){buildPaths();return [{mesh:makeThreads(12,900,.0235,10)}]},
 objs(M,o,p){return[{m:p[0].mesh,M,mode:2,path:tPath,k:[o.state.tight??0,.060,.17,0],col:[.030,.115,.56],col2:[.15,.153,.165]}]}})}
