// The player: turns the tables of a short (PLAN, SCENES, WORDS, INFO in data.js) into pictures on the stage (gl.js). Nobody writes this for one video.
// Places are percent of the picture, sizes percent of its height, seconds those of the short. window.seek(t), window.measure(t) -> what stands where.
const PG={key:{d:[-.62,1.15,.55],c:[.83,.82,.81],r:.10},sky:[.345,.345,.36],amb:[.05,.05,.052],pap:[.70,.70,.71]};
const NG={key:{d:[-.62,.80,.50],c:[1.30,1.40,1.62],r:.10},sky:d=>[.05+.03*d[1],.065+.03*d[1],.11],amb:[.010,.014,.030],rim:{d:[.62,.20,-.70],c:[.10,.34,1.35]},env:1,floor:false};
const RG={...NG,key:{d:[-.55,.70,.62],c:[1.25,1.24,1.22],r:.10},sky:d=>[.15,.16,.19],amb:[.04,.045,.055],rim:{d:[.62,.20,-.70],c:[.10,.14,.26]}};
const UP=H>W,FOV=.6,DIST=6,VH=2*DIST*Math.tan(FOV/2),VW=VH*W/H,num=(x,d)=>Number.isFinite(+x)&&x!==null&&x!==''?+x:d;
const card=(M,w,h,o={})=>{const a=o.a??1;if(a<=0)return;const l=o.lift??1;boxq(M4.c(M4.T(7*l,12*l),M),-w/2,-h/2,w,h,{c:[0,0,0],a:a*.55,soft:16*l+3});boxq(M4.c(M4.T(2,3),M),-w/2,-h/2,w,h,{c:[0,0,0],a:a*.5,soft:4});boxq(M,-w/2,-h/2,w,h,{c:[.86,.86,.85],a,pap:1+(o.seed||0),shade:o.shade||0})};
const planeM=(s,d)=>{const f=v3.n(v3.s(s.tgt,s.eye)),r=v3.n(v3.x(f,[0,1,0])),u=v3.x(r,f),k=2*Math.tan(s.fov/2)*d/H,o=v3.a(s.eye,v3.k(f,d));return M4.c([...r,0,...u,0,...v3.k(f,-1),0,...o,1],M4.S(k,-k,k),M4.T(-W/2-(s.shift?s.shift[0]:0),-H/2-(s.shift?s.shift[1]:0)))};
function hole(VP,q,v,g){gl.enable(gl.DEPTH_TEST);gl.disable(gl.BLEND);use(pHole,{uM:q.M,uVP:VP,uMode:0,uK:[0,0,0,0],uPath:tNone,F:tFoot,uV:[v.x-W/2/v.z,v.y-H/2/v.z,v.z],uGl:g,uCut:0,uTex:tNone});gl.bindVertexArray(q.mesh.va);gl.drawElements(gl.TRIANGLES,q.mesh.n,gl.UNSIGNED_INT,0);gl.disable(gl.DEPTH_TEST);over()}

// ---------- the speaker: which part of the footage is seen. {z,x,y}: the point (x,y) of the footage stands in the middle, z times large
const TRIM=INFO.trim||[0,0,W,H];
function faceOf(r){const F=TALK.faces.filter(f=>f[0]>=r.a-.01&&f[0]<=r.b+.01),L=(F.length?F:TALK.faces.slice().sort((p,q)=>Math.abs(p[0]-r.a)-Math.abs(q[0]-r.a)).slice(0,1)).map(f=>f.slice(1).sort((p,q)=>q[2]*q[3]-p[2]*p[3])[0]).filter(Boolean);if(!L.length)return[W*.4,H*.25,W*.2,H*.25];const md=k=>{const v=L.map(q=>q[k]).sort((a,b)=>a-b);return v[v.length>>1]};return[0,1,2,3].map(md)}
const inside=v=>{const hw=W/2/v.z,hh=H/2/v.z;return{z:v.z,x:TRIM[2]-TRIM[0]>2*hw?cl(v.x,TRIM[0]+hw,TRIM[2]-hw):(TRIM[0]+TRIM[2])/2,y:TRIM[3]-TRIM[1]>2*hh?cl(v.y,TRIM[1]+hh,TRIM[3]-hh):(TRIM[1]+TRIM[3])/2}};
const least=Math.max(W/(TRIM[2]-TRIM[0]),H/(TRIM[3]-TRIM[1]));
function viewOf(r,t){const f=r.face,sp=r.speaker,z=Math.max(least,num(sp.zoom,1.1))*(1+(sp.push?.020:.007)*(t-r.a));const px={left:.36,right:.64}[sp.side]??.5,py=UP?.40:.42;const v=inside({z,x:f[0]+f[2]/2+(W/2-px*W)/z,y:f[1]+f[3]/2+(H/2-py*H)/z});if(UP){const b=(r.bigs||[]).find(b=>!b.front&&num((b.place||[])[1],28)<34);if(b)v.y-=mix(0,.085,sst(num(b.at,r.a)-.08,num(b.at,r.a)+.25,t))*H/z}return v}
// on a drawn page: cut out, black and white, standing on the lower edge
function pageView(r,t){const f=r.face,sp=r.speaker,o=(r.sc.speaker)||{},small=sp.how=='small';const tall=num(o.tall,UP?(small?20:25):(small?22:28))/100*H,z=Math.min(1.5,tall/f[3])*(1+.006*(t-r.a)),yb=Math.min(TRIM[3],H-1,UP?1e9:f[1]+f[3]*3.7);const px=num((o.place||[])[0],UP?50:{left:18,right:82}[sp.side]??18)/100*W;return{z,x:f[0]+f[2]/2+(W/2-px)/z,y:yb-(H*.985-H/2)/z}}
function foot(v,o={}){use(pFoot,{F:tFoot,C:tPers,uV:[v.x-W/2/v.z,v.y-H/2/v.z,v.z],uHas:hasPers?1:0,uOut:o.out||0,uBW:o.bw||0,uSharp:o.sharp??.3,uBot:o.bot??0,uA:o.a??1,uFade:o.fade||0,uRoom:o.room||[1,1,1],uPers:o.pers||[1,1,1],uSide:[0,1,0,0],uSat:o.sat||[1.03,1.03],uEdge:o.edge||0,uCon:o.con??.18,uSpill:o.spill||0,uStreak:0,uSF:o.sides||0});gl.bindVertexArray(vaQ);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}

// ---------- the camera of a drawn row: tilt (0 from the front, 80 from above), then moves: [second, {to:[x,y], zoom, tilt, turn, in}]
function camOf(r,t){const c=r.sc.camera||{},k={x:50,y:50,zoom:1,tilt:num(c.tilt,r.ground=='wall'?0:16),turn:0};if(c.from){k.x=num((c.from.to||[])[0],50);k.y=num((c.from.to||[])[1],50);k.zoom=num(c.from.zoom,1);k.turn=num(c.from.turn,0)}
 for(const m of c.moves||[]){const t0=num(m[0],r.a),o=m[1]||{},u=eio((t-t0)/num(o.in,.7));if(u<=0)continue;for(const [q,v] of [['x',(o.to||[])[0]],['y',(o.to||[])[1]],['zoom',o.zoom],['tilt',o.tilt],['turn',o.turn]])if(v!=null)k[q]=q=='zoom'?1/mix(1/k[q],1/Math.max(.2,+v),u):mix(k[q],+v,u)}
 k.zoom*=1+num(c.creep,.018)*(t-r.a);return k}
function sceneOf(r,t,near=1){const k=camOf(r,t),z=k.zoom*near,th=k.tilt*RAD,tu=k.turn*RAD,L=r.world=='paper'?PG:r.world=='room'?RG:NG;const eye=[DIST*Math.cos(th)*Math.sin(tu),DIST*Math.sin(th),DIST*Math.cos(th)*Math.cos(tu)];
 return{...L,eye,tgt:[0,0,0],fov:2*Math.atan(Math.tan(FOV/2)/z),shift:[(.5-k.x/100)*W*z,(.5-k.y/100)*H*z],c:[0,.4,0],r:4.8,ap:r.world=='room'?0:.010,fd:DIST,k,objs:[],...(r.ground=='wall'?{floor:true,floorM:M4.c(M4.T(0,0,-.32),M4.RX(Math.PI/2)),c:[0,0,0],r:4.6,sky:[.40,.40,.415],key:{d:[-.55,.72,1.15],c:[1.02,1.01,.995],r:.09}}:r.world=='paper'?{}:{floor:false,a:.999})}}
// from a place on the picture (percent, as the camera stands before it moves) to a point in space
function spot(r,p,near=0,float=false){const th=num((r.sc.camera||{}).tilt,r.ground=='wall'?0:16)*RAD,eye=[0,DIST*Math.sin(th),DIST*Math.cos(th)],f=[0,-Math.sin(th),-Math.cos(th)],u=[0,Math.cos(th),-Math.sin(th)];const x=(p[0]/100-.5)*2*Math.tan(FOV/2)*W/H,y=(.5-p[1]/100)*2*Math.tan(FOV/2),d=v3.a(f,v3.a([x,0,0],v3.k(u,y)));
 if(!float&&r.world=='paper'&&r.ground!='wall'&&d[1]<-.06){const q=-eye[1]/d[1];if(q<16)return{p:v3.a(eye,v3.k(d,q)),d:q}}const q=DIST-near;return{p:v3.a(eye,v3.k(d,q)),d:q}}

// ---------- things and what they do
const ENTER={'drops in':1,'slides in':1,'swings in':1,'comes down':1,'grows':1,'pops in':1,'rises':1,'fades in':1,'floats in':1,'flies in':1};
const wobble=(t,t0,a)=>a*Math.exp(-7*Math.max(0,t-t0))*Math.sin(Math.max(0,t-t0)*24);
function prepThings(r){r.items=[];(r.sc.things||[]).forEach((q,qi)=>{const name=q.letters?'':q.thing,I=q.letters?{size:q.mesh.size,origin:'feet'}:TH.info(name);if(!I)return;const n=Math.max(1,Math.min(24,num(q.count,1)|0)),hang=I.origin=='hang',th=num((r.sc.camera||{}).tilt,r.ground=='wall'?0:16)*RAD,flat=I.size[1]<I.size[0]*.12&&I.size[2]>I.size[0]*.5;const th2=(hang||r.world!='paper'&&!num((r.sc.camera||{}).tilt,0)?0:th)+num(q.lean,0)*RAD,seen=I.size[1]*Math.abs(Math.cos(th2))+I.size[2]*Math.abs(Math.sin(th2));
  const float=!!q.air||hang||r.ground=='wall'||r.world!='paper';const at=q.place||[50,I.origin=='feet'?75:50],near=num(q.near,0),S0=spot(r,at,near,float);const hW=2*Math.tan(FOV/2)*S0.d;let sc;
  if(q.wide!=null||q.tall==null&&flat)sc=num(q.wide,80)/100*hW*W/H/I.size[0];else sc=num(q.tall,45)/100*hW/Math.max(seen,I.size[1]*.3);
  const mapOf=()=>(r.items.find(x=>x.name=='world map')||{});const pt=(p,g)=>{if(g){const m=mapOf();if(m.p){const e=TH.geo('world map',+g[0],+g[1]);return v3.a(m.p,v3.k(e,m.s))}}return p?spot(r,p,near,float).p:null};
  for(let i=0;i<n;i++){const u=n>1?i/(n-1):0,one=(q.one||{})[i+1]||{};let p=S0.p,face=num(q.face,0);const g=q['on map'];if(g)p=pt(null,g);
   if(n>1){if(q.ring){const a=i/n*2*Math.PI+Math.PI/2;const c=S0.p,R=num(q.ring,20)/100*hW*W/H;if(float&&!(r.world=='paper'&&r.ground!='wall'))p=v3.a(c,[R*Math.cos(a),R*Math.sin(a),0]);else{p=v3.a(c,[R*Math.cos(a),0,R*Math.sin(a)]);face=Math.atan2(-Math.cos(a),-Math.sin(a))/RAD+num(q.face,0)}}
     else if(q.scatter){p=spot(r,[at[0]+(rnd(qi*31+i*7+1)-.5)*num(q.scatter[0],80),at[1]+(rnd(qi*37+i*11+2)-.5)*num(q.scatter[1],50)],near-2.2*rnd(i*13+5),float).p}
     else{const to=q.to||[at[0]+(at[0]>50?-50:50),at[1]],s=num(q.sag,0);p=spot(r,[mix(at[0],to[0],u),mix(at[1],to[1],u)+s*4*u*(1-u)],near,float).p;if(q.sag)face-=(u-.5)*24}}
   if(one.place)p=spot(r,one.place,near,float).p;
   {const [bw,bh,bd]=I.size,R=M4.c(M4.RX(num(q.lean,0)*RAD),M4.RZ(num(q.roll,0)*RAD));let lo=0;if(!float&&I.origin=='feet'&&(q.lean||q.roll))for(const x of [-bw/2,bw/2])for(const y of [0,bh])for(const z of [-bd/2,bd/2])lo=Math.min(lo,R[1]*x+R[5]*y+R[9]*z);if(lo<0)p=[p[0],p[1]-lo*sc*num(one.size,1),p[2]]}
   r.items.push({q,name,i,n,p,s:sc*num(one.size,1),face,tall:I.size[1]*sc,colour:one.colour||q.colour,says:one.says||q.says,I,seed:(name||'x').length*.31+i*.117,from:pt(q.from,q['from map']),to2:pt(q.end,q['end map']),acts:(q.acts||[]).filter(a=>!(a[2]||{}).who||[].concat(a[2].who).map(Number).includes(i+1))})}})}
function pose(r,it,t){const o={p:[...it.p],rx:num(it.q.lean,0)*RAD,ry:it.face*RAD,rz:num(it.q.roll,0)*RAD,s:1,sy:1,a:1,on:true,st:{...(it.q.state||{})},pz:0};const h=it.tall,W2=VW*.75;let hanging=it.I.origin=='hang';
 it.acts.forEach((a,k)=>{const v=String(a[0]).toLowerCase(),x=a[2]||{},t0=num(a[1],r.a)+num(x.each,ENTER[v]&&it.n>1?.06:0)*(x.who?[].concat(x.who).map(Number).indexOf(it.i+1):it.i),d=t-t0,dir={left:-1,right:1}[x.from]??(it.p[0]<0?-1:1);
  const go=(s,dur,p=4)=>eo((d+s)/dur,p);
  if(ENTER[v]){if(v=='drops in'){const u=(d+.20)/.20;if(u<=0)o.on=false;else if(u<1)o.p[1]+=2.6*(1-u*u);else{o.p[1]+=.10*h*Math.abs(Math.exp(-9*d)*Math.sin(d*19));o.rz+=wobble(t,t0,.05)*(it.i%2?1:-1)}}
   else if(v=='comes down'||v=='swings in'){const D=num(x.in,.5),u=(d+D)/D;if(u<=0)o.on=false;else{const e=eo(u,3);if(v=='comes down'){o.p[1]+=(1-e)*(VH*.6+h);o.rz+=.12*Math.exp(-1.8*Math.max(0,d+D*.4))*Math.sin((d+D)*5.2)}else o.rz+=dir*1.7*Math.cos(Math.min(1,u)*Math.PI/2)-dir*.14*Math.exp(-3*Math.max(0,d))*Math.sin(Math.max(0,d)*6)}}
   else if(v=='slides in'){const u=(d+.26)/.32;if(u<=0)o.on=false;else{const e=1-eo(u,3);if(x.from=='front')o.p[2]+=3.6*e;else if(x.from=='back')o.p[2]-=5*e;else o.p[0]+=dir*W2*e;o.ry+=(it.i%2?.5:-.5)*e;o.rz+=wobble(t,t0+.03,.05)}}
   else if(v=='grows'){const u=(d+.06)/num(x.in,.34);if(u<=0)o.on=false;else o.s*=u>=1?1:eo(u,3)*(1+.22*Math.sin(Math.PI*cl(u)))}
   else if(v=='pops in'){const u=(d+.12)/.24;if(u<=0)o.on=false;else{o.s*=mix(1.6,1,eo(u,3));o.a*=cl(u*4);o.rz+=wobble(t,t0+.05,.08)}}
   else if(v=='rises'){const D=num(x.in,.5),u=(d+D*.7)/D;if(u<=0)o.on=false;else o.p[1]-=(1-eo(u,3))*(h*1.1+(r.world=='paper'&&r.ground!='wall'?0:1.8))}
   else if(v=='fades in'){const u=(d+.1)/num(x.in,.4);if(u<=0)o.on=false;o.a*=cl(u)}
   else if(v=='floats in'){const D=num(x.in,1.1),u=(d+D)/D;if(u<=0)o.on=false;else{const e=1-(1-Math.pow(1-cl(u),2.4));o.p[0]+=dir*W2*e;o.p[1]-=(x.from=='below'?2.4:.7)*e;o.ry+=1.1*e*dir;o.rz-=.6*e*dir}}
   else if(v=='flies in'){const u=(d+.30)/.34;if(u<=0)o.on=false;else{const e=1-eo(u,3);o.p[2]+=5.2*e;o.rx+=1.4*e;o.rz+=.8*e*dir}}
   return}
  if(d<=0&&v!='hits')return;const D=num(x.in,.5);
  if(v=='sinks'){o.sy*=1-.09*Math.exp(-6.5*d)*Math.sin(d*13)-.012*cl(d*8)}
  else if(v=='rocks'){const e=eo(d/.24,3)*(1-sst(D+.25,D+.55,d));o.rx-=.48*e;o.pz=-.26;o.rx+=.03*Math.sin(Math.max(0,d-.2)*15)*e-.03*Math.exp(-9*Math.max(0,d-D-.55))*Math.sin(Math.max(0,d-D-.55)*20)}
  else if(v=='shakes'){o.rz+=.10*num(x.by,1)*Math.exp(-3.2*d)*Math.sin(d*28)}
  else if(v=='swings'){o.rz+=num(x.by,14)*RAD*Math.exp(-1.6*d)*Math.sin(d*5.6)}
  else if(v=='jumps'){const u=d/.34;o.p[1]+=h*.30*(u<1?4*u*(1-u):.25*Math.abs(Math.sin((u-1)*5))*Math.exp(-3*(u-1)));o.sy*=1+(u<1?.05*Math.sin(u*6.28):0)}
  else if(v=='turns'){o.ry+=num(x.by,180)*RAD*eio(d/D)}
  else if(v=='tips over'){const u=cl(d/.42);o.rz-=dir*(Math.PI/2)*Math.min(1,u*u*1.02)-dir*.05*Math.exp(-6*Math.max(0,d-.42))*Math.sin(Math.max(0,d-.42)*22)}
  else if(v=='moves'){const e=eio(d/D),q=x['to map']?null:spot(r,x.to||[50,50],num(it.q.near,0),!!it.q.air||hanging||r.ground=='wall'||r.world!='paper').p;if(q){const off=it.n>1&&!x.who?v3.s(it.p,r.items.find(z=>z.q==it.q).p):[0,0,0];o.p=v3.m(o.p,v3.a(q,off),e)}}
  else if(v=='grows to'){o.s*=mix(1,num(x.size,1.5),d/D<1?eo(d/D,4)*(1+.08*Math.sin(Math.PI*cl(d/D))):1)}
  else if(v=='lifts off'||v=='drifts'){const w=d,q=k=>rnd(it.i*7+k+3)-.5;const up=v=='drifts'?0:num(x.up,14)/100*VH;o.p[1]+=up*(1-Math.exp(-1.6*w))+.03*Math.sin(w*1.7+it.i*2);o.rx+=q(1)*1.0*(1-Math.exp(-.8*w))+.06*Math.sin(w*1.1+it.i);o.rz+=q(2)*.9*(1-Math.exp(-.8*w))+.05*Math.sin(w*.9+it.i*1.7);o.ry+=q(3)*.8*w}
  else if(v=='flies up'){const w=d,q=k=>rnd(it.i*7+k)-.5;o.p[1]+=(3.4+3*rnd(it.i+40))*Math.pow(w,1.9);o.rx+=q(1)*4*w;o.rz+=q(2)*3.6*w;o.p[2]+=(q(5)+.3)*2.4*w}
  else if(v=='falls'){o.p[1]-=.3*d+6.5*d*d;o.rz+=(it.i%2?1:-1)*(1.0*d+3.4*d*d);o.rx+=4*d;if(o.p[1]<-VH*1.4)o.on=false}
  else if(v=='flies at us'){const e=Math.pow(cl(d/num(x.in,.4)),1.8);o.p=v3.m(o.p,[0,.1,DIST-.25],e);o.rx+=1.4*e;if(d>num(x.in,.4))o.on=false}
  else if(v=='leaves'){const e=ei(d/num(x.in,.35),2.2);o.p[0]+=({left:-1,right:1}[x.to]??dir)*W2*1.2*e;if(x.to=='up')o.p[1]+=VH*e;if(e>=1)o.on=false}
  else if(v=='fades out'){o.a*=1-cl(d/D);if(o.a<=0)o.on=false}
  else if(v=='becomes'){const e=eio(d/D);for(const k in x)if(k!='in'&&k!='who'&&k!='each')if(k=='colour'){if(e>.5)o.colour=x[k]}else o.st[k]=mix(num(o.st[k],0),num(x[k],1),k=='tight'?ei(d/.13,2):e)}
  else if(v=='writes'){o.st.written=cl(d/.2)}});
 if(it.name=='slot machine')o.t=t;return o}
function objsOf(r,s,t,front){for(const it of r.items){if(!!it.q.front!=front)continue;const o=pose(r,it,t);if(!o.on)continue;const z=it.s*o.s,pv=o.pz?o.pz*it.s:0;const M=M4.c(M4.T(o.p[0],o.p[1],o.p[2]),M4.RY(o.ry),M4.T(0,0,pv),M4.RX(o.rx),M4.T(0,0,-pv),M4.RZ(o.rz),M4.S(z,z*o.sy,z));it.M=M;const far=r.world=='paper'?1:cl(1-(DIST-num(it.q.near,0)-DIST)*.0,.4,1);
  if(it.q.letters)s.objs.push({m:it.q.mesh,cut:1,tex:it.q.mesh.tex,M,col:colour(o.colour||it.colour,COL.white),a:o.a});
  else s.objs.push(...TH.objs(it.name,M,{colour:o.colour||it.colour,state:o.st,says:it.says||[],seed:it.seed,t:o.t??t,eye:s.eye,a:o.a,li:far,from:it.from,to:it.to2,trip:it.i}))}}

// ---------- letters
const BIGC={blue:{c:B0,c2:B1},white:{c:[.90,.91,.94],c2:[.70,.72,.77],lit:.3,sh:.55},grey:{c:[.62,.63,.67],c2:[.44,.46,.51],lit:.3,sh:.5},black:{c:INK},red:{c:lc('#d01e2a'),c2:lc('#8d0a18'),sh:.4}};
const bigs=r=>r.bigs;
function bigBox(b){const f=b.slanted===false?'s':'i',w=num(b.wide,60)/100*W;let z=fitW(b.text,f,w);z=Math.min(z,H*(UP?.30:.52));return{f,z,w:wid(b.text,f,z),x:num((b.place||[])[0],50)/100*W,y:num((b.place||[])[1],28)/100*H+z*.30}}
function drawBig(r,b,t,M){const q=bigBox(b),out=b.until!=null?1-lin(+b.until,+b.until+.12,t):1;if(out<=0)return;const c=r.dark&&(b.colour=='blue'||b.colour=='black')?BIGC.white:!r.dark&&(b.colour=='white')?BIGC.blue:BIGC[b.colour]||(r.dark?BIGC.white:BIGC.blue);hero(t,num(b.at,r.a),b.text,q.f,q.z,q.x,q.y,{from:1.27,M,o:{...c,a:out}})}
const cardBox=c=>{const h=num(c.tall,c.lines.length>1?15:9.5)/100*H,z1=c.lines.length>1?h*.44:h*.62,z2=h*.28,w=Math.max(wid(c.lines[0],c.lines.length>1?'s':'b',z1),c.lines[1]?wid(c.lines[1],'b',z2):0)+h*.42;return{h,z1,z2,w,x:num((c.place||[])[0],75)/100*W,y:num((c.place||[])[1],50)/100*H}};
function drawCard(c,k,t){const d=t-num(c.at,0),u=(d+.10)/.26;if(u<=0||c.until!=null&&t>+c.until+.1)return;const q=cardBox(c),e=eo(u,3);let M=M4.c(M4.T(q.x,q.y),M4.RZ(num(c.turn,k%2?1.2:-1)*RAD+wobble(t,num(c.at,0),.07)),M4.S(mix(1.5,1,e))),l=mix(3,1,cl(u)),sh=0;
 if(c.falls!=null&&t>+c.falls){const w=t-c.falls,s=k%2?1:-1;l=1+16*w;M=M4.c(M4.T(q.x+s*(60*w+140*w*w),q.y+90*w+2500*w*w,60*w),M4.RZ(s*(1.1*w+4*w*w)),M4.RX(5.2*w*s),M4.RY(2.6*w*s));sh=-.35*Math.abs(Math.sin(5.2*w))}
 else if(c.line){const x1=c.line[0]/100*W,y1=c.line[1]/100*H,x0=q.x+(x1<q.x?-1:1)*q.w/2,g=eo((d+.02)/.22,3),L=Math.hypot(x1-x0,y1-q.y)*g,an=Math.atan2(y1-q.y,x1-x0);for(const s of [1,0])boxq(M4.c(M4.T(x0,q.y),M4.RZ(an)),0,-2,L,4,s?{c:[0,0,0],a:.35,soft:5}:{c:[.95,.96,.98]})}
 card(M,q.w,q.h,{a:cl(u*4),lift:l,seed:k*.7+.2,shade:sh});const two=c.lines.length>1;word(M,c.lines[0],two?'s':'b',q.z1,-q.w/2+q.h*.2,two?-q.h*.02:q.z1*.35,{c:INK,a:cl(u*4)});if(two)word(M,c.lines[1],'b',q.z2,-q.w/2+q.h*.21,q.h*.34,{c:lc('#4a4b52'),a:cl(u*4)})}
function drawMarks(m,t){const u=(t-num(m.at,0)+.05)/.25;if(u<=0||m.until!=null&&t>+m.until)return;const e=eo(u,4),z=mix(1.6,1,e),b=m.box.map((v,i)=>v/100*(i%2?H:W)),w=(b[2]-b[0])/2*z,h=(b[3]-b[1])/2*z,l=H*.033,th=H*.0046,M0=M4.T((b[0]+b[2])/2,(b[1]+b[3])/2);for(const s of [[1,1],[-1,1],[-1,-1],[1,-1]])for(const k of [1,0]){const M=M4.c(M0,M4.S(s[0],s[1],1)),o=k?{c:[0,0,0],a:cl(u*4)*.35,soft:5}:{c:[.95,.96,.98],a:cl(u*4)};boxq(M,w-l,h-th,l,th,o);boxq(M,w-th,h-l,th,l-th,o)}}
const wordBlocks=r=>(WORDS[r.n]||[]).filter(b=>b.lines&&b.lines.length);
function blockGeo(b){const z=num(b.size,7)/100*H,x=num(b.place[0],50)/100*W,y=num(b.place[1],80)/100*H;return b.lines.map((l,i)=>({ws:l.map(w=>[w[0],w[1],w[2]?'i':'b']),x,y:y+z*(.88+1.2*i),z}))}
function drawWords(r,t){const L=wordBlocks(r);L.forEach((b,k)=>{const nx=L[k+1],e0=nx?nx.lines[0][0][1]-.13:null,end=b.until!=null?(e0!=null?Math.min(e0,+b.until):+b.until):e0;if(end!=null&&t>end+.12||t<b.lines[0][0][1]-.06)return;for(const g of blockGeo(b))line(t,g.ws,g.x,g.y,g.z,{al:{left:'l',center:'c',right:'r'}[b.align]||'c',dark:!r.dark,out:end??undefined,outd:.06})})}

// ---------- the rows
const ROWS=PLAN.map(p=>{const sc=SCENES[p.n]||{},r={...p,sc};r.face=faceOf(p);const how=p.speaker.how;r.page=how!='full';r.world=sc.world||(how=='full'?'room':'paper');if(how=='full'&&r.world!='night')r.world='room';if(how!='full'&&r.world=='room')r.world='paper';r.ground=sc.ground||(r.world=='paper'?((sc.things||[]).some(q=>q.thing&&!q.air)?'floor':'wall'):'');r.dark=r.world!='paper';
 let B=sc.big?[].concat(sc.big).filter(b=>b&&b.text):[];r.bigs=B;return r});
const rowAt=t=>ROWS.find(r=>t<r.b-.004)||ROWS[ROWS.length-1];
const busy=(r,t)=>r.fast.some(q=>t>q-.32&&t<q+.40);
function drawRow(r,tt,t){const near=r.page&&r.world=='paper'?mix(r.kin?1:1.9,1,eo((tt-r.a+.004)/.42,4)):1;
 const B=bigs(r),full_=r.speaker.how=='full';let s=null,VP=null;
 if(full_){const v=viewOf(r,tt),dk=hasPers&&(B.some(b=>!b.front)||r.items.some(i=>!i.q.front)),nt=r.world=='night'?sst(r.a,r.a+.5,tt):0,lo=num(r.sc.light,dk?.62:.9),rm=v3.k([1,1.01,1.03],r.sc.light!=null||dk?mix(1,lo,sst(r.a-.05,r.a+.25,tt)):lo+.06);
  foot(v,{room:rm,bot:.42});if(nt>0)full(pSky,{uE:[H*2.8,H*3.7,0,0],uS:[0,30*(tt-r.a),0],uAlt:1,uA:nt});
  for(const b of B)if(!b.front)drawBig(r,b,tt);
  if(r.items.length){s=sceneOf(r,tt);objsOf(r,s,tt,false);if(s.objs.length)VP=scene(s)}
  if(hasPers)foot(v,{out:1,bot:.42,spill:nt*.8});
  if(r.items.some(i=>i.q.front)){s=sceneOf(r,tt);objsOf(r,s,tt,true);if(s.objs.length)scene(s)}
  for(const b of B)if(b.front)drawBig(r,b,tt)}
 else{if(r.world=='paper')full(pBack,{uC:[.708,.706,.716],uCam:[W/2*(1-near),H/2*(1-near),near,0],uT:.6});
  else if(r.world=='night'){const d=tt-r.a,e=r.sc.earth;full(pSky,{uE:[e===false?H*2.8:num(e,84)/100*H-6*d,H*4,30*d,e===false?0:1],uS:[14*d,-4*d,0],uAlt:1,uA:1})}
  s=sceneOf(r,tt,near);objsOf(r,s,tt,false);VP=scene(s);const w=r.items.find(i=>i.name=='station window'&&i.M);if(w){const h=TH.hole('station window',w.M),c=toPx(s,[w.M[12],w.M[13],w.M[14]]),big=(w.tall/2)*H/VH*s.k.zoom,vz=Math.max(least*.62,Math.min(2,big*2/H*1.05)),f=r.face;hole(VP,h,{z:vz,x:f[0]+f[2]/2+(W/2-c[0])/vz,y:f[1]+f[3]*.75+(H/2-c[1])/vz},1-sst(H*.55,H*1.0,big))}
  for(const b of B){const q=bigBox(b);if(b.front||r.world!='paper'&&!r.items.length)drawBig(r,b,tt);else if(r.ground=='wall')inScene(VP,planeM(s,DIST*1.0+.27),()=>drawBig(r,b,tt));else{const yb=(q.y+q.z*.14)/H*100,S0=spot(r,[50,Math.min(99,yb)],-.9),d=Math.min(DIST+.9,S0.d*.96);inScene(VP,planeM(s,d),()=>drawBig(r,b,tt))}}
  if(r.items.some(i=>i.q.front)){const f=sceneOf(r,tt,near);f.floor=false;f.a=.999;objsOf(r,f,tt,true);if(f.objs.length)scene(f)}
  if(r.speaker.how!='away'&&hasPers)foot(pageView(r,tt),{out:1,bw:r.world=='paper'?1:0,edge:1,fade:.985,sharp:.4,sides:UP?150:60})}
 for(const m of r.sc.marks||[])drawMarks(m,tt);(r.sc.cards||[]).forEach((c,k)=>drawCard(c,k,tt));drawWords(r,tt)}
const SHIFT={'whip left':[-1,0],'whip right':[1,0],'whip up':[0,-1],'whip down':[0,1]};
function postOf_(r,t){const i=ROWS.indexOf(r),nx=ROWS[i+1],o={def:0,flash:0,vig:r.dark?.34:.42,halo:r.world=='night'?.10:r.dark?.045:.02,gr:r.dark?.016:.012,sx:0,sy:0,vx:0,vy:0,zoom:0,white:0},d=t-r.a,e=nx?nx.a-t:9;
 if(r.comes=='flash'&&i)o.flash=.19*Math.pow(1-cl(d/.27),1.6);if(r.page&&r.world=='paper'&&!r.kin)o.def=24*Math.pow(1-cl(d/.27),2);
 let q=SHIFT[r.comes];if(q&&i){const f=u=>-Math.pow(1-cl(u/.22),3),a=f(d),v=Math.abs(f(d+.017)-f(d-.017));o.sx=q[0]*a*W*.9;o.sy=q[1]*a*H*.9;o.vx=q[0]?v*W*.9:0;o.vy=q[1]?v*H*.9:0}
 q=nx&&SHIFT[nx.comes];if(q&&e<.17){const f=u=>Math.pow(1-cl(u/.17),3),a=f(e),v=Math.abs(f(e-.017)-f(e+.017));o.sx=q[0]*a*W*1.1;o.sy=q[1]*a*H*1.1;o.vx=q[0]?v*W*1.1:0;o.vy=q[1]?v*H*1.1:0}
 if(nx&&nx.comes=='dive'&&e<.24){const u=1-e/.24;o.zoom=1.1*u*u*u;o.def=14*u*u}if(r.comes=='dive'&&i&&!r.page)o.def=18*Math.pow(1-cl(d/.25),2);
 if(nx&&nx.comes=='block'&&e<.12)o.white=Math.pow(1-e/.12,2);if(r.comes=='block'&&i&&d<.14)o.white=1-d/.14;return o}
const SHOT=ROWS.map(r=>({row:r,a:r.a,b:r.b,shutter:.75,n:t=>{const drawn=r.items.length||r.page;if(!drawn)return r.fast.some(q=>t>q-.1&&t<q+.3)?10:1;return busy(r,t)||t<r.a+.4?84:48},post:t=>postOf_(r,t),draw:(tt,t)=>drawRow(r,cl(tt,r.a,r.b),t),prep:t=>footage(r,t)}));
const tinyC=mk(4,4);let lastF=-1;
async function footage(r,t){if(r.speaker.how=='away'&&!r.items.some(i=>i.name=='station window'))return;const f=TALK.at(cl(t,r.a+.001,r.b-.02));if(f==lastF)return;const [p,c]=await Promise.all([TALK.picture(f/TALK.fps),TALK.person(f/TALK.fps)]);upl(p,{t:tFoot});hasPers=!!c;upl(c||tinyC,{t:tPers});lastF=f}
window.ready=(async()=>{await fontsReady;floorMesh.m=makeFloor();const need=[];for(const r of ROWS)for(const q of r.sc.things||[]){if(q.letters){const f=q.slanted===false?'s':'i',z=440,c0=mk(8,8),x0=c0.getContext('2d');setF(x0,f,z);const w=x0.measureText(q.letters).width,p=z*.2,c=mk(w+2*p,z*1.12+2*p),x=c.getContext('2d');setF(x,f,z);x.fillStyle='#fff';x.fillText(q.letters,p,p+z*.86);const m=makeCut(c,c.width/z,.10,{base:1-(p+z*.86)/c.height});m.size=[w/z,.74,.10];q.mesh=m}else if(q.thing)need.push(q.thing)}
 for(const n of new Set(need))try{await TH.load([n])}catch(e){console.error(String(e.message||e))}
 ROWS.forEach((r,i)=>{prepThings(r);const p=ROWS[i-1];r.kin=!!(p&&p.page&&p.world==r.world&&r.comes=='cut'&&p.items.length&&r.items.length);r.fast=[...bigs(r).map(b=>num(b.at,r.a)),...(r.sc.cards||[]).flatMap(c=>[num(c.at,r.a),...(c.falls!=null?[+c.falls+.2,+c.falls+.5]:[])]),...r.items.flatMap(it=>it.acts.map(a=>num(a[1],r.a)+num((a[2]||{}).each,.06)*it.i)),...((r.sc.camera||{}).moves||[]).flatMap(m=>[num(m[0],r.a),num(m[0],r.a)+num((m[1]||{}).in,.7)*.6])]})})();
window.seek=async t=>{await window.ready;t=cl(t,0,TALK.seconds-.001);const r=rowAt(t),i=ROWS.indexOf(r),nx=ROWS[i+1],pv=ROWS[i-1];
 for(const [A,B,at] of [[r,nx,nx&&nx.a],[pv,r,r.a]])if(A&&B&&B.comes=='soft'&&Math.abs(t-at)<.12){lastF=-1;await gather2(cl(t,A.a,A.b-.01),SHOT[ROWS.indexOf(A)],cl(t,B.a+.001,B.b),SHOT[ROWS.indexOf(B)],sst(at-.12,at+.12,t));lastF=-1;return}
 await footage(r,t);gather(t,SHOT[i])};
// what stands where at a second, in percent
window.measure=async t=>{await window.ready;const r=rowAt(t),out=[],pc=(kind,name,x0,y0,x1,y1,front=true)=>out.push({kind,name,x0:Math.round(x0/W*1000)/10,y0:Math.round(y0/H*1000)/10,x1:Math.round(x1/W*1000)/10,y1:Math.round(y1/H*1000)/10,front});
 if(r.speaker.how!='away'){const v=r.speaker.how=='full'?viewOf(r,t):pageView(r,t),X=x=>(x-v.x)*v.z+W/2,Y=y=>(y-v.y)*v.z+H/2,F=TALK.faces.reduce((a,b)=>Math.abs(b[0]-t)<Math.abs(a[0]-t)?b:a,TALK.faces[0]||[0]);for(const f of F.slice(1))pc('face','face',X(f[0]),Y(f[1]),X(f[0]+f[2]),Y(f[1]+f[3]));pc('view','footage',X(0),Y(0),X(W),Y(H))}
 for(const b of bigs(r))if(t>=num(b.at,r.a)-.05&&(b.until==null||t<+b.until+.1)){const q=bigBox(b);pc('big',b.text,q.x-q.w/2,q.y-q.z*.74,q.x+q.w/2,q.y+q.z*.10,!!b.front)}
 const s=sceneOf(r,t),G={};for(const it of r.items){const o=pose(r,it,t);if(!o.on||o.a<.1)continue;const z=it.s*o.s,[w,h,d]=it.I.size,y0=it.I.origin=='hang'?-h:it.I.origin=='middle'?-h/2:0,M=M4.c(M4.T(...o.p),M4.RY(o.ry),M4.RX(o.rx),M4.RZ(o.rz),M4.S(z));let P=[];for(const a of [-w/2,w/2])for(const b of [y0,y0+h])for(const c of [-d/2,d/2])P.push(toPx({...s,...{}},M4.p(M,[a,b,c]).slice(0,3)));if(it.from&&it.to2)P=[toPx(s,it.from),toPx(s,it.to2)];const n=it.q.letters?'letters "'+it.q.letters+'"':it.name+(it.n>1?' '+(it.i+1):'');pc('thing',n,Math.min(...P.map(p=>p[0])),Math.min(...P.map(p=>p[1])),Math.max(...P.map(p=>p[0])),Math.max(...P.map(p=>p[1])),!!it.q.front)}
 (r.sc.cards||[]).forEach(c=>{if(t<num(c.at,0)||c.falls!=null&&t>+c.falls+.3||c.until!=null&&t>+c.until)return;const q=cardBox(c);pc('card',c.lines[0],q.x-q.w/2,q.y-q.h/2,q.x+q.w/2,q.y+q.h/2)});
 const L=wordBlocks(r);L.forEach((b,k)=>{const nx=L[k+1],end=b.until!=null?+b.until:nx?nx.lines[0][0][1]-.06:1e9;if(t>end||t<b.lines[0][0][1]-.05)return;for(const g of blockGeo(b)){let w=0;for(const q of g.ws)w+=wid(q[0],q[2],g.z*(q[2]=='i'?1.1:1))+.235*g.z;w-=.235*g.z;const x=b.align=='left'?g.x:b.align=='right'?g.x-w:g.x-w/2;pc('word',g.ws.map(q=>q[0]).join(' '),x,g.y-g.z*.78,x+w,g.y+g.z*.22)}});
 return out};
