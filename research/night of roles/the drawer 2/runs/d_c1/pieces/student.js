// 1 STATES: 0 walking in with a book; 1 seated at the lamp desk; 2 bent over the open book; 3 head on folded arms, eyes shut, z letters; 4 upright, eyes open, lit bulb.
// 2 MOVES: x, hip, lean, head angle, stride, feet, hands, book, its opening, eyes glide; half way: stepping, lowering, bending, dropping head, z fading, bulb growing.
// 3 BOX: about 90% wide, 68-75% high; box(p) is the union of the bounds of every primitive painted.
// 4 ANCHORS: feet = midpoint of the two feet, in frame px.
// 5 INPUTS: only the name; long names are cut with an ellipsis, squeezed by maxWidth and clamped inside the slot.
// 6 LEAST SIZES: tag and z text >= 40 px; book and bulb above 24 px.
// 7 DEPTH: student, chair, desk, lamp, book have two tones, floor or desk shadows, and edges, page lines, bulb thread.
// 8 EDGES: walk starts inside -440, desk ends at 450, bulb and z stay below -450, tag x is clamped.
KINDS["student"] = (function(){
const GY=430, SKIN='#e8b48c';
const lerp=(a,b,t)=>Array.isArray(a)?a.map((v,i)=>lerp(v,b[i],t)):a+(b-a)*t;
function shade(h,f){const n=parseInt(h.slice(1),16);return '#'+[16,8,0].map(s=>Math.round(((n>>s)&255)*f).toString(16).padStart(2,'0')).join('');}
function joint(a,b,l,sg){const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.max(1,Math.min(Math.hypot(dx,dy),2*l-.1)),g=Math.atan2(dy,dx),t=Math.acos(d/(2*l));
 return {j:[a[0]+l*Math.cos(g+sg*t),a[1]+l*Math.sin(g+sg*t)],e:[a[0]+d*Math.cos(g),a[1]+d*Math.sin(g)]};}
const sit={x:-90,hip:235,st:0,ph:13.17,f0:[50,416],f1:[10,416]};
const K=[
 {x:-320,hip:165,lean:.06,ha:.06,st:70,ph:.6,f0:[-298,416],f1:[-342,416],h0:[-235,100],h1:[-340,160],bk:[-215,80],op:0,eye:1},
 {...sit,lean:0,ha:0,h0:[70,155],h1:[40,155],bk:[130,152],op:0,eye:1},
 {...sit,lean:.65,ha:1.1,h0:[60,155],h1:[190,155],bk:[125,152],op:1,eye:.8},
 {...sit,lean:1,ha:1.2,h0:[190,155],h1:[120,155],bk:[300,152],op:.3,eye:0},
 {...sit,lean:0,ha:0,h0:[75,155],h1:[30,155],bk:[180,152],op:.6,eye:1}];
function scene(p){
 const s=Math.max(0,Math.min(4,p.s)),i=Math.min(3,Math.floor(s)),u=s-i,e=u*u*(3-2*u),o={};
 for(const key in K[0])o[key]=lerp(K[i][key],K[i+1][key],e);
 const col=p.col,k=Math.min(p.w/960,p.h/1100),q=[];
 const L=(pts,w,c,a=1)=>q.push({t:'L',pts,w,c,a}),P=(pts,c,a=1)=>q.push({t:'P',pts,c,a}),E=(x,y,rx,ry,c,a=1)=>q.push({t:'E',x,y,rx,ry,c,a});
 const R=(x,y,w,h,c,a=1)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],c,a);
 const fs=Math.max(48,40/k);
 const T=(x,y,v,mw,size,a=1,c=col.ink)=>q.push({t:'T',x,y,s:v,fs:size,mw,c,a});
 E(-95,GY,110,13,col.ink,.18);E(235,GY,215,15,col.ink,.18);
 L([[-180,40],[-180,420]],24,shade(col.third,.7));L([[-25,285],[-25,420]],22,shade(col.third,.7));
 R(-185,265,185,26,col.third);R(-185,291,185,10,shade(col.third,.65));R(-195,40,32,110,col.third);
 const sh=[o.x+Math.sin(o.lean)*190,o.hip-Math.cos(o.lean)*190],hd=[sh[0]+Math.sin(o.ha)*100,sh[1]-Math.cos(o.ha)*100],hip=[o.x,o.hip];
 const feet=[o.f0,o.f1].map((f,n)=>{const a=o.ph+n*Math.PI,w=o.st/70;return [f[0]*(1-w)+(o.x+70*Math.cos(a))*w,f[1]-Math.max(0,Math.sin(a))*o.st*.55];});
 E(o.x,GY+4,90,12,col.ink,.2);
 const arm=(h,c)=>{const m=joint(sh,h,112,1);L([sh,m.j,m.e],42,c);E(m.e[0],m.e[1],22,22,SKIN);};
 const leg=(ft,c)=>{const m=joint(hip,ft,142,-1);L([hip,m.j,m.e],52,c);L([m.e,[m.e[0]+32,m.e[1]]],28,col.ink);};
 leg(feet[1],shade(col.second,.65));arm(o.h1,shade(col.accent,.65));leg(feet[0],col.second);
 L([hip,sh],112,col.accent);L([[hip[0]-30,hip[1]],[sh[0]-30,sh[1]]],40,shade(col.accent,.8));
 R(40,170,400,30,col.third);R(40,200,400,14,shade(col.third,.65));
 R(60,214,28,216,shade(col.third,.8));R(395,214,28,216,shade(col.third,.8));
 P([[375,-20],[300,170],[450,170]],col.paper,.14);
 E(405,170,45,10,shade(col.second,.6));L([[405,165],[435,60],[385,-30]],16,col.second);
 P([[350,-55],[400,-55],[430,10],[320,10]],col.second);P([[388,-55],[400,-55],[430,10],[398,10]],shade(col.second,.7));E(375,10,55,10,col.paper);
 E(hd[0]-14,hd[1]-4,70,70,shade(col.ink,.8));E(hd[0],hd[1],66,68,SKIN);
 E(hd[0]-10,hd[1]-44,62,30,shade(col.ink,.8));
 if(o.eye>.15)E(hd[0]+30,hd[1]-2,8,10*o.eye,col.ink);else L([[hd[0]+19,hd[1]],[hd[0]+41,hd[1]]],7,col.ink);
 L([[hd[0]+22,hd[1]+32],[hd[0]+44,hd[1]+29]],7,col.ink);
 const [bx,by]=o.bk,op=o.op;
 E(bx,170,80,7,col.ink,.25*Math.max(0,1-Math.abs(by-152)/30));
 const w=55+25*op;
 P([[bx-w,by-20*op],[bx,by-8],[bx+w,by-20*op],[bx+w,by+12],[bx,by+20],[bx-w,by+12]],col.second);
 P([[bx-w+8,by-28*op-6],[bx,by-12],[bx+w-8,by-28*op-6],[bx+w-8,by+4],[bx,by+12],[bx-w+8,by+4]],col.paper);
 L([[bx,by-12],[bx,by+12]],5,shade(col.paper,.7));
 for(const d of [-1,1])L([[bx+d*14,by-4],[bx+d*(w-18),by-4-18*op]],4,col.ink,.4*op);
 arm(o.h0,col.accent);
 let name=String(p.name);if(name.length>16)name=name.slice(0,15)+'…';
 const tw=Math.min(420,Math.max(120,name.length*fs*.6+44)),tx=Math.max(-470+tw/2,Math.min(470-tw/2,hd[0])),ty=hd[1]-85-fs*.7;
 R(tx-tw/2,ty-fs*.7,tw,fs*1.4,col.paper);T(tx,ty,name,tw-28,fs);
 const z=Math.max(0,1-Math.abs(s-3)*1.8),zs=Math.max(44,40/k);
 for(let n=0;n<3;n++)T(hd[0]+80+n*40+Math.sin(p.t*2+n)*5,ty-fs*.7-zs*.7-n*zs*1.25,'z',zs*.8,zs+n*6,z,col.paper);
 const b=Math.max(0,s-3);
 if(b>.02){const g=b*b*(3-2*b),y=ty-fs*.7-105,x=hd[0];
  E(x,y,75*g,75*g,col.paper,.2*g);
  for(let n=0;n<7;n++){const a=Math.PI*(.9+n*.2),r=(78+4*Math.sin(p.t*5))*g;L([[x+Math.cos(a)*r,y+Math.sin(a)*r],[x+Math.cos(a)*(r+22*g),y+Math.sin(a)*(r+22*g)]],10*g,col.accent,g);}
  E(x,y,50*g,50*g,'#ffd84a',g);E(x+14*g,y-14*g,12*g,16*g,'#fff6c0',g);
  R(x-24*g,y+40*g,48*g,34*g,col.ink,g);L([[x-22*g,y+57*g],[x+22*g,y+57*g]],6*g,col.paper,g);}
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
 report(p){const g=scene(p);return {state:['coming','sitting','reading','asleep','idea'][Math.round(g.s)],anchors:{feet:[p.x+g.feet[0]*g.k,p.y+g.feet[1]*g.k]}};}
};
})();
