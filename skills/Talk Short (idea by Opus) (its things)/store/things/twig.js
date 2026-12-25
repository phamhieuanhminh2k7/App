THING('twig',{about:'a bare twig of grey clay with bark, buds and small leaves; it grows in from the left edge; things can hang from it',size:[3.1,.75,.1],origin:'middle',states:{grown:'0 .. 1 how far it has grown to the right'},colours:[],
 pictures:()=>{const o={full:'full.png'};for(let i=0;i<99;i+=3)o[i]='grow_'+String(i).padStart(3,'0')+'.png';return o},
 // the height of its wood at x (metres from its middle, -1.5 .. 1.2): where a thing hangs
 hangAt(x){const u=(x+1.55)*4-.8;return (1.02-.36*u+.0325*u*u+.13*Math.sin(u*1.25+.5)+.045*Math.sin(u*3.1))*.25},
 objs(M,o){const p=cl(o.state.grown??1),i=Math.min(96,Math.floor(p*99/3)*3),q=TH.I['twig/'+(p>=.995?'full':i)];return p<=0?[]:[picObj(M,q,q.w/2,q.h/2,3.1/q.w,o)]}});
