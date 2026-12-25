// The things of the film: cherry, twig, tag, forked stem.
const stemX=(L,b)=>b*(Math.sin(2.6)*.75+.35)+.03*Math.sin(L*3.1+b*7);
const FR={c0:[2.3,.34,130],c1:[2.3,-.30,130],c2:[2.3,.12,130],long0:[6.5,.42,120],long1:[6.5,-.42,120]};
// a cherry hanging from its stem's end at (x,y), R = its radius in points, a = angle, m = picture (canvas or bitmap)
function hangCherry(c,k,x,y,r,a,o={}){const [L,b,px]=FR[k],m=o.m||IM[k],z=r/px;c.save();c.translate(x,y);c.rotate(a);c.scale(z*(o.sq||1),z);const X=-m.width/2-stemX(L,b)*px,Y=-1.2*px;if(o.sh)shade(c,SH[k],X+(o.sx??30)/z,Y+(o.sy??40)/z,m.width,m.height,o.sh);c.drawImage(m,X,Y);c.restore()}
// where the middle of the fruit is, seen from the stem's end
const fruitAt=(k,r)=>[-stemX(FR[k][0],FR[k][1])*r,FR[k][0]*r];
const SH={},rcv=mk(338,611),rcx=rcv.getContext('2d');
// ripening runs from the stem downwards: p 0 unripe, 1 red
function ripen(c,v,x,y,r,a,p,o={}){const k='c'+v;if(p>=1)return hangCherry(c,k,x,y,r,a,o);hangCherry(c,k,x,y,r,a,{...o,m:IM['u'+v]});if(p<=0)return;rcx.globalCompositeOperation='source-over';rcx.clearRect(0,0,338,611);rcx.drawImage(IM[k],0,0);rcx.globalCompositeOperation='destination-in';const y0=mix(150,600,p);const g=rcx.createLinearGradient(0,y0-70,30,y0+70);g.addColorStop(0,'#000');g.addColorStop(1,'rgba(0,0,0,0)');rcx.fillStyle=g;rcx.fillRect(0,0,338,611);hangCherry(c,k,x,y,r,a,{...o,m:rcv,sh:0})}

// ---------- the twig of the page: 1 unit = 100 points, x 0 at the left edge, y 0 at TY
const TY=330,cyT=x=>1.02-.36*x+.0325*x*x+.13*Math.sin(x*1.25+.5)+.045*Math.sin(x*3.1),twY=x=>TY-100*cyT(x/100);
const GN=100,gOf=i=>-.5+i*11.3/(GN-1);
// ---------- the twig of the room
const cyR=x=>.16*Math.sin(x*.75+.6)+.05*Math.sin(x*2.3)+.03*Math.sin(x*5.1);
const RC=[...Array(9)].map((_,i)=>({x:62+i*118+(rnd(i+3)-.5)*26,v:[0,1,2,1,0,2,0,1,2][i],l:.93+.16*rnd(i+40)}));
// ripe: a function i -> 0..1; born: i -> second when it pops out
function roomTwig(t,o={}){const e=o.t0?out((t-o.t0)/.62,4):1,dx=(1-e)*1150,kick=o.t0?Math.exp(-(t-o.t0)*4)*Math.sin((t-o.t0)*17)*.03*(t>o.t0?1:0):0;if(e<=0)return;B.save();B.translate(1120+dx,o.y||46);B.rotate(kick+.0035*Math.sin(t*1.1));B.translate(-1120,-62);const g=B.globalAlpha;
 const im=IM.twigRoom,x0=-40,y0=62-120,w=1200,h=220;shade(B,SH.twigRoom,x0+22,y0+30,w,h,.30);
 for(let i=0;i<9;i++){const q=RC[i],b=o.born?o.born(i):-9;const u=(t-b)/.30;if(u<=0)continue;const s=u>=1?1:out(u,3)*(1+.32*Math.sin(Math.PI*cl(u))*(1-u*.4));const age=t-b;const sw=.030*Math.sin(t*2.1+i*1.9)+(o.born?.22*Math.exp(-2.6*age)*Math.sin(age*8+i):0)+(o.jolt?o.jolt(t,i):0);
  const p=o.ripe?o.ripe(i):0,j=o.jump?o.jump(i):0;const x=q.x,y=62-100*cyR(x/100)+3;ripen(B,q.v,x,y-j*20,35*q.l*s*(1+.20*j),sw,p,{sh:.26,sx:16,sy:22})}
 B.drawImage(im,x0,y0,w,h);if(o.over)o.over();B.restore()}

// ---------- the paper tag: hole at (0,0), w = its width
function tag(c,w,o={}){const z=w/1200,yaw=o.yaw||0,cy=Math.cos(yaw);c.save();c.scale(z*Math.max(.03,Math.abs(cy)),z);const m=IM.tag;if(o.sh)shade(c,SH.tag,-650+(o.sx??26)/z,-145+(o.sy??40)/z,m.width,m.height,o.sh);
 if(Math.abs(cy)<.995)c.filter=`brightness(${(.62+.38*Math.abs(cy)).toFixed(3)})`;c.drawImage(m,-650,-145);c.filter='none';if(o.draw&&cy>0)o.draw(c);c.restore()}
// a twine between two points, loop = how wide the two strands stand at the hole
function twine(c,x0,y0,x1,y1,w=5,o={}){const L=Math.hypot(x1-x0,y1-y0);if(L<2)return;const n=Math.max(4,Math.ceil(L/(w*.62)));for(const d of (o.only?[o.only]:[-1,1])){const pt=s=>{const m=(x0+x1)/2+d*w*(o.open||1.5),q=1-s;return[q*q*(x0+d*w*.25)+2*q*s*m+s*s*(x1+d*w*.35)+w*.10*Math.sin(s*n*.31+d),q*q*y0+2*q*s*(y0+y1)/2+s*s*y1]};
  const path=()=>{c.beginPath();for(let i=0;i<=30;i++)c[i?'lineTo':'moveTo'](...pt(i/30))};c.lineCap='round';c.lineJoin='round';if(o.sh){c.save();c.translate(o.sh,o.sh*1.4);c.strokeStyle='rgba(20,20,34,.13)';c.lineWidth=w*1.5;path();c.stroke();c.restore()}
  c.strokeStyle='#57524a';c.lineWidth=w;path();c.stroke();const tx=(x1-x0)/L,ty=(y1-y0)/L;
  for(let i=0;i<n;i++){const p=pt((i+.5)/n),v=rnd(i*3+d),g=Math.round(150+44*v);c.strokeStyle=`rgb(${g},${g-7},${g-22})`;c.lineWidth=w*.40;const h=w*.30,k=w*.34;c.beginPath();c.moveTo(p[0]-tx*k+ty*h,p[1]-ty*k-tx*h);c.lineTo(p[0]+tx*k-ty*h,p[1]+ty*k+tx*h);c.stroke()}}}
// text on a tag is written in the tag's own measure (1200 wide, hole at 0,0, writing room from y 130 to 480)
function tagName(c,small,big,p1,p2,col=[.0,1]){const t=c;if(small){t.globalAlpha=out(p1,2);t.fillStyle=INK;put(t,small,'sans',135,-width(small,'sans',135)/2,196)}t.globalAlpha=1;if(p2>0){const s=Math.min(330,1010/width(big,'serif',1)),w=width(big,'serif',s),z=mix(1.18,1,out(p2,4));t.globalAlpha=out(p2*2,2);t.save();t.translate(0,small?462:330);t.scale(z,z);t.fillStyle=ramp(t,-w/2,0,w/2,0,['#2a319c','#2954ae','#2c7ebe']);put(t,big,'serif',s,-w/2,0);t.restore();t.globalAlpha=1}}

// ---------- the forked stem: joint at (540,430), 150 points a unit
function forkPart(c,i,a,o={}){const m=IM['fork'+i];c.save();c.translate(540,430);c.rotate(a);if(o.sh)c.globalAlpha*=o.sh;if(o.only=='shade'){c.rotate(-a);c.translate(o.sx,o.sy);c.rotate(a);c.globalAlpha=o.sh;shade(c,SH['fork'+i],-600,-450,1200,1500,1)}else c.drawImage(m,-600,-450);c.restore()}

async function loadThings(){await Promise.all([...[0,1,2].map(i=>loadImg('c'+i,`img/c_00${i}.png`)),...[0,1,2].map(i=>loadImg('u'+i,`img/c_00${i+3}.png`)),...[0,1].map(i=>loadImg('long'+i,`img/long_00${i}.png`)),...[0,1,2,3].map(i=>loadImg('fork'+i,`img/fork_00${i}.png`)),loadImg('tag','img/tag.png'),loadImg('twigRoom','img/twig-room.png'),loadImg('twigFull','img/twig-full.png'),loadImg('shoot','img/shoot.png')]);
 for(const k of ['c0','c1','c2','long0','long1'])SH[k]=shadowOf(IM[k],20,.35);for(let i=0;i<4;i++)SH['fork'+i]=shadowOf(IM['fork'+i],34,.25);SH.tag=shadowOf(IM.tag,34,.2);SH.twigRoom=shadowOf(IM.twigRoom,16,.35);SH.twigFull=shadowOf(IM.twigFull,24,.25)}
const GT=new Map();
const growPic=i=>{if(!GT.has(i))GT.set(i,(async()=>{const m=new Image();m.src=`img/grow_${String(i).padStart(3,'0')}.png`;await m.decode();const b=await createImageBitmap(m);return{b,s:shadowOf(b,12,.4)}})());return GT.get(i)};
