// A small path tracer on signed distance fields (WebGL2). One scene per file in rt/scenes; draws only for `draw`.
const HEAD=`#version 300 es
precision highp float;precision highp int;
uniform vec2 uRes;uniform float uT;uniform int uSeed;uniform vec4 uQ;
out vec4 O;
#define PI 3.14159265
uvec4 S;
uvec4 pcg(uvec4 v){v=v*1664525u+1013904223u;v.x+=v.y*v.w;v.y+=v.z*v.x;v.z+=v.x*v.y;v.w+=v.y*v.z;v^=v>>16u;v.x+=v.y*v.w;v.y+=v.z*v.x;v.z+=v.x*v.y;v.w+=v.y*v.z;return v;}
vec4 R4(){S=pcg(S);S.x+=1u;return vec4(S)/4294967296.;}
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 h23(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yxz+33.33);return fract((q.xxy+q.yzz)*q.zyx);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec2 e=vec2(0,1);
#define H3(o) h21((i+o).xy+(i+o).z*vec2(37.1,17.7))
return mix(mix(mix(H3(e.xxx),H3(e.yxx),f.x),mix(H3(e.xyx),H3(e.yyx),f.x),f.y),mix(mix(H3(e.xxy),H3(e.yxy),f.x),mix(H3(e.xyy),H3(e.yyy),f.x),f.y),f.z);}
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float smax(float a,float b,float k){return -smin(-a,-b,k);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float ell(vec3 p,vec3 r){float k0=length(p/r),k1=length(p/(r*r));return k0*(k0-1.)/max(k1,1e-5);}
float box(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
float box2(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
float cap(vec3 p,vec3 a,vec3 b,float r){vec3 q=p-a,c=b-a;float h=clamp(dot(q,c)/dot(c,c),0.,1.);return length(q-c*h)-r;}
float cone(vec3 p,vec3 a,vec3 b,float r1,float r2){vec3 q=p-a,c=b-a;float h=clamp(dot(q,c)/dot(c,c),0.,1.);return length(q-c*h)-mix(r1,r2,h);}
float cyl(vec3 p,float r,float h,float e){vec2 d=vec2(length(p.xz)-r+e,abs(p.y)-h+e);return min(max(d.x,d.y),0.)+length(max(d,0.))-e;}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
void mn(inout vec2 r,float d,float m){if(d<r.x)r=vec2(d,m);}
`;
const TAIL=`
vec3 nrm(vec3 p,float e){vec2 k=vec2(1,-1);return normalize(k.xyy*map(p+k.xyy*e).x+k.yyx*map(p+k.yyx*e).x+k.yxy*map(p+k.yxy*e).x+k.xxx*map(p+k.xxx*e).x);}
#ifndef STEPS
#define STEPS 160
#endif
#ifndef FAR
#define FAR 60.
#endif
#ifndef BOUNCES
#define BOUNCES 3
#endif
#ifndef SAFE
#define SAFE .9
#endif
#ifndef EPS
#define EPS .0004
#endif
vec2 trace(vec3 ro,vec3 rd,float tmax,float px){float t=0.;vec2 h=vec2(1e9,0);
#ifdef TOPY
if(ro.y>TOPY){if(rd.y>=0.)return vec2(-1.,0.);t=(TOPY-ro.y)/rd.y;}else if(rd.y>0.)tmax=min(tmax,(TOPY-ro.y)/rd.y);
#endif
for(int i=0;i<STEPS;i++){h=map(ro+rd*t);if(h.x<EPS+px*t)return vec2(t,h.y);t+=h.x*SAFE;if(t>tmax)return vec2(-1.,0.);}
return h.x<.02?vec2(t,h.y):vec2(-1.,0.);}
vec3 cosd(vec3 n,vec2 u){float a=u.x*2.*PI,z=u.y*2.-1.;vec3 d=vec3(sqrt(max(0.,1.-z*z))*vec2(cos(a),sin(a)),z);return normalize(n+d*.999);}
vec3 jitL(vec3 l,float r,vec2 u){vec3 a=normalize(cross(l,vec3(.3,1,.2))),b=cross(l,a);float q=sqrt(u.x)*r,p=u.y*6.2831853;return normalize(l+(a*cos(p)+b*sin(p))*q);}
vec4 rad(vec3 ro,vec3 rd){vec3 T=vec3(1),L=vec3(0);float px=.35/uRes.y*TANF;float first=-1.;
for(int b=0;b<BOUNCES;b++){
 vec2 h=trace(ro,rd,FAR,b==0?px:.0006);float tf=-1.;
#ifdef FLOOR
 if(rd.y<0.){tf=-ro.y/rd.y;if(tf>FAR)tf=-1.;}
 if(tf>0.&&(h.x<0.||tf<h.x))h=vec2(tf,-1.);
#endif
 if(h.x<0.){
  if(b==0){
#ifdef CATCH
   return vec4(0);
#else
   return vec4(bg(rd),1.);
#endif
  }
  L+=T*env(rd);break;}
 vec3 p=ro+rd*h.x;if(b==0)first=h.x;
 vec3 n=h.y<0.?vec3(0,1,0):nrm(p,b==0?max(.0005,px*h.x):.0012);
 if(dot(n,rd)>0.)n=normalize(n-1.05*dot(n,rd)*rd);
 vec4 u=R4(),w=R4();
 vec3 o=p+n*.002;
#ifdef CATCH
 if(h.y<0.&&b==0){float v=0.;vec3 l=jitL(KEYD,KEYR,u.xy);v=trace(o,l,12.,.001).x<0.?1.:0.;vec3 d=cosd(n,u.zw);float a=trace(o,d,AOD,.001).x<0.?1.:0.;
  float s=mix(a,v,KEYSH);return vec4(CATCHC*(1.-s),1.-s)*vec4(vec3(1),1);}
#endif
 vec3 em=emit(h.y,p,n);L+=T*em;if(em.x+em.y+em.z>.5&&b==0&&EMSTOP)break;
 vec4 A=mat(h.y,p,n); // rgb, gloss
 if(A.w>1.){vec3 m=normalize(n+vec3((w.x-.5)*.05,(w.y-.5)*(A.w-1.),(w.z-.5)*.05));rd=normalize(reflect(rd,m));if(dot(rd,n)<0.)rd=normalize(rd-2.*dot(rd,n)*n);T*=A.rgb;ro=o;continue;}
 float F=.035+FRES*pow(1.-max(0.,dot(n,-rd)),5.);float ps=A.w>0.?clamp(F*(A.w>.8?3.:1.4),0.,.9):0.;
 if(w.x<ps){vec3 r=reflect(rd,n);float ro2=(1.-min(A.w,1.));rd=normalize(r+(cosd(n,w.yz)-n)*ro2*.75);if(dot(rd,n)<0.)rd=reflect(rd,n);T*=min(1.,F/ps)*1.;ro=o;
  // the key light seen in the gloss
  continue;}
 vec3 l=jitL(KEYD,KEYR,u.xy);float nl=dot(n,l);
 vec3 kc=keyc(p);if(nl>0.&&kc.x+kc.y+kc.z>.001&&trace(o,l,KEYT,.001).x<0.)L+=T*A.rgb*kc*nl;
 L+=T*A.rgb*extra(p,n,o,u.zw,w.yz);
 T*=A.rgb;rd=cosd(n,w.yz);ro=o;
}
 vec4 c=vec4(L,1.);c.rgb=fogf(c.rgb,first,rd);return c;}
void main(){S=uvec4(gl_FragCoord.xy,uint(uSeed),uint(uSeed)*7919u+13u);R4();
 vec4 a=R4(),b=R4();float t=uT+(a.x-.5)*SHUTTER;vec3 ro,ta;float fov,roll,ap,fd;cam(t,ro,ta,fov,roll,ap,fd);
 vec2 uv=(gl_FragCoord.xy+(a.yz-.5)*1.3-.5*uRes)/uRes.y+SHIFT;
 float cr=cos(roll),sr=sin(roll);uv=mat2(cr,sr,-sr,cr)*uv;
 vec3 f=normalize(ta-ro),r=normalize(cross(f,vec3(0,1,0))),u=cross(r,f);
 vec3 rd=normalize(f+fov*(uv.x*r+uv.y*u));
 if(ap>0.){vec3 pf=ro+rd*fd/dot(rd,f);float q=sqrt(b.x)*ap,an=b.y*6.2831853;ro+=(r*cos(an)+u*sin(an))*q;rd=normalize(pf-ro);}
 vec4 c=rad(ro,rd);if(any(isnan(c))||any(isinf(c)))c=vec4(0,0,0,1);O=vec4(min(c.rgb,vec3(CLAMP)),c.a);}
`;
const DEF={SHUTTER:'0.',FRES:'.965',SHIFT:'vec2(0)',CLAMP:'6.',KEYT:'30.',KEYR:'.16',KEYD:'normalize(vec3(-.55,1.,.6))',AOD:'1.2',KEYSH:'.55',CATCHC:'vec3(.03,.03,.04)',EMSTOP:'true',TANF:'fov0'};
const HOOK={mat:'vec4 mat(float m,vec3 p,vec3 n){return vec4(vec3(.5),.2);}',emit:'vec3 emit(float m,vec3 p,vec3 n){return vec3(0);}',env:'vec3 env(vec3 d){return vec3(.8);}',bg:'vec3 bg(vec3 d){return env(d);}',keyc:'vec3 keyc(vec3 p){return vec3(2.);}',extra:'vec3 extra(vec3 p,vec3 n,vec3 o,vec2 u,vec2 w){return vec3(0);}',fogf:'vec3 fogf(vec3 c,float t,vec3 d){return c;}',fov0:'const float fov0=.6;'};
let LIB='';
function RT(scene,opt={}){
 const q=new URLSearchParams(location.search);const spp=+(q.get('spp')||opt.spp||64);
 const cv=document.createElement('canvas');cv.style.cssText='position:absolute;left:0;top:0;width:100vw;height:100vh';document.body.style.cssText='margin:0;background:transparent;overflow:hidden';document.body.appendChild(cv);
 const gl=cv.getContext('webgl2',{alpha:true,premultipliedAlpha:true,preserveDrawingBuffer:true,antialias:false,powerPreference:'high-performance'});gl.getExtension('EXT_color_buffer_float');gl.getExtension('EXT_float_blend');
 let src=HEAD;for(const k in DEF)if(!scene.includes('#define '+k+' '))src+=`#define ${k} ${DEF[k]}\n`;
 src+=HOOK.fov0.replace('.6',opt.fov||'.6')+'\n'+LIB+'\n'+scene+'\n';
 for(const k of ['env','mat','emit','bg','keyc','extra','fogf'])if(!new RegExp('(vec3|vec4) '+k+'\\(').test(scene))src+=HOOK[k]+'\n';
 src+=TAIL;
 const sh=(ty,s)=>{const o=gl.createShader(ty);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS)){const e=gl.getShaderInfoLog(o);const n=+(e.match(/0:(\d+)/)||[0,0])[1];const l=s.split('\n').slice(Math.max(0,n-3),n+2).join('\n');document.body.innerHTML='<pre style="font:20px Consolas;color:#f33;background:#000;white-space:pre-wrap">'+(e+'\n'+l).replace(/</g,'&lt;')+'</pre>';throw e}return o};
 const V='#version 300 es\nin vec2 a;void main(){gl_Position=vec4(a,0,1);}';
 const prog=f=>{const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,V));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,f));gl.bindAttribLocation(p,0,'a');gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS)){document.body.innerHTML='<pre style="color:red;background:#000">'+gl.getProgramInfoLog(p)+'</pre>'}return p};
 const P=prog(src),D=prog(`#version 300 es
precision highp float;uniform sampler2D A;uniform float n;uniform vec4 G;out vec4 O;
vec3 tm(vec3 x){x=max(x,0.);return ${opt.tone||'pow(x/(1.+x*.12),vec3(1./2.2))'};}
void main(){vec4 c=texelFetch(A,ivec2(gl_FragCoord.xy),0)/n;float a=clamp(c.a,0.,1.);vec3 k=a>0.?c.rgb/a:vec3(0);k=clamp(tm(k),0.,1.);float d=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5;k+=d/255.;O=vec4(k*a,a);}`);
 const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
 let tx,fb,w=0,h=0;
 const size=()=>{const W=innerWidth,H=innerHeight;if(W===w&&H===h)return;w=W;h=H;cv.width=w;cv.height=h;tx=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tx);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA32F,w,h);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tx,0)};
 const wait=()=>new Promise(r=>{const f=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);gl.flush();const c=()=>{const s=gl.clientWaitSync(f,0,0);if(s===gl.TIMEOUT_EXPIRED)setTimeout(c,1);else{gl.deleteSync(f);r()}};c()});
 const u=n=>gl.getUniformLocation(P,n);const Q=(q.get('q')||'0,0,0,0').split(',').map(Number);
 window.seek=async t=>{size();if(q.has('t0'))t=+q.get('t0')+t;gl.viewport(0,0,w,h);gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.useProgram(P);gl.uniform2f(u('uRes'),w,h);gl.uniform1f(u('uT'),t);gl.uniform4f(u('uQ'),Q[0]||0,Q[1]||0,Q[2]||0,Q[3]||0);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);
  const nt=opt.tiles||2;gl.enable(gl.SCISSOR_TEST);
  for(let i=0;i<spp;i++){gl.uniform1i(u('uSeed'),i+1+Math.round(t*1000)*131);for(let k=0;k<nt;k++){gl.scissor(0,Math.floor(h*k/nt),w,Math.ceil(h/nt)+1>h?h:Math.floor(h*(k+1)/nt)-Math.floor(h*k/nt));gl.drawArrays(gl.TRIANGLES,0,3);if(opt.heavy)await wait()}if(!opt.heavy&&i%2)await wait()}
  gl.disable(gl.SCISSOR_TEST);gl.disable(gl.BLEND);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.useProgram(D);gl.uniform1f(gl.getUniformLocation(D,'n'),spp);gl.bindTexture(gl.TEXTURE_2D,tx);gl.drawArrays(gl.TRIANGLES,0,3);await wait()};
 window.ready=Promise.resolve();
}
