import json,re
F="research/night of roles/fresh trials/t3a/A"
d=json.loads(re.search(r'\{.*\}',open(F+"/drawing_final.txt",encoding="utf-8").read(),re.S)[0])
TPL=r'''<!DOCTYPE html><meta charset="utf-8"><canvas width="1080" height="1920" style="width:360px"></canvas><script>
const D=__D__,c=document.querySelector('canvas').getContext('2d');
const COL={sun_yellow:'#ffd23f',sun_orange:'#ff9f1c',cloud_white:'#f4f7fb',cloud_grey:'#aab6c6',cloud_dark:'#66758c',rain_blue:'#3d8bff'};
const T={Aro:[500,620,12],Bex:[810,940,15],Cole:[590,1320,18],Dun:[290,960,11]};
const fx=t=>Math.max(0,Math.min(1,(t-0.6)/18))*1450;
const when=x=>0.6+x/1450*18;
window.state=t=>{const o={};for(const[n,v]of Object.entries(T))o[n]={x:v[0],y:v[1],icon:fx(t)>=v[0]?'rain':'sun'};return{front_x:fx(t),towns:o,island:D.island}};
function soft(list){for(const s of list){if(s.kind!=='circle'&&s.kind!=='ellipse'){shapes([s]);continue}const rx=s.r||s.rx,ry=s.r||s.ry;c.save();c.translate(...s.c);c.scale(rx*1.25,ry*1.25);const g=c.createRadialGradient(0,0,0,0,0,1);g.addColorStop(0,COL[s.colour]);g.addColorStop(.6,COL[s.colour]+'cc');g.addColorStop(1,COL[s.colour]+'00');c.fillStyle=g;c.beginPath();c.arc(0,0,1,0,7);c.fill();c.restore()}}
function path(p){c.beginPath();p.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath()}
function shapes(list){for(const s of list){c.fillStyle=c.strokeStyle=COL[s.colour];c.beginPath();
 if(s.kind==='circle'){c.arc(s.c[0],s.c[1],s.r,0,7);c.fill()}else if(s.kind==='ellipse'){c.ellipse(s.c[0],s.c[1],s.rx,s.ry,0,0,7);c.fill()}
 else if(s.kind==='line'){c.lineWidth=s.w;c.lineCap='round';c.moveTo(...s.a);c.lineTo(...s.b);c.stroke()}else{path(s.pts);c.fill()}}}
const rnd=i=>{const v=Math.sin(i*12.9898)*43758.5453;return v-Math.floor(v)};
function rain(t,x){c.strokeStyle='rgba(150,200,255,.75)';c.lineWidth=5;c.lineCap='round';for(let i=0;i<420;i++){const px=rnd(i)*1220-40,py=(rnd(i+999)*1920+t*(620+rnd(i+5)*200))%1920;if(px>x-40-rnd(i+31)*170)continue;c.beginPath();c.moveTo(px,py);c.lineTo(px-9,py+38);c.stroke()}}
window.seek=t=>{const x=fx(t);
 const g=c.createLinearGradient(0,0,0,1920);g.addColorStop(0,'#1d5f8f');g.addColorStop(1,'#123e66');c.fillStyle=g;c.fillRect(0,0,1080,1920);
 c.strokeStyle='rgba(255,255,255,.12)';c.lineWidth=4;for(let i=0;i<60;i++){const px=rnd(i+50)*1080+Math.sin(t+i)*14,py=rnd(i+70)*1920;c.beginPath();c.moveTo(px,py);c.quadraticCurveTo(px+18,py-10,px+36,py);c.stroke()}
 c.lineJoin='round';path(D.island);c.strokeStyle='#f1dfa3';c.lineWidth=26;c.stroke();c.fillStyle='#5fa85a';c.fill();
 c.save();path(D.island);c.clip();const w=c.createLinearGradient(x-220,0,x,0);w.addColorStop(0,'rgba(20,45,80,.38)');w.addColorStop(1,'rgba(20,45,80,0)');c.fillStyle=w;c.fillRect(0,0,x,1920);c.restore();
 rain(t,x);
 c.save();c.translate(x,970);c.globalAlpha=.8;soft(D.front);c.restore();
 for(const[n,[px,py,temp]]of Object.entries(T)){const wet=x>=px,since=t-when(px),pop=wet&&since<0.6?1+0.45*Math.sin(Math.PI*since/0.6):1;
  c.fillStyle=wet?'#dbe9fb':'#fff4c7';c.beginPath();c.arc(px,py-100,82*pop,0,7);c.fill();c.lineWidth=6;c.strokeStyle=wet?'#3d8bff':'#ff9f1c';c.stroke();
  c.save();c.translate(px,py-100);c.scale(pop,pop);if(!wet)c.rotate(Math.sin(t*.8)*.2);shapes(wet?D.rain:D.sun);c.restore();
  c.fillStyle='#fff';c.beginPath();c.arc(px,py,11,0,7);c.fill();
  c.textAlign='center';c.textBaseline='alphabetic';c.lineWidth=12;c.strokeStyle='rgba(10,30,45,.85)';
  c.font='bold 72px Arial';c.strokeText(n,px,py+76);c.fillStyle='#fff';c.fillText(n,px,py+76);
  c.font='bold 112px Arial';c.strokeText(temp+'°',px,py+182);c.fillStyle='#ffe066';c.fillText(temp+'°',px,py+182);}
};
window.seek(0);
if(!navigator.webdriver&&!/Headless/.test(navigator.userAgent)){const s=performance.now();(function f(){seek(((performance.now()-s)/1000)%20);requestAnimationFrame(f)})()}
</script>'''
open(F+"/page.html","w",encoding="utf-8").write(TPL.replace("__D__",json.dumps(d)))
