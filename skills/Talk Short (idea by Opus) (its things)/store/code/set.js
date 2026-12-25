// What stands around the speakers, and the places the speakers leave free.
const BUST=[[.0,1],[.03,.80],[.12,.70],[.33,.62],[.41,.56],[.40,.50],[.35,.42],[.33,.27],[.36,.12],[.43,.03],[.5,0],[.57,.03],[.64,.12],[.67,.27],[.65,.42],[.60,.50],[.59,.56],[.67,.62],[.88,.70],[.97,.80],[1,1]];
// where a person stood in each shot: left, top, width, height. In a talk short the cut-out footage goes there
const PLACE={"A": [540.0, 70.0, 1035.0, 845.0], "Ah1": [415.0, 465.0, 282.0, 450.0], "Ah2": [965.0, 505.0, 445.0, 410.0], "H": [-10.0, 520.0, 1535.0, 395.0], "C": [236.0, 515.0, 1294.0, 400.0], "Ch": [65.0, 452.0, 285.0, 463.0], "E": [380.0, 78.0, 1020.0, 837.0], "Eh1": [195.0, 388.0, 275.0, 442.0], "Eh2": [1178.0, 336.0, 240.0, 464.0], "G": [505.0, 132.0, 825.0, 783.0], "Gh": [455.0, 540.0, 235.0, 180.0], "I": [240.0, 145.0, 825.0, 770.0], "Uh1": [240.0, 682.0, 180.0, 233.0], "Uh2": [772.0, 553.0, 172.0, 267.0], "L": [280.0, 95.0, 800.0, 820.0], "Lh1": [478.0, 512.0, 202.0, 158.0], "Lh2": [866.0, 480.0, 196.0, 190.0], "M": [265.0, 82.0, 770.0, 833.0], "Mh": [565.0, 560.0, 103.0, 140.0], "S": [-10.0, 143.0, 1545.0, 772.0], "B": [262.0, 247.0, 683.0, 668.0], "Bh": [928.0, 668.0, 190.0, 247.0], "Q": [402.0, 155.0, 523.0, 557.0], "N": [132.0, 262.0, 322.0, 346.0], "T1": [487.0, 415.0, 165.0, 330.0], "T2": [884.0, 399.0, 162.0, 341.0], "V": [631.0, 272.0, 304.0, 388.0]};
const OUTL=new Proxy({},{get:(_,k)=>{const b=PLACE[k];return !b||/h/.test(k)?null:BUST.map(p=>[b[0]+p[0]*b[2],b[1]+p[1]*b[3]])}});
function man(k,m={}){const o=OUTL[k];if(o)blob(P,o,m)}
const sway=(t,i,a=6)=>({x:a*Math.sin(t*1.3+i)+a*.4*Math.sin(t*3.1+i*2),y:a*.5*Math.sin(t*1.7+i*3)});

// ---------- things drawn once
const PRE={};
function pre(){
 // the box of the sponsor, front side
 let c=PRE.box=mk(700,800),x=c.getContext('2d');let g=x.createLinearGradient(0,0,700,800);g.addColorStop(0,'#24262c');g.addColorStop(.45,'#121317');g.addColorStop(1,'#08090b');x.fillStyle=g;x.fillRect(0,0,700,800);
 g=x.createLinearGradient(0,560,0,800);g.addColorStop(0,'rgba(20,70,170,0)');g.addColorStop(.45,'rgba(24,84,190,.55)');g.addColorStop(1,'rgba(10,30,80,.05)');x.fillStyle=g;x.fillRect(0,0,700,800);
 x.fillStyle='#dfe3ea';x.font='700 74px "Segoe UI"';x.fillStyle='#2f7fd8';x.beginPath();x.moveTo(596,150);x.lineTo(616,150);x.lineTo(640,179);x.lineTo(616,208);x.lineTo(596,208);x.lineTo(618,179);x.fill();
 const poly=(p,f)=>{x.fillStyle=f;x.beginPath();p.forEach((q,i)=>i?x.lineTo(...q):x.moveTo(...q));x.fill()};
 g=x.createLinearGradient(330,280,560,620);g.addColorStop(0,'#aab0c4');g.addColorStop(.5,'#6d7288');g.addColorStop(1,'#3a3d4c');poly([[395,265],[540,470],[410,650],[268,470]],g);g=x.createLinearGradient(200,300,330,600);g.addColorStop(0,'#59607a');g.addColorStop(1,'#15171d');poly([[196,320],[268,470],[410,650],[262,560]],g);poly([[396,265],[402,272],[272,472],[268,470]],'#d8dcea');
 x.fillStyle='rgba(255,255,255,.35)';x.fillRect(0,0,700,3);x.fillStyle='rgba(255,255,255,.12)';x.fillRect(0,0,3,800);
 for(const [n,b] of [['box1',5],['box2',11]]){const d=PRE[n]=mk(780,880),y=d.getContext('2d');y.filter=`blur(${b}px)`;y.drawImage(c,40,40)}
 const soft=(n,m,b,w,h)=>{const d=PRE[n]=mk(w+80,h+80),y=d.getContext('2d');y.imageSmoothingQuality='high';y.filter=`blur(${b}px)`;y.drawImage(m,40,40,w,h)};
 soft('chairS',IM.chair,7,900,900);soft('micS',IM.mic,7,1000,1500);
 for(const [n,a,b] of [['lid','#9a9ea6','#4d5158'],['lidD','#6d737a','#2a2e33']]){const d=PRE[n]=mk(1500,1000),y=d.getContext('2d');y.drawImage(IM.lid,0,0);y.globalCompositeOperation='multiply';const q=y.createLinearGradient(200,40,700,960);q.addColorStop(0,a);q.addColorStop(1,b);y.fillStyle=q;y.fillRect(0,0,1500,1000);y.globalCompositeOperation='destination-in';y.drawImage(IM.lid,0,0)}
 {const d=PRE.cup=mk(500,750),y=d.getContext('2d');y.drawImage(IM.cup,0,0);y.globalCompositeOperation='multiply';y.fillStyle='#8b8e94';y.fillRect(0,0,500,750);y.globalCompositeOperation='destination-in';y.drawImage(IM.cup,0,0)}
 {const m=IM.paper,d=PRE.paper=mk(m.width,m.height),y=d.getContext('2d');y.drawImage(m,0,0);y.globalCompositeOperation='destination-in';const q=y.createLinearGradient(m.width*.84,0,m.width*.985,0);q.addColorStop(0,'#000');q.addColorStop(1,'rgba(0,0,0,0)');y.fillStyle=q;y.fillRect(0,0,m.width,m.height)}
 // screen of the small computer
 c=PRE.tab=mk(760,560);x=c.getContext('2d');rr(x,0,0,760,560,26);x.fillStyle='#0c0d10';x.fill();g=x.createLinearGradient(0,0,760,560);g.addColorStop(0,'#8a93a6');g.addColorStop(.25,'#5f8d92');g.addColorStop(1,'#2f5a5e');rr(x,16,16,728,528,14);x.fillStyle=g;x.fill();x.fillStyle='#0c0d10';rr(x,330,10,100,26,8);x.fill();x.fillStyle='rgba(12,20,24,.86)';x.fillRect(16,96,728,74);x.fillStyle='rgba(220,240,240,.55)';for(let i=0;i<9;i++){rr(x,50+(i%3)*230,210+Math.floor(i/3)*104,110+60*rnd(i),12,6);x.fill();x.globalAlpha=.5;rr(x,50+(i%3)*230,238+Math.floor(i/3)*104,150+20*rnd(i+9),9,4);x.fill();x.globalAlpha=1}
 // rows of the hall: the clay people, blue
 PRE.crowd=['manB','woT','casT','woc','oldT','cas','wo','manB','wocT','old'].map((n,i)=>{const m=IM[n];if(!m)return null;const h=Math.round(m.height*.50),d=mk(m.width,h),y=d.getContext('2d');y.drawImage(m,0,0,m.width,h,0,0,m.width,h);y.globalCompositeOperation='multiply';y.fillStyle='#4a6cf0';y.fillRect(0,0,m.width,h);y.globalCompositeOperation='multiply';const g=y.createLinearGradient(m.width*.2,0,m.width*.85,h*.8);g.addColorStop(0,'#d4dbff');g.addColorStop(.45,'#8b96cc');g.addColorStop(1,'#1c2030');y.fillStyle=g;y.fillRect(0,0,m.width,h);
  y.globalCompositeOperation='destination-in';y.drawImage(m,0,0,m.width,h,0,0,m.width,h);y.globalCompositeOperation='destination-out';const q=y.createLinearGradient(0,h*.62,0,h);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,'#000');y.fillStyle=q;y.fillRect(0,0,m.width,h);
  const lv=[d];for(let k=1;k<4;k++){const s=mk(Math.round(d.width/2**k),Math.round(d.height/2**k)),z=s.getContext('2d');z.imageSmoothingQuality='high';z.drawImage(lv[k-1],0,0,s.width,s.height);lv.push(s)}return lv}).filter(Boolean);
 // the army, darker from row to row
 PRE.bots=[];for(let r=0;r<9;r++){const h=[600,520,440,360,300,250,210,180,160][r];PRE.bots.push([0,1,2].map(v=>{const m=IM['robot'+v],w=Math.round(h*m.width/m.height);let s=m,hh=m.height;while(hh/2>h){const q=mk(Math.round(s.width/2),Math.round(s.height/2)),z=q.getContext('2d');z.imageSmoothingQuality='high';z.drawImage(s,0,0,q.width,q.height);s=q;hh/=2}
  const d=mk(w,h),y=d.getContext('2d');y.imageSmoothingQuality='high';y.drawImage(s,0,0,w,h);y.globalCompositeOperation='source-atop';y.fillStyle=`rgba(3,4,7,${.34+.05*r})`;y.fillRect(0,0,w,h);const g=y.createLinearGradient(0,0,0,h);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.45)');y.fillStyle=g;y.fillRect(0,0,w,h);return d}))}
 PRE.small=[0,1,2].map(v=>{let s=IM['robot'+v];while(s.height>300){const q=mk(Math.round(s.width/2),Math.round(s.height/2)),z=q.getContext('2d');z.imageSmoothingQuality='high';z.drawImage(s,0,0,q.width,q.height);s=q}return s});
}
// ---------- the room of the talk
const sign=()=>{};
function box(x,y,w,n=0,a=1){B.save();B.globalAlpha=a;const s=w*K/700,m=n==0?PRE.box:PRE['box'+n],o=n?40:0;B.drawImage(m,X(x)-o*s,Y(y)-o*s,m.width*s,m.height*s);B.restore()}
function chair(x,y,w,a=.55,sq=1){B.save();B.globalAlpha=a;const s=w*K/900;B.drawImage(PRE.chairS,X(x)-40*s,Y(y)-40*s,980*s,980*s*sq);B.restore()}
function mic(x,y,w,ang,soft=0,a=1){F.save();if(a<1)F.filter=`brightness(${a})`;F.translate(X(x),Y(y));F.rotate(ang);const s=w*K/228;F.scale(s,s);if(soft)F.drawImage(PRE.micS,-540,-130);else F.drawImage(IM.mic,-500,-90);F.restore()}
function lid(x,y,w,d){const s=w*K/1391;F.drawImage(d?PRE.lidD:PRE.lid,X(x)-61*s,Y(y)-47*s,1500*s,1000*s)}
function desk(dx=0,dy=0,d=1){ // the second speaker's desk, before him
 F.save();F.translate(dx*K,dy*K);if(d<1)F.filter=`brightness(${d})`;
 F.save();F.translate(X(1120),Y(772));F.rotate(.06);let g=F.createLinearGradient(0,-14,0,34);g.addColorStop(0,'#34363b');g.addColorStop(.3,'#17181b');g.addColorStop(1,'#050506');F.fillStyle=g;rr(F,0,-14,620,44,18);F.fill();F.restore();
 F.drawImage(PRE.cup,X(1330),Y(700),190,285);
 F.save();F.transform(1,-.16,.34,1,X(905),Y(778));F.drawImage(PRE.tab,0,0,390,300);F.restore();
 mic(752,556,96,-.27);lid(216,728,588,1);F.restore()}

// the hall: rows of people one behind the other. d0 = how far the camera has gone back
function hall(t,t0,back,o={}){const rows=11;for(let r=rows-1;r>=0;r--){const p=(t-t0-r*.055)/.26;if(p<=0)continue;const e=out(p,3),d=1+r*.52+back,s=2.35/d,yy=172+back*66+215/d+(o.y||0);const step=475/d,n=Math.ceil(1100/step)+1,dim=Math.max(0,(1-r*.085))*e;
  for(let i=-n;i<=n;i++){const id=r*37+i*11+400,m=PRE.crowd[Math.floor(rnd(id)*PRE.crowd.length)];const im=m[s>.6?0:s>.32?1:s>.16?2:3],w=m[0].width*s,h=m[0].height*s;const xx=960+(i+(r%2)*.5+(rnd(id+1)-.5)*.22)*step+3*Math.sin(t*1.1+id),y=yy+(rnd(id+2)-.5)*46/d+(1-e)*46/d;if(xx<-w||xx>W+w)continue;
   B.globalAlpha=dim;const fl=rnd(id+3)>.72?-1:1;B.save();B.translate(xx,y);B.scale(fl*s*(m[0].width/im.width),s*(m[0].width/im.width));B.drawImage(im,-im.width/2,0);B.restore()}
  // the air between two rows
  B.globalAlpha=.16;B.fillStyle='#000208';B.fillRect(0,0,W,H)}
 B.globalAlpha=1;const g=B.createLinearGradient(0,700,0,1010);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'#000');B.fillStyle=g;B.fillRect(0,0,W,H)}
function army(t,t0){for(let r=8;r>=0;r--){const p=(t-t0-r*.062)/.24;if(p<=0)continue;const e=out(p,3),h=[372,318,270,230,195,166,141,120,102][r],feet=[1120,975,846,736,640,556,484,420,364][r]-34,step=h*.60,n=Math.ceil(1000/step)+1;
  for(let i=-n;i<=n;i++){const x=960+(i+(r%2)*.5)*step,id=i*7+r*31+99,v=x<700?1:x>1220?2:0,m=PRE.bots[r][v],w=h*m.width/m.height;if(x<-w||x>W+w)continue;B.globalAlpha=e*(1-.035*r);B.drawImage(m,x-w/2,feet-h+(1-e)*50+1.4*Math.sin(t*2+rnd(id)*6),w,h)}}
 B.globalAlpha=1;const g=B.createLinearGradient(0,820,0,1080);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.7)');B.fillStyle=g;B.fillRect(0,0,W,H)}
