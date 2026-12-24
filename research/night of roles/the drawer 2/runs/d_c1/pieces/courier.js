// 1 STATES: 0 walker mid step with parcel at left; 1 he is at the door, parcel in both arms; 2 bent, parcel on the ground; 3 upright, fist on door, knock marks; 4 faces left, mid step, empty handed, parcel left behind.
// 2 MOVES: x, hip, lean, facing, stride, step phase, hands, parcel glide; half way: stepping, lowering parcel, rising, turning through front view, marks fading.
// 3 BOX: about 90% wide, 73% high in states 0-4; box(p) is the union of the bounds of every primitive that draw paints.
// 4 ANCHORS: feet = midpoint of the two feet x at ground level, mapped to frame px.
// 5 INPUTS: only the name; long names widen the tag to a limit, are cut with an ellipsis, squeezed by maxWidth and kept inside the slot.
// 6 LEAST SIZES: text >= 40 px; smallest key part (fist, 44 units) >= 24 px at normal slot sizes.
// 7 DEPTH: person, parcel, door have light and dark tones, ground shadows, and button/tape/panel and knob details.
// 8 EDGES: walking foot and tag at left are kept within -470 units; door ends at 450; tag x is clamped.
KINDS["courier"] = (function(){
const GY=430, SKIN='#e8b48c';
const lerp=(a,b,t)=>Array.isArray(a)?a.map((v,i)=>lerp(v,b[i],t)):a+(b-a)*t;
function shade(h,f){const n=parseInt(h.slice(1),16);return '#'+[16,8,0].map(s=>Math.round(((n>>s)&255)*f).toString(16).padStart(2,'0')).join('');}
function joint(a,b,l,sg){const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.max(1,Math.min(Math.hypot(dx,dy),2*l-.1)),g=Math.atan2(dy,dx),t=Math.acos(d/(2*l));
 return {j:[a[0]+l*Math.cos(g+sg*t),a[1]+l*Math.sin(g+sg*t)],e:[a[0]+d*Math.cos(g),a[1]+d*Math.sin(g)]};}
function limb(a,b,l,f){const m=joint(a,b,l,-1),n=joint(a,b,l,1);return [a,lerp(m.j,n.j,(f+1)/2),m.e];}
const K=[
 {x:-300,hip:165,lean:.06,f:1,st:75,ph:.6,h0:[-160,100],h1:[-230,75],pc:[-190,60]},
 {x:150,hip:160,lean:0,f:1,st:0,ph:13.17,h0:[280,100],h1:[210,75],pc:[250,60]},
 {x:120,hip:230,lean:1.15,f:1,st:0,ph:13.17,h0:[350,345],h1:[290,335],pc:[330,378]},
 {x:170,hip:160,lean:0,f:1,st:0,ph:13.17,h0:[284,-20],h1:[180,165],pc:[330,378]},
 {x:-280,hip:165,lean:.06,f:-1,st:75,ph:25.73,h0:[-325,160],h1:[-235,160],pc:[330,378]}];
function scene(p){
 const s=Math.max(0,Math.min(4,p.s)),i=Math.min(3,Math.floor(s)),u=s-i,e=u*u*(3-2*u),o={};
 for(const key in K[0])o[key]=lerp(K[i][key],K[i+1][key],e);
 const col=p.col,k=Math.min(p.w/960,p.h/1100),q=[];
 const L=(pts,w,c,a=1)=>q.push({t:'L',pts,w,c,a}),P=(pts,c,a=1)=>q.push({t:'P',pts,c,a}),E=(x,y,rx,ry,c,a=1)=>q.push({t:'E',x,y,rx,ry,c,a});
 const R=(x,y,w,h,c,a=1)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],c,a);
 const near=n=>Math.max(0,1-Math.abs(s-n)*2.5);
 E(362,GY,115,16,col.ink,.18);
 R(268,-290,182,720,col.second);R(420,-290,30,720,shade(col.second,.7));
 R(295,-250,110,250,shade(col.second,.85));R(295,50,110,300,shade(col.second,.85));E(288,40,13,13,col.paper);
 E(o.x,GY+4,105,15,col.ink,.2);
 const hip=[o.x,o.hip],sh=[o.x+Math.sin(o.lean)*o.f*190,o.hip-Math.cos(o.lean)*190];
 const hd=[sh[0]+Math.sin(o.lean)*o.f*100,sh[1]-Math.cos(o.lean)*100];
 const feet=[0,1].map(n=>{const a=o.ph+n*Math.PI;return [o.x+o.st*Math.cos(a)*o.f+(n?-22:22)*(1-o.st/75),GY-14-Math.max(0,Math.sin(a))*o.st*.55];});
 const h0=o.h0.slice();h0[0]-=12*near(3)*Math.abs(Math.sin(p.t*8));
 const arm=(h,c)=>{const a=limb(sh,h,112,o.f);L(a,42,c);E(a[2][0],a[2][1],22,22,SKIN);};
 const leg=(ft,c)=>{const a=limb(hip,ft,142,-o.f);L(a,52,c);L([a[2],[a[2][0]+32*o.f,a[2][1]]],30,col.ink);};
 arm(o.h1,shade(col.accent,.65));leg(feet[1],shade(col.third,.65));leg(feet[0],col.third);
 L([hip,sh],112,col.accent);L([[hip[0]-30*o.f,hip[1]],[sh[0]-30*o.f,sh[1]]],40,shade(col.accent,.8));
 E((hip[0]+sh[0])/2+18*o.f,(hip[1]+sh[1])/2,9,9,col.paper);
 E(hd[0]-14*o.f,hd[1]-4,70,70,shade(col.ink,.8));E(hd[0],hd[1],66,70,SKIN);
 E(hd[0]+30*o.f,hd[1]-6,8,10,col.ink);L([[hd[0]+20*o.f,hd[1]+32],[hd[0]+44*o.f,hd[1]+28]],7,col.ink);
 P([[hd[0]-68,hd[1]-30],[hd[0]-50,hd[1]-78],[hd[0],hd[1]-92],[hd[0]+50,hd[1]-78],[hd[0]+68,hd[1]-30]],col.accent);
 L([[hd[0],hd[1]-34],[hd[0]+92*o.f,hd[1]-32]],18,shade(col.accent,.65));
 const [px,py]=o.pc;
 E(px,GY,75,12,col.ink,.25*Math.max(0,1-(GY-52-py)/100));
 R(px-60,py-50,120,100,col.paper);R(px+32,py-50,28,100,shade(col.paper,.82));R(px-14,py-50,26,100,col.third);
 arm(h0,col.accent);
 const m=near(3);
 if(m>0)for(const d of [[-1,-.8],[0,-1],[1,-.8]])L([[322+d[0]*24,-48+d[1]*24],[322+d[0]*58,-48+d[1]*58]],10,col.ink,m);
 const fs=Math.max(48,40/k);let name=String(p.name);if(name.length>16)name=name.slice(0,15)+'…';
 const tw=Math.min(420,Math.max(120,name.length*fs*.6+44)),tx=Math.max(-470+tw/2,Math.min(470-tw/2,hd[0])),ty=hd[1]-92-20-fs*.7;
 R(tx-tw/2,ty-fs*.7,tw,fs*1.4,col.paper);
 q.push({t:'T',x:tx,y:ty,s:name,fs,mw:tw-28,c:col.ink,a:1});
 return {q:q.filter(a=>a.a>.01),k,feet:[(feet[0][0]+feet[1][0])/2,GY],s};
}
return {
 draw(c,p){const g=scene(p);c.save();c.translate(p.x,p.y);c.scale(g.k,g.k);c.lineCap='round';c.lineJoin='round';
  for(const a of g.q){c.globalAlpha=a.a;c.fillStyle=c.strokeStyle=a.c;c.beginPath();
   if(a.t==='E'){c.ellipse(a.x,a.y,a.rx,a.ry,0,0,Math.PI*2);c.fill();}
   else if(a.t==='T'){c.font='bold '+a.fs+'px sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillText(a.s,a.x,a.y,a.mw);}
   else{a.pts.forEach((v,n)=>n?c.lineTo(v[0],v[1]):c.moveTo(v[0],v[1]));if(a.t==='P'){c.closePath();c.fill();}else{c.lineWidth=a.w;c.stroke();}}}
  c.restore();},
 box(p){const g=scene(p),b=[1e9,1e9,-1e9,-1e9];const add=(x,y,rx,ry)=>{b[0]=Math.min(b[0],x-rx);b[1]=Math.min(b[1],y-ry);b[2]=Math.max(b[2],x+rx);b[3]=Math.max(b[3],y+ry);};
  for(const a of g.q){if(a.t==='E')add(a.x,a.y,a.rx,a.ry);else if(a.t==='T')add(a.x,a.y,a.mw/2,a.fs*.6);else for(const v of a.pts)add(v[0],v[1],a.w?a.w/2:0,a.w?a.w/2:0);}
  return [p.x+b[0]*g.k,p.y+b[1]*g.k,p.x+b[2]*g.k,p.y+b[3]*g.k];},
 report(p){const g=scene(p);return {state:['walking','door','down','knock','leaving'][Math.round(g.s)],anchors:{feet:[p.x+g.feet[0]*g.k,p.y+g.feet[1]*g.k]}};}
};
})();
