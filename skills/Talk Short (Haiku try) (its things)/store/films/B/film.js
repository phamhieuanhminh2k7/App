// The short, row by row. One entry in S is one picture of the film (the pages of rows 7 to 9 are one).
const S=[];
const shot=(row,a,b,o)=>{const s=Object.assign({row,a,b,use:o.paper?'BPF':'RBPF'},o);const sub=o.sub;s.sub=t=>{if(o.paper&&!o.soft&&t-a<.44)return 14;for(const q of (o.fast||[]))if(t>=q[0]-.03&&t<=q[1])return q[2]||10;return sub?sub(t):1};S.push(s);return s};
// the footage: s times large, its corner at (x,y); push: grows slowly about the face
let ZF=null;
function view(s,x,y,o={}){const z=o.z||1,cx=o.cx??540,cy=o.cy??720;let S1=s*z,X=cx*(1-z)+x*z,Y=cy*(1-z)+y*z;if(ZF){X=X*ZF.z+ZF.x;Y=Y*ZF.z+ZF.y;S1*=ZF.z}X=Math.min(0,Math.max(W-W*S1,X));
 // where the footage ends above the lower edge, the black shirt runs on into the dark
 const Yb=Y+H*S1;if(Yb<H-.5){const g=ramp(F,0,Yb-230,0,Yb-4,[0,.10,.34,.66,.90,1].map(a=>`rgba(9,9,12,${a})`));F.save();F.setTransform(1,0,0,1,0,0);F.fillStyle=g;F.fillRect(0,Yb-230,W,H-Yb+232);F.restore()}

 for(const [c,m] of [[R,PIC],[P,o.person?PER:null]]){if(!m)continue;c.setTransform(S1,0,0,S1,X,Y);c.drawImage(m,0,0,W,H);if(c==R&&Y>0){c.setTransform(S1,0,0,-S1,X,Y+1);c.drawImage(m,0,0,W,H)}}}
const push=(t,a,k=.012)=>({z:1+k*(t-a)});
const LX=84,WS=88;
// a page is entered from very near; afterwards the camera never quite stops
const nearZ=(t,a,z0,k=.022)=>{const u=t-a;return mix(z0,1,out(u/.42,4))*(1+k*Math.max(0,1.6-u)*.6)};
const pageCam=(z,cx,cy)=>{for(const c of [B,F])c.setTransform(z,0,0,z,cx*(1-z),cy*(1-z))};
const pagePost=(t,a,z0,cx,cy,k)=>{const z=nearZ(t,a,z0,k);return{def:0,uDef:24*Math.pow(1-cl((t-a)/.32),1.7),cam:[cx*(1-z),cy*(1-z),z]}};
const cursor=(c,t,x,y,h,w,col,a=1)=>{const on=((t%1.0)+1)%1<.58?1:0;c.save();c.globalAlpha*=a*on;c.fillStyle=col;rr(c,x,y,w,h,w*.35);c.fill();c.restore()};

// ROW 1  My favorite word in. The paper tag drops into the room behind him from the first picture on: which word?
function askTag(t){const u=t+.235,w=t-1.31,w2=t-2.21,X=815,PY=-420,Y=96;const d=u<.24?Math.pow(cl(u/.24),1.5):1+.13*Math.exp(-6*(u-.24))*Math.sin((u-.24)*24);const go=inn((t-4.98)/.25,2.2);if(u<0||go>=1)return;
 const a=.095*Math.exp(-.9*u)*Math.sin(u*5.2+.6)+(w>0?.050*Math.exp(-1.6*w)*Math.sin(w*6.5):0)+(w2>0?.022*Math.exp(-2*w2)*Math.sin(w2*6.5):0)+.006*Math.sin(t*1.7);
 const yaw=.55*Math.exp(-3*u)*Math.cos(u*8)+.10*Math.sin(t*1.5)+2*Math.PI*Math.pow(sst(.50,1.36,t),1.25),sc=mix(1.7,1,out(u/.42,4))*(1+(w>0?.10*Math.exp(-5*w)*Math.sin(Math.min(Math.PI,w*9)):0));
 const L=Y-PY-(1-d)*430-go*520;B.save();B.translate(X,PY);B.rotate(a);twine(B,0,0,0,L+4,5,{sh:16,only:-1});B.save();B.translate(0,L);B.scale(sc,sc);
 tag(B,474,{yaw,sh:.42,sx:24,sy:34,draw:c=>{const s=560,ww=width('?','serif',s);c.lineWidth=20;c.lineJoin='round';c.translate(-ww/2,492);c.fillStyle=ramp(c,0,-370,ww,0,['#2a319c','#2954ae','#2c7ebe']);c.strokeStyle=c.fillStyle;c.font=fontOf('serif',s);c.strokeText('?',0,0);c.fillText('?',0,0)}});B.restore();twine(B,0,0,0,L+3,5,{only:1});B.restore()}
shot(1,0,3.70,{post:()=>({uShade:.35}),draw(t){const hit=t>.11?9*Math.exp(-9*(t-.11))*Math.sin((t-.11)*38):0;view(1,0,-50+hit,{z:mix(1.30,1.005,out((t+.05)/.50,4))+.045*out((t-1.28)/.30,4)+.006*t,cx:480,cy:760,person:1});askTag(t);
 cap(t,[['My',.10],['favorite',1.31,'ital',1.75]],{end:2.19,dyn:1,max:150});cap(t,[['word',2.21],['in',3.25]],{dyn:1,max:170})}});

// ROWS 2 and 3  English is / cherries
const C2={x:620,r:62};
shot(2,3.70,8.733,{fast:[[5.3,5.95,6],[6.28,6.85,12],[8.44,8.74,16]],
 post:t=>{const d=sst(6.30,6.44,t)*(1-sst(8.60,8.733,t));return{uDimR:1-.40*d,uShade:.9*d,uKeyY:560*d,uVig:.30+.2*d,uDefB:42*sst(8.48,8.60,t)}},
 draw(t){const land_=t-6.34,tilt=mix(0,150,out((t-6.28)/.34,4))*(1-sst(8.52,8.733,t));const kick=t>6.36?10*Math.exp(-9*(t-6.36))*Math.sin((t-6.36)*42):0;
 const z=t<6.3?1+.004*(t-3.7):1.0104+.016*(t-6.3);view(1,0,tilt+kick-50*(1-tilt/150),{z,cy:900,person:1});
 // the tag of row 1 is pulled away, the cherry comes down in its place
 askTag(t);
 // the word lands behind him, in front of the room; at the end it falls behind him
 const sw=solid('cherries','serif',1012,'red',15);const f=inn((t-8.46)/.27,2.1);B.save();if(f>0){B.translate(540,400+f*2100);B.rotate(-.10*f);B.translate(-540,-400)}land(B,t,6.36,sw,34,424+kick*.5,{from:1.25,sx:26,sy:34,sh:.55});B.restore();
 // the cherry comes down, sees him, is knocked by the word
 const u=t-5.28;if(u>0){const e=u<.52?Math.sin(cl(u/.52)*Math.PI/2):1+.05*Math.exp(-5*(u-.52))*Math.sin((u-.52)*16);const k='long0',r=C2.r,py=-265-46*(1-tilt/150)-(1-e)*300-(t>8.44?inn((t-8.44)/.24,2)*420:0)+tilt*.28;
  let a=.10*Math.exp(-1.5*u)*Math.sin(u*5.2);if(t>6.38){const w=t-6.38;a=.085*Math.exp(-1.0*w)*Math.sin(w*5.9)+a*Math.exp(-6*w)}
  hangCherry(F,k,C2.x-fruitAt(k,r)[0],py,r,a,{sh:.16,sx:34,sy:30})}
 cap(t,[['English',3.75,'sans',1.12],['is',5.18,'ital',1.95]],{end:6.34,dyn:1})}});

// ROW 4  which means a
const V4=[1.15,-88,-300];
shot(4,8.733,11.0,{use:'RF',post:t=>({uDef:16*inn((t-10.76)/.22,1.6)}),fast:[[10.78,11.0,12]],draw(t){const d=inn((t-10.74)/.26,2.6);ZF=d>0?{z:1+d*2.4,x:-(d*2.4)*430,y:-(d*2.4)*1500}:null;view(...V4,push(t,8.73,.014));ZF=null;
 F.save();if(d>0){F.setTransform(1+d*2.4,0,0,1+d*2.4,-(d*2.4)*430,-(d*2.4)*1500)}cap(t,[['which',8.87],['means',9.07,'ital',1.75],['a',9.71]]);F.restore()}});

// ROW 5  small fruit
{const sz=()=>solid('fru\u0131t','serif',952,'blue',7);const Z=t=>[nearZ(t,11.0,3.0,.03),640,1010];
const X0=64,Y0=1150;
shot(5,11.0,13.6,{paper:1,use:'BF',fast:[[11.78,12.12,14],[12.12,12.5,6]],post:t=>pagePost(t,11.0,3.0,640,1010,.03),draw(t){pageCam(...Z(t));const sw=sz();
 const hit=t>11.95?9*Math.exp(-11*(t-11.95))*Math.sin((t-11.95)*30):0;
 land(B,t,11.80,sw,X0,Y0+hit,{from:1.2,sx:12,sy:18,sh:.36});
 line(F,t,[['small',11.17]],X0+18,Y0-sw.size*.80,86,{dark:1});
 // the dot of the i: middle of the dotless i, top of its serif
 const ix=X0+width('fru','serif',sw.size)+width('\u0131','serif',sw.size)*.47,iy=Y0-sw.size*.449,r=37;const T1=11.95;let h=0,sq=1,x=ix,a=0;
 if(t<T1)h=1500*(1-Math.pow(1-cl((T1-t)/.42),2))*cl((T1-t)/.42)**.15;else{const w=t-T1,b=[[0,.30,150],[.30,.19,46],[.49,.11,12]];for(const q of b)if(w>=q[0]&&w<q[0]+q[1]){const s=(w-q[0])/q[1];h=q[2]*4*s*(1-s)}const rl=out((w-.30)/.75,3);x=ix-13+13*rl;a=-.34*Math.exp(-3.2*w)*Math.cos(w*8)+.10*rl}
 if(t>11.5){const k='c2',f=fruitAt(k,r),cy=iy-r*.93-h+hit;B.save();const near=Math.exp(-h/60);B.globalAlpha=.30+.25*near;B.fillStyle='#10122a';B.filter=`blur(${5+h*.05}px)`;B.beginPath();B.ellipse(x+10+h*.16,iy+hit-2+h*.10,r*.82,r*.26,0,0,7);B.fill();B.restore();
  F.save();F.translate(x,cy);F.rotate(a);hangCherry(F,k,-f[0],-f[1],r,0,{sh:.22*(1-near*.5),sx:20+h*.2,sy:24+h*.2});F.restore()}}})}

// ROW 6  that is delicious.
shot(6,13.6,16.167,{use:'RF',fast:[[15.86,16.17,16]],draw(t){view(1.3,-176,-566,{...push(t,13.6,.022),cy:900});
 cap(t,[['that',13.88],['is',14.18]],{end:14.92});cap(t,[['delicious.',14.91,'ital',2.15]]);
 const u=(t-15.88)/.27;if(u>0){const e=u*u*u,s=mix(.04,1.15,e);F.save();F.translate(mix(900,540,u),mix(-120,960,Math.min(1,u*1.05)));F.rotate(mix(-1.0,.03,out(u,2)));F.transform(1,.20*(1-cl(u)),0,mix(.45,1,cl(u)),0,0);F.scale(s,s);F.shadowColor='rgba(0,0,0,.55)';F.shadowBlur=60;F.fillStyle=ramp(F,-800,-1200,800,1200,['#e6e6ea','#c4c4ca']);F.fillRect(-1000,-1500,2000,3000);F.restore()}}});

// ROWS 7 to 9  one page, one twig, one camera
const TG=[{x:166,len:128,t:19.31,s:'my',b:'parents'},{x:402,len:296,t:20.53,s:'my',b:'family'},{x:664,len:124,t:21.95,s:'my',b:'neighbors'},{x:908,len:318,t:23.09,s:'at',b:'school'}],TW=304;
let GNOW=null;const GT0=16.24,gT=t=>-.5+10.4*Math.pow(cl((t-GT0)/2.80),.88)+Math.max(0,t-19.04)*3;
const io=(a,b,x)=>{x=cl((x-a)/(b-a));return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
function cam7(t){const u=t-16.167,e=out(u/.42,4);let z=mix(2.6,1,e)*(1+.012*Math.max(0,t-16.4)),x=540,y=mix(560,960,e);
 const q=io(18.86,19.36,t);if(q>0){const go=io(19.72,20.72,t);const tx=mix(196,404,go)+9*(t-19.3),ty=mix(416,532,go)+3*(t-19.3),tz=2.08+.05*(t-19.3);const iv=mix(1/z,1/tz,q);z=1/iv;x=mix(x,tx,q);y=mix(y,ty,q);
  const p=out((t-21.40)/.42,3.2);if(p>0){const wz=1.0+.012*(t-21.4);z=1/mix(1/z,1/wz,p);x=mix(x,540,p);y=mix(y,960,p)}}return{z,x,y}}
function paperMan(s,x,y,cut){if(!PER)return;P.save();P.transform(s,0,0,s,x,y);P.drawImage(PER,0,0,W,H);P.globalCompositeOperation='destination-in';P.drawImage(BUSTM(),0,0,W,H);if(cut){P.globalCompositeOperation='destination-out';P.filter='blur(5px)';P.fillStyle='#000';P.beginPath();for(const q of [[-60,1085],[222,1085],[250,1180],[268,1262],[215,1296],[-60,1372]])P.lineTo(...q);P.fill();P.filter='none'}P.restore()}
// the portrait ends in a soft round, like an old studio photograph
let BM=null;function BUSTM(){if(BM)return BM;BM=mk(540,960);const x=BM.getContext('2d');x.fillStyle='#000';x.fillRect(0,0,540,600);x.save();x.translate(262,600);x.scale(1,1.65);const g=x.createRadialGradient(0,0,120,0,0,262);for(let i=0;i<=10;i++)g.addColorStop(i/10,`rgba(0,0,0,${1-sst(0,1,i/10)})`);x.fillStyle=g;x.fillRect(-300,0,600,300);x.restore();x.globalCompositeOperation='destination-in';const h=x.createLinearGradient(0,0,540,0);h.addColorStop(0,'rgba(0,0,0,0)');h.addColorStop(.16,'#000');h.addColorStop(.82,'#000');h.addColorStop(.97,'rgba(0,0,0,0)');x.fillStyle=h;x.fillRect(0,0,540,960);return BM}
shot(7,16.167,23.733,{paper:1,fast:[[18.86,19.42,14],[20.25,20.7,8],[21.38,22.2,12],[22.8,23.4,8]],
 post(t){const v=cam7(t);return{uDef:24*Math.pow(1-cl((t-16.167)/.26),2)+7*Math.sin(Math.PI*cl((t-18.9)/.42))+8*Math.sin(Math.PI*cl((t-21.38)/.26)),cam:[540-v.x*v.z,960-v.y*v.z,v.z],uSatP:0,uCon:.75,uDimP:1.04,uWarm:0,uKeyY:t<20?1230:1080,uShade:t<20||t>21.3?.75:0}},
 draw(t){const v=cam7(t);for(const c of [B,P,F])c.setTransform(v.z,0,0,v.z,540-v.x*v.z,960-v.y*v.z);
 // the lines from the tags to him
 if(t>21.9)for(const g of TG){const i=TG.indexOf(g),t0=Math.max(22.1,g.t+.06)+(i<2?i*.12:0),e=out((t-t0)/.34,3);if(e<=0)continue;const x0=g.x,y0=twY(g.x)+g.len+150,x1=540+(i-1.5)*46,y1=1160,pt=s=>{const a=(1-s)**3,b=3*(1-s)**2*s,c=3*(1-s)*s*s,d=s**3;return[a*x0+b*x0+c*x1+d*x1,a*y0+b*(y0+150)+c*(y1-300)+d*y1]};
  const pth=()=>{B.beginPath();for(let k=0;k<=36;k++)B[k?'lineTo':'moveTo'](...pt(k/36*e))};B.lineCap='round';B.save();B.translate(5,8);B.strokeStyle='rgba(20,30,70,.15)';B.lineWidth=6;pth();B.stroke();B.restore();B.strokeStyle='#3f6fd4';B.lineWidth=4.2;pth();B.stroke();
  const run=(s,al)=>{if(s<=0||s>=1)return;const p=pt(s);B.save();B.globalAlpha=al;B.fillStyle=(()=>{const g2=B.createRadialGradient(p[0],p[1],0,p[0],p[1],40);g2.addColorStop(0,'rgba(120,165,255,.75)');g2.addColorStop(1,'rgba(120,165,255,0)');return g2})();B.beginPath();B.arc(p[0],p[1],40,0,7);B.fill();B.fillStyle='#fff';B.beginPath();B.arc(p[0],p[1],10,0,7);B.fill();B.restore()};
  const a0=[22.72,22.84,22.90,23.14][i];run(sst(a0,23.56,t)*.86,1)}
 // the twig
 const full=sst(19.06,19.26,t);B.save();
 if(full<1&&GNOW){const [a,b,f]=GNOW;for(const [q,al] of [[a,1],[b,f]]){if(!q||al<=0)continue;B.globalAlpha=al*(1-0);shade(B,q.s,-80+20,TY-260+30,1240,520,.30*(al==1?1:.4));B.globalAlpha=al;B.drawImage(q.b,-80,TY-260,1240,520)}}
 if(full>0){B.globalAlpha=full;shade(B,SH.twigFull,-80+20,TY-260+30,1240,520,.30);B.globalAlpha=full;B.drawImage(IM.twigFull,-80,TY-260,1240,520)}B.restore();
 // cherries, shoots, strings and tags
 for(const g of TG){const i=TG.indexOf(g),A=g.t-.27,u=t-A;if(u<-.35)continue;const y0=twY(g.x)+8,ge=out((u+.33)/.34,3);
  B.save();B.translate(g.x,y0-6);B.rotate((i%2?-.12:.12));B.scale(ge,ge);B.drawImage(IM.shoot,-34,-8,68,68);B.restore();
  if(u>0){const d=u<.15?Math.pow(u/.15,1.7):1+.16*Math.exp(-7*(u-.15))*Math.sin((u-.15)*26),sw=(i%2?-1:1)*.12*Math.exp(-1.35*u)*Math.sin(u*5.1+.5)+.012*Math.sin(t*1.6+i),yaw=1.50*Math.exp(-6.5*u)*Math.cos(u*8.5)+.10*Math.sin(t*1.2+i*2)*cl(u);const px=g.x+(i%2?3:-3),py=y0+38,L=(g.len-46)*d,sc=mix(1.2,1,out(u/.33,4));
   B.save();B.translate(px,py);B.rotate(sw);twine(B,0,-2,0,L+2,3.0,{sh:9,only:-1});B.save();B.translate(0,L);B.scale(sc,sc);tag(B,TW,{yaw,sh:.34,sx:12,sy:17,draw:c=>{const q=sst(.12,.25,u),v=1-sst(23.54,23.63,t);if(q*v>0){if(v<1){c.filter='opacity('+v.toFixed(3)+')'}tagName(c,g.s,g.b,q,q);c.filter='none'}}});B.restore();twine(B,0,-2,0,L+1,3.0,{only:1});B.restore()}
  // the cherry beside it swells as it settles
  const cu=(t-g.t-.10)/.5;if(cu>0){const s=out(cu,3)*(1+.18*Math.sin(Math.PI*cl(cu)));const cx=g.x+[78,74,78,72][i];hangCherry(B,'c'+(i%3),cx,twY(cx)+4,25*s,.05*Math.sin(t*2+i*2)+.16*Math.exp(-3*cu)*Math.sin(cu*7),{sh:.30,sx:11,sy:15})}}
 // him, in black and white
 if(t<19.25)paperMan(.68,172,812,1);else if(t>21.33)paperMan(.84,96,672);
 const fd=1-sst(18.98,19.2,t);if(fd>0){F.save();F.globalAlpha=fd;const sB=solid('learned','serif',610,'blue',7);const li=width('I','sans',92)+34,x0=540-(li+610)/2;line(F,t,[['I',17.24]],x0,640,92,{dark:1});F.globalAlpha=fd;land(F,t,17.36,sB,x0+li,640,{from:1.2,sx:8,sy:12});F.globalAlpha=fd;line(F,t,[['this',17.81],['language',18.09],['from',18.57]],540,790,92,{dark:1,al:'c'});F.restore()}}});

// ROW 10  I will teach you
shot(10,23.733,25.2,{use:'RF',fast:[[24.42,24.8,4]],draw(t){view(1.2,-100,-370,push(t,23.7,.010));cap(t,[['I',23.98],['will',24.04],['teach',24.24],['you',24.48,'ital',2.1]])}});

// ROW 11  some words and phrases in this language.
const born=i=>25.52+i*.158;
shot(11,25.2,28.567,{fast:[[25.3,25.9,10],[25.9,27.0,4]],post:()=>({uShade:.35}),draw(t){view(1,0,-52,{...push(t,25.2,.007),person:1});roomTwig(t,{t0:25.30,born});
 cap(t,[['some',24.9],['words',25.32],['and',26.14]],{end:26.33});cap(t,[['phrases',26.32,'ital',2.0]],{end:27.30});
 cap(t,[['in',27.32],['this',27.58],['language.',28.02,'ital',1.7]])}});

// ROW 12  Hello!
const jump=(t,t0)=>{const u=t-t0;return u>0&&u<.42?Math.sin(Math.PI*u/.42)*(1-u/.42)*1.6:0};
shot(12,28.567,30.133,{fast:[[28.78,29.2,12]],post:t=>({uShade:.95,uKeyY:560,uDimR:1-.22*sst(28.78,28.92,t),uVig:.36}),draw(t){const k=t>28.88?7*Math.exp(-9*(t-28.88))*Math.sin((t-28.88)*40):0;view(1,0,138+k,{...push(t,28.567,.012),person:1});
 const sw=solid('Hello!','sans',960,'white',13);land(B,t,28.86,sw,62,512+k*.5,{from:1.28,sx:24,sy:32,sh:.5});
 roomTwig(t,{ripe:i=>i==0?cl((t-28.86)/.14):0,jump:i=>i==0?jump(t,28.90):0,jolt:(t,i)=>t>28.88?.12*Math.exp(-3*(t-28.88))*Math.sin((t-28.88)*9+i*.5):0})}});

// ROW 13  My name is Daniel.
const nameLine=(c,t)=>{const s=172,ws=[['My',30.24],['name',31.32],['is',32.25]];let L=0;const w=ws.map(q=>{const x=L;L+=width(q[0],'sans',s)+.25*s;return x});L-=.25*s;c.fillStyle=INK;ws.forEach((q,i)=>{const p=(t-q[1]+.03)/.14;if(p<=0)return;c.globalAlpha=out(p,2);put(c,q[0],'sans',s,-L/2+w[i],212);c.globalAlpha=1});
 const p=(t-33.01+.05)/.32;if(p>0){const f=330,W1=width('Daniel','serif',f),z=mix(1.25,1,out(p,4));c.globalAlpha=out(p*2.2,2);c.save();c.translate(0,462);c.scale(z,z);c.fillStyle=ramp(c,-W1/2,0,W1/2,0,['#2a319c','#2954ae','#2c7ebe']);put(c,'Daniel','serif',f,-W1/2,0);c.restore();c.globalAlpha=1}};
const dive13=t=>{const d=inn((t-33.40)/.27,2.4),K=1+d*2.7,ox=618,oy=1520;return[ox-ox*K+(540-ox)*d,oy-oy*K+(960-oy)*d,K]};
shot(13,30.133,33.667,{fast:[[30.2,30.7,12],[33.40,33.667,16]],post:t=>({uShade:.35,uHand:t<33.62?1:0,hand:dive13(t),uDef:20*inn((t-33.42)/.2,1.5)}),draw(t){const d=inn((t-33.40)/.27,2.4),K=1+d*2.7,ox=618,oy=1520;const mv=c=>{c.setTransform(K,0,0,K,ox-ox*K+(540-ox)*d,oy-oy*K+(960-oy)*d)};
 ZF=d>0?{z:K,x:ox-ox*K+(540-ox)*d,y:oy-oy*K+(960-oy)*d}:null;view(1.05,-27,-128,{z:1+.006*(t-30.13),person:1});ZF=null;
 mv(B);roomTwig(t,{ripe:i=>i==0?1:i==1?cl((t-33.01)/.16):0,jump:i=>i==1?jump(t,33.05):0});
 const u=t-30.20;if(u>0){mv(F);const e=u<.13?Math.pow(u/.13,1.6):1,a=.16*Math.exp(-2.1*u)*Math.sin(u*7+.8)+.018*Math.sin(t*1.5)-.02;const big=mix(2.1,1,out(u/.30,4));F.globalAlpha=out(u/.12,2);F.translate(602,1398+(1-out(u/.30,4))*90);F.scale(big,big);F.rotate(a);
  // its own loop of twine over the collar
  twine(F,0,-36,0,32,4.4,{only:-1});F.save();F.translate(0,30);tag(F,386,{yaw:.9*Math.exp(-7*u)*Math.cos(u*9),sh:.75,sx:12,sy:18,draw:c=>nameLine(c,t)});F.restore();twine(F,0,-36,0,31,4.4,{only:1})}}});

// ROW 14  What is your name?
function tagPage(t,dy=0,wa=1){const z=nearZ(t,33.667,2.8,.03),cx=590,cy=1240;for(const c of [B,F])c.setTransform(z,0,0,z,cx*(1-z),cy*(1-z)+dy);
 const u=t-33.6,a=-.045+.050*Math.exp(-.9*u)*Math.cos(u*4.2)+.008*Math.sin(t*1.9);B.save();B.translate(606,-420);B.rotate(a+.055);twine(B,0,-300,-30,1404,8,{sh:26,only:-1});B.save();B.translate(-30,1400);B.rotate(-.045);
 tag(B,890,{yaw:.10*Math.sin(t*1.4),sh:.40,sx:34,sy:50,draw:c=>{c.fillStyle='rgba(63,111,212,.50)';c.fillRect(-470,412,940,7);cursor(c,t-33.7,-452,165,225,15,'#3f6fd4')}});B.restore();twine(B,0,-300,-30,1402,8,{only:1});B.restore();
 if(wa<=0)return;F.globalAlpha=wa;const sw=solid('your','serif',450,'blue',8);line(F,t,[['What',33.78],['is',34.64]],LX,330,104,{dark:1});land(F,t,34.86,sw,LX-4,535,{from:1.22,sx:10,sy:14});line(F,t,[['name?',35.14]],LX,712,104,{dark:1})}
shot(14,33.667,35.933,{paper:1,use:'BF',fast:[[34.8,35.15,10]],post:t=>pagePost(t,33.667,2.8,590,1240,.03),draw(t){tagPage(t)}});

// ROW 15  Nice to meet you.
const SPL=700,V16=[1.35,-270,-690];
const split=t=>t<36.0+.3?mix(1960,SPL,out((t-35.933)/.32,3.4)):t<37.5?SPL:mix(SPL,-60,io(37.50,37.80,t));
shot(15,35.933,37.8,{fast:[[35.93,36.25,12],[36.25,36.9,14],[37.5,37.8,12]],use:'RBF',post:t=>({uSplit:split(t),uSpV:Math.abs(split(t+.013)-split(t-.013))*.5,uDef:Math.min(18,Math.abs(split(t+.013)-split(t-.013))*.07),cam:[0,split(t)-SPL,1],uVig:.15}),draw(t){const q=split(t),e=io(37.50,37.80,t),y0=q+455-SPL;
 view(mix(1.0,V16[0],e),mix(0,V16[1],e),mix(y0,V16[2],e),{z:1+.010*(t-35.93)*(1-e),cy:1100});
 if(t<36.28)tagPage(t,q-1960,1-sst(35.92,35.97,t));
 const oy=(q-SPL)*(e>0?1:.6),r=98;B.setTransform(1,0,0,1,0,oy);const w=t-36.68;
 if(t>36.26)for(const s of [-1,1]){const k=s<0?'long0':'long1',f=fruitAt(k,r);const a=-s*.085*Math.abs(Math.sin(w*5.6))*Math.exp(-3.0*w);
  const px=540+s*(r*.962),py=-232;B.save();hangCherry(B,k,px-f[0],py,r,(w<0?-s*1.52*Math.sin(Math.min(Math.PI/2,-w*2.6)):a),{sh:.30,sx:34,sy:44});B.restore()}
 if(t<36.02)return;F.setTransform(1,0,0,1,0,oy);F.globalAlpha=1-sst(37.46,37.58,t);const sw=solid('meet','ital',300,'blue',5);const s=82,w1=width('Nice','sans',s)+width('to','sans',s)+.62*s,tot=w1+300+.3*s+width('you.','sans',s),x0=540-tot/2;line(F,t,[['Nice',36.06],['to',36.40]],x0,648,s,{dark:1});land(F,t,36.68,sw,x0+w1,648,{from:1.25,sx:6,sy:9});line(F,t,[['you.',36.98]],x0+w1+300+.3*s,648,s,{dark:1})}});

// ROW 16  How are you?
shot(16,37.8,39.1,{use:'RF',draw(t){view(...V16,{z:1+.018*(t-37.8),cy:600});cap(t,[['How',37.86],['are',38.13],['you?',38.43,'ital',2.0]])}});

// ROW 17  Thank you!
const ripeTo=n=>i=>i<n?1:0;
shot(17,39.1,40.233,{post:t=>({uShade:.35,uBlack:1-sst(40.13,40.23,t)*.97}),draw(t){view(1,0,-46,{...push(t,39.1,.012),person:1});roomTwig(t,{ripe:i=>i<5?1:i==5?cl((t-39.18)/.16):0,jump:i=>i==5?jump(t,39.23):0});
 const u=t-39.32;if(u>0){const x=962+46*Math.sin(u*4.6),y=96+u*760+260*u*u;F.save();F.translate(x,y);F.rotate(.9*Math.sin(u*4.2+.8)+.4);F.transform(1,0,0,.35+.65*Math.abs(Math.cos(u*3.4)),0,0);F.shadowColor='rgba(0,0,0,.35)';F.shadowBlur=16;F.shadowOffsetX=10;F.shadowOffsetY=14;F.drawImage(IM.leaf,-64,-64,128,128);F.restore()}
 cap(t,[['Thank',39.21,'ital',1.95],['you!',39.45,'sans',1.12]],{y:1478,wide:770,x:486})}});

// ROW 18  Good luck!
let DR=null;
function drums(){if(DR)return DR;const w=290,p=380,n=6,c=mk(w,p*n),x=c.getContext('2d');x.fillStyle='#e9e5da';x.fillRect(0,0,w,p*n);x.globalAlpha=.16;x.fillStyle=x.createPattern(NOISE,'repeat');x.fillRect(0,0,w,p*n);x.globalAlpha=1;
 for(let i=0;i<n;i++){x.save();x.translate(w/2,p*i+p/2);x.fillStyle='rgba(60,55,45,.16)';x.fillRect(-w/2,-p/2-1,w,2);const g='#4c4c50';x.fillStyle=ramp(x,-60,-100,60,100,['#6b6b70','#3a3a3e']);
  if(i==0){hangCherry(x,'c0',stemX(2.3,.34)*86+0,-142,88,0,{sh:.22,sx:12,sy:14})}
  else if(i==2||i==4){x.font='700 250px SitkaV';x.textAlign='center';x.fillText('7',0,88);x.textAlign='left'}
  else if(i==1||i==5){x.beginPath();x.moveTo(0,-98);x.bezierCurveTo(62,-92,58,-10,72,34);x.quadraticCurveTo(80,58,100,66);x.lineTo(-100,66);x.quadraticCurveTo(-80,58,-72,34);x.bezierCurveTo(-58,-10,-62,-92,0,-98);x.fill();x.beginPath();x.arc(0,84,19,0,7);x.fill()}
  else for(const y of [-70,-17,36]){rr(x,-92,y,184,36,8);x.fill()}x.restore()}
 const b=mk(w,p*n),y=b.getContext('2d');const N=26;for(let i=0;i<N;i++){y.globalAlpha=1/(i+1);for(const o of [-p*n,0,p*n])y.drawImage(c,0,o+(i/N-.5)*150)}return DR={c,b,w,p,n}}
function drum(k,t,stop){const D=drums(),tot=D.p*D.n,u=t-stop,pos=u<0?(-u)*27*D.p*(.55+.45*cl(-u*9)):-26*Math.exp(-17*u)*Math.sin(u*44);const im=u<-.03?D.b:D.c,cx=540+k*310,cy=1170,Rr=430,hw=137,st=5;
 for(let y=-316;y<316;y+=st){const a0=Math.asin(y/Rr),a1=Math.asin(Math.min(.999,(y+st)/Rr)),s=((a0*Rr+D.p/2+pos)%tot+tot)%tot,h=(a1-a0)*Rr;B.drawImage(im,0,s,D.w,Math.min(h,tot-s),cx-hw-6,cy+y,hw*2+12,st+.8)}
 const g=ramp(B,0,cy-316,0,cy+316,['rgba(18,12,6,.93)','rgba(24,16,8,.42)','rgba(0,0,0,.03)','rgba(0,0,0,.0)','rgba(24,16,8,.36)','rgba(18,12,6,.93)']);B.fillStyle=g;B.fillRect(cx-hw-8,cy-318,hw*2+16,640);B.fillStyle=ramp(B,cx-hw,0,cx+hw,0,['rgba(20,12,4,.5)','rgba(0,0,0,0)','rgba(0,0,0,0)','rgba(20,12,4,.5)']);B.fillRect(cx-hw-8,cy-318,hw*2+16,640)}
const STOPS=[40.55,40.72,40.90];
shot(18,40.233,41.467,{use:'BF',sub:t=>t<40.95?24:1,post:t=>({uVig:.55,uHalo:.05+.20*Math.exp(-5*Math.max(0,t-40.9))*(t>40.9?1:0)+(t>40.9?.05:0),uBlack:t<40.33?cl((t-40.2)/.08):1}),draw(t){const u=t-40.233;let kick=0;for(const s of STOPS)if(t>s)kick+=6*Math.exp(-16*(t-s))*Math.sin((t-s)*60);const z=(1.10-.05*out(u/.6,3)+.025*u);B.setTransform(z,0,0,z,540*(1-z),1170*(1-z)+kick);
 [-1,0,1].forEach((k,i)=>drum(k,t,STOPS[i]));
 const lit=t>40.9?1:0,j=lit?Math.exp(-6*(t-40.9)):0;B.fillStyle=`rgba(8,5,2,${lit?0:.34})`;B.fillRect(60,840,960,660);if(lit){B.globalCompositeOperation='lighter';B.fillStyle=`rgba(255,196,120,${.045+.10*j})`;B.fillRect(60,840,960,660);B.globalCompositeOperation='source-over'}
 // glass before the drums
 for(const k of [-1,0,1]){B.save();B.beginPath();B.rect(540+k*310-134,862,268,618);B.clip();B.fillStyle=ramp(B,540+k*310-134,862,540+k*310+120,1300,['rgba(255,255,255,.20)','rgba(255,255,255,.05)','rgba(255,255,255,0)']);B.beginPath();B.moveTo(540+k*310-134,862);B.lineTo(540+k*310+70,862);B.lineTo(540+k*310-134,1240);B.fill();B.restore()}
 B.filter=`brightness(${(lit?1.12+.35*j:.80).toFixed(3)})`;B.drawImage(IM.slot,0,0,1080,1920);B.filter='none';
 const g=ramp(B,0,1420,0,1920,['rgba(0,0,0,0)','rgba(0,0,0,.86)']);B.fillStyle=g;B.fillRect(-80,1420,1240,700);
 line(F,t,[['Good',40.30]],150,300,104);const sw=solid('luck!','ital',620,'ivory',9);land(F,t,40.88,sw,290,580,{from:1.28,sx:10,sy:16,sh:.6})}});

// ROW 19  I miss you.
shot(19,41.467,42.95,{use:'RF',post:()=>({uSat:.80,uWarm:-.32,uDimR:.90,uVig:.42}),draw(t){view(1.15,-30,-240,{z:1+.004*(t-41.47)});cap(t,[['I',41.90],['miss',42.03,'ital',1.95],['you.',42.31]],{slow:.38,from:1.05})}});

// ROW 20 and 23  the forked stem, with one cherry and with two
function forkPage(t,a,left,right,bare,z){B.setTransform(z,0,0,z,540*(1-z),900*(1-z));const sx=52,sy=66;
 if(bare){const x=704,y=1132,g=B.createRadialGradient(x,y,96,x,y,176);g.addColorStop(0,'rgba(30,30,46,.0)');g.addColorStop(.30,'rgba(30,30,46,.06)');g.addColorStop(.46,'rgba(30,30,46,.085)');g.addColorStop(1,'rgba(30,30,46,0)');B.fillStyle=g;B.fillRect(480,900,460,460);const g2=B.createRadialGradient(x+14,y+18,10,x+14,y+18,150);g2.addColorStop(0,'rgba(30,30,46,.10)');g2.addColorStop(1,'rgba(30,30,46,0)');B.fillStyle=g2;B.fillRect(480,900,460,460)}
 const sh={sx,sy,only:'shade'};forkPart(B,0,0,{...sh,sh:.26});forkPart(B,1,left,{...sh,sh:.34});forkPart(B,bare?3:2,right,{...sh,sh:bare?.24:.34});
 forkPart(B,bare?3:2,right);forkPart(B,1,left);forkPart(B,0,0)}
const zoom20=t=>1.10-.030*(t-42.75);
shot(20,42.75,44.2,{paper:1,soft:1,use:'B',post:t=>{const z=zoom20(t);return{cam:[540*(1-z),900*(1-z),z]}},draw(t){const u=t-42.75;forkPage(t,0,.010*Math.sin(u*2.4),-.055*Math.exp(-1.3*u)*Math.sin(u*17)-.004*Math.sin(u*3),1,zoom20(t))}});

// ROW 21  There's more.
function lastCherry(t,x,y,r){const f=(Math.max(0,t-44.2)*8.5)%48,i=Math.floor(f),m=IM['last'+i],n=IM['last'+(i+1)%48],z=r/80,a=.05*Math.sin(t*1.9);B.save();B.translate(x,y);B.rotate(a);B.scale(z,z);const X=-104-stemX(3.4,.30*Math.cos(f*Math.PI*2/48+.5))*80,Y=-96;B.globalAlpha=.20;B.filter='blur(12px) brightness(0)';B.drawImage(m,X+30,Y+38);B.filter='none';B.globalAlpha=1;B.drawImage(m,X,Y);B.globalAlpha=f-i;B.drawImage(n,X,Y);B.restore()}
shot(21,44.2,48.133,{post:()=>({uShade:.3}),draw(t){view(1,0,-96,{z:1+.08*sst(44.2,48.13,t),cx:560,cy:760,person:1});
 B.save();B.translate(1120,130);B.rotate(-.05+.004*Math.sin(t*1.3));B.translate(-1120,-62);shade(B,SH.twigRoom,790+20,-58+28,1200,220,.28);const lx=952;lastCherry(t,lx,62-100*cyR((lx-830)/100)+2,66);B.drawImage(IM.twigRoom,790,-58,1200,220);B.restore();
 const a=1-sst(46.5,46.9,t);if(a>0)cap(t,[["There\u2019s",44.40],['more.',44.64,'ital',2.0]],{end:46.9,y:1482,wide:800,x:492})}});

// ROW 22  I love you.
const TWL=mk(1200,220),TLX=TWL.getContext('2d');
shot(22,48.133,51.45,{post:t=>{const d=sst(48.2,49.6,t);return{uShade:.45,uKeyY:470,uDimR:1-.30*d,uDimP:1+.02*d,uWarm:.25+.55*d,uVig:.30+.16*d,uGlow:.10*Math.sin(Math.PI*cl((t-48.45)/1.6))}},draw(t){view(1,0,-62,{z:1+.08*sst(48.0,52.0,t),cy:420,person:1});
 const p=cl((t-48.39)/.52);roomTwig(t,{ripe:i=>i<8?1:p,jump:i=>i==8?jump(t,48.62)*.7:0,over(){const q=(t-48.62)/1.25;if(q>0&&q<1){const x=mix(1250,-150,q);TLX.globalCompositeOperation='source-over';TLX.clearRect(0,0,1200,220);TLX.drawImage(IM.twigRoom,0,0,1200,220);TLX.globalCompositeOperation='source-in';const g=TLX.createLinearGradient(x-280,0,x+280,0);g.addColorStop(0,'rgba(255,180,90,0)');g.addColorStop(.5,'rgba(255,186,112,.46)');g.addColorStop(1,'rgba(255,180,90,0)');TLX.fillStyle=g;TLX.fillRect(0,0,1200,220);B.save();B.globalCompositeOperation='lighter';B.drawImage(TWL,-40,-58,1200,220);B.filter='blur(14px)';B.globalAlpha=.8;B.drawImage(TWL,-40,-58,1200,220);B.restore()}}});
 cap(t,[['I',48.32],['love',48.39,'ital',2.15],['you.',48.71]],{from:1.24,max:136})}});

// ROW 23  nobody is missing any more
shot(23,51.2,53,{paper:1,soft:1,use:'B',fast:[[51.35,51.95,8]],post:t=>{const z=1.04+.006*(t-51.2);return{cam:[540*(1-z),900*(1-z),z]}},draw(t){const w=t-51.75;let L=.006*Math.sin(t*2)*(w<0?1:0),Rg;if(w<0)Rg=-.95*Math.sin(Math.min(Math.PI/2,-w*2.9));else{const k=Math.exp(-4.2*w);Rg=.055*k*Math.sin(w*6.2)-.022*k*Math.abs(Math.sin(w*9));L=.075*k*Math.sin(w*6.2)}const near=sst(-.02,.10,w);forkPage(t,0,L-.0055*near,Rg+.0055*near,0,1.04+.006*(t-51.2))}});

// ---------- what happens between two pictures
const FLASH=[[3.70,.34],[13.60,.44],[28.567,.30],[30.133,.30],[39.10,.36],[48.133,.26]];
const JOIN=[{a:23.60,b:23.86,at:23.733,k:'whip'},{a:42.75,b:42.95,k:'soft',from:19,to:20},{a:51.2,b:51.45,k:'soft',from:22,to:23}];
const byRow=r=>S.find(s=>s.row==r);
async function fill(s,t){const t1=cl(t,s.a+1e-3,Math.min(s.b,52.63)-.034);const need=s.use.includes('R')||s.use.includes('P');PIC=s.use.includes('R')?await TALK.picture(t1):null;PER=s.use.includes('P')?await TALK.person(t1):null;
 if(s.row==7&&t<19.3){const g=cl((gT(t)+.5)/11.3*(GN-1),0,GN-1),i=Math.floor(g);GNOW=[await growPic(i),await growPic(Math.min(GN-1,i+1)),g-i]}}
window.ready=(async()=>{const f=[new FontFace('SitkaV','url(file:///C:/Windows/Fonts/SitkaVF.ttf)',{weight:'100 900'}),new FontFace('SitkaV','url(file:///C:/Windows/Fonts/SitkaVF-Italic.ttf)',{weight:'100 900',style:'italic'})];
 await Promise.all(f.map(q=>q.load().then(x=>document.fonts.add(x))));
 NOISE=mk(256,256);{const x=NOISE.getContext('2d'),d=x.createImageData(256,256);for(let i=0;i<65536;i++){const v=rnd(i)*160+rnd((i%256>>2)+(i>>10)*91+7)*95;d.data.set([v,v,v,255],i*4)}x.putImageData(d,0,0)}
 await loadThings();await Promise.all([loadImg('slot','img/slot.png'),loadImg('leaf','img/leaf.png'),...[...Array(48)].map((_,i)=>loadImg('last'+i,`img/last_${String(i).padStart(3,'0')}.png`))])})();
window.seek=async t=>{await window.ready;const o={};const e=t+.004;let A=S.find(s=>e>=s.a&&e<s.b&&!(s.row==20&&t<42.95)&&!(s.row==23&&t<51.45))||S[S.length-1],C=null;
 for(const j of JOIN)if(t>j.a&&t<j.b){if(j.k=='soft'){A=byRow(j.from);C=byRow(j.to);o.uTwo=1;o.uMix=sst(j.a,j.b,t)}else{A=byRow(7);C=byRow(10);const q=x=>io(j.a,j.b,x);o.uTwo=2;o.uShift=q(t);o.uVel=Math.max(4,(q(t+.012)-q(t-.012))*1920)}}
 await fill(A,t);compose(A,t,done[0]);if(C){await fill(C,t);compose(C,t,done[1])}
 for(const [a,k] of FLASH)if(t>=a-.002&&t<a+.26)o.uFlash=k*Math.pow(1-(t-a)/.26,1.6);
 o.uWhite=t<11.0?.96*inn((t-10.80)/.2,2.4):t<11.14?.96*(1-(t-11.0)/.14):t>13.5&&t<13.6?.9*inn((t-13.5)/.1,2):0;
 finish(t,o)};
