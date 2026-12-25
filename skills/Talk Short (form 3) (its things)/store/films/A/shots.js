// The twenty rows of the plan. Every shot draws one part of the open shutter: draw(tt, t) with t = the second of the picture.
const ME={},SHOTS=[];const shot=(a,b,o)=>SHOTS.push(Object.assign({a,b},o));
const PG={key:{d:[-.62,1.15,.55],c:[.83,.82,.81],r:.10},sky:[.345,.345,.36],amb:[.05,.05,.052],pap:[.70,.70,.71]};
const BACKC=[.708,.706,.716];
const NG={key:{d:[-.62,.80,.50],c:[1.30,1.40,1.62],r:.10},sky:d=>[.05+.03*d[1],.065+.03*d[1],.11],amb:[.010,.014,.030],rim:{d:[.62,.20,-.70],c:[.10,.34,1.35]},env:1,floor:false};
const GREY=[.355,.355,.362],BLUE=[.040,.120,.500];
const seedOf=i=>.13+i*.117;
const flash=(t,a,k=.19)=>k*Math.pow(1-cl((t-a)/.27),1.6);
const nearK=(t,a,z0,d=.42)=>mix(z0,1,eo((t-a)/d,4));
const nearDef=(t,a,b=26,d=.27)=>b*Math.pow(1-cl((t-a)/d),2);
// footage. v = {z, x, y}: the point (x,y) of the footage stands in the middle; dx,dy move it on the screen
function foot(v,o={}){const k=v.k||1,z=v.z;const uV=[v.x-960/z-(v.dx||0)/z,v.y-540/z-(v.dy||0)/z,z];
 if(k!=1){uV[0]+=960/z*(1-1/k);uV[1]+=540/z*(1-1/k);uV[2]=z*k}
 use(pFoot,{F:tFoot,C:tPers,uV,uHas:hasPers&&!o.nomask?1:0,uOut:o.out||0,uBW:o.bw||0,uSharp:o.sharp??.35,uBot:o.bot??0,uA:o.a??1,uFade:o.fade||0,uRoom:o.room||[1,1,1],uPers:o.pers||[1,1,1],uSide:o.side||[0,1,0,0],uSat:o.sat||[1,1],uEdge:o.edge||0,uCon:o.con||0,uSpill:o.spill||0,uStreak:v.dx?1:0});gl.bindVertexArray(vaQ);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
const JR={room:[.66,.67,.70],pers:[1.05,1.02,.99],sat:[.84,1.04],bot:.56,con:.14};           // Jessica's room, a little darker than she is
const CR={room:[1.02,1.02,1.0],sat:[1.06,1.06],bot:.60,con:.42};                              // the station
const J=(v,o={})=>foot(v,{...JR,...o}),C=(v,o={})=>foot(v,{...CR,...o});
const P=(x,y,s=1,r=0)=>M4.c(M4.T(x,y),M4.RZ(r),M4.S(s));
const back=(k=1,cx=960,cy=540)=>full(pBack,{uC:BACKC,uCam:[cx*(1-k),cy*(1-k),k,0],uT:.6});
// a card of white paper, middle at the origin of M
function card(M,w,h,o={}){const a=o.a??1;if(a<=0)return;const l=o.lift??1;boxq(M4.c(M4.T(7*l,12*l),M),-w/2,-h/2,w,h,{c:[0,0,0],a:a*.55,soft:16*l+3});boxq(M4.c(M4.T(2,3),M),-w/2,-h/2,w,h,{c:[0,0,0],a:a*.5,soft:4});boxq(M,-w/2,-h/2,w,h,{c:o.c||[.86,.86,.85],a,pap:1+(o.seed||0),shade:o.shade||0})}
// a plane of picture points that hangs in a scene at distance d before its camera
function planeM(s,d){const f=v3.n(v3.s(s.tgt,s.eye)),r=v3.n(v3.x(f,[0,1,0])),u=v3.x(r,f),k=2*Math.tan(s.fov/2)*d/1080,o=v3.a(s.eye,v3.k(f,d));return M4.c([...r,0,...u,0,...v3.k(f,-1),0,...o,1],M4.S(k,-k,k),M4.T(-960,-540))}
function hole(VP,M,v,g,m=ME.hole,tx=null){gl.enable(gl.DEPTH_TEST);gl.disable(gl.BLEND);use(pHole,{uM:M,uVP:VP,uMode:0,uK:[0,0,0,0],uPath:tNone,F:tFoot,uV:[v.x-960/v.z,v.y-540/v.z,v.z],uGl:g,uCut:tx?1:0,uTex:tx||tNone});gl.bindVertexArray(m.va);gl.drawElements(gl.TRIANGLES,m.n,gl.UNSIGNED_INT,0);gl.disable(gl.DEPTH_TEST);over()}
const chairO=(i,M,o={})=>Object.assign({m:ME.chair,M,col:i==2?BLUE:v3.k(GREY,.86+.30*rnd(i+3)),seed:seedOf(i)},o);

// ===== ROW 1: never dreamed
const V1=t=>({z:1.085+.045*t/2.47,x:1010-6*t,y:530});
// the first picture: the blue chair hangs in the air beside her, as if that were nothing; it shoots up and leaves its place to the word
function chair1(t){const up=Math.max(0,t-1.0);return M4.c(M4.T(.690+.045*t,.065+.05*t+17*up*up,3.70),M4.RZ(-.62+.30*t-1.6*up),M4.RX(.50-.22*t-2.0*up),M4.RY(-.80+.45*t),M4.T(0,-.45,0))}
const S1={...NG,eye:[0,0,6],tgt:[0,0,0],fov:.6,c:[.7,0,3.7],r:1.6,a:.999,key:{d:[-.55,.70,.62],c:[1.30,1.30,1.28],r:.10},sky:d=>[.12,.135,.18],amb:[.04,.045,.06]};
shot(0,2.46,{n:t=>t<.98?56:t<1.40?128:t<1.75?16:1,shutter:.7,post:t=>({vig:.40,halo:.06}),draw(t){const v=V1(t);J(v,{room:[.30,.315,.36],sat:[.62,1.04]});
 if(t<1.38){const q=6.2832*hal(I+1,2),r=30*Math.sqrt(hal(I+1,3));scene({...S1,noshadow:1,shift:[92+r*Math.cos(q),74+r*Math.sin(q)],objs:[chairO(2,chair1(t),{li:0,a:.42})]});scene({...S1,objs:[chairO(2,chair1(t))]})}
 const g={c:[.80,.81,.84],c2:[.56,.58,.63],lit:.35,sh:.55,shb:26};
 hero(t,1.153,'never','s',238,376,452,{from:1.25,o:{...g,c2:[.74,.75,.79]}});hero(t,1.353,'dreamed','i',214,1514,452,{from:1.25,o:{...g,c:[.90,.91,.94]}});
 J(v,{out:1,spill:.8});
 const lx=376-wid('never','s',238)/2+8,rx=1514-wid('dreamed','i',214)/2+10;line(t,[['This',-1],['is',-1]],lx,196,124);line(t,[['something',.44],['that',.66],['we',.99]],lx,300,88);line(t,[['could',1.67],['happen.',1.93]],rx+70,596,96)}});

// ===== ROW 2: her name
const PATCH=[[2.467,1129,795],[2.6,1131,796],[2.733,1122,796],[2.9,1119,796],[3.067,1122,803],[3.2,1129,802],[3.333,1131,803],[3.5,1132,804],[3.667,1142,804],[3.8,1142,803],[3.933,1140,804],[4.06,1137,803]];
const patch=t=>{let i=0;while(i<PATCH.length-2&&PATCH[i+1][0]<t)i++;const a=PATCH[i],b=PATCH[i+1],u=sst(a[0],b[0],t);return[mix(a[1],b[1],u),mix(a[2],b[2],u)]};
const whip=(t,b,d,k)=>{const u=lin(b-d,b,t);return k*u*u*u};
shot(2.46,4.015,{n:t=>t>3.86?72:(t>2.56&&t<3.2)?16:1,shutter:.8,post:t=>({flash:flash(t,2.467),vig:.30,halo:.05}),draw(t){const wx=whip(t,4.03,.18,-2900);const v={z:1.2+.012*(t-2.467),x:1112,y:562,dx:wx};J(v);
 const X=x=>(x-v.x)*v.z+960+wx,Y=y=>(y-v.y)*v.z+540;const pt=patch(t),cx=X(pt[0]),cy=Y(pt[1]);
 const u=(t-2.60)/.25;if(u>0){const e=eo(u,4),z=mix(1.7,1,e),w=128*z,h=88*z,l=36,th=5,a=cl(u*4);const M=P(cx,cy,1,.095*e);for(const s of [[1,1],[-1,1],[-1,-1],[1,-1]]){const m=M4.c(M,M4.S(s[0],s[1],1));for(const sh of [1,0]){const o=sh?{c:[0,0,0],a:a*.35,soft:5}:{c:[.95,.96,.98],a};boxq(m,w-l,h-th,l,th,o);boxq(m,w-th,h-l,th,l-th,o)}}}
 const q=eo((t-2.80)/.20,3);const x0=cx+132,y0=cy-26,x1=1352+wx,y1=560;if(q>0){const L=Math.hypot(x1-x0,y1-y0)*q,an=Math.atan2(y1-y0,x1-x0);boxq(P(x0,y0,1,an),0,-2,L,4,{c:[0,0,0],a:.35,soft:5});boxq(P(x0,y0,1,an),0,-1.6,L,3.2,{c:[.95,.96,.98]})}
 const c=eo((t-2.92)/.26,4);if(c>0){const w=492,h=168;const M=M4.c(M4.T(1352+wx+w/2*c+0,528),M4.RY((1-c)*-1.35),M4.RZ(-.012));card(M,w,h,{a:cl(c*3),seed:.4});word(M,'Jessica Meir','s',74,-w/2+30,-4,{c:INK,a:cl(c*3)});word(M,'first flight: September','b',47,-w/2+32,54,{c:lc('#4a4b52'),a:cl(c*3)})}
 const X2=1352+wx;line(t,[['when',2.44],['we',2.59],['first',2.80,'i']],X2,150,88);line(t,[['started',3.04],['training',3.27]],X2,250,88);line(t,[['together,',3.59]],X2,350,88)}});

// ===== ROWS 3 and 4: eight chairs, a joke, and they fly
const PLACE3=i=>[(i-3.5)*.480,.062*(i-3.5)*(i-3.5)-.35,-(i-3.5)*.115];
const LIFT=[9.50,9.02,8.62,9.53,9.47,9.52,9.20,9.55];
function chair34(i,t){const [x,z,yaw]=PLACE3(i);let y=0,rx=0,rz=0,sy=1,ry=yaw,dx=0,dz=0;
 const land=4.10+i*.05,u=(t-(land-.17))/.17;if(u<1){y=2.4*(1-Math.max(0,u)**2);if(u<0)y=99}else{y=.07*Math.abs(ring(t,land,19,9));rz=.05*(i%2?1:-1)*ring(t,land,17,8)}
 const sa=5.36+rnd(i)*.07;sy-=.075*Math.max(0,ring(t,sa,13,6.5))+.010*sst(sa,sa+.1,t);
 if(i==5){const a=t<6.48?0:.50*eo((t-6.48)/.24,3)*(1-sst(7.22,7.52,t))+.085*Math.sin((t-6.7)*15)*sst(6.66,6.75,t)*(1-sst(7.2,7.45,t));rx=-a+.035*ring(t,7.52,20,9)*-1}
 if(i==4||i==6)rz+=.050*ring(t,6.62,26,3.6)*(i==4?1:-1);
 const L=LIFT[i];if(t>L){const w=t-L,m=Math.max(0,t-9.53);y+=.20*(1-Math.exp(-2.2*w))*(i==2?1.5:1)+.05*w+(1.9+2.6*rnd(i+40))*Math.pow(m,1.45);const s=k=>rnd(i*7+k)-.5;rx+=s(1)*1.1*w+s(1)*4.2*m;rz+=s(2)*.9*w+s(2)*3.6*m;ry+=s(3)*1.0*w+s(3)*3*m;dx=s(4)*1.2*m;dz=s(5)*1.4*m;
  if(i==2){rx=-.30*sst(0,.7,w)-.7*m;rz=.16*sst(0,.8,w)+.5*m;ry=yaw+.5*w}
  if(i==6){const p=ei((t-9.60)/.42,2.1);dx=mix(0,-.55,p);dz=mix(0,4.6,p);y+=.10*p;rx+=1.4*p}}
 return M4.c(M4.T(x+dx,y,z+dz),M4.RY(ry),M4.RZ(rz),M4.T(0,.45,-(i==5?.262:0)*(t<8?1:0)),M4.T(0,t<8?-.45:0,0),M4.RX(rx),M4.T(0,t<8?0:-.45,(i==5?.262:0)*(t<8?1:0)),M4.S(1,sy,1))}
function cover(t){ // the chair that turns into the camera
 if(t<9.84||t>10.27)return;let z,x,y,r,rx;if(t<=10.09){const u=(t-9.84)/.23;const e=Math.pow(cl(u),1.5);z=-Math.exp(mix(Math.log(3.4),Math.log(.115),e));x=mix(.9,.0,eo(u,2));y=mix(-.7,.0,eo(u,2));r=mix(1.5,.10,e);rx=mix(-.6,Math.PI/2,eo(u,2))}else{const u=(t-10.09)/.16;z=-mix(.115,.20,u);x=-mix(0,.62,u*u*.6+u*.4);y=mix(0,.30,u*u);r=mix(.10,-.7,u);rx=Math.PI/2-.5*u}
 scene({...PG,floor:false,a:.999,near:.01,eye:[0,0,0],tgt:[0,0,-1],fov:.95,c:[x,y,z],r:1.2,objs:[chairO(4,M4.c(M4.T(x,y,z),M4.RZ(r),M4.RX(rx),M4.T(0,-.45,0)))]})}
function cam34(t){const e=eio((t-7.93)/.62),d=t-4.02;const s={...PG,eye:v3.m([.25+.05*d,2.10-.02*d,6.0-.05*d],[.10,.40,4.15-.10*(t-8.5)],e),tgt:v3.m([.12,.36,0],[0,mix(.62,1.02,sst(8.4,9.9,t)),0],e),fov:mix(.555,.665,e),c:[0,1.0,.6],r:3.7,shift:[mix(296,0,e),mix(76,0,e)],ap:.012,fd:5.2};
 const k=nearK(t,4.02,2.1,.42);s.fov=2*Math.atan(Math.tan(s.fov/2)/k);s.k=k;s.shift[0]+=1500*Math.pow(1-cl((t-4.015)/.24),3);return s}
shot(4.015,10.085,{n:t=>t<4.6||t>9.5?96:(t>6.45&&t<6.9)||(t>7.9&&t<8.6)?72:48,shutter:.7,post:t=>({def:nearDef(t,4.02),vig:.42,halo:.02,gr:.012}),draw(t){
 const s=cam34(t);back(1);s.objs=[];for(let i=0;i<8;i++)s.objs.push(chair34(i,t)[13]>50?null:chairO(i,chair34(i,t)));const VP=scene(s);
 // the word stands in the air between the chairs
 if(t>9.45)inScene(VP,planeM(s,4.0),()=>hero(t,9.56,'flying','j',556,960,668,{from:1.28,d:.30,creep:.10,o:{lit:.15}}));
 // she, cut out of her picture, in black and white
 const sl=ei((t-7.95)/.26,2.2);if(t<8.12&&sl<1){const z=.735,e=eo((t-4.02)/.5,4);const kk=(1+.30*(s.k-1))*(1+.006*(t-4.02)),x=332+360*Math.pow(1-cl((t-4.015)/.24),3);const v={z,x:955+(960-332)/z,y:1078-(1062-540)/z-6*(t-4)/z,k:kk,dx:-760*sl+(x-960)/kk+628};foot(v,{out:1,bw:1,edge:1,fade:.985,pers:[.98,.98,1],sharp:.5,a:1})}
 const K=P(0,0,1);
 if(t<8){const O={dark:1,al:'l'};line(t,[['all',4.05],['eight',4.25],['of',4.45],['us,',4.59]],706,236,74,{...O,out:5.92,outd:.05});line(t,[['we',5.19],['sat',5.34],['there',5.56]],706+wid('all eight of us, ','b',74)+22,236,74,{...O,out:5.92,outd:.05});
  line(t,[['there',6.02],['was',6.08],['actually',6.14],['a',6.30]],706,206,74,O);hero(t,6.473,'joke','i',268,948,390,{from:1.28,o:{gw:480}});line(t,[['made',6.70],['one',6.85],['day',7.13]],1200,384,74,O)}
 if(t>=8){line(t,[['talking',8.07],['about',8.32]],960,196,80,{dark:1,al:'c',out:8.53});line(t,[['if',8.62],['we',8.81],['could',8.88],['actually',9.0],['end',9.26],['up',9.38]],960,196,80,{dark:1,al:'c'});line(t,[['together.',9.74]],960,900,96,{dark:1,al:'c'})}
 cover(t)}});

// ===== ROW 5: many rookies, then one
const LAB=[[10.64,1530,336,-.055],[10.88,1636,474,.045],[11.14,1500,608,-.03],[11.38,1652,740,.06]];
shot(10.085,12.62,{n:t=>t<10.26?72:(t>11.85&&t<12.62)?40:t>10.55?16:1,shutter:.8,post:t=>({vig:.30,halo:.045}),draw(t){const v={z:1.165+.010*(t-10.1),x:1086,y:488};J(v);
 LAB.forEach(([t0,x,y,r],i)=>{const u=(t-t0)/.24;if(u<=0)return;const e=u<1?1+2.2*Math.pow(u-1,3)+1.2*Math.pow(u-1,2):1,z=mix(1.5,1,cl(e,0,1.2));let M,l=mix(3,1,cl(u)),a=cl(u*4),sh=0;const f0=11.90+[.0,.055,0,.105][i];
  if(i!=2&&t>f0){const w=t-f0,s=i==1?1:-1;const yy=y+90*w+2500*w*w,an=r+s*(1.1*w+4.0*w*w);l=1+16*w;M=M4.c(M4.T(x+s*(60*w+140*w*w),yy,60*w),M4.RZ(an),M4.RX(5.2*w*(i%2?1:-1)),M4.RY(2.6*w*s));sh=-.35*Math.abs(Math.sin(5.2*w))}
  else M=M4.c(M4.T(x,y),M4.RZ(r+(i==2?.10*ring(t,12.02,16,5):0)+.09*ring(t,t0,24,9)),M4.S(z));
  card(M,376,132,{a,lift:l,seed:i*.7+.2,shade:sh});word(M,'rookie','b',104,-wid('rookie','b',104)/2,36,{c:INK,a})});
 const O={out:11.58,outd:.06};line(t,[['And',10.14],['usually,',10.30],['you',10.64],["don't",10.78]],1236,122,84,O);line(t,[['have',10.88],['many',11.14],['rookies',11.38,'i']],1236,218,84,O);line(t,[['in',11.66],['the',11.80],['same',11.90]],1236,122,84);line(t,[['flight.',12.08]],1236,218,84);cover(t)}});

// ===== ROWS 6, 7, 8: disbelief; the chairs behind her; for us
const FL=[[1.17,-.10,2.5,-.55,.18,-.16],[-1.55,.62,1.2,.8,-.3,.35],[-1.85,-.72,.3,2.6,.5,-.5],[1.85,1.30,-.8,2.2,-.6,.8],[-3.1,1.35,-2.0,1.2,.9,.3],[-3.10,-1.95,-1.4,3.6,.4,-.7],[-.55,1.95,-3.2,.5,1.4,.6],[-3.6,-.3,-4.4,4.4,-.7,1.1]];
const V68=t=>{const a=sst(14.93,16.25,t),b=eo((t-17.27)/.42,3);let z=mix(1.22+.021*(t-12.63),1.055,a),x=mix(998,992,a),y=mix(456,528,a);z=mix(z,1.32,b);x=mix(x,1058,b);y=mix(y,436,b);return{z,x,y}};
const TITLE='';
shot(12.62,19.04,{n:t=>t<14.93||t>17.75&&t<18.88?1:t>17.2?72:64,shutter:.7,post:t=>({flash:flash(t,12.633),vig:mix(.30,.42,sst(15,16,t)*(1-sst(17.25,17.6,t))),halo:.05}),draw(t){const v=V68(t);const nt=sst(14.96,16.05,t)*(1-sst(17.27,17.62,t));
 J(v,{room:v3.k(JR.room,1)});
 if(nt>0){full(pSky,{uE:[3000,4000,0,0],uS:[0,40*(t-15),0],uAlt:1,uA:nt});
  const up=Math.max(0,t-17.22);const s={...NG,eye:[0,0,6],tgt:[0,0,0],fov:.6,c:[0,0,0],r:5.4,ap:.020,fd:3.6,a:.999,objs:[]};
  FL.forEach((q,k)=>{const on=k==0?16.60:15.30+.16*k,l=eo((t-on)/.42,3)*(1-sst(17.42,17.58,t));if(l<=0)return;const w=t-15,far=cl((3-q[2])/8);const rise=(k==0?26:17+5*rnd(k))*up*up;
   s.objs.push({m:ME.chair,M:M4.c(M4.T(q[0]+.03*Math.sin(w*.8+k),q[1]+.45+.05*Math.sin(w*.9+k*2)+.05*w+rise,q[2]),M4.RY(q[3]+.16*w),M4.RX(q[4]+.13*w),M4.RZ(q[5]+.10*w),M4.T(0,-.45,0)),col:k==0?BLUE:v3.k(GREY,.9),seed:seedOf(k==0?2:k+8),a:l,li:mix(1.0,.42,far)*(k==0?.95*l+.6*Math.exp(-6*Math.max(0,t-16.68)):l)})});
  s.objs.sort((a,b)=>a.M[14]-b.M[14]);scene(s)}
 if(nt>0||t>14.9)foot(v,{...JR,out:1,spill:nt,pers:v3.m(JR.pers,[.92,.95,1.02],nt),bot:mix(.56,.66,nt)});
 // row 6
 if(t<15){const x=1262,O={out:14.80};line(t,[['We',12.76],["couldn't",12.87],['believe',13.13]],x,352,84,O);line(t,[['that',13.37],['this',13.55],['would',13.69]],x,448,84,O);line(t,[['actually',13.85],['be',14.15]],x,544,84,O);line(t,[['happening.',14.33,'i']],x-4,668,112,O)}
 // row 7
 else if(t<17.4){const x=1430,O={out:16.08,outd:.05},Q={out:17.24};line(t,[['I',14.98],['still',15.33],['kind',15.41],['of',15.63]],x,776,84,O);line(t,[["can't",15.71],['believe',15.92]],x,872,84,O);line(t,[['that',16.13],["we'll",16.29],['all',16.43],['be',16.55]],x,776,84,Q);line(t,[['up',16.69],['there',16.81]],x,872,84,Q);line(t,[['together.',16.93,'i',1.2]],x-4,986,84,Q)}
 // row 8
 if(t>17.4)line(t,[['for',17.58,'b'],['us,',17.67,'i',1.08]],1398,560,150,{al:'l',sh:.5});
 const w=lin(18.90,19.045,t);if(w>0){const h=1180*w*w*(3-2*w);boxq(M4.I(),-40,1080-h,2000,1300,{c:[0,0,0],a:.6,soft:46});boxq(M4.I(),-40,1080-h,2000,1300,{c:[.80,.80,.81],pap:3})}}});

// ===== ROW 9: the dream behind that dream
const D9={w:3.3,b:7.2,W:8.5};
function buildWords(){const mkW=(s,f,z,sp)=>{const c=mk(8,8),x=c.getContext('2d');setF(x,f,z,sp);const w=x.measureText(s).width;const p=z*.18;c.width=Math.ceil(w+2*p);c.height=Math.ceil(z*1.12+2*p);const y=c.getContext('2d');setF(y,f,z,sp);y.fillStyle='#fff';y.fillText(s,p,p+z*.86);return{c,base:1-(p+z*.86)/c.height,z,w}};
 const a=mkW('dream','s',560,.055),b=mkW('dream','i',640,.012);D9.a=a;D9.bc=b;const wa=D9.w*a.c.width/(a.c.width-2*.18*560),wb=D9.W*b.c.width/(b.c.width-2*.18*640);
 ME.w1=[];{const sc=D9.w/a.w;for(const [s,u] of [['dre',0],['am',1]]){const m=mkW(s,'s',560,.055),h=makeCut(m.c,m.c.width*sc,.26,{base:m.base});const x0=-D9.w/2+(u?a.w-m.w:0)*sc;h.x=x0+m.w*sc/2;ME.w1.push(h);if(u)D9.gap=x0-.015*560*sc}}ME.w2=makeCut(b.c,wb,.42,{base:b.base});
 // the field inside the d of the blue word: where the camera goes through
 const g=8,c=b.c,W_=Math.floor(c.width*.3/g),H_=Math.floor(c.height/g),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,F=new Uint8Array(W_*H_);const q=[0];while(q.length){const i=q.pop();if(F[i])continue;const x=i%W_,y=(i-x)/W_;if(d[(y*g*c.width+x*g)*4+3]>60)continue;F[i]=1;if(x)q.push(i-1);if(x<W_-1)q.push(i+1);if(y)q.push(i-W_);if(y<H_-1)q.push(i+W_)}
 let sx=0,sy=0,n=0;for(let i=0;i<W_*H_;i++){const x=i%W_,y=(i-x)/W_;if(!F[i]&&d[(y*g*c.width+x*g)*4+3]<60&&x<W_-2){sx+=x*g;sy+=y*g;n++}}D9.h=[((sx/n)/c.width-.5)*wb,(1-(sy/n)/c.height-b.base)*ME.w2.h,-D9.b];D9.n=n;
 const k=mk(c.width/2,c.height/2),kx=k.getContext('2d');kx.scale(.5,.5);kx.fillStyle='#fff';for(let i=0;i<W_*H_;i++){const x=i%W_,y=(i-x)/W_;if(!F[i]&&d[(y*g*c.width+x*g)*4+3]<60&&x<W_-2){kx.beginPath();kx.arc(x*g+g/2,y*g+g/2,17,0,7);kx.fill()}}ME.win=upl(k);const q2=new Geo();q2.grid(1,1,(u,v)=>[[(u-.5)*wb,(1-v)*ME.w2.h-b.base*ME.w2.h,0],[0,0,1],[9,0,u,v]]);ME.winq=q2.done()}
const V10=t=>({z:1.12+.012*(t-21.15),x:1000,y:500});
const cap10=t=>{const x=1290;line(t,[['because',21.31],['we',21.43]],x,300,84);line(t,[['all',21.63],['know',21.79]],x,396,84);line(t,[['each',21.97],['other',22.12]],x,492,84);line(t,[['so',22.42],['well,',22.53,'i',1.2]],x,604,96)};
function cam9(t){const e=eio((t-19.60)/.84);const A=[-.04,.12,4.30-.12*(t-19.05)],G=[D9.gap,.36,.10],B=[0,1.35,-1.75-.10*(t-20.4)];
 // one soft curve through the space between the letters
 let eye=[0,1,2].map(k=>(1-e)**2*A[k]+2*(1-e)*e*(2*G[k]-(A[k]+B[k])/2)+e*e*B[k]);eye[1]=Math.max(.10,eye[1]);
 let tgt=v3.m([0,.47,0],[-.05,1.12,-D9.b],sst(.05,.8,e));tgt[0]+=.30*Math.sin(Math.PI*e);let fov=mix(.70,1.0,e);
 const q=ei((t-20.90)/.42,2.2);if(q>0){const h=D9.h;eye=v3.m(eye,[h[0],h[1],h[2]+.0],q);tgt=v3.m(tgt,[h[0],h[1],h[2]-1],Math.min(1,q*4))}
 return{...PG,key:{d:[-.60,.95,.88],c:[.98,.97,.955],r:.10},sky:[.34,.34,.355],e,eye,tgt,fov,c:[0,1.1,-3.2],r:7.4,ap:.018,fd:mix(4.3,5.8,e)*(1-q)+.5*q,q,near:.02}}
shot(19.04,21.35,{n:t=>t<19.24?32:(t>19.25&&t<19.6)||t>19.65&&t<20.45||t>20.94?96:56,shutter:.7,post:t=>({def:0,vig:mix(.42,.30,lin(21.1,21.35,t)),halo:.02,gr:.012}),draw(t){const s=cam9(t);back();s.objs=[];
 const p=(t-19.24)/.30;if(p>0&&s.eye[2]>-1.2){const e=eo(p,4),k=mix(1.2,1,e);const o=.34*sst(.12,.46,s.e);ME.w1.forEach((m,i)=>s.objs.push({m,cut:1,tex:m.tex,M:M4.c(M4.T(0,.55*(1-e)*(1-e),0),M4.S(k),M4.T(m.x+(i?o:-o),0,0),M4.RY((i?-1:1)*.35*o)),col:[.74,.74,.735]}))}
 const r=lin(19.60,20.02,t),st=r<1?eo(r,3):1+.0*r;if(r>0)s.objs.push({m:ME.w2,cut:1,tex:ME.w2.tex,M:M4.c(M4.T(0,-.55*(1-st),-D9.b),M4.RX(-1.5*(1-st)-.045*ring(t,19.98,17,6))),col:[.035,.105,.46]});
 const VP=scene(s);if(t>20.93){if(s.eye[2]<D9.h[2]+.10)J(V10(t));else hole(VP,M4.T(0,0,-D9.b+.05),V10(t),0,ME.winq,ME.win)}
 const O={dark:1,al:'c'};line(t,[['the',19.08]],960,176,84,{...O,out:19.52});line(t,[['behind',19.66],['that',20.05]],960,176,84,{...O,out:20.34});line(t,[['come',20.59],['true',20.83]],960,1000,92,{...O,out:21.10});
 if(t>21.12)cap10(t)}});

// ===== ROW 10: like a family
shot(21.35,22.80,{post:t=>({vig:.30,halo:.045}),draw(t){J(V10(t));cap10(t)}});
function chair10(k,t){const a=Math.PI/2+k*Math.PI/4;/* k 0 = the gap at the front */const c=Math.cos(a),s=Math.sin(a);const t0=k==0?24.02:22.97+[0,.02,.20,.34,.44,.52,.30,.10][k],d=k==0?.24:.30;const u=(t-t0)/d;const e=eo(u,3);const far=k==0?1.7:3.4;let r=1.20+far*(1-e)+(k==0?-.03:0);const hit=t0+d*.72;let wob=.05*ring(t,hit,24,9)*(k%2?1:-1);if(k==0)r+=.035*ring(t,24.20,26,10);
 return{on:u>-.0,M:M4.c(M4.T(c*r,0,s*r),M4.RY(Math.atan2(-c,-s)+wob+(rnd(k+60)-.5)*.16+(1-e)*(k%2?.7:-.7)),M4.RX(.10*ring(t,hit,20,9)))}}
shot(22.80,24.52,{n:t=>t<23.9||t>23.98&&t<24.4?80:56,shutter:.75,post:t=>({def:nearDef(t,22.81),vig:.36,halo:.03,gr:.012,iris:t<24.38?1:1-eo((t-24.38)/.13,2)}),draw(t){
 const k=nearK(t,22.81,2.2,.40),d=t-22.8;const s={...PG,key:{...PG.key,c:[.86,.85,.83]},eye:[.40-.10*d,3.52-.03*d,4.10-.06*d],tgt:[0,.40,.12],fov:2*Math.atan(Math.tan(.300)/k),shift:[0,140],c:[0,.4,0],r:4.0,pool:[-.05,.10,2.3,.60],ap:.012,fd:4.4,objs:[{m:ME.table,M:M4.RY(.35)}]};
 for(let i=0;i<8;i++){const q=chair10(i,t);if(q.on)s.objs.push(chairO(i==0?2:i==2?9:i,q.M))}
 const h=.018*ring(t,24.19,30,12);s.objs[0].M=M4.c(M4.T(0,0,-h),M4.RY(.35));scene(s);
 line(t,[['and',22.83],['we',22.99],['truly',23.15],['are',23.35],['like',23.65],['a',23.89]],960,120,80,{dark:1,al:'c'});hero(t,24.043,'family','i',280,960,326,{from:1.25})}});

// ===== ROWS 11 and 12: through the window
const ease11=t=>{const u=cl((t-26.0)/1.34);return .25*u*u+.75*u*u*u};
const V11=t=>{const e=sst(26.1,27.36,t);const s=t-27.4;return{z:mix(1.16+.012*(t-24.5),1.45,e)+(t>27.36?.0232*(t-27.36):0),x:mix(925,928,e),y:mix(402,425,e),dy:mix(-46,0,e),dx:0}};
function cap11(t){const y=mix(934,966,sst(26.0,26.5,t));if(t<26.06)line(t,[['Jessica',24.66,'i',1.12],['said',25.03],['it',25.33],['really',25.49],['well',25.69]],960,960,80,{al:'c',out:25.98});else line(t,[['and',26.07],['in',26.51],['particular',27.01]],960,980,80,{al:'c',out:27.40})}
shot(24.52,27.40,{n:t=>t<24.9||t<26.02?48:96,shutter:.8,post:t=>({dim:eo((t-24.52)/.40,2),vig:.34,halo:mix(.16,.05,sst(26.6,27.2,t)),gr:.018}),draw(t){
 const e=ease11(t),D=Math.exp(mix(Math.log(7.55-.10*(t-24.5)),Math.log(.22),e));const inn=D<.55;const dr=t-24.5;
 full(pSky,{uE:[912-6*dr,4300,30*dr,1.0],uS:[14*dr,-4*dr,0],uAlt:1,uA:1});
 const v=V11(t);
 const cx=960+0*mix(0,0,e),cy=mix(494,540,e);
 const s={...NG,key:{d:[-.62,.72,.62],c:[1.25,1.32,1.5],r:.10},eye:[0,0,D],tgt:[0,0,D-5],fov:.62,c:[0,0,0],r:1.7,shift:[0,cy-540],near:.02,objs:[{m:ME.ring,M:M4.c(M4.RZ(.10+.018*dr),M4.RY(.075*Math.sin(dr*.7+.6)*(1-e)),M4.RX(.05*Math.cos(dr*.6)*(1-e))),li:1.0}]};
 const VP=scene(s);const vv={...v,dy:undefined,dx:undefined};vv.y=v.y-(cy-540)/v.z;if(D<.62)C({...v,dx:0,dy:0});else hole(VP,M4.T(0,0,-.30),vv,1-sst(26.4,27.1,t));
 // the label at its side
 const c=eo((t-24.86)/.28,4),k=7.4/D;if(c>0&&k<5){const w=500,h=168,x0=960+(1346-960)*k,yy=cy+(520-494)*k;boxq(P(960+316*k,yy,k),0,-1.6,(1346-960-316)*c,3.2,{c:[.8,.86,.95]});const M=M4.c(M4.T(x0+w/2*k,yy),M4.S(k),M4.RY((1-c)*-1.35),M4.RZ(.010));card(M,w,h,{a:cl(c*3),seed:.9});word(M,'Christina Koch','s',68,-w/2+28,-6,{c:INK,a:cl(c*3)});word(M,'on the space station','b',47,-w/2+30,54,{c:lc('#4a4b52'),a:cl(c*3)})}
 cap11(t)}});
shot(27.40,30.415,{n:t=>t>30.2?72:1,shutter:.8,post:t=>({vig:.44,halo:.045}),draw(t){const wx=whip(t,30.43,.18,-2000);C({...V11(t),dx:wx});
 line(t,[["I'm",27.47],['just',27.77],['really',27.89],['excited',28.15],['for',28.55],['Jessica',28.83]],960+wx,980,80,{al:'c',out:29.36});line(t,[['to',29.41],['join',29.50,'i',1.12],['us.',29.72]],960+wx,980,92,{al:'c'})}});

// ===== ROW 13: back and forth
let PA,PB;
function buildMap(){const c=landCanvas(2400);const w=6.4;ME.land=makeCut(c,w,.075,{lie:1,step:2});const R=w*.492;PA=proj(-95.1,29.6);PB=proj(37.6,55.8);PA=[PA[0]*R,.115,PA[1]*R];PB=[PB[0]*R,.115,PB[1]*R];const g=new Geo();lathe(g,[[1e-4,.040],[R*1.012-.006,.040],[R*1.012,.034],[R*1.012,0]],8,220);ME.sea=g.done()}
const TRIPS=(()=>{const L=[];let t=33.83,d=.24;L.push([31.32,33.66,0]);for(let i=1;i<14;i++){L.push([t,t+d,i]);t+=d*(i<2?1.18:.86);d=Math.max(.075,d*.80)}return L})();
const rev13=(k,t)=>{const [a,b]=TRIPS[k];if(k==0){return t<33.15?.40*Math.pow(lin(31.32,33.2,t),.8):mix(.3937,1,eio((t-33.15)/.47))}return eio((t-a)/(b-a))};
shot(30.415,34.945,{n:t=>t<30.95||t>33.1?88:56,shutter:.42,foot:false,post:t=>({def:nearDef(t,30.42),vig:.42,halo:.02,gr:.012}),draw(t){
 const e=sst(31.0,33.15,t),n=nearK(t,30.42,1.9,.45),d=t-30.4;const mid=v3.k(v3.a(PA,PB),.5);const near=v3.a(PA,[.42,1.42,1.75]),far=[mid[0]-.05+.03*d,4.35-.05*d,mid[2]+3.05];
 const s={...PG,eye:v3.m(near,far,e),tgt:v3.m(v3.a(PA,[.30,.16,-.10]),[mid[0]+.02*d,0,mid[2]-.42],e),fov:2*Math.atan(Math.tan(.31)/n),c:[mid[0],0,mid[2]],r:4.4,ap:.014,fd:mix(2.3,5.2,e),objs:[{m:ME.sea,col:[.43,.435,.45]},{m:ME.land,cut:1,tex:ME.land.tex,M:M4.T(0,.040,0),col:[.80,.80,.80]}]};
 const pin=(p,t0)=>{const u=(t-t0)/.16;if(u<=0)return;const y=u<1?1.6*(1-u*u):-.012*ring(t,t0+.16,40,14);s.objs.push({m:ME.pin,M:M4.c(M4.T(p[0],p[1]+y,p[2]),M4.RZ(p==PA?.10:-.10),M4.S(1.25))})};pin(PA,30.10);pin(PB,31.9);
 const h=.30;TRIPS.forEach((q,k)=>{if(t<q[0])return;const r=rev13(k,t),f=k%2;const a=v3.a(f?PB:PA,[0,h,0]),b=v3.a(f?PA:PB,[0,h,0]);s.objs.push({m:ME.pair,mode:1,k:[k,0,(f?-1:1)*(k?.18+.44*rnd(k+3):.50),.42],q0:a,q1:b,rev:Math.min(r,.9999),col:[.030,.115,.56],col2:[.105,.108,.118]})});
 scene(s);
 const lab=(p,s1,t0,dx,dy)=>{const c=eo((t-t0)/.24,4);if(c<=0)return;const q=toPx(s,p);const w=wid(s1,'b',58)+52;const M=M4.c(M4.T(q[0]+dx,q[1]+dy),M4.RZ(-.014),M4.S(mix(1.3,1,c)));card(M,w,92,{a:cl(c*2.5),seed:dx*.01+3});word(M,s1,'b',58,-w/2+26,20,{c:INK,a:cl(c*2.5)})};
 lab(PA,'Johnson Space Center',30.86,mix(250,96,e),mix(120,92,e));lab(PB,'Russia',32.12,34,92);
 const O={dark:1,al:'l'};line(t,[['She',30.72],['and',31.07],['I',31.19],['trained',31.33],['together',31.53]],112,176,80,{...O,out:33.27});line(t,[['almost',31.92],['all',32.37],['of',32.61],['last',32.77],['year',32.95]],112,268,80,{...O,out:33.27});
 hero(t,33.446,'back and forth','i',216,112+wid('back and forth','i',216)/2,246,{from:1.2})}});

// ===== ROW 14
const V14=t=>({z:1.30,x:996-13*(t-34.95),y:432});
shot(34.945,37.61,{post:t=>({flash:flash(t,34.95),vig:.44,halo:.045}),draw(t){C(V14(t));const O={al:'c'};
 line(t,[['as',35.09],['you',35.37],['can',35.49],['imagine,',35.67]],960,980,80,{...O,out:35.93});line(t,[['going',35.98],['through',36.23],['an',36.43],['experience',36.57,'i'],['like',36.93],['that',37.27]],960,980,80,O)}});

// ===== ROW 15: bond
let tPath;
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
shot(37.61,38.945,{n:t=>t>38.22&&t<38.8?96:56,shutter:.8,foot:false,post:t=>({vig:.40,halo:.02,gr:.012}),draw(t){
 const pull=.30*sst(38.26,38.50,t)+.70*ei((t-38.44)/.115,2),q=t<38.555?pull:1;const sh=ring(t,38.55,58,9),d=t-37.6;
 const s={...PG,eye:[.0,2.75-.10*d-.16*eo((t-38.5)/.15,3),1.15],tgt:[0,.1,.16-.02*d+.012*sh],fov:.62,shift:[0,-38],c:[0,0,0],r:3.4,ap:.010,fd:2.75,objs:[{m:ME.cord,mode:2,path:tPath,k:[q+.0,.060,.17,0],M:M4.T(0,.02*Math.abs(sh),.045*sh-.02),col:[.030,.115,.56],col2:[.15,.153,.165]}]};
 const V=scene(s);const u=t-38.545;if(u>0)for(let i=0;i<70;i++){const a=rnd(i)*6.283,v=300+900*rnd(i+100),x=960+(rnd(i+200)-.5)*520+Math.cos(a)*v*(1-Math.exp(-5*u))*.42,y=470+Math.sin(a)*v*(1-Math.exp(-5*u))*.22+260*u*u,r=2+5*rnd(i+300)**2;boxq(P(x,y,1,a*3+u*4),-r,-r*.6,r*2,r*1.2,{c:i%4?[.20,.21,.24]:[.05,.16,.6],a:.8*(1-u/.5),soft:2})}
 line(t,[['you',37.87],['truly',38.29]],960,170,96,{dark:1,al:'c'});hero(t,38.547,'bond','i',400,960,990,{from:1.35,d:.26})}});

// ===== ROWS 16 and 20: the place that is kept, and the one who takes it
const V16=t=>({z:1.35,x:1140,y:432});
const M16=t=>M4.c(M4.T(.0,.020*Math.sin(t*1.7),0),M4.RY(-.62+.05*Math.sin(t*.9)),M4.RX(.10+.02*Math.sin(t*1.3)),M4.RZ(-.13+.015*Math.sin(t*1.1)),M4.T(0,-.43,0));
const S16={...NG,eye:[0,.62,2.86],tgt:[0,.02,0],fov:.50,c:[0,0,0],r:1.5,shift:[424,62],a:.999};
const SIDE=[.42,.62,.62,0];
const glow=(x,y,r,c,a)=>{gl.blendFunc(gl.ONE,gl.ONE);use(pBox,{uC:c,uA:a,uSoft:r,uRad:r*.4,uPap:0,uShade:0});quad(M4.I(),x-r*1.5,y-r*1.5,r*3,r*3);over()};
shot(38.945,42.29,{n:t=>t>40&&t<40.75?40:32,shutter:.5,post:t=>({vig:.40,halo:.75,th:.80,gr:.018}),draw(t){const v=V16(t);const dk=sst(39.2,40.1,t);C(v,{side:[.40,.60,.60*dk,0],bot:.62});
 const r=eio((t-40.04)/.68)*.6+.4*lin(40.04,40.68,t);if(t>39.72&&t<40.22){const c=toPx(S16,M4.p(M16(t),[-.19,.825,-.25])),q=eio((t-39.80)/.26),x=mix(905,c[0],q),y=mix(585,c[1],q)-90*Math.sin(Math.PI*q),a=lin(39.74,39.84,t)*(1-lin(40.06,40.2,t));glow(x,y,16,[.75,.88,1],a);glow(x,y,60,[.22,.45,1],a*.55)}if(t>40.03){const br=1.0+.5*Math.exp(-7*Math.max(0,t-40.66))*(t>40.66?1:0)+.10*Math.sin(t*3);scene({...S16,noshadow:1,objs:[{m:ME.line,M:M16(t),col:[.42,.68,1.0],em:2.3*br,rev:r}]});glow(980,560,150,[.20,.42,1],.10*sst(40.4,40.8,t))}
 const L=[104,914],M=[104,992];line(t,[['and',38.97],['so',39.17],["I'm",39.45],['ready',39.69],['for',39.87]],96,902,80,{out:40.88});line(t,[['her',40.13],['to',40.25],['get',40.37],['up',40.47],['here',40.62,'i',1.12]],96,992,80,{out:40.88});
 line(t,[['and',41.02],['for',41.08],['us',41.15],['to',41.31]],96,902,80);line(t,[['have',41.47],['a',41.61],['good',41.73],['time',41.88]],96,992,80)}});

// ===== ROW 17: and she looks up
shot(42.29,45.425,{n:t=>t>44.93?96:1,shutter:.85,post:t=>({flash:flash(t,42.3),vig:.32,halo:.05}),draw(t){const u=(t-44.98)/.45,f=u>0?1750*Math.pow(u,2.6):0;const v={z:1.15+.010*(t-42.3),x:1002,y:494,dy:f};
 if(u>0)full(pSky,{uE:[2400,4000,0,1],uS:[0,f*.5,18*u*u],uAlt:1,uA:1});J(v,{edge:u>0?170:0});
 // one block of words on the blue wall; its last line takes the whole block up with it
 const q=Math.max(0,t-45.16),g=2600*q*q,k=1+3.0*q,x=1270,O={M:M4.c(M4.T(0,480-g),M4.S(1,k),M4.T(0,-480))};
 line(t,[['and',42.45],["I'm",42.9],['so',43.35]],x,282,84,O);line(t,[['looking',43.55],['forward',43.81]],x,378,84,O);line(t,[['to',44.09],['joining',44.31]],x,474,84,O);line(t,[['all',44.55],['of',44.81],['them',44.91]],x,570,84,O);
 line(t,[['up',45.0,'i'],['there.',45.13,'i']],x-6,730,150,O)}});

// ===== ROW 18
shot(45.425,47.955,{n:t=>t<45.75?96:1,shutter:.85,post:t=>({vig:.44,halo:.045}),draw(t){const u=1-eo((t-45.40)/.34,3),f=-1250*u;if(u>0.001)full(pSky,{uE:[2400,4000,0,1],uS:[0,900+f*.5+1250,14*u],uAlt:1,uA:1});C({z:1.5+.018*(t-45.4),x:928,y:434,dy:f},{edge:u>.001?170:0});
 line(t,[['I',45.62],['think',45.73],['my',45.86],['main',46.06,'i'],['thing',46.50,'i'],['for',47.04],['her',47.22]],960,980,80,{al:'c',out:47.32});line(t,[['would',47.38],['just',47.54],['be',47.80]],960,980,80,{al:'c'})}});

// ===== ROW 19: the ride
const rush=(k,x,t)=>{if(k>0&&x<1)full(pRush,{uK:k,uX:x,uT:t})};
function cloudQ(x,y,w,h,sc,seed,th,sf,ox,oy,a,dk=1){use(pCloud,{uK:[sc,seed,th,sf],uO:[ox,oy],uA:a,uDark:dk});quad(M4.I(),x-w/2,y-h/2,w,h)}
shot(47.955,50.665,{n:t=>t<48.75?80:t>50.2?96:56,shutter:.8,foot:false,post:t=>({vig:.34,halo:.10,gr:.018}),draw(t){const d=t-47.96,go=ei((t-50.33)/.33,2.0),aw=sst(49.78,50.34,t);
 const rise=eo(d/1.1,3);full(pSky,{uE:[mix(560,770,rise)+26*d+900*go,3300,60*d,1.15],uS:[8*d,60*rise+10*d+1700*go,240*go],uAlt:.8,uA:1});
 cloudQ(960,mix(640,940,rise)+30*d+1300*go,3000,560,1.25,2.3,.40,.30,.02*d,0,.92,.72);
 // the word stands behind the chair
 if(t>48.7&&t<49.95){hero(t,48.84,'ride','s',500,790,690,{from:1.22,creep:.03,o:{c:WHITE,c2:[.62,.72,.92],lit:.2,sh:.4,a:1-sst(49.70,49.86,t)}})}
 // the chair
 const u=(t-48.18)/.62;let y=mix(-2.6,0,u<0?0:1+1.9*Math.pow(cl(u)-1,3)+.9*Math.pow(cl(u)-1,2)),rk=Math.sin((t-48.3)*5.2)*.13*Math.exp(-.35*(t-48.3));let z=.35,x=.62;y+=.035*Math.sin((t-48.4)*2.6);
 z-=1.9*aw*(1-go);y-=.32*aw*(1-go);y+=5.2*go;z+=1.5*go;x-=.10*go;
 const s={...NG,key:{...NG.key,c:[1.25,1.32,1.45]},sky:d=>[.13,.16,.23],amb:[.025,.035,.06],eye:[0,.35,3.5],tgt:[0,.35,0],fov:.60,c:[x,y,z],r:1.4,a:.999,objs:[chairO(2,M4.c(M4.T(x,y+.42,z),M4.RY(-.62+.16*(t-48.3)+.4*aw),M4.RX(rk+.12-.5*go),M4.RZ(.10+rk*.55),M4.T(0,-.42,0)))]};scene(s);
 // shreds of cloud that hang from its legs, and the layer it came through
 const c=toPx(s,[x,y+.05,z]);for(let i=0;i<4;i++){const a=(1-lin(48.45+.08*i,49.25+.18*i,t))*lin(48.15,48.3,t);if(a>0)cloudQ(c[0]+(i-1.5)*120+30*Math.sin(i*3+t),c[1]+40+60*rnd(i)+330*Math.pow(Math.max(0,t-48.55),1.5),360,300,1.3,5+i*1.7,.34,.36,0,.25*t,a*.9,1.0)}
 cloudQ(960,mix(560,1180,eo((t-48.02)/.80,2.2))+40*d+2200*go,3400,1000,1.0,7.7,.26,.34,-.03*d,.05*d,1,.95);
 cloudQ(1200,mix(860,1420,eo((t-48.02)/.95,2.4)),3600,900,.75,3.1,.30,.34,.05*d,0,.95,1.05);
 line(t,[['to',47.98],['enjoy',48.28],['the',48.64]],418,250,92,{al:'l',out:49.13});
 line(t,[["It's",49.27],['going',49.81],['to',49.96],['come',50.04]],418,250,92,{al:'l',out:50.42});
 const f=(t-50.375)/.29;if(f>-.1){const q=Math.max(0,t-50.44),k=1+34*q*q;hero(t,50.375,'fast,','i',360,960,640-4200*q*q,{from:1.15,d:.12,M:M4.c(M4.T(0,560),M4.S(1,k),M4.T(0,-560)),o:{c:WHITE,c2:[.70,.82,1],sh:.4}})}
 rush(ei((t-50.38)/.27,1.5),0,t)}});

// ===== ROW 20: I can't wait to see you
shot(50.665,52.5,{n:t=>t<50.95?96:56,shutter:.7,post:t=>({vig:.40,halo:.75,th:.80,gr:.018}),draw(t){const v={z:1.35+.018*(t-50.67),x:1140,y:432};C(v,{side:[.40,.60,.56,0],bot:.62});
 const u=cl((t-51.10)/.80),e=1-Math.pow(1-u,2.6),k=1-e;const on=t>51.78?Math.exp(-4.2*(t-51.80))*sst(51.76,51.82,t):0;const fit=sst(51.80,52.12,t);const M=M16(t);
 const objs=[];if(t>51.08)objs.push(chairO(2,M4.c(M4.T(1.25*k,-1.15*k,.75*k),M4.RY(.9*k),M4.RZ(-.55*k),M4.RX(.35*k),M),{li:1+.9*on}));
 const la=1-fit;if(la>0)objs.push({m:ME.line,M,col:[.42,.68,1.0],em:2.3+4*on,a:la,nosh:1,nodepth:u>.93?1:0,rev:.99995});
 scene({...S16,key:{...NG.key,c:[1.12,1.10,1.06]},sky:d=>[.33,.34,.35],amb:[.05,.055,.06],rim:{d:[.62,.20,-.70],c:[.10,.16,.34]},objs});if(on>0)glow(1390,600,420,[.22,.46,1],.20*on);
 line(t,[['and',50.80],['I',51.0],["can't",51.15],['wait',51.34],['to',51.50],['see',51.60]],96,960,80);hero(t,51.80,'you.','i',200,96+wid('and I can\'t wait to see ','b',80)+14+wid('you.','i',200)/2,966,{from:1.25,o:{c:WHITE,c2:WHITE,sh:.7}});
 rush(1,Math.pow(lin(50.65,50.98,t),1.2),t)}});
