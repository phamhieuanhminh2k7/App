// The stage: one WebGL2 picture in linear light. Every picture is gathered from many parts of an open shutter;
// each part also moves the lamp, the sky and the lens a little, so motion blur, soft shadows and smooth edges come from one sum.
const W=TALK.w,H=TALK.h; // the short's own size: lying or upright
const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x,mix=(a,b,u)=>a+(b-a)*u,sst=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},lin=(a,b,x)=>cl((x-a)/(b-a));
const eo=(u,p=4)=>1-Math.pow(1-cl(u),p),ei=(u,p=3)=>Math.pow(cl(u),p),eio=u=>{u=cl(u);return u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2};
const rnd=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const hal=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r};
// a damped swing that begins at t0
const ring=(t,t0,f,d)=>t<t0?0:Math.exp(-d*(t-t0))*Math.sin((t-t0)*f);
const lc=h=>[1,3,5].map(i=>Math.pow(parseInt(h.slice(i,i+2),16)/255,2.2));

// ---- matrices (columns first)
const M4={
 I:()=>[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],
 mul(a,b){const o=new Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o},
 T:(x,y,z=0)=>[1,0,0,0,0,1,0,0,0,0,1,0,x,y,z,1],
 S:(x,y=x,z=x)=>[x,0,0,0,0,y,0,0,0,0,z,0,0,0,0,1],
 RX(a){const c=Math.cos(a),s=Math.sin(a);return[1,0,0,0,0,c,s,0,0,-s,c,0,0,0,0,1]},
 RY(a){const c=Math.cos(a),s=Math.sin(a);return[c,0,-s,0,0,1,0,0,s,0,c,0,0,0,0,1]},
 RZ(a){const c=Math.cos(a),s=Math.sin(a);return[c,s,0,0,-s,c,0,0,0,0,1,0,0,0,0,1]},
 c(...m){return m.reduce((a,b)=>M4.mul(a,b))},
 look(e,t,roll=0){let f=v3.n(v3.s(t,e)),u=Math.abs(f[1])>.999?[0,0,-1]:[0,1,0],r=v3.n(v3.x(f,u));u=v3.x(r,f);if(roll){const c=Math.cos(roll),s=Math.sin(roll),r2=r.map((q,i)=>q*c+u[i]*s);u=u.map((q,i)=>q*c-r[i]*s);r=r2}
  return[r[0],u[0],-f[0],0,r[1],u[1],-f[1],0,r[2],u[2],-f[2],0,-v3.d(r,e),-v3.d(u,e),v3.d(f,e),1]},
 persp(fov,as,n,f){const k=1/Math.tan(fov/2);return[k/as,0,0,0,0,k,0,0,0,0,(f+n)/(n-f),-1,0,0,2*f*n/(n-f),0]},
 ortho(r,n,f){return[1/r,0,0,0,0,1/r,0,0,0,0,-2/(f-n),0,0,0,-(f+n)/(f-n),1]},
 p(m,v){const w=m[3]*v[0]+m[7]*v[1]+m[11]*v[2]+m[15];return[0,1,2].map(i=>(m[i]*v[0]+m[4+i]*v[1]+m[8+i]*v[2]+m[12+i])/w).concat(w)}
};
const v3={s:(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],a:(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],k:(a,k)=>[a[0]*k,a[1]*k,a[2]*k],d:(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],x:(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],n:a=>{const l=Math.hypot(...a)||1;return[a[0]/l,a[1]/l,a[2]/l]},m:(a,b,u)=>[mix(a[0],b[0],u),mix(a[1],b[1],u),mix(a[2],b[2],u)]};

const scr=document.createElement('canvas');scr.width=W;scr.height=H;document.body.appendChild(scr);
const gl=scr.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
for(const e of ['EXT_color_buffer_float','OES_texture_float_linear','EXT_float_blend'])gl.getExtension(e);
const ANI=gl.getExtension('EXT_texture_filter_anisotropic');
function prog(vs,fs,name){const p=gl.createProgram();for(const [ty,s] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){const o=gl.createShader(ty);gl.shaderSource(o,'#version 300 es\nprecision highp float;precision highp int;precision highp sampler2DShadow;\n'+s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS)){const e=gl.getShaderInfoLog(o);const n=+(e.match(/0:(\d+)/)||[0,3])[1];throw new Error(name+': '+e+'\n'+('\n\n'+s).split('\n').slice(Math.max(0,n-2),n+1).join('\n'))}gl.attachShader(p,o)}
 ['aP','aN','aA'].forEach((n,i)=>gl.bindAttribLocation(p,i,n));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(name+': '+gl.getProgramInfoLog(p));
 const loc={},n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);let unit=0;const o={p,u:{},smp:{}};for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i),nm=a.name.replace('[0]','');o.u[nm]=[gl.getUniformLocation(p,a.name),a.type];if(a.type==gl.SAMPLER_2D||a.type==gl.SAMPLER_2D_SHADOW)o.smp[nm]=unit++}
 gl.useProgram(p);for(const k in o.smp)gl.uniform1i(o.u[k][0],o.smp[k]);return o}
let cur=null;
function use(o,v={}){if(cur!==o){gl.useProgram(o.p);cur=o}set(o,v);return o}
function set(o,v){for(const k in v){const q=o.u[k];if(!q)continue;const x=v[k],l=q[0];switch(q[1]){case gl.FLOAT:gl.uniform1f(l,x);break;case gl.INT:case gl.BOOL:gl.uniform1i(l,x);break;case gl.FLOAT_VEC2:gl.uniform2fv(l,x);break;case gl.FLOAT_VEC3:gl.uniform3fv(l,x);break;case gl.FLOAT_VEC4:gl.uniform4fv(l,x);break;case gl.FLOAT_MAT4:gl.uniformMatrix4fv(l,false,x);break;case gl.SAMPLER_2D:case gl.SAMPLER_2D_SHADOW:gl.activeTexture(gl.TEXTURE0+o.smp[k]);gl.bindTexture(gl.TEXTURE_2D,x);break}}}

const NOISE=`
float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float h3(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec2 e=vec2(0,1);return mix(mix(mix(h3(i),h3(i+e.yxx),f.x),mix(h3(i+e.xyx),h3(i+e.yyx),f.x),f.y),mix(mix(h3(i+e.xxy),h3(i+e.yxy),f.x),mix(h3(i+e.xyy),h3(i+e.yyy),f.x),f.y),f.z);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n2(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.5;}return s;}
float fb6(vec2 p){float s=0.,a=.5;for(int i=0;i<7;i++){s+=a*n2(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.52;}return s;}
vec3 lin(vec3 c){return pow(max(c,0.),vec3(2.2));}
`;
// the sheet: cloudy pulp, short fibres, fine tooth. p in pixels of the sheet seen from the front
const PAPER=`
mat2 R2(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float pulp(vec2 p){float s=(n2(p*.011)-.5)*.05+(n2(p*.045)-.5)*.025+(n2(p*.33)-.5)*.026+(n2(p*.9)-.5)*.035;
 for(int i=0;i<4;i++){vec2 q=R2(float(i)*.83+.35)*p;s-=.05*smoothstep(.86,.97,n2(vec2(q.x*.030,q.y*.55)+float(i)*31.))*n2(q*.05+9.);s+=.03*smoothstep(.88,.98,n2(vec2(q.x*.045,q.y*.7)+70.+float(i)*17.));}return s;}
`;

// ---- flat things (letters, labels, soft shadows): unit square -> pixels -> picture
const vbQ=gl.createBuffer(),vaQ=gl.createVertexArray();gl.bindVertexArray(vaQ);gl.bindBuffer(gl.ARRAY_BUFFER,vbQ);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([0,0,1,0,0,1,1,1]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
const VQ='in vec2 aP;uniform mat4 uM;uniform vec4 uR;out vec2 v;void main(){v=aP;gl_Position=uM*vec4(uR.xy+aP*uR.zw,0.,1.);}';
const VF='in vec2 aP;out vec2 v;void main(){v=aP;gl_Position=vec4(aP*2.-1.,0.,1.);}';
const pTxt=prog(VQ,`in vec2 v;uniform sampler2D T;uniform vec3 uC,uC2;uniform vec2 uG;uniform float uA,uLit;out vec4 O;void main(){float a=texture(T,v,-.6).a;vec3 c=pow(mix(pow(uC,vec3(.4545)),pow(uC2,vec3(.4545)),clamp(uG.x+uG.y*v.x,0.,1.)),vec3(2.2));c*=1.+uLit*(.5-v.y);a*=uA;O=vec4(c*a,a);}`,'txt');
// a card: white paper with a little life, or any soft-cornered field
const pBox=prog(VQ,`in vec2 v;uniform vec4 uR;uniform vec3 uC;uniform float uA,uSoft,uRad,uPap,uShade;out vec4 O;${NOISE}${PAPER}
void main(){vec2 s=uR.zw,p=(v-.5)*s,q=abs(p)-(s*.5-uSoft-.75-uRad);float d=length(max(q,0.))+min(max(q.x,q.y),0.)-uRad;float a=uSoft>1.?pow(clamp(1.-(d+uSoft*.5)/(uSoft*1.5),0.,1.),2.2):clamp(.5-d,0.,1.);
 vec3 c=uC;if(uPap>0.){c*=1.+pulp(v*s*1.3+uPap*100.)*1.2;c*=mix(1.,mix(1.04,.88,v.y*.6+v.x*.4),1.);c*=1.+uShade;float e=smoothstep(3.,0.,-d);c*=1.-.10*e*(v.y+v.x-.6);}
 a*=uA;O=vec4(c*a,a);}`,'box');
const P2=(()=>{const D=2600;return[2/W,0,0,0,0,-2/H,0,0,0,0,0,-1/D,-1,1,0,1]})(); // pixels; z comes nearer
let QP=P2;
function quad(M,x,y,w,h){gl.bindVertexArray(vaQ);set(cur,{uM:M4.mul(QP,M),uR:[x,y,w,h]});gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
function boxq(M,x,y,w,h,o={}){use(pBox,{uC:o.c||[1,1,1],uA:o.a??1,uSoft:o.soft||0,uRad:o.r||0,uPap:o.pap||0,uShade:o.shade||0});const s=(o.soft||0)+.75;quad(M,x-s,y-s,w+2*s,h+2*s)}
function full(o,v){use(o,v);gl.bindVertexArray(vaQ);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}

// ---- the footage
const pFoot=prog(VF,`in vec2 v;uniform sampler2D F,C;uniform vec3 uV;uniform float uHas,uOut,uBW,uSharp,uBot,uA,uFade;uniform vec3 uRoom,uPers;uniform vec4 uSide;uniform vec2 uSat;uniform float uEdge,uCon,uSpill,uStreak,uSF;out vec4 O;${NOISE}
vec3 cub(vec2 p){vec2 ts=vec2(${W}.,${H}.),q=p-.5,i=floor(q),f=q-i;vec2 w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),w12=w1+w2;vec2 a=(i-.5)/ts,b=(i+.5+w2/w12)/ts,c=(i+2.5)/ts;
 return max(vec3(0),texture(F,vec2(b.x,a.y)).rgb*w12.x*w0.y+texture(F,vec2(a.x,b.y)).rgb*w0.x*w12.y+texture(F,b).rgb*w12.x*w12.y+texture(F,vec2(c.x,b.y)).rgb*w3.x*w12.y+texture(F,vec2(b.x,c.y)).rgb*w12.x*w3.y)/(w12.x*w0.y+w0.x*w12.y+w12.x*w12.y+w3.x*w12.y+w12.x*w3.y);}
void main(){vec2 px=vec2(v.x,1.-v.y)*vec2(${W}.,${H}.);vec2 p=uV.xy+px/uV.z;float ed=uEdge>0.?smoothstep(0.,uEdge,p.y-8.)*smoothstep(0.,uEdge,${H-2}.-p.y):1.;if(uOut>.5&&(p.x<1.||p.x>${W-1}.))discard;float ex=uStreak>.5?smoothstep(${W-40}.,${W+40}.,p.x):0.;if(uStreak>.5)p.x=min(p.x,${W-18}.);if(p.x>${W-2}.)p.x=${2*W-4}.-p.x;if(p.x<2.)p.x=4.-p.x;p=clamp(p,vec2(1.5,8.5),vec2(${W-1.5},${H-1.5}));vec2 u=p/vec2(${W}.,${H}.);
 float a=uHas>.5?texture(C,u).a:1.;vec3 c=cub(p);if(ex>0.){vec3 k=vec3(0);for(int i=0;i<9;i++)k+=texture(F,(p+vec2(-3.*float(i),(float(i)-4.)*9.))/vec2(${W}.,${H}.)).rgb;c=mix(c,k/9.,ex);}vec2 e=vec2(1.7)/vec2(${W}.,${H}.);vec3 b=(texture(F,u+e).rgb+texture(F,u-e).rgb+texture(F,u+e*vec2(1,-1)).rgb+texture(F,u+e*vec2(-1,1)).rgb)*.25;
 c=clamp(c+(c-b)*uSharp,0.,1.);
 if(uOut>.5&&uOut<1.5){vec4 k=texture(C,u);if(k.a>.002)c=mix(k.rgb/max(k.a,.35)*1.,c,smoothstep(.75,.98,k.a));}
 if(uSpill>0.){float hd=smoothstep(${H*.51},${H*.458},p.y)*uSpill;c.b=mix(c.b,min(c.b,max(c.r*.55+c.g*.55,0.)),hd);c.r=mix(c.r,min(c.r,c.g*1.9+.12),0.);}
 c=mix(c,c*c*(3.-2.*c),uCon);
 float l=dot(c,vec3(.3,.56,.14));
 if(uBW>0.){float m=dot(c,vec3(.42,.46,.12));m=smoothstep(-.04,.97,m);m=pow(m,1.12);c=mix(c,vec3(m)*vec3(1.,1.,1.012),uBW);}
 vec3 r=mix(vec3(l),c,uSat.x),q=mix(vec3(l),c,uSat.y);
 c=mix(lin(r)*uRoom,lin(q)*uPers,uHas>.5?a:0.);
 c*=1.-uBot*smoothstep(.62,1.02,1.-v.y);c*=1.-uSide.z*smoothstep(uSide.x,uSide.y,v.x)*(uHas>.5?1.-a:1.);
 float o=uOut<.5?1.:uOut<1.5?a:1.-a;o*=uA*ed;if(uSF>0.)o*=smoothstep(0.,uSF,p.x)*smoothstep(0.,uSF,${W}.-p.x);if(uFade>0.)o*=smoothstep(uFade,uFade-.20,1.-v.y);
 O=vec4(c*o,o);}`,'foot');

// ---- paper behind everything
const pBack=prog(VF,`in vec2 v;uniform vec4 uCam;uniform vec3 uC;uniform float uT;out vec4 O;${NOISE}${PAPER}
void main(){vec2 px=vec2(v.x,1.-v.y)*vec2(${W}.,${H}.);vec3 c=uC;if(uT>0.)c*=1.+uT*pulp((px-uCam.xy)/uCam.z+300.);O=vec4(c,1.);}`,'back');

// ---- the night above the Earth
const pSky=prog(VF,`in vec2 v;uniform vec4 uE;/* height of the edge, radius, shift, brightness */uniform vec3 uS;/* stars: shift x,y, stretch */uniform float uAlt,uA;out vec4 O;${NOISE}
vec3 stars(vec2 p,float st){vec3 c=vec3(0);for(int k=0;k<3;k++){float s=k==0?210.:k==1?120.:70.;vec2 q=(p+uS.xy*(k==0?1.:k==1?.6:.35)+float(k)*431.)/s;vec2 i=floor(q);for(int dy=-1;dy<=1;dy++){vec2 j=i+vec2(0.,float(dy));float r=h2(j+float(k)*17.);if(r>.62){vec2 w=vec2(h2(j+3.1),h2(j+8.7))*.8+.1;vec2 d=(q-j-w)*s;d.y=max(abs(d.y)-st,0.);float b=pow(h2(j+5.5),5.)*1.6+.10;c+=b*exp(-dot(d,d)/(k==0?2.6:1.5))*mix(vec3(.75,.86,1.),vec3(1.,.92,.82),h2(j+9.9))/(1.+st*.03);}}}return c;}
void main(){vec2 px=vec2(v.x,1.-v.y)*vec2(${W}.,${H}.);
 vec3 c=mix(vec3(.0016,.0030,.0105),vec3(.0032,.0070,.026),smoothstep(0.,1.1,1.-v.y));c+=vec3(.002,.005,.022)*fbm(px*.0016+3.);
 c+=stars(px,uS.z)*1.2;
 vec2 o=vec2(${W/2}.+uE.z,uE.x+uE.y);float d=length(px-o)-uE.y;/* >0 above the edge */float dp=max(d,0.);
 float side=.55+.6*exp(-pow((px.x-${W*.32})/${W*.47},2.));
 {float g=exp(-dp/9.)*1.6+exp(-dp/34.)*.42+exp(-dp/150.)*.075;c+=vec3(.12,.36,1.)*g*side*uE.w;c+=vec3(.65,.86,1.)*exp(-dp/3.2)*1.1*side*uE.w;}
 if(d<0.){float z=-d;float w=smoothstep(0.,14.,z);
  // the ground seen flat: the nearer to the edge, the more it is pressed together
  float dep=220./(z*uAlt+9.);vec2 g=vec2((px.x-${W/2}.)*(.0016+dep*.0009),dep*2.6);
  float cl=fb6(g*2.2+vec2(3.,uE.z*.0004+1.7));cl=mix(.42,smoothstep(.42,.80,cl+.10*n2(g*9.)),smoothstep(6.,90.,z));float cs=fb6(g*2.2+vec2(3.03,1.62+uE.z*.0004));
  vec3 sea=vec3(.004,.018,.060);vec3 k=mix(sea,vec3(.30,.40,.56)*(.35+.9*clamp((cs-.35)*1.8,0.,1.)),cl*.72);
  float li=.16+.95*exp(-z/120.);k*=li*1.35;k+=vec3(.10,.34,.95)*(exp(-z/26.)*.80+exp(-z/110.)*.16);k+=vec3(.6,.85,1.)*exp(-z/5.)*.7;c=mix(c,k*side*uE.w,w);}
 O=vec4(c*uA,uA);}`,'sky');

// soft cloud as a layer with its own light
const pCloud=prog(VQ,`in vec2 v;uniform vec4 uK;/* scale,seed,threshold,softness */uniform vec2 uO;uniform float uA,uDark;uniform vec4 uR;out vec4 O;${NOISE}
float den(vec2 p){float f=fb6(p+1.4*vec2(fbm(p*.7+uK.y),fbm(p*.7+uK.y+5.)));return f;}
void main(){vec2 p=(v*uR.zw/uR.w+uO)*uK.x+uK.y*7.;float b=1.-pow(abs(v.y*2.-1.),2.2);float bx=1.-pow(abs(v.x*2.-1.),6.);float th=uK.z+(1.-b*bx)*.75;
 float d=den(p),d2=den(p+vec2(-.10,.16)*1.1);float a=smoothstep(th,th+uK.w,d);float li=clamp(.62+(d-d2)*3.4,0.,1.);li=mix(li,1.,.25*a);
 vec3 c=mix(vec3(.10,.15,.28),vec3(.80,.88,1.),li)*uDark;a*=uA;O=vec4(c*a,a);}`,'cloud');

// ---- things in space
const VM=`in vec3 aP,aN;in vec4 aA;uniform mat4 uM,uVP;uniform int uMode;uniform vec4 uK;uniform sampler2D uPath;uniform vec3 uQ0,uQ1;out vec3 vP,vN,vO;out vec4 vA;
float hh(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
// 1: threads from pin to pin; 2: a bundle on a path that is pulled tight
vec3 gO;
vec3 cu(float s,float id){
 if(uMode==1){float tr=uK.x,w=mod(id,2.);float b=uK.z*(.55+.45*sin(tr*2.4))+tr*.012;vec3 a=uQ0,c=uQ1;vec3 p=mix(a,c,s);vec2 d=normalize(c.xz-a.xz);vec2 n=vec2(d.y,-d.x);float si=sin(3.14159*s);
  p.xz+=n*(si*(b+ (tr>0.?(hh(tr*7.3)-.5)*.5:0.))+(w-.5)*.050*min(1.,si*3.)+ .02*sin(s*9.+id*2.)*si*step(.5,tr));p.y+=si*(uK.w*(.55+.6*hh(tr*3.1)));p.y+=.012*sin(s*13.+id);return p;}
 float u=s;vec3 l=textureLod(uPath,vec2(u,.125),0.).xyz,g=textureLod(uPath,vec2(u,.375),0.).xyz;vec3 c=mix(l,g,uK.x);
 vec3 l2=textureLod(uPath,vec2(u+.002,.125),0.).xyz,g2=textureLod(uPath,vec2(u+.002,.375),0.).xyz,l3=textureLod(uPath,vec2(u-.002,.125),0.).xyz,g3=textureLod(uPath,vec2(u-.002,.375),0.).xyz;vec3 t=normalize(mix(l2-l3,g2-g3,uK.x)+1e-6);
 vec3 n=mix(textureLod(uPath,vec2(u,.625),0.).xyz,textureLod(uPath,vec2(u,.875),0.).xyz,uK.x);n=normalize(n-t*dot(n,t)+1e-6);vec3 m=cross(n,t);
 float ly=id<3.?.34:1.;float an=id*(id<3.?2.0944:.69813)+hh(id)*.3*(1.-uK.x);float tw=mix(3.,34.,uK.x);float r1=uK.y*ly,r0=uK.z*(.35+.9*hh(id*3.7))*(.75+.5*sin(s*17.+id*2.7));
 float a=an+s*tw*6.2832*.5;vec3 o=(n*cos(a)+m*sin(a));gO=o;vec3 lo=o*r0+vec3(0.,0.,.03*sin(s*23.+id*4.)+.02*sin(s*41.+id));return c+mix(lo,o*r1,uK.x);}
void main(){vec3 p=aP,n=aN;if(uMode>0){float s=aP.x,id=aP.z;vec3 c=cu(s,id);vec3 go=gO;vec3 t=normalize(cu(s+.0015,id)-cu(s-.0015,id));vec3 up=uMode==2?go:abs(t.y)>.95?vec3(1,0,0):vec3(0,1,0);vec3 a=normalize(cross(t,up)),b=cross(a,t);n=a*cos(aP.y)+b*sin(aP.y);p=c+n*aA.y;}
 vO=p;vec4 w=uM*vec4(p,1.);vP=w.xyz;vN=mat3(uM)*n;vA=aA;if(uMode>0)vA=vec4(aA.x,0.,aP.x,aP.z);gl_Position=uVP*w;}`;
const pDep=prog(VM,`in vec3 vP,vN,vO;in vec4 vA;uniform sampler2D uTex;uniform float uCut;uniform float uRev;out vec4 O;void main(){if(uRev<1.&&vA.z>uRev)discard;if(uCut>.5&&vA.x>11.5&&vA.x<12.5&&texture(uTex,vA.zw).a<.5)discard;if(vA.x>17.5&&texture(uTex,vA.zw).a<.45)discard;O=vec4(1);}`,'depth');
const pMesh=prog(VM,`in vec3 vP,vN,vO;in vec4 vA;out vec4 O;
uniform vec3 uEye,uKD,uKC,uSD,uSC,uAmb,uRD,uRC,uCol,uCol2,uPap;uniform mat4 uKS,uSS;uniform sampler2DShadow uKT,uST;uniform sampler2D uTex,uF;uniform float uCut,uSeed,uEnv,uLi,uRev,uEm,uFA,uSp,uPS;uniform vec4 uPool;uniform vec3 uV;${NOISE}${PAPER}
float sh(sampler2DShadow t,mat4 m,vec3 p,vec3 n,vec3 l,float r){float nl=max(dot(n,l),0.);vec4 q=m*vec4(p+n*(.0045+.006*(1.-nl)),1.);vec3 u=q.xyz/q.w*.5+.5;if(any(greaterThan(abs(u-.5),vec3(.5))))return 1.;u.z-=.0007;
 float a=h2(gl_FragCoord.xy+uSeed*13.7)*6.2832,s=0.;for(int i=0;i<4;i++){float k=(float(i)+.5)/4.;float b=a+float(i)*2.39996;s+=texture(t,vec3(u.xy+vec2(cos(b),sin(b))*sqrt(k)*r,u.z));}return s*.25;}
vec3 envm(vec3 r){if(uEnv<.5){float y=r.y;float c=mix(.30,.62,smoothstep(-.5,.02,y));c=mix(c,.16,smoothstep(.16,.0,abs(y-.06)));c+=1.1*smoothstep(.55,.95,dot(r,uKD));c+=.35*smoothstep(.2,1.,y);return vec3(c)*vec3(.98,.99,1.03);}
 float k=smoothstep(.62,.93,dot(r,uKD));vec3 c=uKC*k*1.1+uRC*1.3*smoothstep(.45,.95,dot(r,uRD))+uAmb*.8;return c;}
void main(){if(uRev<1.&&vA.z>uRev)discard;vec3 n=normalize(vN),V=normalize(uEye-vP);float id=vA.x;
 if(uEm>0.){O=vec4(uCol*uEm,1.)*uFA;return;}
 bool two=dot(n,V)<0.;if(two&&(id<11.5||id>12.5))n=-n;float fk=.05;
 if(id>18.5){vec4 tx=texture(uTex,vA.zw,-.5);if(tx.a<.03)discard;O=vec4(pow(max(tx.rgb/tx.a,0.),vec3(2.2))*uLi,1.)*tx.a*uFA;return;}
 vec3 al=uCol;float sp=.04,gl=24.;float met=0.;vec3 o=vO;float ao=1.;
 if(id<.5){ // painted bent wood, worn at its edges
  vec2 g=vA.zw;float e=vA.y;float gr=n2(vec2(g.x*28.+uSeed*0.+uCol2.x*40.,g.y*620.))*.5+n2(vec2(g.x*9.+uCol2.x*40.,g.y*170.))*.5;float bl=n2(g*22.+uCol2.x*90.);
  vec3 wood=mix(vec3(.40,.335,.265),vec3(.62,.55,.465),gr);
  float nz=n2(g*75.+uCol2.x*31.)*.55+n2(g*210.+uCol2.x*77.)*.45;
  al*=.86+.22*gr+.10*bl;
  float wr=smoothstep(.62,.80,(e>1.?1.02:e*e*e)*.62+nz*.42);
  float sc=smoothstep(.93,.985,n2(vec2(g.x*13.+g.y*70.,g.y*24.-g.x*190.)+uCol2.x*50.))*smoothstep(.45,.75,n2(g*13.+3.));
  float seat=smoothstep(.13,.02,length(g*vec2(1.,1.)))*.20*nz;
  al=mix(al,wood,clamp(wr*.95+sc*.55+seat,0.,1.));
  if(e>1.){float h=(e-1.)*5.;float ly=mod(floor(h),2.);vec3 ed=mix(wood*1.12,wood*.55,ly*.8)*(.8+.4*n2(vec2(g.x*160.+g.y*160.,h*2.)));al=mix(ed,uCol*.95,smoothstep(.55,.35,nz)*.55);}
  sp=.045;gl=30.;}
 else if(id<1.5){float ru=n3(o*60.)*.6+n3(o*170.)*.4;al=vec3(.34,.345,.36)*(.8+.3*ru);met=1.;al=mix(al,vec3(.16,.14,.125),smoothstep(.62,.8,ru)*.6);if(smoothstep(.62,.8,ru)>.5)met=.35;}
 else if(id<2.5){al=vec3(.022)*(1.+n3(o*200.));}
 else if(id<3.5){al=vec3(.80)*(1.+pulp(vO.xy*900.)*.8);}// card edge
 else if(id<4.5){ // the table: pale worn boards
  float b=floor((o.x+5.)/.19);float f=abs(fract((o.x+5.)/.19)-.5)*2.;float gr=n2(vec2(o.x*230.+b*31.,o.z*5.+b*17.))*.45+n2(vec2(o.x*70.+b*7.,o.z*1.7+b*3.))*.35+n2(vec2(o.x*600.,o.z*14.))*.2;
  al=mix(vec3(.30,.285,.265),vec3(.56,.545,.52),gr)*(.88+.20*h2(vec2(b,3.)));al*=1.-.55*smoothstep(.965,.995,f);al*=1.-.17*smoothstep(.45,.85,n2(o.xz*5.)*.5+n2(o.xz*vec2(60.,17.))*.3+n2(o.xz*90.)*.2);
  float rr=length(o.xz);al=mix(al,vec3(.60,.565,.52),smoothstep(.905,.945,rr)*(.35+.5*n2(o.xz*60.))*step(.5,abs(n.y)));
  {float q=abs(length(o.xz-vec2(-.27,.33))-.052);al*=1.-.22*smoothstep(.005,.002,q)*n2(o.xz*40.);q=abs(length(o.xz-vec2(.31,-.12))-.049);al*=1.-.18*smoothstep(.005,.002,q)*n2(o.xz*44.);}
  sp=.05;gl=40.;}
 else if(id<5.5){ // the window ring: old grey-brown metal
  float a=atan(o.y,o.x),r=length(o.xy);float br=n2(vec2(a*220.,r*9.))*.5+n2(vec2(a*900.,r*30.))*.5;float st=n3(o*7.)*.6+n3(o*25.)*.4;al=mix(vec3(.21,.185,.155),vec3(.36,.335,.30),st)*(.75+.4*br);al=mix(al,vec3(.10,.085,.07),smoothstep(.60,.78,n3(o*13.))*.55);met=.72;
  float sc=smoothstep(.94,.985,n2(vec2(a*40.+r*60.,r*90.-a*13.)));al+=sc*.18;}
 else if(id<6.5){float r=n3(o*50.);al=vec3(.30,.285,.26)*(.7+.6*r);met=.85;}
 else if(id<7.5){ // thread: spun
  float w=sin(vA.z*2600.+atan(vN.y,vN.z)*2.+vA.w);al=mod(vA.w,2.)<.5?uCol:uCol2;al*=.74+.34*w*.5+.17+.15*n2(vec2(vA.z*900.,vA.w));sp=.02;gl=12.;}
 else if(id<8.5){al=uCol*(1.+pulp(vO.xz*620.+40.)*1.1);} // grey card (sea)
 else if(id<9.5){al=vec3(.012,.013,.015);sp=.05;gl=60.;}
 else if(id<10.5){al=uPap*(1.+uPS*pulp(vP.xz*vec2(520.)+300.)*exp(-.09*length(vP-uEye)));}
 else if(id>12.5&&id<13.5){ // clay: matte, uneven, a little worn
  float a=n3(o*38.+uCol2.x*9.),b=n3(o*150.),c=n3(o*9.+3.);al=uCol*(.80+.20*a+.14*b+.10*c);al=mix(al,uCol*1.35+.03,smoothstep(.66,.86,a*.6+b*.4)*.30);sp=.03;gl=14.;
  n=normalize(n+(vec3(n3(o*120.),n3(o*120.+9.),n3(o*120.+17.))-.5)*.22);}
 else if(id>13.5&&id<14.5){ // lacquer, fruit skin
  float a=n3(o*30.+uCol2.x*9.),b=n3(o*7.+1.);al=uCol*(.80+.22*a+.18*b);sp=.42;gl=70.*(.6+.8*a);fk=.55;n=normalize(n+(vec3(n3(o*22.),n3(o*22.+9.),n3(o*22.+17.))-.5)*.07);}
 else if(id>14.5&&id<15.5){float r=n3(o*45.)*.6+n3(o*160.)*.4;al=uCol*(.80+.30*r);met=.9;al=mix(al,uCol*.42,smoothstep(.62,.82,r)*.55);}
 else if(id>15.5&&id<16.5){float a=n3(o*60.),w=sin(vA.z*420.)*sin(vA.w*420.);al=uCol*(.80+.25*a+.05*w);sp=.03;gl=18.;}
 else if(id>17.5&&id<18.5){vec4 tx=texture(uTex,vA.zw,-.7);if(tx.a<.45)discard;al=pow(max(tx.rgb/tx.a,0.),vec3(2.2))*(1.+pulp(vO.xy*900.)*.6);sp=.02;}
 else if(id>11.5){ // faces cut from card, their outline comes from a picture
  vec4 tx=texture(uTex,vA.zw,-1.);if(tx.a<.5)discard;al=uCol;float e=textureLod(uTex,vA.zw,3.2).a;vec2 ts=vec2(textureSize(uTex,0));vec2 d=vec2(textureLod(uTex,vA.zw+vec2(5.,0.)/ts,2.6).a-textureLod(uTex,vA.zw-vec2(5.,0.)/ts,2.6).a,textureLod(uTex,vA.zw+vec2(0.,5.)/ts,2.6).a-textureLod(uTex,vA.zw-vec2(0.,5.)/ts,2.6).a);
  al*=1.+pulp(vO.xy*vec2(700.)+vO.xz*vec2(0.,700.)+uSeed*0.)*1.1;al*=1.+.10*(n2(vA.zw*vec2(9.,5.))-.5);if(uCut>1.5)al=mix(al,vec3(.72,.76,.86),smoothstep(.80,.56,e+.16*n2(vA.zw*260.))*.45);
  vec3 tg=abs(n.y)>.7?vec3(-d.x,0.,-d.y):vec3(-d.x,d.y,0.);n=normalize(n+tg*.55);}
 float nk=max(dot(n,uKD),0.);float sk=nk>0.?sh(uKT,uKS,vP,n,uKD,.0016):0.;
 float ns=max(dot(n,uSD),0.);float ss=ns>0.?sh(uST,uSS,vP,n,uSD,.0075):0.;
 float pool=1.;vec3 pc=vec3(1);if(uPool.w>0.){float d=length(vP.xz-uPool.xy);float g=smoothstep(uPool.z*1.5,uPool.z*.30,d);pool=mix(uPool.w,1.10,g);pc=mix(vec3(.97,.985,1.02),vec3(1.08,1.005,.90),g);}
 vec3 E=uKC*nk*sk*pool+uSC*ns*ss*2.*mix(1.,pool,.6)+uAmb*(.6+.4*n.y)*mix(1.,pool,.5);
 E+=uRC*max(dot(n,uRD),0.)*(uEnv>.5?.40:0.);
 float up=max(-n.y,0.);if(uEnv<.5)E+=uPap*.42*up*pool;
 vec3 c;float fr=pow(1.-max(dot(n,V),0.),5.);
 vec3 R=reflect(-V,n);
 if(id>9.5&&id<10.5){float a=dot(uSC,vec3(.333))*2.*ns*ss;float k=dot(uKC,vec3(.333))*nk*sk;c=al*(k+a)*pool;}
 else{vec3 hv=normalize(uKD+V);float hs=pow(max(dot(n,hv),0.),gl)*(gl+8.)/25.;c=al*E*(1.-met*.75);c+=uKC*hs*sp*sk*nk*(1.-met)*pool;
  vec3 en=envm(normalize(R+(vec3(h3(vP*900.),h3(vP*900.+3.),h3(vP*900.+7.))-.5)*.10));c+=en*met*al*1.9*mix(.45,1.,ss)*mix(.4,1.,pool);c+=en*fr*(met>0.?.25:fk)*mix(.4,1.,ss)*uSp;
  if(uEnv>.5)c+=uRC*pow(1.-max(dot(n,V),0.),2.6)*smoothstep(-.2,.7,dot(n,uRD))*1.2;}
 c*=pc;O=vec4(c*uLi,1.)*uFA;}`,'mesh');
// the opening of the window: the footage seen through it
const pHole=prog(VM,`in vec3 vP,vN,vO;in vec4 vA;uniform sampler2D F;uniform vec3 uV,uEye;uniform float uGl,uCut;uniform sampler2D uTex;out vec4 O;${NOISE}
void main(){if(uCut>.5&&texture(uTex,vA.zw).a<.5)discard;vec2 px=vec2(gl_FragCoord.x,${H}.-gl_FragCoord.y);vec2 p=clamp(uV.xy+px/uV.z,vec2(2.),vec2(${W-2}.,${H-2}.));vec3 c=texture(F,p/vec2(${W}.,${H}.)).rgb;float ig=1.-uGl;c=mix(c,c*c*(3.-2.*c),.42*ig);c=lin(c);if(uCut<.5)c*=1.-.60*ig*smoothstep(.62,1.02,px.y/${H}.);float r=length(vO.xy);
 c*=mix(1.,.55+.45*smoothstep(1.02,.74,r),uGl);float g=smoothstep(.12,.0,abs(vO.x*.8+vO.y*.6-.36+.05*vO.y))*.5+smoothstep(.04,.0,abs(vO.x*.8+vO.y*.6-.60))*.6;c+=vec3(.5,.62,.85)*g*.07*uGl;c+=vec3(.25,.45,1.)*.10*uGl*smoothstep(.80,1.02,r);O=vec4(c,1.);}`,'hole');

// a rush of blue light: it shoots up from below (uK 0..1) and leaves upward (uX 0..1)
const pRush=prog(VF,`in vec2 v;uniform float uK,uX,uT;out vec4 O;${NOISE}
void main(){float x=v.x*${W}.;float a=n2(vec2(x*.012,3.)),b=n2(vec2(x*.05,9.)),c=n2(vec2(x*.21,17.)),f=n2(vec2(x*.6,29.));float n=a*.45+b*.35+c*.2;
 float h1=uK*2.2-n*.65,h2=uX*2.3-.62-n*.62*smoothstep(0.,.12,uX);float al=smoothstep(h1,h1-.60,v.y)*smoothstep(h2,h2+.55,v.y+.0001);
 float w=n2(vec2(x*.09,v.y*1.3-uT*9.))*.6+n2(vec2(x*.33,v.y*2.1-uT*14.))*.4;vec3 k=mix(vec3(.010,.032,.26),vec3(.05,.22,.95),smoothstep(.2,.85,w*.6+b*.4));k+=vec3(.30,.55,1.)*pow(smoothstep(.62,.98,f*.5+w*.5),2.)*.9;
 O=vec4(k*al,al);}`,'rush');
// ---- sums and the last pass
const tex=(w,h,ifmt,o={})=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,o.lv||1,ifmt,w,h);const f=o.near?gl.NEAREST:gl.LINEAR;gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,o.lv>1?gl.LINEAR_MIPMAP_LINEAR:f);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,f);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return t};
const fbo=(t,dep)=>{const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);if(t)gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);if(dep=='rb'){const r=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,r);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,W,H);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,r)}return f};
const tMain=tex(W,H,gl.RGBA16F),fMain=fbo(tMain,'rb'),tAcc=tex(W,H,gl.RGBA32F,{near:1}),fAcc=fbo(tAcc),tRes=tex(W,H,gl.RGBA16F,{lv:9}),fRes=fbo(tRes);
const SM=4096,shadowMap=()=>{const t=tex(SM,SM,gl.DEPTH_COMPONENT24);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,t,0);gl.drawBuffers([gl.NONE]);return{t,f}};
const smK=shadowMap(),smS=shadowMap();
const pCopy=prog(VF,'in vec2 v;uniform sampler2D T;uniform float w;out vec4 O;void main(){O=texture(T,v)*w;}','copy');
const pPost=prog(VF,`in vec2 v;uniform sampler2D T;uniform float uDef,uFlash,uT,uDim,uVig,uHalo,uGr,uIris,uTh,uZoom,uWhite;uniform vec2 uSh,uVe;uniform vec3 uTint;out vec4 O;${NOISE}
vec3 sm(vec2 u,float r){if(r<.6)return textureLod(T,u,0.).rgb;vec3 c=vec3(0);float l=max(0.,log2(r*.42));for(int i=0;i<32;i++){float k=float(i)+.5,q=sqrt(k/32.)*r,a=k*2.39996;c+=textureLod(T,u+vec2(cos(a),sin(a))*q/vec2(${W}.,${H}.),l).rgb;}return c/32.;}
vec3 wide(vec2 u,float r){vec3 c=vec3(0);float ro=h2(u*vec2(${W}.,${H}.)+r)*6.2832,rj=h2(u*vec2(1080.,1920.)+r*3.);for(int i=0;i<28;i++){float k=float(i)+rj,q=sqrt(k/28.)*r,a=k*2.39996+ro;c+=clamp(textureLod(T,u+vec2(cos(a),sin(a))*q/vec2(${W}.,${H}.),log2(r*.16)).rgb-uTh,0.,3.);}return c/28.;}
void main(){vec2 px=vec2(v.x,1.-v.y)*vec2(${W}.,${H}.);vec2 u0=v+vec2(-uSh.x,uSh.y)/vec2(${W}.,${H}.);vec3 c;if(abs(uVe.x)+abs(uVe.y)<.5&&uZoom<.001)c=sm(u0,uDef);else{c=vec3(0);float j=h2(px+uT*7.);for(int i=0;i<56;i++){float k=(float(i)+j)/56.-.5,z=1./(1.+uZoom*(1.+k*.8));vec2 u=(u0-.5)*z+.5+vec2(-uVe.x,uVe.y)*k/vec2(${W}.,${H}.);c+=uDef<.6?textureLod(T,clamp(u,.002,.998),1.).rgb:sm(clamp(u,.002,.998),uDef);}c/=56.;}vec3 g=wide(v,46.)*.5+wide(v,170.)*.5;
 c+=max(g-.0,0.)*uHalo;c=c*(1.+2.2*uFlash)+g*1.6*uFlash;
 vec2 q=(px-vec2(${W/2}.,${H*.4815}))/vec2(${W*.573},${H*.8857});float r=length(q);c*=1.-uVig*smoothstep(.35,1.18,r);
 if(uIris<1.)c*=smoothstep(uIris*1.35+.0001,uIris*1.35-.45,r);
 c*=uDim*uTint;
 vec3 k=max(c-.82,0.);c=min(c,vec3(.82))+k/(1.+k*2.6);
 c=pow(max(c,0.),vec3(1./2.2));float l=dot(c,vec3(.3,.56,.14));
 float gr=h2(px+floor(uT*30.+.5)*vec2(17.3,9.1))+h2(px*1.3+floor(uT*30.+.5)*vec2(7.1,19.7)+4.)-1.;c=mix(c,vec3(.885,.885,.89),uWhite);c+=gr*uGr*(.35+.65*sqrt(max(l*(1.15-l)*3.,0.)));
 c+=(h2(px*1.7+3.)-.5)/255.;O=vec4(c,1.);}`,'post');

gl.disable(gl.CULL_FACE);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
const over=()=>{gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA)};

// ---- pictures as textures
const upl=(src,o={})=>{const t=o.t||gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,src);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);if(o.mip){gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);if(ANI)gl.texParameterf(gl.TEXTURE_2D,ANI.TEXTURE_MAX_ANISOTROPY_EXT,8)}else gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);return t};
const tNone=(()=>{const c=document.createElement('canvas');c.width=c.height=4;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,4,4);return upl(c)})();
const tFoot=gl.createTexture(),tPers=gl.createTexture();let hasPers=false,footNow=-1;

// ---- a scene in space, one part of the open shutter
// s: {eye,tgt,fov,roll,ap,fd, objs:[{m,M,col,..}], c:[x,y,z], r, key:{d,c,r}, sky:c or fn(d), amb, rim:{d,c}, env, floor, pool}
const SKYD=[];for(let i=0;i<96;i++){const y=.08+.92*hal(i+1,2),a=hal(i+1,3)*2*Math.PI,r=Math.sqrt(1-y*y);SKYD.push([r*Math.cos(a),y,r*Math.sin(a)])}
let I=0,N=1; // which part of how many
const VPof=s=>{const V=M4.look(s.eye,s.tgt,s.roll||0);return M4.mul(M4.persp(s.fov,W/H,s.near||.03,s.far||80),V)};
const toPx=(s,p)=>{const q=M4.p(VPof(s),p);return[(q[0]*.5+.5)*W+(s.shift?s.shift[0]:0),(.5-q[1]*.5)*H+(s.shift?s.shift[1]:0),q[3]]};
const floorMesh={};
function scene(s){
 const i=(I*37)%N,j1=hal(I+1,2),j2=hal(I+1,3),j3=hal(I+1,5),j4=hal(I+1,7);
 let kd=v3.n(s.key.d);{const a=v3.n(v3.x(kd,[.3,1,.2])),b=v3.x(kd,a),r=Math.sqrt(j1)*(s.key.r??.10),p=j2*6.2832;kd=v3.n(v3.a(kd,v3.a(v3.k(a,r*Math.cos(p)),v3.k(b,r*Math.sin(p)))))}
 const n=Math.min(N,96),sd=SKYD[I%n];let ym=0;for(let k=0;k<n;k++)ym+=2*SKYD[k][1]/n;
 let sc=typeof s.sky=='function'?s.sky(sd):s.sky;sc=v3.k(sc,1/ym);
 const lightM=d=>{const e=v3.a(s.c,v3.k(d,s.r*2));return M4.mul(M4.ortho(s.r,.01,s.r*4),M4.look(e,s.c))};
 const kM=lightM(kd),sM=lightM(sd);
 const far=o=>{const m=o.M||M4.I();return Math.hypot(m[12]-s.eye[0],m[13]-s.eye[1],m[14]-s.eye[2])},list=s.objs.filter(o=>o&&!o.soft).concat(s.objs.filter(o=>o&&o.soft).sort((a,b)=>far(b)-far(a)));
 const drawAll=(p,shadow)=>{for(const o of list){if(!o||(shadow&&o.nosh))continue;const v={uM:o.M||M4.I(),uMode:o.mode||0,uK:o.k||[0,0,0,0],uRev:o.rev??1,uCut:o.cut||0,uPath:o.path||tNone,uTex:o.tex||tNone};if(o.mode==1){v.uQ0=o.q0;v.uQ1=o.q1}if(!shadow)Object.assign(v,{uCol:o.col||[.5,.5,.5],uCol2:o.col2||[o.seed||0,0,0],uEm:o.em||0,uFA:o.a??1,uLi:o.li??1});
   const bl=!shadow&&(o.soft||(o.a??1)<1);if(bl)over();if(!shadow&&o.nodepth)gl.disable(gl.DEPTH_TEST);set(p,v);gl.bindVertexArray(o.m.va);gl.drawElements(gl.TRIANGLES,o.m.n,gl.UNSIGNED_INT,0);if(!shadow&&o.nodepth)gl.enable(gl.DEPTH_TEST);if(bl&&!(s.a!=null&&s.a<1))gl.disable(gl.BLEND)}};
 gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.viewport(0,0,SM,SM);
 for(const [f,m] of [[smK,kM],[smS,sM]]){gl.bindFramebuffer(gl.FRAMEBUFFER,f.f);gl.clear(gl.DEPTH_BUFFER_BIT);if(s.noshadow)continue;use(pDep,{uVP:m});drawAll(pDep,true)}
 gl.bindFramebuffer(gl.FRAMEBUFFER,fMain);gl.viewport(0,0,W,H);if(!s.keep)gl.clear(gl.DEPTH_BUFFER_BIT);
 let eye=s.eye,tgt=s.tgt;let P=M4.persp(s.fov,W/H,s.near||.03,s.far||80);
 if(s.ap){const f=v3.n(v3.s(tgt,eye)),r=v3.n(v3.x(f,[0,1,0])),u=v3.x(r,f),q=Math.sqrt(j3)*s.ap,a=j4*6.2832,fd=s.fd||Math.hypot(...v3.s(tgt,eye));const o=v3.a(v3.k(r,q*Math.cos(a)),v3.k(u,q*Math.sin(a)));eye=v3.a(eye,o);const fp=v3.a(s.eye,v3.k(f,fd));tgt=fp}
 if(N>1){P[8]+=(hal(I+1,11)-.5)*2.2/W;P[9]+=(hal(I+1,13)-.5)*2.2/H}
 if(s.shift){P[8]-=s.shift[0]*2/W;P[9]+=s.shift[1]*2/H}
 const VP=M4.mul(P,M4.look(eye,tgt,s.roll||0));s.VP=VP;
 const com={uVP:VP,uEye:eye,uKD:kd,uKC:s.key.c,uSD:sd,uSC:sc,uAmb:s.amb||[0,0,0],uRD:s.rim?v3.n(s.rim.d):[0,1,0],uRC:s.rim?s.rim.c:[0,0,0],uKS:kM,uSS:sM,uKT:smK.t,uST:smS.t,uEnv:s.env||0,uSeed:I,uPool:s.pool||[0,0,0,0],uPap:s.pap||[.70,.70,.71],uSp:1,uPS:s.ps??1};
 use(pMesh,com);set(pMesh,{uTex:tNone,uPath:tNone,uF:tNone});if(s.a!=null&&s.a<1)over();else gl.disable(gl.BLEND);
 if(s.floor!==false){const f=s.floorM||M4.I();set(pMesh,{uM:f,uMode:0,uRev:1,uCut:0,uEm:0,uFA:1,uLi:1});gl.bindVertexArray(floorMesh.m.va);gl.drawElements(gl.TRIANGLES,floorMesh.m.n,gl.UNSIGNED_INT,0)}
 drawAll(pMesh,false);gl.disable(gl.DEPTH_TEST);over();
 return VP}
// flat letters that stand in the space of the last scene (hidden by things before them)
function inScene(VP,M,fn){gl.enable(gl.DEPTH_TEST);gl.depthMask(false);over();QP=M4.mul(VP,M);fn();QP=P2;gl.depthMask(true);gl.disable(gl.DEPTH_TEST)}

function begin(){gl.bindFramebuffer(gl.FRAMEBUFFER,fMain);gl.viewport(0,0,W,H);gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.disable(gl.DEPTH_TEST);over()}
// one shot over the open shutter -> added up into tAcc
function sumUp(t,shot){N=shot.n?shot.n(t):1;const sh=(shot.shutter||.62)/30;
 gl.bindFramebuffer(gl.FRAMEBUFFER,fAcc);gl.viewport(0,0,W,H);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
 for(I=0;I<N;I++){const tt=N>1?cl(t+((I+.5)/N-.5)*sh,shot.a-.02,shot.b+.02):t;begin();shot.draw(tt,t);
  gl.bindFramebuffer(gl.FRAMEBUFFER,fAcc);gl.viewport(0,0,W,H);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);full(pCopy,{T:tMain,w:1/N})}gl.disable(gl.BLEND)}
const POST={def:0,flash:0,dim:1,vig:.25,halo:.03,th:0,gr:.016,iris:1,tint:[1,1,1],sx:0,sy:0,vx:0,vy:0,zoom:0,white:0};
function lastPass(t,o){gl.bindTexture(gl.TEXTURE_2D,tRes);gl.generateMipmap(gl.TEXTURE_2D);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,W,H);
 full(pPost,{T:tRes,uDef:o.def,uFlash:o.flash,uT:t,uDim:o.dim,uVig:o.vig,uHalo:o.halo,uGr:o.gr,uIris:o.iris,uTh:o.th,uTint:o.tint,uSh:[o.sx,o.sy],uVe:[o.vx,o.vy],uZoom:o.zoom,uWhite:o.white});
 gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4))}
const postOf=(shot,t)=>Object.assign({},POST,shot.post?shot.post(t):{});
function gather(t,shot){sumUp(t,shot);gl.bindFramebuffer(gl.FRAMEBUFFER,fRes);full(pCopy,{T:tAcc,w:1});lastPass(t,postOf(shot,t))}
// two shots dissolved: mix 0 = only A, 1 = only B. shot.prep(t) (may be async) puts the shot's own footage in place first
async function gather2(tA,A,tB,B,mx){const a=postOf(A,tA),b=postOf(B,tB),o={};for(const k in a)o[k]=Array.isArray(a[k])?a[k].map((v,i)=>mix(v,b[k][i],mx)):mix(a[k],b[k],mx);
 if(A.prep)await A.prep(tA);sumUp(tA,A);gl.bindFramebuffer(gl.FRAMEBUFFER,fRes);full(pCopy,{T:tAcc,w:1-mx});
 if(B.prep)await B.prep(tB);sumUp(tB,B);gl.bindFramebuffer(gl.FRAMEBUFFER,fRes);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);full(pCopy,{T:tAcc,w:mx});gl.disable(gl.BLEND);lastPass(tB,o)}
