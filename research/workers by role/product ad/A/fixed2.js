const C="#F6F1E7", I="#1F2A24", T="#C8643C", L="#3E8E55", W="#3B86C8";
const timeline=[
  {name:"hook",from:0,to:3,move:"pop"},
  {name:"p1",from:3,to:7,move:"slide_left"},
  {name:"p2",from:7,to:10.5,move:"rise"},
  {name:"p3",from:10.5,to:14,move:"slide_right"},
  {name:"price",from:14,to:16.5,move:"drop"},
  {name:"end",from:16.5,to:20,move:"pop"}
];
const clamp=v=>Math.max(0,Math.min(1,v));
const ease=v=>1-Math.pow(1-clamp(v),2);

function product(g,x,y,s,level){
  g.group("product",()=>{
    g.at(x,y,s,()=>{
      g.group("body",()=>g.poly([[-150,-260],[150,-260],[115,0],[-115,0]],{fill:T}));
      g.group("rim",()=>g.rect(-170,-310,340,50,{fill:I,r:14}));
      g.group("window",()=>{
        g.rect(-30,-228,60,188,{fill:I,r:20});
        g.rect(-22,-220,44,172,{fill:C,r:14});
      });
      g.group("water",()=>{
        const h=160*level;
        g.rect(-18,-52-h,36,h,{fill:W,r:8});
      });
      g.group("plant",()=>{
        g.line(0,-310,0,-470,{stroke:L,width:16});
        g.ellipse(-65,-400,70,32,{fill:L,turn:25});
        g.ellipse(65,-435,70,32,{fill:L,turn:-25});
        g.ellipse(0,-495,36,55,{fill:L});
      });
    });
  });
}
function words(g,name,str,x,y,size,color,bold){
  g.group(name,()=>g.text(str,x,y,size,{fill:color||I,bold:!!bold}));
}
function draw(t,g){
  let m=timeline[0];
  for(const k of timeline) if(t+1e-6>=k.from) m=k;
  const lt=Math.max(0,t-m.from);
  const e=ease(lt/0.4);
  g.group("bg",()=>g.rect(0,0,1080,1920,{fill:C}));

  if(m.name==="hook"){
    g.group("headline",()=>g.at(540,300,0.5+0.5*e,()=>g.text("SIPPO",0,0,220,{fill:I,bold:true})));
    words(g,"sub","Forgot to water again?",540,520,64,I,true);
    product(g,540,1680,1.4+0.4*e,0.85);
  }
  else if(m.name==="p1"){
    words(g,"headline","30 days",540+150*(1-e),170,150,I,true);
    words(g,"sub","It waters itself",540,300,56);
    const p=clamp((lt-0.4)/3);
    const days=Math.floor(p*30+1e-6);
    g.group("pic1",()=>{
      for(let i=0;i<30;i++){
        const x=118+(i%10)*86, y=370+Math.floor(i/10)*86;
        g.rect(x,y,70,70,{fill:I,r:12,alpha:0.15});
        if(i<days) g.rect(x,y,70,70,{fill:L,r:12});
      }
    });
    product(g,540,1720,1.96,0.95-0.75*p);
  }
  else if(m.name==="p2"){
    words(g,"headline","See the window",540,170+45*(1-e),110,I,true);
    words(g,"sub","Know when to refill",540,300,56);
    const p=ease((lt-0.5)/2.2);
    const level=0.9-0.65*p;
    g.group("pic2",()=>{
      g.rect(460,360,160,260,{fill:I,r:36});
      g.rect(474,372,132,236,{fill:C,r:26});
      const h=220*level;
      g.rect(486,598-h,108,h,{fill:W,r:14});
      const y=598-h;
      g.poly([[360,y-35],[445,y],[360,y+35]],{fill:T});
      for(let i=0;i<5;i++) g.line(645,400+i*45,710,400+i*45,{stroke:I,width:10});
    });
    product(g,540,1720,1.96,level);
  }
  else if(m.name==="p3"){
    words(g,"headline","No battery",540-110*(1-e),170,130,I,true);
    words(g,"sub","No plug. No wires.",540,300,56);
    g.group("pic3",()=>{
      g.at(142.5,-21.25,0.75,()=>{
        g.line(300,760,300,850,{stroke:I,width:18});
        g.rect(230,620,140,150,{fill:I,r:30});
        g.rect(255,540,24,90,{fill:I,r:8});
        g.rect(321,540,24,90,{fill:I,r:8});
        g.rect(690,570,140,250,{fill:I,r:24});
        g.rect(730,535,60,45,{fill:I,r:8});
        g.rect(715,720,90,70,{fill:L,r:10});
        const a=ease((lt-0.5)/0.6), b=ease((lt-1.2)/0.6);
        for(const [cx,p] of [[300,a],[760,b]]){
          if(p>0){
            g.line(cx-130,550,cx-130+260*p,550+280*p,{stroke:T,width:30});
            g.line(cx+130,550,cx+130-260*p,550+280*p,{stroke:T,width:30});
          }
        }
      });
    });
    product(g,540,1720,1.96,0.7);
  }
  else if(m.name==="price"){
    words(g,"price","$24",540,400-130*(1-e),340,T,true);
    words(g,"sub","Happy plants, less fuss",540,625,52);
    product(g,540,1700,1.8,0.7);
  }
  else{
    words(g,"headline","SIPPO",540,230,190,I,true);
    words(g,"price","$24",540,460,170,T,true);
    product(g,540,1460,1.4,0.85);
    g.group("button",()=>g.at(540,1650,0.6+0.4*e,()=>{
      g.rect(-320,-90,640,180,{fill:I,r:90});
      g.text("Get yours",0,0,80,{fill:C,bold:true});
    }));
  }
}
video({timeline,draw});
