// Things: what stands in a scene. A thing is written once (THING) and then only named (TH.objs). Measures in metres. y up, front = +z.
const RAD=Math.PI/180,COL={grey:[.355,.355,.362],blue:[.040,.120,.500],red:[.46,.010,.022],white:[.80,.80,.79],black:[.022,.022,.025],wood:[.42,.30,.19],steel:[.34,.345,.36],brass:[.62,.43,.16],green:[.16,.27,.09]};
const colour=(c,d=COL.grey)=>!c?d:Array.isArray(c)?c:c[0]=='#'?lc(c):COL[String(c).toLowerCase()]||d;
const MAT={paint:0,steel:1,rubber:2,card:3,boards:4,oldmetal:5,bolt:6,thread:7,greycard:8,clay:13,gloss:14,metal:15,cloth:16,leaf:16,wood:0,print:18,picture:19};
const place=o=>{const t=o.turn||[0,0,0],a=o.at||[0,0,0];return M4.c(M4.T(a[0],a[1],a[2]||0),M4.RY((t[1]||0)*RAD),M4.RX((t[0]||0)*RAD),M4.RZ((t[2]||0)*RAD))};
const part=(mesh,o,d='clay')=>({...o,mesh,M:place(o),col:colour(o.col)});
const mat=(o,d='clay')=>MAT[o.mat||d]??13;
// ---- the small kit for whoever makes a new thing. o: {mat,col,at:[x,y,z],turn:[degrees],name,tint}
const P={
 box(w,h,d,o={}){const H=[w/2,h/2,d/2],r=Math.min(o.round??Math.min(w,h,d)*.12,...H)*.999,g=new Geo(),n=6,ax=[[0,1,2],[1,2,0],[2,0,1]];
  const co=(u,k)=>{const i=Math.round(u*(2*n+1)),R=H[k]-r;return i<=n?-R-r*Math.tan((1-i/n)*Math.PI/4):R+r*Math.tan((i-n-1)/n*Math.PI/4)};
  for(const [a,b,c] of ax)for(const s of [1,-1])g.grid(2*n+1,2*n+1,(u,v)=>{const p=[0,0,0];p[a]=co(u,a);p[b]=co(v,b);p[c]=s*H[c];const q=p.map((x,k)=>cl(x,-(H[k]-r),H[k]-r)),m=v3.n(v3.s(p,q));return[v3.a(q,v3.k(m,r)),m,[mat(o),.2,p[a],p[b]]]});return part(g.done(),o)},
 ball(r,o={}){const q=o.squash||1,s=Array.isArray(q)?q:[1,q,1],g=new Geo();g.grid(48,28,(u,v)=>{const a=u*2*Math.PI,b=(v-.5)*Math.PI,n=[Math.cos(b)*Math.cos(a),Math.sin(b),Math.cos(b)*Math.sin(a)];return[n.map((x,k)=>x*r*s[k]),v3.n(n.map((x,k)=>x/s[k])),[mat(o),.2,u,v]]});return part(g.done(),o)},
 tube(pts,r,o={}){const g=new Geo();const Q=o.straight?pts.map(p=>[...p]):smooth(pts);tube(g,Q,r,mat(o),o.sides||16,{closed:o.closed});return part(g.done(),o)},
 turned(profile,o={}){const g=new Geo();lathe(g,profile.map(p=>[Math.max(p[0],1e-4),p[1]]),mat(o),o.sides||96);return part(g.done(),o)},
 // a flat thing cut out of card or board: outline points [x,y] in metres (or a function that draws it into a canvas: draw(ctx,w,h), white where there is something, with o.w,o.h)
 plate(pts,th,o={}){const f=typeof pts=='function';let x0=0,y0=0,w=o.w,h=o.h;if(!f){const X=pts.map(p=>p[0]),Y=pts.map(p=>p[1]);x0=Math.min(...X);y0=Math.min(...Y);w=Math.max(...X)-x0;h=Math.max(...Y)-y0}
  const k=700/Math.max(w,h),pad=14,c=mk(w*k+2*pad,h*k+2*pad),x=c.getContext('2d');x.fillStyle=x.strokeStyle='#fff';x.translate(pad,pad);if(f)pts(x,w*k,h*k);else{x.beginPath();pts.forEach((p,i)=>x[i?'lineTo':'moveTo']((p[0]-x0)*k,(h-(p[1]-y0))*k));x.closePath();x.fill()}
  const m=makeCut(c,c.width/k,th,{base:pad/c.height}),q=part(m,o);if(!f)q.M=M4.mul(q.M,M4.T(x0+w/2,y0,0));q.cut=1;q.tex=m.tex;return q},
 // a printed sheet: draw(ctx,w,h) paints it, in points; w,h in metres; its middle at the origin
 print(w,h,draw,o={}){const k=900/Math.max(w,h),c=mk(w*k,h*k);draw(c.getContext('2d'),c.width,c.height);const g=new Geo();g.grid(1,1,(u,v)=>[[(u-.5)*w,(.5-v)*h,0],[0,0,1],[o.mat=='picture'?19:18,0,u,v]]);const q=part(g.done(),o);q.tex=upl(c,{mip:true});return q},
 join:(...L)=>L.flat(9)};
function smooth(p){if(p.length<3)return resample(p,Math.max(.004,Math.hypot(...v3.s(p[1],p[0]))/12));const o=[];for(let i=0;i<p.length-1;i++){const a=p[Math.max(0,i-1)],b=p[i],c=p[i+1],d=p[Math.min(p.length-1,i+2)];for(let k=0;k<10;k++){const t=k/10;o.push([0,1,2].map(j=>.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t*t*t)))}}o.push(p[p.length-1]);return o}

// ---- the shelf
const TH={base:'things/',D:{},P:{},I:{},
 names:()=>Object.keys(TH.D),info:n=>TH.D[n],has:n=>!!TH.D[n],
 async load(names){for(const n of new Set(names)){if(!TH.D[n])await new Promise((ok,no)=>{const s=document.createElement('script');s.src=TH.base+encodeURIComponent(n)+'.js';s.onload=ok;s.onerror=()=>no(Error('there is no thing "'+n+'"'));document.head.appendChild(s)});
   const d=TH.D[n];if(!d)throw Error('the file of the thing "'+n+'" does not call THING with that name');if(!TH.P[n]){await fontsReady;if(d.pictures)await Promise.all(Object.entries(typeof d.pictures=='function'?d.pictures():d.pictures).map(([k,f])=>TH.pic(n+'/'+k,TH.base+n+'/'+f)));TH.P[n]=[await(d.make?d.make():[])].flat(9)}}},
 pic(k,src){const m=new Image();m.src=encodeURI(src);return m.decode().then(()=>{TH.I[k]={im:m,w:m.width,h:m.height,t:upl(m,{mip:true})}})},
 geo:(n,lo,la)=>TH.D[n].geo(lo,la),
 // where the footage is seen through a thing: {mesh,M} for hole()
 hole:(n,M=M4.I())=>TH.D[n].hole?TH.D[n].hole(M):null,
 // o: {colour,state:{},says:[],li,a,seed,t,eye,flat (a picture that does not turn to the camera), ...}
 objs(n,M=M4.I(),o={}){const d=TH.D[n],p=TH.P[n];if(!d||!p)throw Error('the thing "'+n+'" is not loaded');o={state:{},says:[],seed:0,t:0,...o};let L;
  if(d.objs)L=d.objs(M,o,p);else{const pose=d.pose?d.pose(o.state,o.t):{},any=p.some(q=>q.tint);L=p.map((q,i)=>{const N=pose[q.name],c=(any?q.tint:i==0)&&o.colour;if(N===null)return null;const {mesh,M:m,name,tint,mat,at,turn,round,...rest}=q;return{...rest,m:mesh,M:M4.mul(M,N?M4.mul(N,m||M4.I()):m||M4.I()),col:c?colour(o.colour):q.col,seed:o.seed+i*.01}})}
  return L.filter(Boolean).map(q=>({...q,li:(q.li??1)*(o.li??1),a:(q.a??1)*(o.a??1)}))}};
const THING=(n,d)=>{d.name=n;TH.D[n]=d};
// a picture as a thing: the point (hx,hy) of the picture (in its points) lies at M's origin; k = metres a point
let picMesh;
function picObj(M,q,hx,hy,k,o={}){if(!picMesh){const g=new Geo();g.grid(1,1,(u,v)=>[[u,-v,0],[0,0,1],[19,0,u,v]]);picMesh=g.done()}
 let B=M;if(o.eye&&!o.flat){const p=[M[12],M[13],M[14]],s=Math.hypot(M[0],M[1],M[2])||1,roll=Math.atan2(M[1],Math.hypot(M[0],M[2])*(M[0]<0?-1:1)),f=v3.n(v3.s(o.eye,p)),r=v3.n(v3.x(Math.abs(f[1])>.995?[0,0,-1]:[0,1,0],f)),u=v3.x(f,r);B=M4.c([...r,0,...u,0,...f,0,...p,1],M4.RZ(roll),M4.S(s))}
 return{m:picMesh,M:M4.c(B,o.R||M4.I(),M4.T(-hx*k,hy*k,o.z||0),M4.S(q.w*k,q.h*k,1)),tex:q.t,soft:1,li:1}}
const SAID={};
// a picture with something written or mixed into it: made once for each key
const mixed=(key,w,h,draw)=>{if(!SAID[key]){const c=mk(w,h);draw(c.getContext('2d'),c);SAID[key]={t:upl(c,{mip:true}),w:c.width,h:c.height}}return SAID[key]};
function PICTURE(n,about,file,hx,hy,k,size,origin='feet',more={}){THING(n,{about,size,origin,states:{},colours:[],pictures:{p:file},objs:(M,o)=>[picObj(M,TH.I[n+'/p'],hx,hy,k,o)],...more})}
