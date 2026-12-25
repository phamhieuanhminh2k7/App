// The stage: three flat canvases (behind the person, the person's place, before the person) that are gathered
// over the open shutter on the graphics card and graded there.
const W=1920,H=1080,K=1.2308,END=48.84;
const X=x=>(x-2)*K,Y=y=>(y-20)*K;               // measured in the enlarged reference picture
const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x,mix=(a,b,u)=>a+(b-a)*u,sst=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const out=(u,p=4)=>1-Math.pow(1-cl(u),p),expo=u=>u<=0?0:u>=1?1:1-Math.pow(2,-10*u);
const spring=(u,f=2.2,d=5)=>u<=0?0:1-Math.exp(-d*u)*Math.cos(f*Math.PI*u);
const rnd=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const cB=mk(W,H),cP=mk(W,H),cF=mk(W,H),B=cB.getContext('2d'),P=cP.getContext('2d'),F=cF.getContext('2d');
for(const c of [B,P,F])c.imageSmoothingQuality='high';
const IM={};
const loadImg=(n,src)=>{const m=new Image();m.src=src;return m.decode().then(()=>createImageBitmap(m)).then(b=>IM[n]=b)};

// ---------- letters
const SX=.80,INK='#1d1d21',LS={sans:0,ital:-.018,serif:-.022,num:-.03,thin:-.025};
const fontOf=(f,s)=>f=='sans'?`700 ${s}px "Segoe UI"`:f=='ital'?`italic 400 ${s}px SitkaV`:f=='num'?`400 ${s}px "Times New Roman"`:f=='thin'?`400 ${s}px SitkaV`:f=='cam'?`400 ${s}px Cambria`:`600 ${s}px SitkaV`;
const mc=mk(8,8).getContext('2d'),wc={};
function width(s,f,size){const k=f+s;if(!(k in wc)){mc.font=fontOf(f,200);mc.letterSpacing=(LS[f]||0)*200+'px';wc[k]=mc.measureText(s).width*(f=='sans'?SX:f=='num'?1:1)/200}return wc[k]*size}
const fit=(s,f,w)=>w/width(s,f,1);
function put(c,s,f,size,x,y){c.font=fontOf(f,size);c.letterSpacing=(LS[f]||0)*size+'px';c.save();c.translate(x,y);if(f=='sans')c.scale(SX,1);c.fillText(s,0,0);if(f=='num'){c.strokeStyle=c.fillStyle;c.lineJoin='round';c.lineWidth=size*.022;c.strokeText(s,0,0)}c.restore()}
function blue(c,x0,x1,a=0,b=1){const g=c.createLinearGradient(x0,0,x1,0);const C=[[0,[38,45,152]],[.5,[41,84,174]],[1,[44,126,190]]];const at=u=>{u=cl(u);const i=u<.5?0:1,v=(u-C[i][0])*2;return'rgb('+C[i][1].map((q,j)=>Math.round(mix(q,C[i+1][1][j],v))).join()+')'};
 for(let i=0;i<=4;i++)g.addColorStop(i/4,at(mix(a,b,i/4)));return g}
// a line of words, each arriving at its second. w=[[text,second,font]], total = width of the whole line in reference pixels
function line(c,t,w,x,y,total,o={}){
 const it=s=>o.ital||1.06;let u=0;const sp=.235;const ws=w.map(q=>{const f=q[2]||'sans',k=f=='ital'?it():1;const v={s:q[0],t:q[1],f,k,x:u};u+=width(q[0],f,k)+sp;return v});u-=sp;
 const size=o.size||total*K/u,L=u*size;let x0=X(x);if(o.al=='c')x0-=L/2;if(o.al=='r')x0-=L;const y0=Y(y);
 for(const v of ws){const p=(t-v.t+.035)/.13;if(p<=0)continue;const a=out(p,2);c.save();c.globalAlpha*=a*(o.a??1);
  if(o.dark!==true){c.shadowColor='rgba(0,0,0,.55)';c.shadowBlur=20;c.shadowOffsetY=2;c.fillStyle='#fdfdfe'}else c.fillStyle=INK;
  put(c,v.s,v.f,size*v.k,x0+v.x*size,y0+(1-out(p,3))*size*.16);c.restore()}
 return size}
// a large word that lands: comes a little too large, settles
function hero(c,t,t0,s,f,x,y,w,o={}){const p=(t-t0+.05)/(o.d||.34);if(p<=0)return;const e=out(p,4),size=fit(s,f,w*K),ww=w*K,x0=X(x),y0=Y(y);
 c.save();c.globalAlpha*=out(p*2.6,2)*(o.a??1);const z=mix(o.from||1.22,1,e)*(1-.012*Math.max(0,t-t0));const ax=x0+ww*(o.ax??.5),ay=y0-size*.3;c.translate(ax,ay+(1-e)*(o.dy||0));c.scale(z,z);c.translate(-ax,-ay);
 c.fillStyle=o.fill||blue(c,0,ww/(f=='sans'?SX:1),o.g0??0,o.g1??1);if(o.sh){c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=26}put(c,s,f,size,x0,y0);c.restore();return size}

// ---------- shapes
function rr(c,x,y,w,h,r){c.beginPath();c.roundRect(x,y,w,h,r)}
// closed soft outline through points of the enlarged reference picture
function blob(c,pts,m={}){const q=pts.map(p=>[X(p[0])*(m.s||1)+(m.x||0),Y(p[1]>=905?1250:p[1])*(m.s||1)+(m.y||0)]),n=q.length,k=.5/3*1.05;c.beginPath();c.moveTo(q[0][0],q[0][1]);
 for(let i=0;i<n;i++){const a=q[(i+n-1)%n],b=q[i],d=q[(i+1)%n],e=q[(i+2)%n];c.bezierCurveTo(b[0]+(d[0]-a[0])*k,b[1]+(d[1]-a[1])*k,d[0]-(e[0]-b[0])*k,d[1]-(e[1]-b[1])*k,d[0],d[1])}c.closePath();c.fill()}
// the camera of a paper scene: zoom z about (cx,cy), a layer nearer than the sheet (d>1) moves more
function cam(c,v,d=1){const z=1+(v.z-1)*d;c.setTransform(z,0,0,z,(v.cx||960)*(1-z)+(v.x||0)*d,(v.cy||540)*(1-z)+(v.y||0)*d)}
const reset=c=>c.setTransform(1,0,0,1,0,0);

// ---------- the graphics card: gather and grade
const scr=mk(W,H);scr.style.cssText='position:absolute;left:0;top:0;width:1920px;height:1080px';document.body.appendChild(scr);
const gl=scr.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true});gl.getExtension('EXT_color_buffer_float');gl.getExtension('OES_texture_float_linear');gl.getExtension('EXT_float_blend');
const VS='#version 300 es\nin vec2 a;out vec2 v;void main(){v=a*.5+.5;gl_Position=vec4(a,0,1);}';
function prog(fs){const p=gl.createProgram();for(const [ty,s] of [[gl.VERTEX_SHADER,VS],[gl.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;in vec2 v;out vec4 O;\n'+fs]]){const o=gl.createShader(ty);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));gl.attachShader(p,o)}gl.bindAttribLocation(p,0,'a');gl.linkProgram(p);return p}
const pAdd=prog('uniform sampler2D T;uniform float w;void main(){O=texture(T,vec2(v.x,1.-v.y))*w;}');
const pEnd=prog(`uniform sampler2D tB,tP,tF;uniform float uPaper,uDef,uFlash,uT,uDim,uVig,uHalo;uniform vec3 uKey;uniform vec3 uCam;
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
mat2 R(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
vec4 sm(sampler2D t,vec2 u,float r){if(r<.6)return texture(t,u);vec4 c=vec4(0);float l=max(0.,log2(r*.42));for(int i=0;i<28;i++){float k=float(i)+.5,q=sqrt(k/28.)*r,a=k*2.39996;c+=textureLod(t,u+vec2(cos(a),sin(a))*q/vec2(1920.,1080.),l);}return c/28.;}
vec4 wide(sampler2D t,vec2 u,float r){vec4 c=vec4(0);for(int i=0;i<24;i++){float k=float(i)+.5,q=sqrt(k/24.)*r,a=k*2.39996+.4;c+=textureLod(t,u+vec2(cos(a),sin(a))*q/vec2(1920.,1080.),log2(r*.32));}return c/24.;}
float tex(vec2 p){ // the sheet: cloudy pulp, short fibres, fine tooth
 float s=(vn(p*.011)-.5)*.018+(vn(p*.045)-.5)*.010+(vn(p*.33)-.5)*.014+(vn(p*.9)-.5)*.022;
 for(int i=0;i<4;i++){vec2 q=R(float(i)*.83+.35)*p;float f=vn(vec2(q.x*.030,q.y*.55)+float(i)*31.);s+=(ss(f)-.5)*.0;s-=.020*smoothstep(.86,.97,f)*vn(q*.05+9.);s+=.012*smoothstep(.88,.98,vn(vec2(q.x*.045,q.y*.7)+70.+float(i)*17.));}
 return s;}
void main(){vec2 u=v,px=vec2(v.x,1.-v.y)*vec2(1920.,1080.);
 vec4 b=sm(tB,u,uDef),p=sm(tP,u,uDef),f=sm(tF,u,uDef);
 vec2 c=(px-vec2(960.,520.))/1100.;float r=length(c*vec2(1.,1.12));
 vec3 bg=vec3(0);float tx=0.;
 if(uPaper>.5){bg=mix(vec3(.868,.868,.873),vec3(.722,.722,.730),smoothstep(.10,1.15,r));bg*=1.+.02*(.5-v.x)+.015*(v.y-.5);tx=tex((px-uCam.xy)/uCam.z+300.);}
 vec3 col=bg*(1.-b.a)+b.rgb;
 float gr=h1(px+floor(uT*25.+.5)*vec2(17.3,9.1))-.5;
 vec3 ff=f.rgb;
 if(uPaper>.5){col*=1.+tx;ff*=1.+tx*.8;col+=gr*.012*(1.-uDef*.01);}
 else{
  vec3 g=wide(tB,u,90.).rgb*.7+wide(tB,u,260.).rgb*.5;vec3 g2=wide(tF,u,70.).rgb;
  float vg=1.-uVig*smoothstep(.45,1.15,r);col*=vg;
  col+=g*uHalo;float l=dot(col,vec3(.3,.55,.15));
  col=mix(col,vec3(l)*1.0,uFlash*.7);col=col*(1.+1.9*uFlash)+(g*1.5)*uFlash;ff=ff*(1.+1.6*uFlash)+g2*.5*uFlash*(1.-f.a);
  col*=uDim;col+=gr*.016*(.25+sqrt(max(l,0.)));}
 col=mix(col,uKey,p.a);
 col=col*(1.-f.a)+ff;
 col+=(h1(px*1.7+3.)-.5)/255.*(1.-p.a);
 O=vec4(col,1);}`.replace('s+=(ss(f)-.5)*.0;',''));
const vb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
const mkT=(lv,ifmt)=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,lv,ifmt,W,H);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,lv>1?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return t};
const up=mkT(1,gl.RGBA8),acc=[0,1,2].map(()=>{const t=mkT(8,gl.RGBA16F),f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);return{t,f}});
gl.viewport(0,0,W,H);
const U=(p,n)=>gl.getUniformLocation(p,n);
function render(t,shot){
 const n=shot.sub(t),o=shot.post(t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
 for(const a of acc){gl.bindFramebuffer(gl.FRAMEBUFFER,a.f);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT)}
 gl.useProgram(pAdd);gl.uniform1f(U(pAdd,'w'),1/n);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.activeTexture(gl.TEXTURE0);
 for(let i=0;i<n;i++){const tt=Math.max(shot.a,t+(n>1?(i/(n-1)-.5)*.034:0));
  for(const c of [B,P,F]){reset(c);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.filter='none';c.shadowColor='transparent';c.clearRect(0,0,W,H)}
  P.fillStyle='#fff';shot.draw(tt);
  [cB,cP,cF].forEach((cv,j)=>{gl.bindTexture(gl.TEXTURE_2D,up);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,cv);gl.bindFramebuffer(gl.FRAMEBUFFER,acc[j].f);gl.drawArrays(gl.TRIANGLES,0,3)})}
 gl.disable(gl.BLEND);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.useProgram(pEnd);
 acc.forEach((a,j)=>{gl.activeTexture(gl.TEXTURE0+j);gl.bindTexture(gl.TEXTURE_2D,a.t);gl.generateMipmap(gl.TEXTURE_2D);gl.uniform1i(U(pEnd,['tB','tP','tF'][j]),j)});
 const f=(k,v)=>gl.uniform1f(U(pEnd,k),v);f('uPaper',shot.paper?1:0);f('uDef',o.def||0);f('uFlash',o.flash||0);f('uT',t);f('uDim',o.dim??1);f('uVig',o.vig??.35);f('uHalo',o.halo??.05);
 const key=document.body.dataset.who=='black'?[0,0,0]:[0,177/255,64/255];gl.uniform3f(U(pEnd,'uKey'),...key);const cv=o.cam||{z:1};gl.uniform3f(U(pEnd,'uCam'),(cv.cx||960)*(1-cv.z)+(cv.x||0),(cv.cy||540)*(1-cv.z)+(cv.y||0),cv.z);
 gl.drawArrays(gl.TRIANGLES,0,3);gl.activeTexture(gl.TEXTURE0);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4))}
