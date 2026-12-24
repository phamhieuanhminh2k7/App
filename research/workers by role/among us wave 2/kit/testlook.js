// node testlook.js look.js  -> prints nothing when every function paints and a whole film plays on a stand-in canvas
const fs=require('fs'), vm=require('vm'), path=require('path'); const P=require('./player.js');
const FN=['background','corridor','room','prop','crew','body','darkness','killFlash','taskBar','alert','voteTable','eject','caption','ending'];
let paint=0; const grad={addColorStop(){}};
const ctx=new Proxy({},{get(o,k){ if(k in o) return o[k]; if(k==='measureText') return s=>({width:String(s).length*30}); if(/Gradient$|Pattern$/.test(k)) return ()=>grad;
  if(k==='canvas') return {width:1080,height:1920}; if(k==='getTransform') return ()=>({a:1,d:1,e:0,f:0});
  const M='save restore translate scale rotate transform setTransform resetTransform beginPath closePath moveTo lineTo arc arcTo ellipse rect roundRect quadraticCurveTo bezierCurveTo fill stroke clip fillRect strokeRect clearRect fillText strokeText setLineDash drawImage'.split(' ');
  if(M.includes(k)) return (...a)=>{ if(/^(fill|stroke)/.test(k)) paint++; if(a.some(v=>typeof v==='number'&&!isFinite(v))) throw new Error(k+' got NaN'); if(k==='arc'&&a[2]<0) throw new Error('arc with negative radius'); if(k==='ellipse'&&(a[2]<0||a[3]<0)) throw new Error('ellipse with negative radius'); };
  return undefined; }, set(o,k,v){o[k]=v;return true;}});
try{
  const src=fs.readFileSync(process.argv[2],'utf8'); const box={module:{exports:{}},Math,String,Array,Object,Number,JSON}; vm.runInNewContext(src,box,{timeout:5000}); const L=box.module.exports;
  for(const f of FN) if(typeof L[f]!=='function') throw new Error('look.js lacks the function '+f);
  const c={name:'ANA',colour:'#e53e3e'}; const rows=Array.from({length:8},(_, i)=>({name:'N'+i,colour:'#3b6fe0',dead:i==1,voted:i>2,voters:i==3?['#e53e3e','#2fae5a']:[],votes:i==3?2:0,leading:i==3}));
  const calls=[['background',0],['corridor',{x:0,y:0,w:150,h:140}],['room',{x:0,y:0,w:520,h:400,name:'LAB'},{meeting:true,zoom:.55}],
    ...'table console engine crate bed reactor screen tank plant wires'.split(' ').flatMap(k=>[['prop',k,100,100,1.3,false],['prop',k,100,100,2.7,true]]),
    ...['stand','walk','task','kill'].flatMap(s=>[0,.5,1].map(p=>['crew',{...c,state:s,phase:p*3.3,facing:p<.5?-1:1,zoom:.55+p,progress:p}])),['body',{...c,zoom:1}],
    ...[0,.3,1].flatMap(p=>[['darkness',[{x:100,y:200,r:120},{x:600,y:900,r:200}],p,3],['killFlash',500,900,p,1],['taskBar',p],['alert','BODY REPORTED',p],['voteTable',{title:'VOTING',rows,p,t:30}],['eject',{name:'ANA',colour:c.colour,line:'ANA was not the impostor.',p,t:40}],['caption','The lights go out',p,12],['ending',{title:'IMPOSTOR WINS',name:'ANA',colour:c.colour,line:'ANA was the impostor.',p,t:55}]])];
  for(const [f,...a] of calls){ paint=0; try{ L[f](ctx,...a); }catch(e){ throw new Error(f+'('+JSON.stringify(a).slice(0,100)+') throws: '+e.message); } if(!paint && !(a[a.length-1]===0||a.includes(0)||(a[0]&&a[0].p===0)||f==='darkness')) throw new Error(f+' paints nothing for '+JSON.stringify(a).slice(0,100)); }
}catch(e){ console.log(e.message); }
