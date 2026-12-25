// Letters: a bold narrow plain one for the running words, a serif for the big word, the one stressed word slanted.
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=Math.max(1,Math.ceil(w));c.height=Math.max(1,Math.ceil(h));return c};
const FONT={b:s=>`700 ${s}px Run`,s:s=>`600 ${s}px Ser`,i:s=>`italic 500 ${s}px Ser`,l:s=>`500 ${s}px Ser`,j:s=>`italic 500 ${s}px Ser`},TRK={j:0,b:.002,s:-.022,i:-.014,l:-.012};
const mctx=mk(8,8).getContext('2d'),WD={};
const setF=(c,f,s,tr)=>{c.font=FONT[f](s);c.fontStretch=f=='b'?'condensed':'normal';c.letterSpacing=(tr??TRK[f])*s+'px'};
function wid(s,f,z){const k=f+s;if(!(k in WD)){setF(mctx,f,200);WD[k]=mctx.measureText(s).width/200}return WD[k]*z}
const fitW=(s,f,w)=>w/wid(s,f,1);
const SPR=new Map();
// a word as a picture of its shape: {t,w,x0,y0,W,H}; blur = the soft shadow under it
function spr(s,f,z,blur=0){z=Math.round(z);const k=s+'|'+f+z+'|'+blur;let q=SPR.get(k);if(q)return q;const os=z<90?2:z<320?1.35:1,p=Math.ceil(z*.30+blur*2.2),w=wid(s,f,z);const c=mk((w+2*p)*os,(z*1.35+2*p)*os),x=c.getContext('2d');x.scale(os,os);if(blur)x.filter=`blur(${blur*os}px)`;setF(x,f,z);x.fillStyle='#fff';x.fillText(s,p,p+z);q={t:upl(c,{mip:true}),x0:-p,y0:-p-z,W:c.width/os,H:c.height/os,w};SPR.set(k,q);if(SPR.size>260){const o=SPR.keys().next().value;gl.deleteTexture(SPR.get(o).t);SPR.delete(o)}return q}
const WHITE=[.96,.965,.98],INK=lc('#1b1b20'),B0=lc('#262d98'),B1=lc('#2c7ebe'),BL=lc('#2f5fcf');
// one word: M places it (pixels), x,y = left end of its base line
function word(M,s,f,z,x,y,o={}){const q=spr(s,f,z);const a=o.a??1;if(a<=0)return q;
 if(o.sh){const b=spr(s,f,z,o.shb||Math.max(6,z*.16));use(pTxt,{T:b.t,uC:[0,0,0],uC2:[0,0,0],uG:[0,0],uA:a*o.sh,uLit:0});quad(M,x+b.x0,y+b.y0+z*.03,b.W,b.H)}
 const c=o.c||WHITE,c2=o.c2||c;const kk=q.W/((o.gw||q.w));use(pTxt,{T:q.t,uC:c,uC2:c2,uG:[(q.x0-(o.gx||0))/(o.gw||q.w),kk],uA:a,uLit:o.lit||0});quad(M,x+q.x0,y+q.y0,q.W,q.H);return q}
// a line of words, each with the voice. ws = [[text,second,font?,scale?],...]; al l c r
function line(t,ws,x,y,z,o={}){const M0=o.M||M4.I(),sp=o.sp??.235;let u=0;const L=ws.map(w=>{const f=w[2]||'b',k=(w[3]||1)*(f=='i'?1.10:1),q={s:w[0],t:w[1],f,z:z*k,x:u};u+=wid(w[0],f,z*k)+sp*z;return q});u-=sp*z;const x0=o.al=='c'?x-u/2:o.al=='r'?x-u:x;const out=o.out?1-lin(o.out,o.out+(o.outd||.10),t):1;
 for(const q of L){const p=(t-q.t+.045)/.17;if(p<=0)continue;const e=eo(p,3);word(M4.c(M0,M4.T(0,(1-e)*z*.30+(1-out)*-z*.2)),q.s,q.f,q.z,x0+q.x,y,{a:eo(p*1.3,2)*out*(o.a??1),c:o.c||(o.dark?INK:WHITE),sh:o.dark?0:(o.sh??.72)})}return u}
// the big word: lands too large, settles
function hero(t,t0,s,f,z,cx,y,o={}){const p=(t-t0+.05)/(o.d||.34);if(p<=0)return 0;const e=eo(p,4),w=wid(s,f,z),k=mix(o.from||1.25,1,e)*(1+(o.creep??.012)*Math.max(0,t-t0));const ay=y-z*.3;
 const M=M4.c(o.M||M4.I(),M4.T(cx,ay+(o.dy||0)*(1-e)),M4.S(k),M4.T(-cx,-ay));word(M,s,f,z,cx-w/2,y,Object.assign({a:eo(p*2.4,2)*(o.a??1),c:B0,c2:B1},o.o));return w}
const fontsReady=(async()=>{const F='file:///C:/Windows/Fonts/';const f=[new FontFace('Run',`url(${F}bahnschrift.ttf)`,{weight:'300 700',stretch:'75% 100%'}),new FontFace('Ser',`url(${F}SitkaVF.ttf)`,{weight:'100 900'}),new FontFace('Ser',`url(${F}SitkaVF-Italic.ttf)`,{weight:'100 900',style:'italic'})];await Promise.all(f.map(q=>q.load().then(x=>document.fonts.add(x))))})();
