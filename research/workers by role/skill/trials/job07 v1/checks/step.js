// runs the joined code every 0.1 s against a stand-in canvas: errors, NaN, inside the frame, doubled pieces, board the right way up
const fs=require('fs');
const [state,draw]=new Function(fs.readFileSync(process.argv[2],'utf8')+';return [state,draw]')();
const out=[];
for(let i=0;i<=200;i++){
  const t=i/10, texts=[];
  const c={fillRect:(...a)=>{if(a.some(v=>!Number.isFinite(v)))out.push(`t=${t}: rect NaN [code]`)},
    fillText:(s,x,y)=>{texts.push([s,x,y]);if(!Number.isFinite(x+y)||x<0||x>1080||y<0||y>1920)out.push(`t=${t}: "${s}" outside [code]`)},strokeText(){}};
  draw(c,t);
  const rest=state(t).filter(p=>!p.moving).map(p=>p.sq);
  if(new Set(rest).size<rest.length) out.push(`t=${t}: two pieces on one square [moves]`);
  if(i===0){
    const k=s=>state(0).find(p=>p.kind==='king'&&p.side===s), w=k('white'), b=k('black');
    if(w&&b&&!(w.at[1]>b.at[1])) out.push('t=0: white is not at the bottom [code]');
  }
}
console.log([...new Set(out)].slice(0,10).join('\n'));
