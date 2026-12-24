(function(){
const L=window.LINES, T=window.ROWS, ID=['R1','R2','Y1','Y2','C'], HEL={R1:'red',R2:'red',Y1:'yellow',Y2:'yellow',C:'white'};
const G=780, FIREX=2190, FIREY=560, LADX=2545, CATX=2440, ROOF=300;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), lerp=(a,b,k)=>a+(b-a)*k, ease=k=>{k=cl(k);return k*k*(3-2*k)};
const lineAt=t=>{let i=L.findIndex(l=>t<l[2]);return i<0?L.length-1:i};
const row=i=>T[Math.max(0,i)];
const waterOn=(t,i)=>row(i).water==='on'||(i===11&&t<L[11][1]+L[11][2]-L[11][1]-1.8);
const hoseOn=(t,i)=>row(i).hose==='joined'&&!(i===7&&t<L[7][1]+2);
// trucks: x of truck1, truck2
const HOME=[390,40], FIRE=[1430,1080];
function trucks(t){const i=lineAt(t),l=L[i],m=row(i).trucks;let k=0,drive=false;
 if(m==='driving'){k=ease((t-l[1])/(l[2]-l[1]-0.3));drive=true}
 else if(m==='bakery')k=1;
 else if(m==='home'){k=1-ease((t-l[1]-1.3)/(l[2]-l[1]-1.6));drive=k>0&&k<1}
 return {x:[lerp(HOME[0],FIRE[0],k),lerp(HOME[1],FIRE[1],k)],moving:drive,k}}
const bunk={R1:150,R2:260,Y1:370,Y2:480,C:590};
const truckN={R1:0,R2:0,C:0,Y1:1,Y2:1}, seat={R1:40,R2:105,C:178,Y1:150,Y2:60};
const front={R1:1975,R2:2065,C:2150,Y1:1740,Y2:1640};
function spot(id,place,t){ if(place==='upstairs')return [bunk[id],380];
 if(place==='truck')return [trucks(t).x[truckN[id]]+seat[id], 705];
 if(place==='hydrant')return [1812,G]; if(place==='roof')return [CATX-60,ROOF]; return [front[id],G]; }
function person(id,t){const i=lineAt(t),l=L[i],now=row(i)[id],prev=i?row(i-1)[id]:'upstairs',n=ID.indexOf(id);
 const d=t-l[1], len=l[2]-l[1];
 if(now==='roof'){ // the chief: walk to the ladder, up, take the cat, down
  const a=spot(id,prev,t), f=d/len; let p,pose='walk',where='front',cat='roof';
  if(f<.2){p=[lerp(a[0],LADX,ease(f/.2)),G]}
  else if(f<.45){p=[LADX,lerp(G,ROOF,(f-.2)/.25)];pose='climb';where='roof'}
  else if(f<.6){p=[lerp(LADX,CATX+20,ease((f-.45)/.15)),ROOF];where='roof';if(f>.55){cat='carried';pose='carry'}}
  else if(f<.72){p=[lerp(CATX+20,LADX,ease((f-.6)/.12)),ROOF];pose='carry';where='roof';cat='carried'}
  else if(f<.95){p=[LADX,lerp(ROOF,G,(f-.72)/.23)];pose='carry';where='roof';cat='carried'}
  else{p=[LADX,G];pose='carry';where='front';cat='carried'}
  return {p,pose,where,cat}}
 let b=spot(id,now,t), a=spot(id,prev==='roof'?'front':prev,t); if(prev==='roof')a=[LADX,G];
 const label={upstairs:'upstairs',truck:'truck'+(truckN[id]+1),front:'front',hydrant:'hydrant'};
 const stay=now===prev; let p=b,pose='stand',where=label[now];
 if(!stay){
  if(prev==='upstairs'&&now==='truck'){ const s=[4,3,2,1,0][n]*0.75, q=d-s;
   if(q<0){p=a}else if(q<.45){p=[lerp(a[0],810,q/.45),380];pose='walk';where='upstairs'}
   else if(q<1){p=[810,lerp(380,G,(q-.45)/.55)];pose='slide';where='pole'}
   else if(q<1.4){const k=(q-1)/.4;p=[lerp(810,b[0],k),lerp(G,b[1],k)];pose='walk';where='moving'} }
  else { const k=d/(row(i).trucks==='home'?1.2:1.8); if(k<1){const e=ease(k);p=[lerp(a[0],b[0],e),lerp(a[1],b[1],e)];pose=e>0&&e<1?'walk':'stand';where=e>0?'moving':label[prev]} } }
 if(prev==='upstairs'&&!stay&&p===a)where='upstairs';
 if(pose==='stand'&&waterOn(t,i)&&now==='front'&&(id==='R1'||id==='R2'))pose='hose';
 return {p,pose,where}}
function fireAt(t){const i=lineAt(t),l=L[i],v=[0,.4,.68,1];const a=v[row(i-1).fire],b=v[row(i).fire];return lerp(a,b,ease((t-l[1]-0.5)/(l[2]-l[1]-2)))}
function catAt(t){const c=person('C',t);if(t<46.5)return{s:'roof',p:[CATX,ROOF]};
 const i=lineAt(t); if(row(i)[ 'C']==='roof'){ if(c.cat==='roof')return{s:'roof',p:[CATX,ROOF]};return{s:'carried',p:[c.p[0]+30,c.p[1]-60]}}
 if(row(i).trucks==='home'&&t-L[i][1]>1.25){const x=trucks(t).x[0]+275;return{s:'truck',p:[x,660]}}
 return{s:'carried',p:[c.p[0]+30,c.p[1]-60]}}
// world boxes
function world(t){const tr=trucks(t),b={};const i=lineAt(t),r=row(i);
 b.station=[0,0,900,780]; b.pole=[795,380,30,400]; b.lamp=[690,95,90,90];
 b.truck1=[tr.x[0],600,330,180]; b.truck2=[tr.x[1],600,330,180]; b.bakery=[2000,180,500,600]; b.hydrant=[1845,670,70,110];
 const fire=t>=18?fireAt(t):0; if(fire>0.01)b.fire=[FIREX-210*fire,FIREY-380*fire,420*fire,380*fire];
 const cat=catAt(t); b.cat=[cat.p[0]-50,cat.p[1]-90,100,90];
 const ppl={}; for(const id of ID){const q=person(id,t);ppl[id]=q;b[id]=[q.p[0]-35,q.p[1]-140,70,140]}
 if(hoseOn(t,i))b.hose=[1900,640,200,140];
 return{b,ppl,tr,fire,cat,r,i}}
// camera: frames what the line speaks of
function shot(i){const l=L[i],m=l[1]+(l[2]-l[1])*0.75;let names=l[4];
 if(names[0]==='map')names=['station'];
 let xs=[],ys=[],xe=[],ye=[];
 const times=i===3||i===5||i===10?[l[1]+.2,l[1]+(l[2]-l[1])*.5,m,l[2]-.2]:[m,l[2]-.1];
 for(const t of times){const w=world(t).b;for(const n of names){const v=w[n];if(!v)continue;xs.push(v[0]);ys.push(v[1]);xe.push(v[0]+v[2]);ye.push(v[1]+v[3])}}
 let x0=Math.min(...xs),y0=Math.min(...ys),x1=Math.max(...xe),y1=Math.max(...ye);
 const s=Math.min(1000/(x1-x0+40),1100/(y1-y0+40),3.2);
 return{cx:(x0+x1)/2,cy:(y0+y1)/2,s}}
let SHOTS=null;
function camera(t){if(!SHOTS)SHOTS=L.map((_,i)=>shot(i));const i=lineAt(t),a=SHOTS[Math.max(0,i-1)],b=SHOTS[i],k=ease((t-L[i][1])/1.1);
 let c={cx:lerp(a.cx,b.cx,k),cy:lerp(a.cy,b.cy,k),s:lerp(a.s,b.s,k)};
 if(i===5){const w=world(t);const x=(w.tr.x[1]+w.tr.x[0]+330)/2;const follow=ease((t-L[i][1])/1.1);c={cx:lerp(a.cx,x,follow),cy:lerp(a.cy,690,follow),s:lerp(a.s,1.3,follow)}}
 return c}
const VY=1120; // screen y of the camera centre
const scr=(c,v)=>[540+(v[0]-c.cx)*c.s, VY+(v[1]-c.cy)*c.s, v[2]*c.s, v[3]*c.s];
const clock=t=>{const k=[[0,0],[9,4],[13.5,5],[22.5,7],[27.5,14],[37,19],[46.5,38],[52,52],[56,100],[60,105]];let i=0;while(i<k.length-2&&t>k[i+1][0])i++;const m=Math.floor(lerp(k[i][1],k[i+1][1],cl((t-k[i][0])/(k[i+1][0]-k[i][0]))));return (21+Math.floor(m/60))+':'+String(m%60).padStart(2,'0')};
function water(c,p0,p1,t){c.strokeStyle='#7fd4ff';c.lineWidth=14;c.lineCap='round';c.beginPath();c.moveTo(p0[0],p0[1]);c.quadraticCurveTo((p0[0]+p1[0])/2,Math.min(p0[1],p1[1])-150,p1[0],p1[1]);c.stroke();c.fillStyle='#dff4ff';for(let k=0;k<18;k++){const u=((k/18)+t*1.7)%1,v=1-u;const x=v*v*p0[0]+2*v*u*(p0[0]+p1[0])/2+u*u*p1[0],y=v*v*p0[1]+2*v*u*(Math.min(p0[1],p1[1])-150)+u*u*p1[1];c.beginPath();c.arc(x,y,7,0,7);c.fill()}}
window.render=function(c,t){const w=world(t),cam=camera(t),H=window.THINGS;
 const g=c.createLinearGradient(0,0,0,1920);g.addColorStop(0,'#0b1030');g.addColorStop(1,'#2a2f5c');c.fillStyle=g;c.fillRect(0,0,1080,1920);
 c.save();c.translate(540,VY);c.scale(cam.s,cam.s);c.translate(-cam.cx,-cam.cy);
 c.fillStyle='#3a3f4a';c.fillRect(-1500,G,5500,1500);c.fillStyle='#e8d44d';for(let x=940;x<1800;x+=130)c.fillRect(x,G+50,60,10);
 const at=(x,y,f)=>{c.save();c.translate(x,y);f();c.restore()};
 at(0,0,()=>H.station(c));at(810,780,()=>H.pole(c,400));at(735,140,()=>H.lamp(c,w.r.lamp==='flashing',t));
 at(2000,180,()=>H.bakery(c));
 if(w.fire>0)at(FIREX,FIREY,()=>H.fire(c,w.fire,t));
 if(w.r.C==='roof')at(LADX,G,()=>H.ladder(c,G-ROOF+40));
 at(1880,G,()=>H.hydrant(c));
 w.tr.x.forEach((x,n)=>at(x,600,()=>H.truck(c,w.tr.moving,t)));
 if(hoseOn(t,w.i)){const a=w.ppl.R1.p,b=w.ppl.R2.p;c.strokeStyle='#c9a227';c.lineWidth=12;c.beginPath();c.moveTo(1912,720);c.quadraticCurveTo(1940,815,a[0],a[1]-70);c.moveTo(1912,720);c.quadraticCurveTo(2000,840,b[0],b[1]-70);c.stroke()}
 if(w.cat.s==='roof')at(w.cat.p[0],w.cat.p[1],()=>H.cat(c,t));
 for(const id of ID){const q=w.ppl[id];at(q.p[0],q.p[1],()=>H.firefighter(c,HEL[id],q.pose,t))}
 if(w.cat.s!=='roof')at(w.cat.p[0],w.cat.p[1],()=>{c.scale(.8,.8);H.cat(c,t)});
 if(waterOn(t,w.i)&&w.fire>0.01){for(const id of['R1','R2']){const q=w.ppl[id];water(c,[q.p[0]+34,q.p[1]-75],[FIREX-40+(id==='R2'?60:0),FIREY-200*w.fire],t)}}
 c.restore();
 // map strip from above, and the clock
 c.fillStyle='#10142a';c.fillRect(0,150,1080,340);const m5=t>=18&&w.r.water!=='on'&&w.fire>0;
 const prog=w.i===5?w.tr.k:null;c.save();c.translate(20,170);H.mapstrip(c,t>=18&&w.fire>0,prog);c.restore();
 c.fillStyle='#000';c.fillRect(390,35,300,100);c.fillStyle='#7CFC9A';c.font='bold 76px monospace';c.textAlign='center';c.fillText(clock(t),540,112);
};
window.report=function(t){const w=world(t),cam=camera(t),boxes={};
 for(const n in w.b){const v=scr(cam,w.b[n]);if(v[0]<1080&&v[0]+v[2]>0&&v[1]<1755&&v[1]+v[3]>490)boxes[n]=v}
 boxes.map=[20,170,1040,300];
 const crew={};for(const id of ID)crew[id]=w.ppl[id].where;
 return{boxes,crew,lamp:w.r.lamp==='flashing',hose:hoseOn(t,w.i),water:waterOn(t,w.i)&&w.fire>0.01,fire:t>=18?w.fire:1,cat:w.cat.s,clock:clock(t)}};
})();
