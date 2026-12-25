// The stage of the short: four flat canvases (the room, what stands behind the speaker, the speaker, what stands before him),
// gathered over the open shutter on the graphics card, graded there, and two such pictures joined in the passages.
const W=1080,H=1920;
const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x,mix=(a,b,u)=>a+(b-a)*u,sst=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const out=(u,p=4)=>1-Math.pow(1-cl(u),p),inn=(u,p=3)=>Math.pow(cl(u),p);
const rnd=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=Math.max(1,Math.round(w));c.height=Math.max(1,Math.round(h));return c};
const cR=mk(W,H),cB=mk(W,H),cP=mk(W,H),cF=mk(W,H),R=cR.getContext('2d'),B=cB.getContext('2d'),P=cP.getContext('2d'),F=cF.getContext('2d');
const ALL=[R,B,P,F];for(const c of ALL)c.imageSmoothingQuality='high';
const IM={};
const loadImg=(n,src)=>{const m=new Image();m.src=src;return m.decode().then(()=>createImageBitmap(m)).then(b=>IM[n]=b)};

// ---------- letters
const SX=.82,INK='#1d1d21',LS={sans:-.004,ital:-.020,serif:-.024};
const fontOf=(f,s)=>f=='sans'?`700 ${s}px "Segoe UI"`:f=='ital'?`italic 500 ${s}px SitkaV`:`600 ${s}px SitkaV`;
const mc=mk(8,8).getContext('2d'),wc={};
function width(s,f,size=1){const k=f+s;if(!(k in wc)){mc.font=fontOf(f,200);mc.letterSpacing=(LS[f]||0)*200+'px';wc[k]=mc.measureText(s).width*(f=='sans'?SX:1)/200}return wc[k]*size}
function put(c,s,f,size,x,y){c.font=fontOf(f,size);c.letterSpacing=(LS[f]||0)*size+'px';c.save();c.translate(x,y);if(f=='sans')c.scale(SX,1);c.fillText(s,0,0);c.restore()}
// a line of words, each arriving at its second. w=[[text,second,font,times larger]]; al: l c r; dark: ink on paper
const lay=w=>{let u=0;const ws=w.map(q=>{const f=q[2]||'sans',k=q[3]||1,v={s:q[0],t:q[1],f,k,x:u};u+=width(q[0],f,k)+.29*(f=='sans'?1:.9)*Math.max(1,k*.62);v.r=u;return v});return[ws,u-.29]};
// the words on the speaker: one line in the middle, as large as it can be, above the place where the phone's own text lies. dyn: stays centred while it grows
const CX=520,CY=1500;
function cap(t,w,o={}){const a=1-(o.end?sst(o.end-.09,o.end,t):0);if(a<=0||t<w[0][1]-.04)return;const [ws,L]=lay(w),s=Math.min(o.max||140,(o.wide||856)/L),y=o.y||CY;let x=(o.x||CX)-L*s/2;
 if(o.dyn){let v=0;ws.forEach((q,i)=>{const e=i?out((t-q.t+.05)/.24,3):1;v=mix(v,q.r-.29,e)});x=(o.x||CX)-v*s/2}
 const on=out((t-w[0][1]+.04)/.2,2);F.save();F.globalAlpha=a*on*(o.dark??.42);F.translate(o.x||CX,y-s*.42);F.scale(1,.30);const g=F.createRadialGradient(0,0,0,0,0,600);g.addColorStop(0,'rgba(5,5,8,1)');g.addColorStop(.45,'rgba(5,5,8,.72)');g.addColorStop(1,'rgba(5,5,8,0)');F.fillStyle=g;F.beginPath();F.arc(0,0,600,0,7);F.fill();F.restore();
 F.save();F.globalAlpha=a;line(F,t,w,x,y,s,o);F.restore()}
function line(c,t,w,x,y,size,o={}){const [ws,L1]=lay(w),L=L1*size;
 let x0=x;if(o.al=='c')x0-=L/2;if(o.al=='r')x0-=L;const base=c.globalAlpha;
 for(const v of ws){const p=(t-v.t+.035)/(o.slow||.15);if(p<=0)continue;const big=v.k>1.25,e=out(p*(big?.62:1),big?4:3);c.save();c.globalAlpha=base*out(p*1.4,2)*(o.a??1);const s=size*v.k,px=x0+v.x*size,ww=width(v.s,v.f,s);
  c.translate(px+ww/2,y-s*.3+(1-e)*s*(big?.06:.18));const z=big?mix(o.from||1.20,1,e):1;c.scale(z,z);c.translate(-ww/2,s*.3);
  if(o.dark)c.fillStyle=INK;else{c.shadowColor='rgba(0,0,0,.62)';c.shadowBlur=26;c.shadowOffsetY=3;c.fillStyle='#fdfdfb'}
  put(c,v.s,v.f,s,0,0);c.restore()}
 return L}
function ramp(c,x0,y0,x1,y1,cols){const g=c.createLinearGradient(x0,y0,x1,y1);cols.forEach((q,i)=>g.addColorStop(i/(cols.length-1),q));return g}
const LOOK={blue:{f:['#2a319c','#2954ae','#2c7ebe'],s:'#16205f',hi:.55,lo:.30},red:{f:['#d01e2a','#b5101f','#8d0a18'],s:'#4d040c',hi:.75,lo:.42,v:1},white:{f:['#ffffff','#dfe0e3','#b9bbc1'],s:'#6b6e76',hi:.9,lo:.25,v:1},ivory:{f:['#ffffff','#f3f2ee','#dcdad4'],s:'#8d8b86',hi:.6,lo:.18,v:1}};
let NOISE;
// a large word as a thing cut from thick card: side, face, lit upper edge, wear. Made once
const SW={};
function solid(s,f,w,look,depth=7,o={}){const key=[s,f,w,look,depth].join();if(SW[key])return SW[key];const L=LOOK[look],size=w/width(s,f,1),pad=Math.ceil(depth+size*.16),asc=size*1.02,des=size*.34;const cw=w+pad*2,ch=asc+des+pad*2,c=mk(cw,ch),x=c.getContext('2d'),bx=pad,by=pad+asc;
 const layer=fn=>{const d=mk(cw,ch),y=d.getContext('2d');fn(y);return d};const face=(y,col,dx=0,dy=0)=>{y.fillStyle=col;put(y,s,f,size,bx+dx,by+dy)};
 for(let i=depth;i>0;i-=.75)face(x,L.s,i*.62,i*.86);
 const g=L.v?ramp(x,0,by-size*.74,0,by+size*.05,L.f):null;const fc=layer(y=>{face(y,L.v?ramp(y,0,by-size*.74,0,by+size*.08,L.f):'#000');if(!L.v){y.globalCompositeOperation='source-in';y.fillStyle=ramp(y,bx,0,bx+w,0,o.cols||L.f);y.fillRect(0,0,cw,ch);y.globalCompositeOperation='source-atop';y.fillStyle=ramp(y,0,by-size*.8,0,by+size*.1,['rgba(255,255,255,.10)','rgba(255,255,255,0)','rgba(0,0,20,.14)']);y.fillRect(0,0,cw,ch)}
  y.globalCompositeOperation='source-atop';y.globalAlpha=.045;y.fillStyle=y.createPattern(NOISE,'repeat');y.fillRect(0,0,cw,ch)});x.drawImage(fc,0,0);
 const e=Math.max(1.4,size*.0085);const hi=layer(y=>{face(y,'#fff');y.globalCompositeOperation='destination-out';y.filter=`blur(${e*.35}px)`;face(y,'#000',e*.8,e)});x.globalAlpha=L.hi;x.drawImage(hi,0,0);
 const lo=layer(y=>{face(y,'#000');y.globalCompositeOperation='destination-out';y.filter=`blur(${e*1.3}px)`;face(y,'#000',-e*1.4,-e*1.8)});x.globalAlpha=L.lo;x.drawImage(lo,0,0);x.globalAlpha=1;
 return SW[key]={c,pad,bx,by,w,size,sh:shadowOf(c,size*.05)}}
// a soft dark shape of a picture, small, for the shadow it throws
function shadowOf(m,blur=14,k=.25){const p=60,d=mk(m.width*k+p*2,m.height*k+p*2),y=d.getContext('2d');y.filter=`brightness(0) blur(${blur*k}px)`;y.drawImage(m,p,p,m.width*k,m.height*k);return{c:d,k,p}}
function shade(c,sh,x,y,w,h,a){const kx=w/((sh.c.width-2*sh.p)),ky=h/((sh.c.height-2*sh.p)),g=c.globalAlpha;c.globalAlpha=g*a;c.drawImage(sh.c,x-sh.p*kx,y-sh.p*ky,sh.c.width*kx,sh.c.height*ky);c.globalAlpha=g}
// a large word that lands: comes a little too large, settles. x = left edge, y = baseline
function land(c,t,t0,sw,x,y,o={}){const p=(t-t0+.05)/(o.d||.34);if(p<=0)return 0;const e=out(p,4),z=mix(o.from||1.22,1,e);c.save();const ax=x+sw.w*(o.ax??.5),ay=y-sw.size*.3+(o.y||0);c.translate(ax,ay);if(o.rot)c.rotate(o.rot);c.scale(z,z);c.translate(-ax,-ay+(o.y||0));const ga=c.globalAlpha*out(p*2.6,2)*(o.a??1);c.globalAlpha=ga;
 const X=x-sw.bx,Y=y-sw.by,q=1+(1-e)*4;shade(c,sw.sh,X+(o.sx??9)*q,Y+(o.sy??14)*q,sw.c.width,sw.c.height,(o.sh??.34)*mix(.4,1,e));c.globalAlpha=ga;c.drawImage(sw.c,X,Y);c.restore();return e}

function rr(c,x,y,w,h,r){c.beginPath();c.roundRect(x,y,w,h,r)}
const T=(c,z,cx,cy,x=0,y=0)=>c.setTransform(z,0,0,z,cx*(1-z)+x,cy*(1-z)+y);
const reset=c=>c.setTransform(1,0,0,1,0,0);

// ---------- the graphics card
const scr=mk(W,H);scr.style.cssText=`position:absolute;left:0;top:0;width:${W}px;height:${H}px`;document.body.appendChild(scr);
const gl=scr.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true});gl.getExtension('EXT_color_buffer_float');gl.getExtension('OES_texture_float_linear');gl.getExtension('EXT_float_blend');
const VS='#version 300 es\nin vec2 a;out vec2 v;void main(){v=a*.5+.5;gl_Position=vec4(a,0,1);}';
function prog(fs){const p=gl.createProgram();for(const [ty,s] of [[gl.VERTEX_SHADER,VS],[gl.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;in vec2 v;out vec4 O;\nconst vec2 SZ=vec2(1080.,1920.);\n'+fs]]){const o=gl.createShader(ty);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));gl.attachShader(p,o)}gl.bindAttribLocation(p,0,'a');gl.linkProgram(p);return p}
const NS=`float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
`;
const pAdd=prog('uniform sampler2D T;uniform float w;void main(){O=texture(T,vec2(v.x,1.-v.y))*w;}');
const pCopy=prog('uniform sampler2D T;void main(){O=texelFetch(T,ivec2(gl_FragCoord.xy),0);}');
const pMix=prog(NS+`uniform sampler2D tR,tB,tP,tF;uniform vec3 uHc;uniform float uDefB,uSplit,uSpV,uDef,uDimR,uDimP,uSatP,uSat,uWarm,uCon,uVig,uHalo,uShade,uHand,uSharp,uBlack,uGlow,uKeyY;uniform vec3 uCam;
mat2 Rt(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
vec4 sm(sampler2D t,vec2 u,float r){if(r<.6)return texture(t,u);vec4 c=vec4(0);float l=max(0.,log2(r*.42));for(int i=0;i<28;i++){float k=float(i)+.5,q=sqrt(k/28.)*r,a=k*2.39996;c+=textureLod(t,u+vec2(cos(a),sin(a))*q/SZ,l);}return c/28.;}
vec4 wide(sampler2D t,vec2 u,float r){vec4 c=vec4(0);for(int i=0;i<20;i++){float k=float(i)+.5,q=sqrt(k/20.)*r,a=k*2.39996+.4;c+=textureLod(t,u+vec2(cos(a),sin(a))*q/SZ,log2(r*.34));}return c/20.;}
float tex(vec2 p){float s=(vn(p*.011)-.5)*.020+(vn(p*.045)-.5)*.011+(vn(p*.33)-.5)*.014+(vn(p*.9)-.5)*.022;
 for(int i=0;i<4;i++){vec2 q=Rt(float(i)*.83+.35)*p;float f=vn(vec2(q.x*.030,q.y*.55)+float(i)*31.);s-=.022*smoothstep(.86,.97,f)*vn(q*.05+9.);s+=.013*smoothstep(.88,.98,vn(vec2(q.x*.045,q.y*.7)+70.+float(i)*17.));}return s;}
vec3 grade(vec3 c,float dim,float sat){c=max(c-.012,0.)*1.055;vec3 s=c*c*(3.-2.*c);c=mix(c,s,uCon);float l=dot(c,vec3(.3,.58,.12));c=mix(vec3(l),c,sat);c*=mix(vec3(1),vec3(1.045,1.,.93),uWarm);return max(c,0.)*dim;}
void main(){vec2 u=v,px=vec2(v.x,1.-v.y)*SZ;vec2 e=1./SZ;
 vec2 hq=(px-uHc.xy)/uHc.z;vec4 b=sm(tB,u,uDef+uDefB),p=sm(tP,u,uDef),f=sm(tF,u,uDef);
 vec2 c=(px-vec2(540.,900.))/1150.;float r=length(c*vec2(1.25,.95));
 float lo=uSplit-uSpV-.5,hi=uSplit+uSpV+.5,pf=1.-smoothstep(lo,hi,px.y);bool pap=pf>.5;vec3 bg=vec3(0),bp=vec3(0);
 if(pf>0.){bg=mix(vec3(.880,.880,.884),vec3(.700,.700,.710),smoothstep(.12,1.02,r));bg*=1.+.05*(.5-v.x)+.03*(v.y-.5);bp=bg;}
 if(pf<1.){vec4 q=sm(tR,u,uDef);if(uSharp>0.&&uDef<1.){vec3 n=(texture(tR,u+vec2(e.x*1.5,0)).rgb+texture(tR,u-vec2(e.x*1.5,0)).rgb+texture(tR,u+vec2(0,e.y*1.5)).rgb+texture(tR,u-vec2(0,e.y*1.5)).rgb)*.25;q.rgb+=clamp((q.rgb-n)*uSharp,-.06,.06);}bg=grade(q.rgb,uDimR,uSat);bg*=1.-uVig*smoothstep(.42,1.05,r);bg=mix(bg,bp,pf);}
 float sh=0.;if(uShade>0.){sh=textureLod(tP,u+vec2(-16.,20.)/SZ,4.5).a*.6+textureLod(tP,u+vec2(-34.,40.)/SZ,5.6).a*.4;}
 if(pap)bg*=1.-.28*sh*uShade;
 vec3 col=bg*(1.-b.a)+b.rgb*(1.-.42*sh*uShade);
 if(p.a>.002){float a=uSatP>.5?p.a:p.a;vec3 pc=p.rgb/p.a;if(uSharp>0.&&uDef<1.&&p.a>.98){vec3 n=(texture(tP,u+vec2(e.x*1.5,0)).rgb+texture(tP,u-vec2(e.x*1.5,0)).rgb+texture(tP,u+vec2(0,e.y*1.5)).rgb+texture(tP,u-vec2(0,e.y*1.5)).rgb)*.25;pc+=clamp((pc-n)*uSharp,-.06,.06);}
  float neu=0.;if(px.y<uKeyY+60.){vec4 q=textureLod(tP,u,2.6);neu=smoothstep(.145,.075,q.r/max(q.a,.02)-q.b/max(q.a,.02))*smoothstep(.42,.64,dot(pc,vec3(.33)))*smoothstep(uKeyY+60.,uKeyY-60.,px.y);}
  vec3 g=grade(pc,uDimP,uSatP)*mix(1.,uDimR,neu*.75);if(!pap)g*=1.-uVig*smoothstep(.42,1.05,r);float ed=smoothstep(.0,.9,a);a=smoothstep(.06,.98,a);if(px.y<uKeyY+60.){vec4 q=textureLod(tP,u,2.6);vec3 qc=q.rgb/max(q.a,.02);a*=1.-smoothstep(.125,.07,qc.r-qc.b)*smoothstep(.67,.78,dot(pc,vec3(.33)))*smoothstep(uKeyY+60.,uKeyY-60.,px.y);}g*=mix(.80,1.,ed);col=mix(col,g,a);}
 vec3 ff=f.rgb;
 if(uHand>0.){float lx=smoothstep(640.,560.,hq.x)*smoothstep(1415.,1450.,hq.y);float hs=dot(textureLod(tP,u+vec2(-14.,22.)/SZ,4.4).rgb,vec3(.33));ff*=1.-.55*smoothstep(.10,.5,hs)*lx;}
 col=col*(1.-f.a)+ff;
 if(uHand>0.&&p.a>.5){vec3 pc=p.rgb/p.a;float l=dot(pc,vec3(.33)),k=smoothstep(.13,.24,l)*smoothstep(.02,.07,pc.r-pc.b)*smoothstep(640.,600.,hq.x)*smoothstep(1415.,1430.,hq.y)*(1.-smoothstep(1640.,1700.,hq.y));col=mix(col,grade(pc,uDimP,uSatP)*(1.-uVig*smoothstep(.42,1.05,r)),k);}
 if(uHalo>0.){vec3 g=wide(tF,u,46.).rgb*.7+wide(tB,u,110.).rgb*.5;col+=g*uHalo;}
 col+=uGlow*vec3(1.,.78,.52)*exp(-pow((px.y-90.)/260.,2.))*.5;
 if(pf>0.){float tx=tex((px-uCam.xy)/uCam.z+300.);col*=1.+pf*tx*(1.-.6*f.a)*(1.-.5*b.a);}
 if(pf>0.&&uSplit<1919.){float d=max(0.,uSplit-px.y);col*=1.-pf*(.34*exp(-d/26.)+.12*exp(-d/90.))/(1.+uSpV*.03);}
 col*=uBlack;O=vec4(col,1);}`);
const pEnd=prog(NS+`uniform sampler2D tA,tC;uniform float uMix,uShift,uVel,uT,uFlash,uWhite,uTwo;
vec3 at(float y,float x){x=clamp(v.x+x/1080.,.001,.999);y+=uShift*1920.;if(y>=1920.)return texture(tC,vec2(x,1.-(y-1920.)/1920.)).rgb;return texture(tA,vec2(x,1.-y/1920.)).rgb;}
void main(){vec2 px=vec2(v.x,1.-v.y)*SZ;vec3 col;
 if(uTwo>1.5){col=vec3(0);float ws=0.;for(int i=0;i<240;i++){float k=(float(i)+h1(px+3.7))/240.-.5,w=.5+.5*cos(6.28318*k);col+=w*at(clamp(px.y+k*uVel*1.5,0.,1919.9),(h1(vec2(float(i)*1.37+px.x*.731,px.y*.913+float(i)*.71))-.5)*uVel*.085);ws+=w;}col/=ws;}
 else{col=texture(tA,v).rgb;if(uTwo>.5)col=mix(col,texture(tC,v).rgb,uMix);}
 float l=dot(col,vec3(.3,.55,.15));col=mix(col,vec3(l),uFlash*.45);col=col*(1.+1.7*uFlash)+uFlash*.16;col=mix(col,vec3(.885,.885,.89),uWhite);
 float gr=h1(px+floor(uT*30.+.5)*vec2(17.3,9.1))-.5,g2=h1(px*.5+floor(uT*30.+.5)*vec2(7.3,19.1))-.5;l=clamp(dot(col,vec3(.33)),0.,1.);col+=(gr*.020+g2*.012)*(.35+.9*sqrt(l)*(1.-.55*l));
 col+=(h1(px*1.7+3.)-.5)/255.;O=vec4(col,1);}`);
const vb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
const mkT=(lv,ifmt)=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,lv,ifmt,W,H);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,lv>1?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return t};
const fbo=(lv,fmt=gl.RGBA16F)=>{const t=mkT(lv,fmt),f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);return{t,f}};
const up=mkT(1,gl.RGBA8),sum=[0,1,2,3].map(()=>fbo(1,gl.RGBA32F)),acc=[0,1,2,3].map(()=>fbo(8)),done=[fbo(1),fbo(1)];
gl.viewport(0,0,W,H);
const UL=new Map(),U=(p,n)=>{const k=n+'|'+(p.id??=Math.random());if(!UL.has(k))UL.set(k,gl.getUniformLocation(p,n));return UL.get(k)};
let PIC=null,PER=null;
// The open shutter. How far does anything travel while it is open? A trial run without paint notes where every picture and word would stand;
// so many moments are then gathered that two neighbours never lie further apart than a few points: a soft blur, no comb.
const SHUT=.036;let REC=null;
for(const c of ALL)for(const k of ['drawImage','fillText','fillRect']){const real=c[k].bind(c);c[k]=(...a)=>{if(!REC)return real(...a);if(c.globalAlpha<.02)return;let x,y,w,h;if(k=='fillRect')[x,y,w,h]=a;else if(k=='fillText'){x=a[1];y=a[2]-90;w=320;h=100}else if(a.length>5)[x,y,w,h]=a.slice(5);else{x=a[1];y=a[2];w=a[3]??a[0].width;h=a[4]??a[0].height}
 const q=c.getTransform(),p=[];for(const [i,j] of [[x,y],[x+w,y],[x,y+h],[x+w,y+h]])p.push(q.a*i+q.c*j+q.e,q.b*i+q.d*j+q.f);const X=[p[0],p[2],p[4],p[6]],Y=[p[1],p[3],p[5],p[7]];const off=Math.max(...X)<0||Math.min(...X)>W||Math.max(...Y)<0||Math.min(...Y)>H;REC.push({off,p:p.map((v,i)=>i%2?cl(v,-500,2400):cl(v,-400,1480))})}}
const wipe=()=>{for(const c of ALL){reset(c);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.filter='none';c.shadowColor='transparent';if(!REC)c.clearRect(0,0,W,H)}};
function travel(shot,t){const r=[-.5,0,.5].map(k=>{REC=[];wipe();shot.draw(t+k*SHUT);return REC});REC=null;let s=0;for(let i=0;i<2;i++){const a=r[i],b=r[i+1],n=Math.min(a.length,b.length);let m=0;for(let j=0;j<n;j++){if(a[j].off&&b[j].off)continue;for(let k=0;k<8;k+=2)m=Math.max(m,Math.hypot(a[j].p[k]-b[j].p[k],a[j].p[k+1]-b[j].p[k+1]))}s+=m}return s}
function compose(shot,t,dst){const far=travel(shot,t),n=Math.max(shot.sub?Math.round(shot.sub(t)):1,far<1.5?1:Math.min(170,Math.max(3,Math.ceil(far/2.6)))),o=shot.post?shot.post(t):{};
 const ws=[];let wt=0;for(let i=0;i<n;i++){const x=(i+.5)/n-.5;ws.push([x*SHUT,.5+.5*Math.cos(2*Math.PI*x)]);wt+=ws[i][1]}gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
 for(const a of sum){gl.bindFramebuffer(gl.FRAMEBUFFER,a.f);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT)}
 gl.useProgram(pAdd);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.activeTexture(gl.TEXTURE0);
 for(let i=0;i<n;i++){const tt=t+ws[i][0];wipe();shot.draw(tt);gl.uniform1f(U(pAdd,'w'),ws[i][1]/wt);
  [cR,cB,cP,cF].forEach((cv,j)=>{if(shot.use&&!shot.use.includes('RBPF'[j]))return;gl.bindTexture(gl.TEXTURE_2D,up);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,cv);gl.bindFramebuffer(gl.FRAMEBUFFER,sum[j].f);gl.drawArrays(gl.TRIANGLES,0,3)})}
 gl.disable(gl.BLEND);gl.useProgram(pCopy);sum.forEach((a,j)=>{gl.bindTexture(gl.TEXTURE_2D,a.t);gl.bindFramebuffer(gl.FRAMEBUFFER,acc[j].f);gl.drawArrays(gl.TRIANGLES,0,3)});gl.bindFramebuffer(gl.FRAMEBUFFER,dst.f);gl.useProgram(pMix);
 acc.forEach((a,j)=>{gl.activeTexture(gl.TEXTURE0+j);gl.bindTexture(gl.TEXTURE_2D,a.t);gl.generateMipmap(gl.TEXTURE_2D);gl.uniform1i(U(pMix,['tR','tB','tP','tF'][j]),j)});
 const D={uSplit:shot.paper?1e5:-1e5,uSpV:0,uDefB:0,uDef:0,uDimR:1,uDimP:1,uSatP:1.05,uSat:1.05,uWarm:.25,uCon:.42,uVig:.30,uHalo:shot.paper?0:.05,uShade:0,uHand:0,uSharp:.55,uBlack:1,uGlow:0,uKeyY:-999};
 for(const k in D)gl.uniform1f(U(pMix,k),o[k]??D[k]);const cv=o.cam||[0,0,1];gl.uniform3f(U(pMix,'uCam'),...cv);gl.uniform3f(U(pMix,'uHc'),...(o.hand||[0,0,1]));gl.drawArrays(gl.TRIANGLES,0,3)}
function finish(t,o){gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.useProgram(pEnd);done.forEach((a,j)=>{gl.activeTexture(gl.TEXTURE0+j);gl.bindTexture(gl.TEXTURE_2D,a.t);gl.uniform1i(U(pEnd,['tA','tC'][j]),j)});
 for(const k of ['uMix','uShift','uVel','uFlash','uWhite','uTwo'])gl.uniform1f(U(pEnd,k),o[k]||0);gl.uniform1f(U(pEnd,'uT'),t);gl.drawArrays(gl.TRIANGLES,0,3);gl.activeTexture(gl.TEXTURE0);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4))}
