const S=[];
const shot=(a,b,o)=>S.push(Object.assign({a,b,sub(t){if(o.paper&&t-a<.46)return 18;for(const q of (o.fast||[]))if(t>=q[0]-.05&&t<=q[1])return q[2]||12;return 1},post(t){const u=t-a;if(o.paper){const v=o.cam?o.cam(t):{z:1};return Object.assign({def:26*Math.pow(1-cl(u/.26),2),cam:v},o.p?o.p(t):{})}return Object.assign({flash:(o.fl??.34)*Math.pow(1-cl(u/.26),1.6)},o.p?o.p(t):{})}},o));
// a paper scene is entered from very near; afterwards the camera never quite stops
const near=(a,z0,cx,cy,o={})=>t=>{const u=t-a,e=out(u/.42,4);return{z:mix(z0,1,e)*(1+.03*(o.k??1)-.021*(o.k??1)*u),cx,cy,x:(o.dx||0)*(1-e),y:(o.dy||0)*(1-e)}};
const sprite=(c,m,x,y,w,h)=>c.drawImage(m,x,y,w,h??w*m.height/m.width);
const pushIn=(t,a,k=.012)=>{const z=1+k*(t-a);for(const c of [B,P])c.setTransform(z,0,0,z,960*(1-z),560*(1-z));F.setTransform(z,0,0,z,960*(1-z),560*(1-z))};
const flat=()=>{reset(F);F.globalAlpha=1};

// KIND 1: one spoken word at a time, giant, behind the person
shot(0,1.34,{fl:1,fast:[[0,.12]],draw(t){pushIn(t,0,.014);chair(1180,615,560,.5);box(118,618,490,1,.62);
 const w=[['Is',0,205,480,118,522],['small',.22,44,700,280,512],['one',.42,72,660,280,540],['some',.62,38,720,236,520],['running',.77,190,1130,262,522]].filter(q=>t>=q[1]-.02).pop();
 const u=t-w[1],g=B.createLinearGradient(0,-430,0,60);g.addColorStop(0,'#c3c4ca');g.addColorStop(1,'#80828a');B.globalAlpha=w[1]==0?1:mix(.42,1,cl(u/.07));const s=fit(w[0],'sans',w[3]*K)*(1+.05*(1-out(u/.2)));B.fillStyle=w[1]==0?'#fff':g;put(B,w[0],'sans',s,X(w[2]),Y(w[5]));B.globalAlpha=1;
 const m=sway(t,1);man('A',m);man('Ah1',{x:m.x+14*Math.sin(t*6),y:m.y+26*Math.sin(t*4.2+1)});man('Ah2',{x:m.x-12*Math.sin(t*5),y:m.y+18*Math.sin(t*4.6)});mic(740,862,130,.62,1);flat();sign()}});

// KIND 2: paper page: a crowd in the form of a sign, one giant blue word
{const cam_=near(1.34,3.6,430,420,{k:1.4});shot(1.34,2.58,{paper:1,cam:cam_,fast:[[1.6,1.92]],draw(t){const v=cam_(t);cam(B,v,1);sprite(B,IM.infinity,X(790)-850,-98,1700);cam(F,v,1.02);
 const s=line(F,t,[['running',1.32]],225,788,172,{dark:true});hero(F,t,1.6,'main word','serif',432,792,720);line(F,t,[['main word.',2.0]],1182,788,0,{dark:true,size:s})}})}

// KIND 3: the speaker, running words under him, the last word slanted
shot(2.58,4.90,{draw(t){pushIn(t,2.58);chair(1130,598,560,.45);box(180,602,450,1,.55);const m=sway(t,2);man('C',m);const r=t<3.4?-60*sst(3.4,3.0,t):0;man('Ch',{x:m.x+10*Math.sin(t*3.4),y:m.y+r*.4+16*Math.sin(t*2.7)});mic(745,826,130,.62,1);flat();
 if(t<3.33)line(F,t,[['Is',2.6],['sentence',2.82],["second",3.02]],474,768,600);else{const z=line(F,t,[['sentence',3.34],['small',3.58]],558,682,448);line(F,t,[['running',3.94],['a',4.22],['running,','4.42'*1,'ital']],502,768,550)}sign()}});

// KIND 4: paper page: a tangle is drawn out into an arrow that leads to the big word
const KN=(()=>{const p=[],n=1500,k=[],N=50;for(let i=0;i<=N+2;i++){const a=i*(Math.PI+.42)+(rnd(i+7)-.5)*.9,r=.70+.38*rnd(i+90);k.push(i>=N?[[508,540],[560,500],[610,478]][i-N]:[388+Math.cos(a)*208*r,474+Math.sin(a)*158*r])}
 for(let i=0;i<=n;i++){const v=i/n*(N-1),j=Math.min(N-2,Math.floor(v)),f=v-j,a=k[Math.max(0,j-1)],b=k[j],c=k[j+1],d=k[j+2];const h=q=>.5*(2*b[q]+(c[q]-a[q])*f+(2*a[q]-5*b[q]+4*c[q]-d[q])*f*f+(3*b[q]-a[q]-3*c[q]+d[q])*f*f*f);p.push([h(0),h(1)])}
 const m=70;for(let i=0;i<=m;i++){const u=i/m,b=p[n],f=u*u*(3-2*u);p.push([mix(b[0],662,u)+(1-u)*u*(-40),mix(b[1],468,f)+Math.sin(u*Math.PI)*26*(1-u)])}return p})();
{const cam_=near(4.9,3.3,430,560,{dy:40});shot(4.9,6.68,{paper:1,cam:cam_,fast:[[6.18,6.5]],draw(t){const v=cam_(t);cam(B,v,1);
  const d=sst(4.72,5.72,t),n=KN.length;const pull=sst(5.72,6.45,t);const i0=Math.floor(pull*330),i1=Math.floor(mix(120,n-71,d))+(t>5.6?Math.floor(70*sst(5.6,5.78,t)):0);
  const tr=()=>{B.beginPath();for(let i=i0;i<Math.min(i1,n);i+=2){const q=KN[i];i==i0?B.moveTo(X(q[0]),Y(q[1])):B.lineTo(X(q[0]),Y(q[1]))}if(i1>=n)B.lineTo(X(KN[n-1][0]),Y(KN[n-1][1]));};
  B.lineJoin=B.lineCap='round';B.save();B.translate(5,9);B.strokeStyle='rgba(20,20,30,.13)';B.lineWidth=9;B.filter='blur(3px)';tr();B.stroke();B.restore();B.strokeStyle='#1f1f23';B.lineWidth=7;tr();B.stroke();
  const e=out((t-5.78)/.62,3);if(e>0){const xe=mix(662,1424,e);const g=B.createLinearGradient(X(655),0,X(700),0);g.addColorStop(0,'#1f1f23');g.addColorStop(1,'#3f6fd4');B.strokeStyle=g;B.lineWidth=10;B.beginPath();B.moveTo(X(660),Y(468));B.lineTo(X(xe),Y(468));B.stroke();const h=out((t-6.18)/.2,3);if(h>0){B.strokeStyle='#3f6fd4';B.beginPath();B.moveTo(X(xe-60*h),Y(468-50*h));B.lineTo(X(xe),Y(468));B.lineTo(X(xe-60*h),Y(468+50*h));B.stroke()}
   else{B.fillStyle='#3f6fd4';B.beginPath();B.arc(X(xe),Y(468),9,0,7);B.fill()}}
  cam(F,v,1.03);line(F,t,[['another',5.04],['A',5.28],['small',5.42],['small',5.6]],158,202,598,{dark:true});line(F,t,[['running',5.82],['some',6.06]],750,396,332,{dark:true});hero(F,t,6.26,'running','serif',712,664,680);line(F,t,[['is,',6.5]],1420,664,56,{dark:true})}})}

// KIND 5: a giant thin grey word behind the speaker at a desk
shot(6.68,8.52,{fast:[[7.44,7.78]],draw(t){pushIn(t,6.68,.010);chair(1090,492,260,.6);box(158,512,345,0,.86);
 hero(B,t,7.46,'main word','thin',62,516,1440,{fill:'#a9abb1',from:1.12});
 const m=sway(t,3,5);man('E',m);const o=sst(6.95,7.25,t);man('Eh1',{x:m.x+10*Math.sin(t*3),y:m.y+(1-o)*120+12*Math.sin(t*3.6)});man('Eh2',{x:m.x-9*Math.sin(t*2.8),y:m.y+(1-o)*190+14*Math.sin(t*3.1)});
 F.globalAlpha=.8;sprite(F,IM.cup,X(140),Y(742),170);F.globalAlpha=1;mic(752,634,86,.66);lid(455,762,628);
 {const g=F.createLinearGradient(0,Y(805),0,Y(900));g.addColorStop(0,'#0b0c0e');g.addColorStop(1,'#050506');F.fillStyle=g;F.beginPath();F.moveTo(X(640),Y(804));F.lineTo(X(922),Y(852));F.lineTo(X(905),Y(915));F.lineTo(X(608),Y(915));F.fill()}
 flat();if(t<7.04)line(F,t,[['the,',6.72,'ital']],150,188,150);else line(F,t,[['A',7.06],['your',7.2]],150,182,140);line(F,t,[['spoken',8.0],['of',8.34]],1224,618,248);sign()}});

// KIND 6: a hall of people behind the speaker, the camera goes back
shot(8.52,11.24,{draw(t){const e=sst(9.72,10.5,t),back=.55*e+.05*(t-8.52);hall(t,8.36,back);const s=mix(1,.775,e),x=215*K*e+(1-s)*0,y=211*K*e;const z=1+.01*(t-8.52);
 for(const c of [P,F])c.setTransform(s*z,0,0,s*z,x*1.0+960*(1-z),y+560*(1-z));const m=sway(t,4,5);man('G',m);if(e>0)man('Gh',{x:m.x+(1-e)*260+8*Math.sin(t*4),y:m.y+(1-e)*160+10*Math.sin(t*3)});
 if(e<1){const q=1-sst(8.52,9.2,t);if(q>.01){man('Eh1',{x:m.x+30+(1-q)*200,y:m.y+30+(1-q)*560});man('Eh2',{x:m.x-140,y:m.y+20+(1-q)*340})}}
 mic(752,596,86,.62);lid(500,700,536);{const g=F.createLinearGradient(0,Y(740),0,Y(915));g.addColorStop(0,'#0b0c0e');g.addColorStop(1,'#050506');F.fillStyle=g;F.beginPath();F.moveTo(X(662),Y(742));F.lineTo(X(888),Y(768));F.lineTo(X(868),Y(935));F.lineTo(X(615),Y(935));F.fill()}
 flat();if(t<9.84)line(F,t,[['spoken',8.52],['is',8.7],['of',8.92],['one',9.02],['and',9.18,'ital'],['the',9.34,'ital'],['to.',9.52,'ital']],358,804,842);else line(F,t,[['Is',9.88],['A',9.98],['the',10.1],['main word',10.3,'ital'],['second,',10.6,'ital']],372,804,812);sign()}});

// KIND 7: paper page: a tower with a giant blue word woven through it
{const cam_=near(11.24,3.0,960,380,{k:1.3,dy:-60});shot(11.24,12.64,{paper:1,cam:cam_,fast:[[12.0,12.36]],draw(t){const v=cam_(t);cam(B,v,1);const c=v;
  // the tower's shadow on the sheet, then the tower
  const w=900,x=X(782)-w*.497,y=-120+22*(t-11.24);B.save();B.globalAlpha=.13;B.filter='blur(16px) brightness(0)';sprite(B,IM.tower,x+46,y+34,w);B.restore();sprite(B,IM.tower,x,y,w);
  cam(F,v,1.04);line(F,t,[['Is',11.3],['A',11.42],['and',11.54],['sentence',11.76]],168,290,406,{dark:true});hero(F,t,12.08,'Spoken','serif',118,648,1322,{from:1.14})}})}

// KIND 8: the speaker at the right, three lines of words at the left
shot(12.64,13.88,{draw(t){pushIn(t,12.64);chair(1150,602,560,.45);box(178,602,450,1,.55);man('H',sway(t,5));mic(735,826,130,.62,1);flat();const s=line(F,t,[['and',12.7],['small',12.88],['A',12.98]],138,386,386);line(F,t,[['other',13.08],['some',13.22]],136,468,0,{size:s});line(F,t,[['another?',13.42,'ital']],136,560,336);sign()}});

// KIND 9: corners close round the head, the key word large and slanted
shot(13.88,15.84,{fast:[[14.94,15.24]],draw(t){pushIn(t,13.88);box(1392,540,430,1,.55);const m=sway(t,6,5);man('A',m);mic(960,735,150,-.38,1,.8);
 const u=(t-14.94)/.36;if(u>0){const e=out(u,4),z=mix(1.42,1,e)*(1+.006*Math.sin(t*3)),cx=X(624)+m.x*.7,cy=Y(361)+m.y*.7,w=196*K*z,h=235*K*z,l=58*K;F.globalAlpha=out(u*2,2);F.strokeStyle='#fff';F.lineWidth=5.5;F.lineCap='butt';for(const [a,b] of [[-1,-1],[1,-1],[1,1],[-1,1]]){F.beginPath();F.moveTo(cx+a*(w-l),cy+b*h);F.lineTo(cx+a*w,cy+b*h);F.lineTo(cx+a*w,cy+b*(h-l));F.stroke()}F.globalAlpha=1}
 flat();const s=line(F,t,[["Spoken",13.92],['a',14.1],['some',14.24],['here',14.64]],884,288,480);hero(F,t,14.98,'main word','ital',868,410,566,{fill:'#fdfdfe',from:1.1,sh:1});line(F,t,[['is',15.32],['words.',15.56]],884,500,0,{size:s});sign()}});

// KIND 10: paper page: one small figure alone, a big blue word
{const cam_=near(15.84,3.1,960,900,{k:1.2,dy:-120});shot(15.84,17.04,{paper:1,cam:cam_,fast:[[16.42,16.76]],draw(t){const v=cam_(t);cam(B,v,1);const h=462,w=h*552/1024;B.save();B.translate(X(782),Y(826));B.scale(1,.16);const g=B.createRadialGradient(0,0,10,0,0,190);g.addColorStop(0,'rgba(20,20,34,.62)');g.addColorStop(.45,'rgba(20,20,34,.25)');g.addColorStop(1,'rgba(20,20,34,0)');B.fillStyle=g;B.fillRect(-200,-200,400,400);B.restore();
  B.filter='contrast(1.12) brightness(.92)';sprite(B,IM.man,X(782)-w*.44,Y(832)-h*.955,w,h);B.filter='none';cam(F,v,1.03);line(F,t,[['Is',16.06],['of',16.16],['to',16.36]],330,158,202,{dark:true});hero(F,t,16.5,'next words,','serif',326,350,904)}})}

// KIND 11: the speaker at a desk, one line of words
shot(17.04,18.46,{draw(t){pushIn(t,17.04,.008);chair(236,496,330,.6);box(1126,462,366,0,.9);const m=sway(t,7,5);man('L',m);const u=sst(17.75,18.0,t);if(u>0){man('Lh1',{x:m.x+20*Math.sin(t*5),y:m.y+(1-u)*260+20*Math.sin(t*7)});man('Lh2',{x:m.x-18*Math.sin(t*5),y:m.y+(1-u)*260+18*Math.cos(t*6)})}desk();flat();line(F,t,[['The',17.1],['another',17.26],['running',17.76,'ital']],410,720,738);sign()}});

// KIND 12: paper page: two badges fall in on ribbons and swing
function badge(c,t,t0,x,name,nt,nw,a0){const u=t-t0;if(u<=0)return;const e=out(u/.36,4),sw=a0*Math.exp(-1.9*u)*Math.cos(u*5.2)+a0*.18,py=-520*K,wd=528*K,ht=526*K,cx=0,yy=X(0)+0;
 c.save();c.translate(X(x),Y(252)-(1-e)*1050+py);c.rotate(sw);c.translate(0,-py);
 // ribbon and clip
 let g=c.createLinearGradient(-17,0,17,0);g.addColorStop(0,'#1f2c7e');g.addColorStop(.5,'#3558b8');g.addColorStop(1,'#1d2a78');c.save();c.shadowColor='rgba(20,20,40,.30)';c.shadowBlur=14;c.shadowOffsetX=8;c.shadowOffsetY=12;c.fillStyle=g;c.fillRect(-16,-1400,32,1374);g=c.createLinearGradient(-14,0,14,0);g.addColorStop(0,'#8b8d93');g.addColorStop(.4,'#f2f3f5');g.addColorStop(1,'#74767c');c.fillStyle=g;rr(c,-24,-44,48,20,6);c.fill();rr(c,-10,-30,20,72,8);c.fill();c.restore();
 c.save();c.shadowColor='rgba(30,30,45,.34)';c.shadowBlur=46;c.shadowOffsetX=10;c.shadowOffsetY=26;g=c.createLinearGradient(-wd/2,0,wd/2,ht);g.addColorStop(0,'#ffffff');g.addColorStop(1,'#eeeff3');c.fillStyle=g;rr(c,-wd/2,0,wd,ht,36);c.fill();c.restore();
 c.strokeStyle='rgba(255,255,255,.95)';c.lineWidth=2.5;rr(c,-wd/2+1.5,1.5,wd-3,ht-3,35);c.stroke();
 c.fillStyle='#c5c6cd';rr(c,-61,26,122,24,12);c.fill();c.fillStyle='rgba(0,0,0,.16)';rr(c,-61,26,122,9,6);c.fill();g=c.createLinearGradient(-9,0,9,0);g.addColorStop(0,'#8b8d93');g.addColorStop(.45,'#eceef1');g.addColorStop(1,'#707278');c.fillStyle=g;rr(c,-9,-20,18,60,7);c.fill();
 c.save();rr(c,-wd/2,0,wd,405,0);c.clip();c.filter='contrast(1.25) brightness(.74)';c.drawImage(IM.bust,-176,112,352,352);c.restore();c.filter='none';
 c.fillStyle='#3f6fd0';c.fillRect(-wd/2,402,wd,15);
 const p=(t-nt+.04)/.24;if(p>0){c.globalAlpha=out(p,2);const s=fit(name,'serif',nw*K),z=mix(1.12,1,out(p,3));c.translate(0,560);c.scale(z,z);c.fillStyle=blue(c,0,nw*K,.05,.75);put(c,name,'serif',s,-nw*K/2,0)}
 c.restore()}
{const cam_=near(18.46,1.7,420,300,{k:.9});shot(18.46,21.72,{paper:1,cam:cam_,fast:[[18.8,19.3,28],[20.04,20.6,28]],draw(t){const v=cam_(t);cam(B,v,1);badge(B,t,18.8,470,'Other words',19.28,434,.085);badge(B,t,20.06,1108,'Another',20.32,344,-.10);cam(F,v,1.03);const s=line(F,t,[['the',18.5],['other',18.8]],199,178,210,{dark:true});line(F,t,[['other',20.1]],849,178,0,{dark:true,size:s});line(F,t,[['is',20.7],['some',21.06]],718,868,138,{dark:true})}})}

// KIND 13: a glass card beside the face, a number counts down while its bar empties
shot(21.72,24.48,{draw(t){pushIn(t,21.76,.008);box(1102,470,336,0,.9);const m=sway(t,8,5);man('M',m);man('Mh',{x:m.x+6*Math.sin(t*5),y:m.y+14*Math.sin(t*4)});desk(28,-30);
 const u=(t-21.82)/.34;if(u>0){const e=out(u,4);F.save();F.globalAlpha=out(u*2,2);F.translate(X(918)+(1-e)*70,Y(224)+5*Math.sin(t*1.6));const w=524*K,h=292*K;
  F.save();F.shadowColor='rgba(0,0,0,.8)';F.shadowBlur=60;F.shadowOffsetY=24;let g=F.createLinearGradient(0,0,w,h);g.addColorStop(0,'#22262c');g.addColorStop(.5,'#15181c');g.addColorStop(1,'#0f1114');F.fillStyle=g;rr(F,0,0,w,h,40);F.fill();F.restore();g=F.createLinearGradient(0,0,w*.6,h);g.addColorStop(0,'rgba(255,255,255,.34)');g.addColorStop(.35,'rgba(255,255,255,.07)');g.addColorStop(1,'rgba(255,255,255,.10)');F.strokeStyle=g;F.lineWidth=2;rr(F,1,1,w-2,h-2,39);F.stroke();
  const q=sst(22.36,23.14,t),val=Math.round(8250*Math.pow(1-q,1.25)/10)*10;F.fillStyle='#a5a7ad';put(F,'Running','sans',fit('Running','sans',115*K),44*K,68*K);
  const s=fit('$8,250','cam',330*K);F.fillStyle=q>=1?'#ff6b73':'#fff';if(q>=1)F.fillStyle=`rgb(255,${Math.round(mix(110,255,cl((t-23.14)/.4)))},${Math.round(mix(118,255,cl((t-23.14)/.4)))})`;put(F,'$'+val.toLocaleString('en-US'),'cam',s,42*K,190*K);
  F.fillStyle='#34373e';rr(F,44*K,228*K,436*K,14,7);F.fill();if(q<1){g=F.createLinearGradient(44*K,0,480*K,0);g.addColorStop(0,'#c62f3c');g.addColorStop(1,'#f0505a');F.fillStyle=g;F.shadowColor='rgba(240,60,70,.6)';F.shadowBlur=18;rr(F,44*K,228*K,Math.max(14,436*K*(1-q)),14,7);F.fill()}F.restore()}
 flat();const s=line(F,t,[['A',21.8],["other",21.98],['your',22.16],['spoken',22.4]],480,698,604);line(F,t,[['small',22.82,'ital'],['is',23.1],['your',23.36],['here',23.66],['second.',23.98]],380,784,800);sign()}});

// KIND 14: a word is typed beside the face and taken back letter by letter
shot(24.48,25.60,{p:()=>({}),draw(t){pushIn(t,24.42,.008);chair(160,488,320,.4);box(966,458,346,0,.62);const m=sway(t,9,6);man('L',{x:m.x+28,y:m.y});const j=Math.sin(t*9);man('Lh1',{x:m.x-160+16*j,y:m.y+30+20*Math.sin(t*6)});man('Lh2',{x:m.x+(-20),y:m.y-10+18*Math.cos(t*7)});desk(-112,-18,.66);flat();
 line(F,t,[['A',24.54],["other",24.7],['your',24.82],['spoken',24.98]],840,232,417);
 // typed, and taken back letter by letter
 const s='letter',n=t<25.34?Math.min(6,Math.ceil((t-25.12)/.03)):Math.max(0,6-Math.ceil((t-25.38)/.05));if(t>25.1){const z=fit('spoken','thin',632*K),a=s.slice(0,Math.max(0,n));F.save();F.shadowColor='rgba(0,0,0,.6)';F.shadowBlur=24;F.fillStyle='#fff';put(F,a,'thin',z,X(842),Y(450));if(n<6&&t>25.34){F.globalAlpha=.32;F.fillStyle='#fff';put(F,s[n],'thin',z,X(842)+width(s.slice(0,n),'thin',z),Y(450));F.globalAlpha=1}F.fillStyle='#4f86e6';F.fillRect(X(842)+(n>0?width(a,'thin',z):0)+10,Y(450)-z*.70,6,z*.86);F.restore()}sign()}});

// KIND 15: a whole dark empty room, words on top
shot(25.60,27.36,{fl:0,p:t=>({def:20*Math.pow(1-cl((t-25.6)/.26),2),vig:.55,halo:.10,dim:.92*(1-.13*(rnd(Math.floor(t*25/2))>.80&&t<26.7?1:0))}),fast:[[25.6,26.06]],draw(t){const u=t-25.6,z=mix(1.75,1,out(u/.42,4))*(1.035+.020*u);B.setTransform(z,0,0,z,960*(1-z),505*(1-z));B.filter='contrast(1.32) brightness(1.02)';B.drawImage(IM.office,-60,-70,2040,1147.5);B.filter='none';reset(B);
 let g=B.createLinearGradient(0,0,0,330);g.addColorStop(0,'rgba(0,0,0,.62)');g.addColorStop(1,'rgba(0,0,0,0)');B.fillStyle=g;B.fillRect(0,0,W,330);const y=mix(-120,0,out(u/.42,4));F.translate(0,y);
 line(F,t,[['A',25.66],["other",25.72],['your',25.84],['spoken',25.98],['spoken',26.14,'ital']],348,144,870);line(F,t,[['is',26.38],['of',26.6],['another',26.78],['spoken.',27.0]],528,228,500)}});

// KIND 16: paper page: a giant word behind the cut-out speaker
{const cam_=near(27.36,2.1,1100,560,{k:.9,dx:120});shot(27.36,28.32,{paper:1,cam:cam_,fast:[[27.72,28.05]],draw(t){const v=cam_(t);cam(B,v,.97);hero(B,t,27.82,'small','sans',228,662,1140,{from:1.13});cam(P,v,1.05);const m=sway(t,1,5),q=95*K*(1-sst(28.1,28.3,t));man('B',{x:m.x+q,y:m.y+30*(1-0)});man('Bh',{x:m.x+q-130*(1-sst(28.1,28.3,t)),y:m.y+70-40*sst(28.1,28.3,t)});cam(F,v,1.03);line(F,t,[['A',27.54],['to',27.7],['one',27.82]],204,180,228,{dark:true})}})}

// KIND 17: paper page: labels joined to the head by drawn blue lines
{const cam_=near(28.32,1.2,860,560,{k:.8,dx:-60});const ND=[['And',28.48,-1,140,140,560,310,600,390],['Small',28.62,-1,85,373,600,396],['Another',28.76,-1,152,604,520,560],['Spoken',28.88,1,1196,140],['Here',29.0,1,1257,373],['Other',29.12,1,1190,604]];
shot(28.32,29.56,{paper:1,cam:cam_,fast:[[29.28,29.6]],p:t=>({def:10*Math.pow(1-cl((t-28.32)/.2),2)}),draw(t){const v=cam_(t);cam(B,v,1);const old=1-cl((t-28.32)/.13);if(old>0){reset(B);{const z=1-.9*(t-28.32);B.setTransform(z,0,0,z,960*(1-z),540*(1-z))}B.globalAlpha=old*.5;B.fillStyle=blue(B,0,1140*K/SX);put(B,'small','sans',fit('small','sans',1140*K),X(228),Y(662));B.globalAlpha=1;cam(B,v,1)}
  B.lineCap='round';for(const [n,t0,d,x,y] of ND){const u=(t-t0+.10)/.26;if(u<=0)continue;const hx=n=='Another'?520:d<0?620:800,hy=n=='Another'?585:392,ex=d<0?x+224:x,ey=y+44,mx=(hx+ex)/2;const pt=s=>{const a=(1-s)**3,b=3*(1-s)**2*s,c=3*(1-s)*s*s,e=s**3;return[X(a*hx+(b+c)*mx+e*ex),Y((a+b)*hy+(c+e)*ey)]};const e=out(u,3);
   B.save();B.translate(3,7);B.strokeStyle='rgba(20,30,70,.13)';B.lineWidth=7;B.beginPath();for(let i=0;i<=40;i++)B[i?'lineTo':'moveTo'](...pt(i/40*e));B.stroke();B.restore();B.strokeStyle='#3f6fd4';B.lineWidth=5;B.beginPath();for(let i=0;i<=40;i++)B[i?'lineTo':'moveTo'](...pt(i/40*e));B.stroke();
   for(let k=0;k<2;k++){const q=(t-t0-.22+k*.32)/.62;const s=q-Math.floor(q);if(t>t0+.2&&q>0){const p=pt(s);B.globalAlpha=Math.sin(Math.PI*s);B.fillStyle='#fff';B.beginPath();B.arc(p[0],p[1],8.5,0,7);B.fill();B.fillStyle='#2f62d6';B.beginPath();B.arc(p[0],p[1],5.5,0,7);B.fill();B.globalAlpha=1}}
   const c=out((t-t0)/.2,3);if(c>0){B.save();B.globalAlpha=c;const w=225*K,h=88*K;B.translate(X(x)+w/2,Y(y)+h/2);const z=mix(1.16,1,c);B.scale(z,z);B.shadowColor='rgba(30,30,45,.30)';B.shadowBlur=30;B.shadowOffsetY=16;const g=B.createLinearGradient(0,-h/2,0,h/2);g.addColorStop(0,'#fff');g.addColorStop(1,'#f1f2f6');B.fillStyle=g;rr(B,-w/2,-h/2,w,h,22);B.fill();B.shadowColor='transparent';B.fillStyle=INK;const s=64;put(B,n,'sans',s,-width(n,'sans',s)/2,s*.26+4);B.restore()}}
  cam(P,v,1.04);const m=sway(t,2,4);man('Q',m);cam(F,v,1.05);const s=line(F,t,[['A',28.44],['and',28.52],['other words',28.74]],570,770,422,{dark:true});hero(F,t,29.34,'next words','serif',558,868,452,{from:1.15})}})}

// KIND 18: the speaker, one line of words
shot(29.56,30.48,{draw(t){pushIn(t,29.56,.008);chair(190,480,300,.45);box(1106,436,350,0,.9);const m=sway(t,3,5);man('L',{x:m.x+20,y:m.y-14});const u=sst(29.6,30.0,t);man('Lh1',{x:m.x+mix(260,90,u),y:m.y+mix(120,70,u)});man('Lh2',{x:m.x+mix(60,-80,u),y:m.y+mix(-60,60,u)});desk(4,-24);flat();line(F,t,[['and',29.6],['A',29.8],['and',29.88],['here',30.0,'ital']],560,734,428);sign()}});

// KIND 19: an army of small figures with a giant number behind the speaker
shot(30.48,32.36,{fl:.2,fast:[[31.38,31.72]],draw(t){pushIn(t,30.48,.012);army(t,30.5);
 const u=(t-31.4+.04)/.34;if(u>0){const e=out(u,4),z=mix(1.16,1,e);const g=B.createLinearGradient(0,-330,0,40);g.addColorStop(0,'#bfc0c7');g.addColorStop(1,'#8d8f98');B.save();B.globalAlpha=out(u*2.4,2);B.translate(960,Y(300));B.scale(z,z);B.translate(-960,-Y(300));B.shadowColor='rgba(0,0,0,.75)';B.shadowBlur=50;B.fillStyle=g;const s=fit('000','sans',530*K);put(B,'5,','sans',s,X(246),Y(424));put(B,'000','sans',s,X(756),Y(424));B.restore()}
 box(1044,480,310,0,.94);const m=sway(t,4,4),a=sst(30.68,31.16,t);
 {const k=mix(.30,1,a);blob(P,OUTL.S.map(p=>{const d=p[0]-600,q=Math.abs(d);if(q<270||p[1]>600)return p;const f=600+Math.sign(d)*(270+(q-270)*k);return[f,p[1]+(1-a)*Math.min(150,(q-270)*.55)]}),m)}
 desk(68,-58);flat();line(F,t,[['to',30.48],['some',30.8],['of',31.14]],650,112,266);line(F,t,[['main word',31.94,'ital']],612,822,340);sign()}});

// KIND 20: paper page: a list whose circles are ticked one after the other
{const cam_=near(32.36,2.9,1500,300,{k:1.0});const IT=['Sentence','Other words','Other words','Other words','Weekly report'];shot(32.36,34.50,{paper:1,cam:cam_,fast:[[33.3,33.66]],draw(t){const v=cam_(t);cam(B,v,1);IT.forEach((n,i)=>{const u=(t-32.32-i*.09)/.3;if(u<=0)return;const e=out(u,4),w=596*K,h=104*K;B.save();B.globalAlpha=out(u*1.5,2);B.translate(X(829),Y(147+i*134)+(1-e)*90);
   const ck=(t-32.88-i*.205)/.22,pulse=ck>0?1+.012*Math.sin(Math.PI*cl(ck)):1;B.translate(w/2,h/2);B.scale(pulse,pulse);B.translate(-w/2,-h/2);
   B.save();B.shadowColor='rgba(30,30,45,.32)';B.shadowBlur=38;B.shadowOffsetY=20;const g=B.createLinearGradient(0,0,0,h);g.addColorStop(0,'#ffffff');g.addColorStop(1,'#f1f2f6');B.fillStyle=g;rr(B,0,0,w,h,30);B.fill();B.restore();
   const cx=55*K,cy=52*K;B.fillStyle='#dfe0e6';B.beginPath();B.arc(cx,cy,27*K,0,7);B.fill();if(ck>0){const q=cl(ck),z=mix(1.35,1,out(q,3));B.globalAlpha*=out(q*2,2);B.fillStyle='#3a70d6';B.beginPath();B.arc(cx,cy,27*K*z,0,7);B.fill();B.globalAlpha=1;const l=out((ck-.25)/.9,2);if(l>0){B.strokeStyle='#fff';B.lineWidth=6.5;B.lineCap=B.lineJoin='round';const p=[[-13,1],[-4,11],[14,-11]].map(a=>[cx+a[0]*K,cy+a[1]*K]);B.beginPath();B.moveTo(...p[0]);const f=cl(l/.38),g2=cl((l-.38)/.62);B.lineTo(mix(p[0][0],p[1][0],f),mix(p[0][1],p[1][1],f));if(g2>0)B.lineTo(mix(p[1][0],p[2][0],g2),mix(p[1][1],p[2][1],g2));B.stroke()}}
   B.globalAlpha=1;B.fillStyle=INK;put(B,n,'sans',58,117*K,68*K);B.restore()});
  cam(F,v,1.04);const s=line(F,t,[['is',32.56],['and',32.72],['of',32.96],['one',33.18]],122,324,350,{dark:true});hero(F,t,33.36,'your','serif',124,542,592,{g1:.35,ax:.3});line(F,t,[['some',33.54],['A',33.72],['some',33.9]],122,636,0,{dark:true,size:s})}})}

// KIND 21: small labels pop up on both sides of the head
shot(34.50,35.98,{draw(t){pushIn(t,34.5);box(1250,534,460,1,.55);const m=sway(t,6,5);man('A',{x:m.x+42,y:m.y-10});man('Uh1',{x:m.x+24*Math.sin(t*4),y:m.y+30*Math.sin(t*5)});man('Uh2',{x:m.x+18*Math.sin(t*4+1),y:m.y+24*Math.sin(t*5+1)});mic(860,735,150,-.36,1,.8);flat();
 for(const [s,t0,x,y,w,r] of [['yes',35.06,291,380,136,-.05],['no',35.26,864,242,112,.045]]){const u=(t-t0)/.26;if(u<=0)continue;const e=out(u,4),z=mix(1.5,1,e);F.save();F.globalAlpha=out(u*2,2);F.translate(X(x+w/2),Y(y+46)+4*Math.sin(t*2+x));F.rotate(r*e);F.scale(z,z);F.shadowColor='rgba(0,0,0,.6)';F.shadowBlur=34;F.shadowOffsetY=14;F.fillStyle='#fff';F.fillRect(-w*K/2,-46*K,w*K,92*K);F.shadowColor='transparent';F.fillStyle='#0c0c0e';const q=fit(s,'sans',(w-38)*K);put(F,s,'sans',q,-(w-38)*K/2,q*.27);F.restore()}
 line(F,t,[['of',34.5],['some',34.68],['A',34.8],['and',34.92],['your',35.06],['main word.',35.26,'ital']],348,776,858);sign()}});

// KIND 22: the speaker leans, one line of words
shot(35.98,36.88,{fl:.1,draw(t){pushIn(t,35.98);chair(200,560,420,.35);box(1250,534,460,1,.55);const m=sway(t,7,5),e=sst(35.86,36.86,t);blob(P,OUTL.I.map(p=>{const k=sst(790,400,p[1]);return[p[0]+k*mix(96,250,e)*(1+.0006*(600-p[1])*e),p[1]+k*34*e]}),{x:m.x+mix(130,190,e),y:m.y+10});mic(860,735,150,-.36,1,.8);flat();line(F,t,[['Here',36.0],['is',36.2],['some',36.5]],602,776,352);sign()}});

// KIND 23: a wide view of two at a table, a typed word above
function pair(t,a){const z=.96+.012*(t-a),c=[B,P,F];for(const q of c)q.setTransform(z,0,0,z,960*(1-z),640*(1-z));
 const s=.705,w=1920*s,h=1080*s,x=X(786)-w/2,y=Y(637)-h*.572;B.filter='contrast(1.1) brightness(.92)';B.drawImage(IM.table0,x,y,w,h);B.filter='none';
 let g=B.createLinearGradient(x,0,x+w,0);g.addColorStop(0,'#000');g.addColorStop(.16,'rgba(0,0,0,0)');g.addColorStop(.84,'rgba(0,0,0,0)');g.addColorStop(1,'#000');B.fillStyle=g;B.fillRect(x-4,y,w+8,h+4);g=B.createLinearGradient(0,y+h*.60,0,y+h*.90);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(.25,'rgba(0,0,0,.50)');g.addColorStop(.75,'rgba(0,0,0,.72)');g.addColorStop(1,'#000');B.fillStyle=g;B.fillRect(x-4,y,w+8,h+6);
 const m=sway(t,1,1.6),n=sway(t,4,1.6);man('T1',m);man('T2',n);F.drawImage(IM.table1,x,y,w,h)}
shot(36.88,37.90,{fl:.22,p:()=>({vig:.2}),draw(t){pair(t,36.88);flat();line(F,t,[['here',37.2]],712,142,137);const s='main word',n=Math.min(9,Math.ceil((t-37.42)/.038));if(n>0){const z=fit(s,'ital',650*K);F.save();F.shadowColor='rgba(0,0,0,.6)';F.shadowBlur=24;F.fillStyle='#fdfdfe';const a=s.slice(0,n-1);put(F,a,'ital',z,X(446),Y(290));F.globalAlpha=cl(((t-37.42)/.038-(n-1))+.35);put(F,s[n-1],'ital',z,X(446)+width(a,'ital',z)+(a?LS.ital*z*0:0),Y(290));F.restore()}sign()}});

// KIND 24: paper page: a telephone with the speaker in its screen, words left and right
{const cam_=near(37.90,1.9,960,520,{k:.75,dy:120});shot(37.90,41.3,{paper:1,cam:cam_,fast:[[38.56,38.92],[39.86,40.24]],draw(t){const v=cam_(t);cam(B,v,1);cam(P,v,1);cam(F,v,1);
  const x=X(617),y=Y(64),w=331*K,h=797*K;B.save();B.shadowColor='rgba(25,25,40,.42)';B.shadowBlur=70;B.shadowOffsetX=16;B.shadowOffsetY=38;let g=B.createLinearGradient(x,0,x+w,0);g.addColorStop(0,'#5c5f66');g.addColorStop(.03,'#17181b');g.addColorStop(.97,'#101113');g.addColorStop(1,'#6b6e76');B.fillStyle='#232429';for(const [yy,hh] of [[190,40],[262,74],[356,74]]){rr(B,x-5,y+yy,10,hh,4);B.fill()}rr(B,x+w-5,y+286,10,116,4);B.fill();B.fillStyle=g;rr(B,x,y,w,h,72);B.fill();B.restore();
  g=B.createLinearGradient(0,y,0,y+h);g.addColorStop(0,'rgba(255,255,255,.55)');g.addColorStop(.08,'rgba(255,255,255,.10)');g.addColorStop(.9,'rgba(255,255,255,.06)');g.addColorStop(1,'rgba(255,255,255,.35)');B.strokeStyle=g;B.lineWidth=2.5;rr(B,x+2,y+2,w-4,h-4,70);B.stroke();
  B.fillStyle='#050506';rr(B,x+13,y+13,w-26,h-26,60);B.fill();g=B.createLinearGradient(0,y,0,y+h);g.addColorStop(0,'#0e0f12');g.addColorStop(1,'#070709');B.fillStyle=g;rr(B,x+17,y+17,w-34,h-34,56);B.fill();B.fillStyle='#000';rr(B,X(732),Y(93),100*K,22*K,14*K);B.fill();
  const vx=X(631),vy=Y(197),vw=303*K,vh=486*K;B.fillStyle='#020203';B.fillRect(vx,vy,vw,vh);
  P.save();P.beginPath();P.rect(vx,vy,vw,vh);P.clip();blob(P,OUTL.V,{x:5*Math.sin(t*1.5),y:3*Math.sin(t*2)});P.restore();
  F.save();F.beginPath();F.rect(vx,vy,vw,vh);F.clip();F.save();const ms=62*K/228;F.translate(X(820),Y(474));F.rotate(-.27);F.scale(ms,ms);F.drawImage(IM.mic,-500,-90);F.restore();F.save();F.transform(1,-.1,.34,1,X(890),Y(576));F.drawImage(PRE.tab,0,0,300,230);F.restore();const s=(214*K)/1391;F.drawImage(PRE.lid,X(622)-61*s,Y(553)-47*s,1500*s,1000*s);F.fillStyle='#e8e9ec';F.beginPath();F.moveTo(X(834),Y(684));F.lineTo(X(868),Y(670));F.lineTo(X(935),Y(676));F.lineTo(X(935),Y(684));F.fill();F.restore();
  const pl=1-sst(38.28,38.5,t);if(pl>0){F.save();F.globalAlpha=pl;F.fillStyle='rgba(255,255,255,.92)';F.beginPath();const q=1+.5*(1-pl);F.moveTo(X(766)-0*q,Y(410));F.lineTo(X(766)+44*q,Y(410)+26*q);F.lineTo(X(766),Y(410)+52*q);F.closePath();F.fill();F.restore()}
  const pr=.26+.60*(t-38.4)/2.9;F.fillStyle='#55575d';rr(F,X(659),Y(755),246*K,9,4.5);F.fill();F.fillStyle='#5f9bf2';const pw=246*K*cl(pr);rr(F,X(659),Y(755),pw,9,4.5);F.fill();F.beginPath();F.arc(X(659)+pw,Y(755)+4.5,11,0,7);F.fillStyle='#fff';F.fill();F.fillStyle='#8c8f96';put(F,'0:'+(38+Math.max(0,Math.floor(t-38))),'sans',26,X(659),Y(755)+44);put(F,'0:48','sans',26,X(905)-width('0:48','sans',26),Y(755)+44);
  // light that crosses the glass
  F.save();rr(F,x+17,y+17,w-34,h-34,56);F.clip();F.globalCompositeOperation='source-over';F.restore();
  const s1=line(F,t,[['the',37.98],['other',38.2]],532,376,210,{dark:true,al:'r'});hero(F,t,38.62,'another','serif',106,512,424,{g1:.12});line(F,t,[["words",38.88],['sentence',39.12],['some',39.32]],532,596,404,{dark:true,al:'r'});
  line(F,t,[['to',39.56],['other',39.7]],1026,376,191,{dark:true});hero(F,t,39.92,'sentence','serif',1028,512,426,{g0:.80,g1:.95});line(F,t,[["words",40.42],['sentence',40.84],['some',41.08]],1026,596,404,{dark:true})}})}

// KIND 25: the wide view again; a falling sheet of paper becomes the next page
shot(41.3,42.76,{fl:.22,p:()=>({vig:.2}),fast:[[42.5,42.62,24],[42.62,42.76,64]],draw(t){pair(t,41.0);flat();line(F,t,[['and',41.36],['here',41.72],['your',41.9]],550,280,450);sign();
 // a sheet of paper falls towards the camera and becomes the next ground
 const u=(t-42.5)/.27;if(u>0){const e=u*u*u,s=mix(.05,1,e);F.save();F.translate(mix(1330,960,u),mix(-60,540,Math.min(1,u*1.05)));F.rotate(mix(-.9,.04,out(u,2)));F.transform(1,.18*(1-u),0,mix(.5,1,u),0,0);F.scale(s,s);F.shadowColor='rgba(0,0,0,.6)';F.shadowBlur=60;const g=F.createLinearGradient(-1500,-1200,1500,1200);g.addColorStop(0,'#e6e6ea');g.addColorStop(1,'#b9b9c0');F.fillStyle=g;F.fillRect(-1500,-1100,3000,2200);F.restore()}}});

// KIND 26: paper page: three figures, the camera goes back, a heap falls beside them, a big number
{const G=44.11;const cam_=t=>{const u=t-42.76,e=out(u/.42,4),q=sst(G-.03,G+.25,t);return{z:mix(2.1,1,e)*(1.02-.007*u),cx:1250,cy:700,x:-90*(1-e),y:0,q}};
shot(42.76,46.84,{paper:1,cam:cam_,fast:[[43.6,43.96],[44.06,44.5,36],[44.5,44.98,8],[45.88,46.3]],draw(t){const v=cam_(t),q=v.q;cam(B,v,1);
  // the three
  const s=mix(1,.172,q),gx=mix(X(1050),X(823),q),gy=mix(Y(822),Y(856),q);const h=640*s;[['man',-198],['wo',0],['cas',198]].forEach(([n,dx],i)=>{const m=IM[n],hh=h*(n=='wo'?.96:1),w=hh*m.width/m.height,cx=gx+dx*K*s*1.02;B.save();B.filter='contrast(1.12) brightness(.90)';B.drawImage(m,cx-w*.44,gy-hh*.955,w,hh);B.restore()});
  // the heap falls in piece by piece
  if(t>G){const w=630,m=PRE.paper,k=760/m.width,x=1375-w*.52,base=Y(850)-m.height*k*.955;const u=(t-G)/.21,e=u<1?Math.pow(u,1.5):1,land=u>=1?Math.exp(-(t-G-.21)*9)*Math.sin((t-G-.21)*38)*7:0;const yy=base-(1-cl(e))*1120+land*(-1);
   B.save();const sh=cl((u-.5)*2);B.globalAlpha=sh*.9;B.translate(1385,Y(846));B.scale(.86,.10);const g=B.createRadialGradient(0,0,60,0,0,420);g.addColorStop(0,'rgba(20,20,34,.55)');g.addColorStop(1,'rgba(20,20,34,0)');B.fillStyle=g;B.fillRect(-440,-440,880,880);B.restore();B.drawImage(m,x,yy,w,m.height*k);
   // loose sheets come down after it
   for(let i=0;i<9;i++){const t0=G+.30+i*.21,p=cl((t-t0)/(1.15+rnd(i)*.5));if(p<=0)continue;const l=1-sst(.80,1,p),sx=X(905+rnd(i+20)*430)+Math.sin(p*7+i)*90*(1-p),sy=mix(-120,Y(858+rnd(i+31)*24),p),a=mix(.5*(rnd(i+50)-.5),Math.sin(p*9+i*2)*.9,l),f=mix(.30,.35+.65*Math.abs(Math.cos(p*8+i)),l);B.save();B.translate(sx,sy);B.rotate(a*.5);B.transform(1,.25*a,0,f*.62,0,0);B.shadowColor='rgba(20,20,40,.30)';B.shadowBlur=16;B.shadowOffsetX=2+12*l;B.shadowOffsetY=4+20*l;const g=B.createLinearGradient(-50,-60,50,60);g.addColorStop(0,'#fbfbfc');g.addColorStop(1,'#bdbec4');B.fillStyle=g;B.fillRect(-46,-62,92,124);B.shadowColor='transparent';B.fillStyle='rgba(60,60,72,.38)';for(let j=0;j<7;j++)B.fillRect(-34,-46+j*13,j%3==2?44:66,3.5);B.restore()}}
  cam(F,v,1.03);const a1=1-cl((t-G+.02)/.12);if(a1>0){F.globalAlpha=a1;const sz=line(F,t,[['words',42.9],['here',43.06],['is',43.32],['your',43.46]],116,172,458,{dark:true});hero(F,t,43.68,'4','num',124,482,182,{g1:.05});line(F,t,[['spoken',43.92]],378,474,206,{dark:true});F.globalAlpha=1}
  if(t>44.2){const z=line(F,t,[['and',44.24],['words',44.36],['some',44.56],['the',44.78],['other',44.92]],124,250,550,{dark:true});line(F,t,[['some',45.14],['your',45.36],['of',45.78]],124,318,0,{dark:true,size:z});hero(F,t,45.94,'250','num',128,636,548,{g1:.5});line(F,t,[['second.',46.36]],128,722,214,{dark:true})}}})}

// KIND 27: paper page: speaker, figures and cards joined by one blue line, the closing words
{const cam_=near(46.84,1.8,300,420,{k:.8,dx:-40});shot(46.84,END+1,{paper:1,cam:cam_,fast:[[48.2,48.84]],draw(t){const v=cam_(t);cam(B,v,1);
  const e=sst(47.04,47.74,t),xe=mix(415,1146,e);if(e>0){B.lineCap='round';B.save();B.translate(3,8);B.strokeStyle='rgba(20,30,70,.13)';B.lineWidth=8;B.beginPath();B.moveTo(X(400),Y(432));B.lineTo(X(xe),Y(432));B.stroke();B.restore();B.strokeStyle='#3f6fd4';B.lineWidth=6.5;B.beginPath();B.moveTo(X(400),Y(432));B.lineTo(X(xe),Y(432));B.stroke();
   for(let k=0;k<3;k++){const q=(t-47.8)/.95+k/3,s=q-Math.floor(q);if(t>47.8){const px=X(mix(420,1140,s));B.globalAlpha=Math.sin(Math.PI*s);B.fillStyle='#fff';B.beginPath();B.arc(px,Y(432),10,0,7);B.fill();B.fillStyle='#2f62d6';B.beginPath();B.arc(px,Y(432),6.5,0,7);B.fill();B.globalAlpha=1}}}
  for(let r=0;r<3;r++)for(let c=0;c<5;c++){const u=(t-47.26-r*.11-c*.022)/.2;if(u<=0)continue;const q=out(u,3),m=PRE.small[c<2?1:c>2?2:0],h=106*K,w=h*m.width/m.height,x=X(655+c*64.5),y=Y(278+r*108);B.save();B.globalAlpha=q;B.translate(x,y+h*.94);B.save();B.scale(1,.2);const g=B.createRadialGradient(0,0,2,0,0,34);g.addColorStop(0,'rgba(20,20,34,.5)');g.addColorStop(1,'rgba(20,20,34,0)');B.fillStyle=g;B.fillRect(-36,-36,72,72);B.restore();B.filter='contrast(1.15) brightness(.86)';B.drawImage(m,-w/2,-h*.95+(1-q)*16,w,h);B.restore()}
  for(let i=0;i<4;i++){const u=(t-47.66-i*.03)/.24;if(u<=0)continue;const q=out(u,3),w=284*K,h=64*K;B.save();B.globalAlpha=q;B.translate(X(1141)+(1-q)*30,Y(274+i*84));B.save();B.shadowColor='rgba(30,30,45,.30)';B.shadowBlur=26;B.shadowOffsetY=14;B.fillStyle='#fbfbfd';rr(B,0,0,w,h,20);B.fill();B.restore();B.fillStyle='#c9cad2';rr(B,78*K,26*K,[164,150,135,120][i]*K,12*K,6*K);B.fill();
   const cx=36*K,cy=32*K,ck=(t-47.9-i*.10)/.2;B.fillStyle='#e2e3e9';B.beginPath();B.arc(cx,cy,18*K,0,7);B.fill();if(ck>0){B.globalAlpha=q*out(ck*2,2);B.fillStyle='#3a70d6';B.beginPath();B.arc(cx,cy,18*K*mix(1.35,1,out(ck,3)),0,7);B.fill();B.strokeStyle='#fff';B.lineWidth=4.6;B.lineCap=B.lineJoin='round';B.beginPath();B.moveTo(cx-10,cy+1);B.lineTo(cx-3,cy+8.5);B.lineTo(cx+11,cy-8.5);B.stroke()}B.restore()}
  cam(P,v,1.04);{const m=sway(t,3,3);m.x-=720*(1-out((t-46.9)/.24,3));man('N',m)}cam(F,v,1.03);const c3={dark:true,al:'c'};line(F,t,[['Here',46.92],['is',46.98],['and',47.04],['your',47.16],['designed',47.92]],463,156,636,{dark:true});const z=line(F,t,[['one',47.1]],281,668,63,c3);line(F,t,[['other words',47.4]],783,668,216,c3);line(F,t,[['sentence',47.78]],1283,668,154,c3);
  const s=fit('other words.','serif',846*K);let xx=X(358);for(const [w,t0] of [['one',48.24],['words',48.44],['small.',48.58]]){const p=(t-t0+.03)/.2;const L=width(w,'serif',s);if(p>0){F.save();F.globalAlpha=out(p,2);F.fillStyle=blue(F,X(358)-xx,X(1204)-xx);put(F,w,'serif',s,xx,Y(832)+(1-out(p,3))*22);F.restore()}xx+=L+width('one','serif',s)-2*width('a','serif',s)}}})}

window.ready=(async()=>{const f=[new FontFace('SitkaV','url(file:///C:/Windows/Fonts/SitkaVF.ttf)',{weight:'100 900'}),new FontFace('SitkaV','url(file:///C:/Windows/Fonts/SitkaVF-Italic.ttf)',{weight:'100 900',style:'italic'})];
 await Promise.all(f.map(q=>q.load().then(x=>document.fonts.add(x))));
 const l={infinity:'../things/infinity',tower:'../things/tower',office:'../things/office',paper:'../things/paper',table0:'../things/table0',table1:'../things/table1',robot0:'../things/robot0',robot1:'../things/robot1',robot2:'../things/robot2',mic:'../things/mic',lid:'../things/lid',chair:'../things/chair',bust:'../things/bust',cup:'../things/cup',man:'../things/clay-man',manB:'../things/clay-man-turned',cas:'../things/clay-man-casual',casT:'../things/clay-man-casual-turned',old:'../things/clay-man-older',oldT:'../things/clay-man-older-turned',wo:'../things/clay-woman',woT:'../things/clay-woman-turned',woc:'../things/clay-woman-casual',wocT:'../things/clay-woman-casual-turned'};
 await Promise.all(Object.entries(l).map(([n,s])=>loadImg(n,s+'.png')));pre()})();
window.seek=async t=>{await window.ready;const s=S.find(q=>t<q.b-1e-4&&t>=q.a-1e-4)||S[S.length-1];render(t,s)};
