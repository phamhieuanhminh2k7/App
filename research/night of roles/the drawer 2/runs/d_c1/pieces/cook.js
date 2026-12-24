// 1 STATES: 0 cook at the pot stirring; 1 walking right to the shelf; 2 arm up, labelled jar lifted off the shelf; 3 walking left with the jar; 4 jar tipped over pot, grains and steam.
// 2 MOVES: x, facing, stride, phase, hands, spoon, jar position and tilt glide; half way: stepping, reaching, turning through front view, jar tilting, grains and steam fading in.
// 3 BOX: about 91% wide, 73-80% high in all states; box(p) is the union of the bounds of every primitive painted.
// 4 ANCHORS: feet = midpoint of the two feet x at ground level, in frame px.
// 5 INPUTS: the label plate grows with its text, wraps to two lines, then ends in an ellipsis; a long name is cut with an ellipsis; no text is squeezed; plates stay in the slot.
// 6 LEAST SIZES: text >= 40 px; hands 44 units and jar 156 units, above 24 px.
// 7 DEPTH: cook, stove, pot, shelf, jars have two tones, contact shadows, and knobs, rim, lids, buttons.
// 8 EDGES: stove starts at -445, shelf ends at 450, name tag and label plate x are clamped, steam and grains stay above the pot.
KINDS["cook"] = (function(){
const GY=430, SKIN='#e8b48c';
const lerp=(a,b,t)=>Array.isArray(a)?a.map((v,i)=>lerp(v,b[i],t)):a+(b-a)*t;
function shade(h,f){const n=parseInt(h.slice(1),16);return '#'+[16,8,0].map(s=>Math.round(((n>>s)&255)*f).toString(16).padStart(2,'0')).join('');}
function joint(a,b,l,sg){const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.max(1,Math.min(Math.hypot(dx,dy),2*l-.1)),g=Math.atan2(dy,dx),t=Math.acos(d/(2*l));
 return {j:[a[0]+l*Math.cos(g+sg*t),a[1]+l*Math.sin(g+sg*t)],e:[a[0]+d*Math.cos(g),a[1]+d*Math.sin(g)]};}
function limb(a,b,l,f){const m=joint(a,b,l,-1),n=joint(a,b,l,1);return [a,lerp(m.j,n.j,(f+1)/2),m.e];}
function em(ch){
 if('mwMW@%'.includes(ch))return .98;
 if("ijlI.,:;!'| ".includes(ch))return .34;
 if('frt()-'.includes(ch))return .46;
 if(ch.charCodeAt(0)>0x2e7f)return 1.05;
 if(ch!==ch.toLowerCase())return .76;
 return .66;}
const wid=(v,fs)=>Array.from(v).reduce((n,ch)=>n+em(ch),0)*fs;
function cut(v,fs,max){
 if(wid(v,fs)<=max)return v;
 const a=Array.from(v);
 while(a.length>1&&wid(a.join('')+'…',fs)>max)a.pop();
 return a.join('').trim()+'…';}
function wrap(v,fs,max){
 v=String(v).trim();
 if(wid(v,fs)<=max)return [v];
 const a=Array.from(v);let n=1;
 while(n<a.length&&wid(a.slice(0,n+1).join(''),fs)<=max)n++;
 const sp=a.slice(0,n+1).lastIndexOf(' ');
 if(sp>0)n=sp;
 return [a.slice(0,n).join('').trim(),cut(a.slice(n).join('').trim(),fs,max)];}
const K=[
 {x:-110,f:-1,st:0,ph:.6,h0:[-240,5],h1:[-130,165],jar:[340,-195],an:0,sp:[-240,5]},
 {x:20,f:1,st:70,ph:13.17,h0:[60,150],h1:[-30,150],jar:[340,-195],an:0,sp:[-250,45]},
 {x:150,f:1,st:0,ph:13.17,h0:[275,-145],h1:[170,165],jar:[290,-210],an:0,sp:[-250,45]},
 {x:-10,f:-1,st:70,ph:25.73,h0:[-105,100],h1:[-40,90],jar:[-135,40],an:0,sp:[-250,45]},
 {x:-90,f:-1,st:0,ph:25.73,h0:[-200,-30],h1:[-190,30],jar:[-260,-80],an:-1.9,sp:[-250,45]}];
function scene(p){
 const s=Math.max(0,Math.min(4,p.s)),i=Math.min(3,Math.floor(s)),u=s-i,e=u*u*(3-2*u),o={};
 for(const key in K[0])o[key]=lerp(K[i][key],K[i+1][key],e);
 const col=p.col,k=Math.min(p.w/960,p.h/1100),q=[];
 const L=(pts,w,c,a=1)=>q.push({t:'L',pts,w,c,a}),P=(pts,c,a=1)=>q.push({t:'P',pts,c,a}),E=(x,y,rx,ry,c,a=1)=>q.push({t:'E',x,y,rx,ry,c,a});
 const R=(x,y,w,h,c,a=1)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],c,a);
 const fs=Math.max(46,40.2/k);
 const T=(x,y,v,mw)=>q.push({t:'T',x,y,s:v,fs,mw,c:col.ink,a:1});
 const stir=Math.max(0,1-s),add=Math.max(0,s-3),ang=p.t*4;
 E(-310,GY,135,16,col.ink,.2);
 R(-430,200,240,230,col.second);R(-230,200,40,230,shade(col.second,.7));R(-445,190,270,24,shade(col.ink,.9));
 E(-380,250,15,15,col.paper);E(-320,250,15,15,col.paper);R(-400,295,160,100,shade(col.second,.82));
 E(345,GY,110,14,col.ink,.18);
 R(235,-120,18,550,shade(col.third,.7));R(432,-120,18,550,shade(col.third,.7));
 for(const y of [-120,110,330]){R(230,y,220,22,col.third);R(230,y+22,220,9,shade(col.third,.65));}
 for(const [x,y] of [[295,110],[390,110],[340,330]]){E(x,y,45,8,col.ink,.2);R(x-36,y-95,72,95,col.paper);R(x+16,y-95,20,95,shade(col.paper,.82));R(x-30,y-115,60,20,col.accent);}
 const sx=o.sp[0]+28*stir*Math.cos(ang),sy=o.sp[1]+8*stir*Math.sin(ang);
 E(-310,192,100,9,col.ink,.3);
 R(-400,90,180,100,col.accent);R(-260,90,40,100,shade(col.accent,.7));L([[-415,115],[-395,115]],18,col.ink);
 E(-310,90,90,18,shade(col.accent,.55));
 L([[sx,sy],[-315+40*stir*Math.cos(ang),95]],16,col.third);
 L([[-396,100],[-224,100]],10,col.accent);
 const sa=Math.max(add,.25*stir);
 if(sa>0)for(let n=0;n<3;n++){const x=-360+n*48,w=Math.sin(p.t*2+n)*12;L([[x,65],[x+18+w,30],[x-8,-5],[x+10+w,-40]],11,col.paper,sa*.75);}
 E(o.x,GY+4,105,15,col.ink,.2);
 const hip=[o.x,160],sh=[o.x,-30],hd=[o.x,-130];
 const feet=[0,1].map(n=>{const a=o.ph+n*Math.PI;return [o.x+o.st*Math.cos(a)*o.f+(n?-24:24)*(1-o.st/70),GY-14-Math.max(0,Math.sin(a))*o.st*.55];});
 const h0=[o.h0[0]+28*stir*Math.cos(ang),o.h0[1]+8*stir*Math.sin(ang)];
 const arm=(h,c)=>{const a=limb(sh,h,112,o.f);L(a,42,c);E(a[2][0],a[2][1],22,22,SKIN);};
 const leg=(ft,c)=>{const a=limb(hip,ft,142,-o.f);L(a,52,c);L([a[2],[a[2][0]+32*o.f,a[2][1]]],30,col.ink);};
 arm(o.h1,shade(col.paper,.72));leg(feet[1],shade(col.third,.45));leg(feet[0],shade(col.third,.65));
 L([hip,sh],118,col.paper);L([[o.x-32*o.f,160],[o.x-32*o.f,-30]],40,shade(col.paper,.84));
 P([[o.x-30+14*o.f,20],[o.x+40+14*o.f,20],[o.x+55+14*o.f,240],[o.x-45+14*o.f,240]],col.second);
 L([[o.x-35+14*o.f,100],[o.x+45+14*o.f,100]],8,shade(col.second,.65));E(o.x+22*o.f,-10,8,8,col.ink);
 E(hd[0]-14*o.f,hd[1]-4,70,70,shade(col.ink,.8));E(hd[0],hd[1],66,70,SKIN);
 E(hd[0]+30*o.f,hd[1]-6,8,10,col.ink);L([[hd[0]+20*o.f,hd[1]+32],[hd[0]+44*o.f,hd[1]+28]],7,col.ink);
 R(o.x-52,-260,104,75,col.paper);for(const d of [-45,0,45])E(o.x+d,-262,38,36,col.paper);
 R(o.x-55,-200,110,24,shade(col.paper,.8));
 const [jx,jy]=o.jar,cs=Math.cos(o.an),sn=Math.sin(o.an),rot=(x,y)=>[jx+x*cs-y*sn,jy+x*sn+y*cs];
 const quad=(x0,y0,x1,y1,c)=>P([rot(x0,y0),rot(x1,y0),rot(x1,y1),rot(x0,y1)],c);
 E(jx,-120,75,8,col.ink,.2*Math.max(0,1-Math.abs(jy+195)/20));
 quad(-78,-62,78,75,col.paper);quad(48,-62,78,75,shade(col.paper,.8));quad(-58,-80,58,-62,col.accent);
 arm(h0,col.paper);
 if(add>0){const m=rot(0,-82);for(let n=0;n<12;n++){const v=(n/12+p.t*.9)%1;E(m[0]+(-320-m[0])*v+((n*7)%5-2)*7,m[1]+(86-m[1])*v*v,7,7,col.ink,add);}}
 // label plate: as wide as its text, never narrower than the text estimate
 const lines=wrap(p.label,fs,290),tl=Math.max(...lines.map(v=>wid(v,fs))),lw=Math.max(130,tl+16),lh=lines.length*fs*1.1+fs*.2;
 const lx=Math.max(-476+lw/2,Math.min(476-lw/2,jx-40*add));
 R(lx-lw/2,jy-lh/2,lw,lh,shade(col.paper,.93));L([[lx-lw/2+8,jy+lh/2],[lx+lw/2-8,jy+lh/2]],5,col.third);
 lines.forEach((v,n)=>T(lx,jy+(n-(lines.length-1)/2)*fs*1.1,v,lw-10));
 const name=cut(String(p.name),fs,500),tw=Math.max(120,wid(name,fs)+36),tx=Math.max(-476+tw/2,Math.min(476-tw/2,o.x)),ty=-312-fs*.7;
 R(tx-tw/2,ty-fs*.7,tw,fs*1.4,col.paper);T(tx,ty,name,tw-20);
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
 report(p){const g=scene(p);return {state:['stirring','going','taking','back','adding'][Math.round(g.s)],anchors:{feet:[p.x+g.feet[0]*g.k,p.y+g.feet[1]*g.k]}};}
};
})();
