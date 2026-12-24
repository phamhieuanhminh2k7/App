// hand-written by the lead, only to test the checks (never shown to a model)
const INK='#1F2A24',TERRA='#C8643C',LEAF='#3E8E55',WATER='#3B86C8',CREAM='#F6F1E7';
const TL=[{name:'hook',from:0,to:3,move:'pop'},{name:'p1',from:3,to:7,move:'rise'},{name:'p2',from:7,to:11,move:'slide_left'},{name:'p3',from:11,to:15,move:'drop'},{name:'price',from:15,to:17,move:'fade'},{name:'end',from:17,to:20,move:'slide_right'}];
const k=(t,a)=>Math.max(0,Math.min(1,(t-a)/0.4));
function pot(g,x,y){g.group('product',()=>g.at(x,y,1,()=>{g.group('body',()=>g.rect(-200,0,400,300,{fill:TERRA,r:30}));g.group('rim',()=>g.rect(-230,-50,460,50,{fill:INK}));g.group('window',()=>g.rect(100,60,40,180,{fill:CREAM}));g.group('water',()=>g.rect(105,150,30,85,{fill:WATER}));g.group('plant',()=>{g.rect(-8,-200,16,150,{fill:LEAF});g.ellipse(-60,-170,60,30,{fill:LEAF})})}))}
video({timeline:TL,draw:(t,g)=>{g.group('bg',()=>g.rect(0,0,1080,1920,{fill:CREAM}));const m=TL.find(m=>t>=m.from&&t<m.to)||TL[5];const q=k(t,m.from);pot(g,540,1100);
const head={hook:'SIPPO drinks alone',p1:'30 days of water',p2:'A water window',p3:'No battery',price:'',end:'SIPPO'}[m.name];
if(head)g.group('headline',()=>{let x=540,y=300,s=70,a=1;if(m.move==='pop')s=40+30*q<44?44+26*q:40+30*q;if(m.move==='rise')y=360-60*q;if(m.move==='drop')y=240+60*q;if(m.move==='slide_left')x=640-100*q;if(m.move==='slide_right')x=480+60*q;g.text(head,x,y,s,{fill:INK,alpha:a})});
const n={p1:'pic1',p2:'pic2',p3:'pic3'}[m.name];if(n)g.group(n,()=>g.circle(200+600*(t-m.from)/4,1600,50,{fill:WATER}));
if(m.name==='price')g.group('price',()=>g.text('$24',540,1600,200,{fill:TERRA,alpha:0.2+0.8*q}));
if(m.name==='end'){g.group('price',()=>g.text('$24',540,500,90,{fill:TERRA}));g.group('button',()=>{g.rect(240+60*q,1600,500,140,{fill:INK,r:70});g.text('Order yours',490+60*q,1670,60,{fill:CREAM})})}}});
